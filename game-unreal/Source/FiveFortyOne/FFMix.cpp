#include "FFMix.h"
#include "FFStage.h"
#include "FFCountry.h"
#include "FFHero.h"
#include "Camera/CameraComponent.h"
#include "Components/AudioComponent.h"
#include "Dom/JsonObject.h"
#include "Kismet/GameplayStatics.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"
#include "Serialization/JsonReader.h"
#include "Serialization/JsonSerializer.h"
#include "Sound/SoundAttenuation.h"
#include "Sound/SoundBase.h"

// (Tools/sound/mix.py works the same rules through without a sound; whoever changes one changes the other)
static float Voice = .75f; static FString FFBase(FString N) { while (N.Len() && FChar::IsDigit(N[N.Len() - 1])) N.LeftChopInline(1); return N; }

static bool FFTuned(const FString& K) { for (const TCHAR* P : {TEXT("bell"), TEXT("organ"), TEXT("clocks"), TEXT("card_"), TEXT("hum_"), TEXT("tune_")}) if (K.StartsWith(P)) return true; return false; } // what has a pitch keeps it: six strokes of one bell are one note

FFFMix::FFFMix(AFFStage& Of) : S(Of)
{
	FString Js; TSharedPtr<FJsonObject> J; if (!FFileHelper::LoadFileToString(Js, *(FPaths::ProjectContentDir() / TEXT("Data/mix.json"))) || !FJsonSerializer::Deserialize(TJsonReaderFactory<>::Create(Js), J) || !J) { UE_LOG(LogTemp, Warning, TEXT("541| no mix.json: nothing will be heard but voices")); return; }
	double Vo = 0; if (J->TryGetNumberField(TEXT("voice"), Vo)) Voice = Vo; Rest = J->GetNumberField(TEXT("rest")); Most = J->GetIntegerField(TEXT("most")); auto Num = [](const TSharedPtr<FJsonValue>& V, int32 I) { return float(V->AsArray()[I]->AsNumber()); };
	for (const auto& P : J->GetObjectField(TEXT("beds"))->Values) Beds.Add(FString(P.Key), P.Value->AsNumber()); for (const auto& P : J->GetObjectField(TEXT("heard"))->Values) Secs.Add(FString(P.Key), P.Value->AsNumber());
	for (const auto& P : J->GetObjectField(TEXT("moments"))->Values) Moments.Add(FString(P.Key), FVector2f(Num(P.Value, 0), Num(P.Value, 1))); for (const auto& P : J->GetObjectField(TEXT("music"))->Values) Tunes.Add(FString(P.Key), FVector2f(Num(P.Value, 0), Num(P.Value, 1)));
	for (const auto& P : J->GetObjectField(TEXT("far"))->Values) Far.Add(FString(P.Key), FFar{P.Value->AsArray()[0]->AsString(), Num(P.Value, 1), Num(P.Value, 2), Num(P.Value, 3)});
	for (const auto& P : J->GetObjectField(TEXT("sounds"))->Values) { TArray<FRow>& R = Rows.Add(FString(P.Key)); for (const auto& Q : P.Value->AsArray()) R.Add(FRow{Num(Q, 0), Num(Q, 1), Num(Q, 2), int32(Num(Q, 3))}); }
	const TSharedPtr<FJsonObject>* Pl = nullptr; if (J->TryGetObjectField(TEXT("places"), Pl) && (*Pl)->TryGetObjectField(UGameplayStatics::GetCurrentLevelName(&S), Pl)) // (Pl: now this place alone)
	{
		for (const auto& P : (*Pl)->GetObjectField(TEXT("beds"))->Values) { FHere H; H.V = Num(P.Value, 0); P.Value->AsArray()[1]->AsString().ParseIntoArrayWS(H.With); H.When = int32(Num(P.Value, 2)); Here.Add(FString(P.Key), H); }
		for (const auto& P : (*Pl)->GetObjectField(TEXT("music"))->Values) HereTunes.Add(FString(P.Key), FVector3f(Num(P.Value, 0), Num(P.Value, 1), Num(P.Value, 2)));
	}
	UE_LOG(LogTemp, Display, TEXT("541| the desk: %d sounds, %d beds"), Rows.Num(), Beds.Num());
	// The tone of a room under everything, for as long as the place lasts: a scene that asks only for machines or murmur was at nothing at all once their few seconds were over (28-Office: 36 of 194 s). It is in none of the lists, so nobody can hush it; and not on the tape, because the film lays the same under itself (STILL in Tools/port/mix.py)
	double Still = 0; if (J->TryGetNumberField(TEXT("still"), Still) && Still > 0) if (USoundBase* W = S.Sound(TEXT("loop_room"))) if (UAudioComponent* A = UGameplayStatics::CreateSound2D(&S, W, 1, 1, 0, nullptr, false, false)) { S.Keep.Add(A); A->FadeIn(.8f, float(Still), FMath::FRand() * 5); }
}

int32 FFFMix::Talk() const { int32 N = 0; for (const auto& V : S.Voices) N += V.Value.End > S.Film; return N; }
void FFFMix::Stop(const FString& G, float Over) { if (FOn O; On.RemoveAndCopyValue(G, O)) { if (O.A.IsValid()) O.A->FadeOut(Over, 0); S.Note(TEXT("stop"), G, Over); Quiet = S.Film; } }
void FFFMix::Start(const FString& N, float V)
{
	S.Note(TEXT("loop"), TEXT("loop_") + N, V); if (USoundBase* W = S.Sound(TEXT("loop_") + N)) if (UAudioComponent* A = UGameplayStatics::CreateSound2D(&S, W, 1, 1, 0, nullptr, false, false)) { A->FadeIn(.8f, V, FMath::FRand() * 5); S.Loops.Add(FName(N), A); }
}
void FFFMix::End(const FString& N, float Over) { S.Note(TEXT("hush"), TEXT("loop_") + N, Over); if (TObjectPtr<UAudioComponent>* L = S.Loops.Find(FName(N))) { if (*L) (*L)->FadeOut(Over, 0); S.Loops.Remove(FName(N)); } }

void FFFMix::Tick()
{
	const float T = S.Film; for (auto I = On.CreateIterator(); I; ++I) if (I.Value().End <= T) { Quiet = FMath::Max(Quiet, I.Value().End); I.RemoveCurrent(); }
	for (auto& V : S.Voices) if (UAudioComponent* A = V.Value.A.Get()) if (V.Value.End > T && A->VolumeMultiplier != Voice) A->SetVolumeMultiplier(Voice); // (they left the game at -9 LUFS, louder than the shells)
	const bool bTalks = Talk() > 0; if (bSpoke && !bTalks) Quiet = T; bSpoke = bTalks;
	if (bTalks) { TArray<FString> Low; for (const auto& P : On) if (P.Value.Rank == 1 && P.Value.End > T + .2f) Low.Add(P.Key); for (const FString& G : Low) Stop(G); }
	for (auto I = Brief.CreateIterator(); I; ++I) if (I.Value() <= T) { End(I.Key(), 1.5f); On.Remove(TEXT("~") + I.Key()); Quiet = T; I.RemoveCurrent(); }
	for (auto& P : Next) if (T >= P.Value) { const FFar& F = Far[P.Key]; P.Value = T + (Put(F.N, F.V, FMath::FRandRange(-1.f, 1.f), 1, true) ? FMath::FRandRange(F.Lo, F.Hi) : 1); }
	if (Tune.Len() && T >= TuneEnd) { S.Note(TEXT("music"), FString(), 4); if (S.Band) S.Band->FadeOut(4, 0); S.Band = nullptr; Tune.Reset(); if (const FVector3f* H = HereTunes.Find(Want)) if (H->Z > 0) Again = T + H->Z; Under(); }
	if (T >= Again) Music(FString(Want)); if (Lies.Num()) Sky();
}

void FFFMix::Sky() // birds by day, crickets after dark. "day" on the tape is how light it was, for the film (Tools/port/mix.py)
{
	const float K = S.Cn.IsValid() ? S.Cn->DayK : 1; if (FMath::Abs(K - Light) < .02f) return; Light = K; S.Note(TEXT("day"), FString(), K);
	for (const FString& N : Lies) if (const FHere* H = Here.Find(N)) if (H->When) if (TObjectPtr<UAudioComponent>* L = S.Loops.Find(FName(N))) if (*L) (*L)->SetVolumeMultiplier(FMath::Max(.02f, H->When > 0 ? K : 1 - K));
}

bool FFFMix::Put(const FString& N, float V, float Pan, float Pitch, bool bFar)
{
	const float T = S.Film; const FString K = FFBase(N); const TArray<FRow>* R = Rows.Find(K); if (!R) R = Rows.Find(TEXT("*")); if (!R || !R->Num()) return false; const FRow* Q = R->FindByPredicate([V](const FRow& A) { return V >= A.From; }); if (!Q) Q = &R->Last();
	const float Vol = bFar ? V : V * Q->Times; const int32 Rank = Q->Rank; if (!Rank || Vol <= 0) return false; auto Since = [this, T](const FString& A) { const float* L = Last.Find(A); return L ? T - *L : 99.f; };
	if (!bFar && Since(K) < Q->Gap && !(K == TEXT("boom") && Since(TEXT("incoming")) < FMath::Min(2.f, Since(K)))) return false; // (one that was heard coming is heard, and only that one)
	const FString G = K == TEXT("incoming") || K == TEXT("boom") ? TEXT("shell") : K.StartsWith(TEXT("zip")) ? TEXT("zip") : K == TEXT("tick") || K == TEXT("tock") ? TEXT("clock") : K; const FOn* Was = On.Find(G); const int32 Speak = Talk(); int32 Live = On.Num() - (Was ? 1 : 0);
	if (Rank == 1 && (Speak || Live || T - Quiet < Rest)) return false;
	while (!Was && Live + Speak >= Most) { FString Low; int32 L = Rank; for (const auto& P : On) if (P.Value.Rank < L && P.Key[0] != '~') { L = P.Value.Rank; Low = P.Key; } if (Low.IsEmpty()) break; Stop(Low); Live--; }
	if (!Was && Live + Speak >= Most && Rank < 3) return false;
	USoundBase* W = S.Sound(K == TEXT("gun") ? FString(TEXT("shot_far")) : N); if (!W) { UE_LOG(LogTemp, Warning, TEXT("541| no sound %s"), *N); return false; }
	Last.Add(K, T); S.Note(TEXT("sfx"), W->GetName(), Vol, Pan, Pitch); const float Hz = Pitch * (FFTuned(K) ? 1 : FMath::FRandRange(.97f, 1.03f)); UAudioComponent* A = nullptr;
	if (FMath::Abs(Pan) < .03f) A = UGameplayStatics::SpawnSound2D(&S, W, Vol, Hz);
	else { const FRotator Y(0, S.Me->Cam->GetComponentRotation().Yaw, 0); const float P = FMath::Clamp(Pan, -1.f, 1.f); A = UGameplayStatics::SpawnSoundAtLocation(&S, W, S.Me->EyeAt() + Y.RotateVector(FVector(FMath::Sqrt(1 - P * P), P, 0)) * 200, FRotator::ZeroRotator, Vol, Hz, 0, S.Beside); }
	const float* L = Secs.Find(K); FOn& O = On.FindOrAdd(G, FOn{0, 0, nullptr}); O.End = FMath::Max(O.End, T + (L ? *L : 1.f) / FMath::Max(.1f, Pitch)); O.Rank = FMath::Max(O.Rank, Rank); O.A = A; return true;
}

void FFFMix::Under() // of the beds that were asked for the loudest, alone; and none while there is music. But a place with something of its own has that, for as long as its music is asked for, heard or not
{
	TArray<FString> Lie; if (Want.Len()) for (const auto& P : Here) if (P.Value.With.Contains(Want)) Lie.Add(P.Key); for (auto I = Lies.CreateIterator(); I; ++I) if (!Lie.Contains(*I)) { End(*I, 3); I.RemoveCurrent(); }
	if (Lie.Num()) { if (Bed.Len()) End(Bed, 1.5f); Bed.Reset(); bool bNew = false; for (const FString& N : Lie) if (!Lies.Contains(N)) { Start(N, Here[N].V); Lies.Add(N); bNew = true; } if (bNew) { Light = -1; Sky(); } return; }
	FString B; float V = -1; if (Tune.IsEmpty()) for (const auto& P : Asked) if (Beds.Contains(P.Key) && P.Value > V) { V = P.Value; B = P.Key; }
	if (B == Bed) return; if (Bed.Len()) End(Bed, 1.5f); if (B.Len()) Start(B, Beds[B]); Bed = B;
}
void FFFMix::Loop(const FString& N, float V)
{
	const float Was = Asked.FindRef(N); Asked.Add(N, V); if (Far.Contains(N) && !Next.Contains(N)) Next.Add(N, S.Film + FMath::FRandRange(2.f, 5.f));
	if (const FVector2f* M = Moments.Find(N)) if (M->X > 0 && V > Was * 1.3f && !Brief.Contains(N) && On.Num() + Talk() < Most) { Brief.Add(N, S.Film + M->Y); On.Add(TEXT("~") + N, FOn{S.Film + M->Y + 9, 2, nullptr}); Start(N, M->X); }
	Under();
}
void FFFMix::Hush(const FString& N) { TArray<FString> Out; if (N.IsEmpty()) Asked.GetKeys(Out); else Out.Add(N); for (const FString& K : Out) { Asked.Remove(K); Next.Remove(K); if (float* B = Brief.Find(K)) *B = S.Film; } Under(); }
void FFFMix::Music(const FString& N)
{
	Want = N; Again = 1e9f; const FVector3f* H = HereTunes.Find(N); const FVector2f M = H ? FVector2f(H->X, H->Y) : Tunes.FindRef(N); const bool bAny = N.Len() && M.X > 0; if (Tune.Len() && !(bAny && Tune == N)) { S.Note(TEXT("music"), FString(), 1.6f); if (S.Band) S.Band->FadeOut(1.6f, 0); S.Band = nullptr; Tune.Reset(); }
	if (bAny && Tune.IsEmpty()) { Tune = N; TuneEnd = S.Film + M.Y; S.Note(TEXT("music"), TEXT("music_") + N, M.X); if (USoundBase* W = S.Sound(TEXT("music_") + N)) { S.Band = UGameplayStatics::CreateSound2D(&S, W, 1, 1, 0, nullptr, false, false); if (S.Band) S.Band->FadeIn(.8f, M.X); } }
	Under();
}

void FFFMix::Keep() { if (Tune.Len()) TuneEnd = 1e9f; }
void FFFMix::Away(float Over) { Want.Reset(); Again = 1e9f; if (Tune.Len()) { S.Note(TEXT("music"), FString(), Over); if (S.Band) S.Band->FadeOut(Over, 0); S.Band = nullptr; Tune.Reset(); } Under(); }

// ---------------------------------------------------------------- what the scenes call. "?" on the tape is what was asked for, whatever became of it
static bool FFCharge(const UObject* O, const TCHAR* N) { return N && !FCString::Strcmp(N, TEXT("murmur")) && UGameplayStatics::GetCurrentLevelName(O) == TEXT("Set"); } // out here the murmur is men, not a hall full of people talking
void AFFStage::Sfx(const TCHAR* N, float V, float Pan, float Wait, float Pitch)
{
	if (bSkips || FCString::Strncmp(N, TEXT("boots_"), 6) == 0 || FCString::Strncmp(N, TEXT("step_"), 5) == 0 || FCString::Strcmp(N, TEXT("bare")) == 0) return; // nobody stomps (12-28: "I hate the stomping sounds")
	if (Wait > 0) { const FString Copy(N); Later.Emplace(Wait, [this, Copy, V, Pan, Pitch] { Sfx(*Copy, V, Pan, 0, Pitch); }); return; }
	if (FMath::IsNearlyEqual(V, .30f, 1e-4f) && FCString::Strcmp(N, TEXT("shot_far")) == 0) N = TEXT("gun"); // (FFFight.cpp: a round of their machine gun. It says when to stay down, so it is not one of the stray shots)
	Note(TEXT("?sfx"), N, V, Pan, Pitch); if (!SoundDesk) SoundDesk = MakeShared<FFFMix>(*this); SoundDesk->Sfx(N, V, Pan, Pitch);
}
void AFFStage::Loop(const TCHAR* N, float V) { if (FFCharge(this, N)) N = TEXT("men"); Note(TEXT("?loop"), FString(TEXT("loop_")) + N, V); if (!SoundDesk) SoundDesk = MakeShared<FFFMix>(*this); SoundDesk->Loop(N, V); }
void AFFStage::Hush(const TCHAR* N) { if (FFCharge(this, N)) N = TEXT("men"); Note(TEXT("?hush"), N ? FString(TEXT("loop_")) + N : FString(TEXT("*"))); if (SoundDesk) SoundDesk->Hush(N ? FString(N) : FString()); }
void AFFStage::Music(const TCHAR* N) { const FName K = N ? FName(N) : NAME_None; if (K == BandName) return; BandName = K; Note(TEXT("?music"), N ? FString(TEXT("music_")) + N : FString(), .62f); if (!SoundDesk) SoundDesk = MakeShared<FFFMix>(*this); SoundDesk->Music(N ? FString(N) : FString()); }

// ---------------------------------------------------------------- what is not said any more: Content/Data/cut.json, two lines in three (12-28, 4:05 PM: "there's so many voices going on bro"). Out of the file, and it is said again
bool FFCut(const FString& Line)
{
	static TSet<FString> Out; static bool bRead = false; if (!bRead) { bRead = true; FString Js; TArray<TSharedPtr<FJsonValue>> A; if (FFileHelper::LoadFileToString(Js, *(FPaths::ProjectContentDir() / TEXT("Data/cut.json"))) && FJsonSerializer::Deserialize(TJsonReaderFactory<>::Create(Js), A)) for (const auto& V : A) Out.Add(V->AsString()); UE_LOG(LogTemp, Display, TEXT("541| %d lines are not said any more"), Out.Num()); }
	return Out.Contains(Line);
}
