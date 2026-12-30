// The fight: who runs, who shoots, who is hit, and what you do about it. Everybody can be hit by anybody
#include "FFStage.h"
#include "FFFigure.h"
#include "FFHerd.h"
#include "FFHero.h"
#include "FFLand.h"
#include "Animation/AnimSequence.h"
#include "Camera/CameraComponent.h"
#include "Components/DecalComponent.h"
#include "Components/DirectionalLightComponent.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "HAL/IConsoleManager.h"
#include "Components/SceneCaptureComponent2D.h"
#include "Engine/TextureRenderTarget2D.h"
#include "ProceduralMeshComponent.h"
#include "Components/PointLightComponent.h"
#include "Components/SpotLightComponent.h"
#include "Components/SkeletalMeshComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Dom/JsonObject.h"
#include "Engine/SkeletalMesh.h"
#include "Engine/StaticMesh.h"
#include "HAL/PlatformMisc.h"
#include "Kismet/GameplayStatics.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"
#include "Serialization/JsonReader.h"
#include "Serialization/JsonSerializer.h"
#include "Engine/Engine.h"
#include "Engine/GameViewportClient.h"
#include "Rendering/DrawElements.h"
#include "Widgets/SLeafWidget.h"
void FFRuns(class AFFStage* S, float After, TFunction<bool(FVector2D&)> Where); bool FFDrain(class AFFStage* S, double X, double Z); FQuat FFSlope(class AFFStage* S, double X, double Z, float Rad, double& Deep); void FFPool(class AFFStage* S, class AFFFigure* F); // what runs out of somebody, where he lies

static const double TZ = 64, OZ = -112;
static float Damp(float A, float B, float K, float Dt) { return FMath::Lerp(A, B, 1 - FMath::Exp(-K * Dt)); }
static float Cl(float V, float A = 0, float B = 1) { return FMath::Clamp(V, A, B); }
static float Mix(float A, float B, float K) { return FMath::Lerp(A, B, K); }
// how high the water stands at this place in the field, or far below everything. field.py writes the list down when it fills the holes: x, z, how far round, level
double FFWater(double X, double Z)
{
	static const TArray<FVector4> Pools = [] { TArray<FVector4> O; FString Text; TArray<TSharedPtr<FJsonValue>> A; if (FFileHelper::LoadFileToString(Text, *(FPaths::ProjectContentDir() / TEXT("Data/pools.json"))) && FJsonSerializer::Deserialize(TJsonReaderFactory<>::Create(Text), A)) for (const TSharedPtr<FJsonValue>& V : A) { const TArray<TSharedPtr<FJsonValue>>& Q = V->AsArray(); if (Q.Num() == 4) O.Add(FVector4(Q[0]->AsNumber(), Q[1]->AsNumber(), Q[2]->AsNumber(), Q[3]->AsNumber())); } UE_LOG(LogTemp, Display, TEXT("541| %d pools"), O.Num()); return O; }();
	double L = -99; for (const FVector4& P : Pools) if ((X - P.X) * (X - P.X) + (Z - P.Y) * (Z - P.Y) < P.Z * P.Z) L = FMath::Max(L, double(P.W)); return L;
}

// the other seven. Where each of them runs, beside you
struct FFFMate { const TCHAR* Body; const TCHAR* First; const TCHAR* Last; int32 Age; float Ox, Oz; };
static const FFFMate Mates[] = {
	{TEXT("soldier_Military_Male_04"), TEXT("Bram"), TEXT("Holloway"), 19, 1.2f, -1.7f}, {TEXT("soldier_Military_Male_01"), TEXT("Corin"), TEXT("Ashby"), 44, 1.9f, -2.6f}, {TEXT("soldier_Military_Male_02"), TEXT("Jory"), TEXT("Pell"), 23, -1.9f, -3.4f}, {TEXT("soldier_Military_Male_06"), TEXT("Osric"), TEXT("Vane"), 31, 3.1f, -1.4f},
	{TEXT("soldier_Military_Male_05"), TEXT("Pavo"), TEXT("Lindqvist"), 20, -2.8f, -.8f}, {TEXT("soldier_Military_Male_24"), TEXT("Teodor"), TEXT("Marsh"), 27, -1.3f, -2.2f}, {TEXT("soldier_Military_Female_01"), TEXT("Milo"), TEXT("Quill"), 18, -3.3f, -1.9f}};
enum { BRAM, CORIN, JORY, OSRIC, PAVO, TEODOR, MILO };

// ================================================================ a bullet stops in the first body in its way, whoever it is
struct FFFHit { enum { NOBODY, MAN, FOE, KNOWN, YOU, MUD }; int32 What = NOBODY; float K = 0; AFFHerd* H = nullptr; int32 I = -1; FFFoe* E = nullptr; AFFFigure* F = nullptr; FVector At = FVector::ZeroVector; };
// a rifle with somebody's name on it, lying where he left it
struct FFFLeft { FVector At = FVector::ZeroVector; UStaticMeshComponent* M = nullptr; FString Label; int32 Kind = 0; bool bGone = false; };
void FFShot(AFFStage* S, AFFFigure* F, FVector Way);

struct FFFBrawl : TSharedFromThis<FFFBrawl>
{
	enum { PLAIN, FORM, LIGHTER, FLOWER }; enum { RUN, AIM, STAB, JUDGE, BACK }; enum { NONE = -1, HIM = -2, SEVEN = -3 }; // what a rifle turns out to be; what a man is doing; whom he is after (from nought up, one of the crowd)
	AFFStage& S; explicit FFFBrawl(AFFStage& In) : S(In) {}
	float Life = 1, Heal = 0, Safe = 0, Arc = 0, Swing = 0, Cross = 0, Next = 0, Heard = 0, JudgeT = 0, EyeT = 0, SendT = 3; int32 Mine = 0, Owed = 0, JudgeMan = -1, JudgeSq = -1, Downs = 0, Took = 0, Mags = 0, Kind = PLAIN, Since = 0, Aimers = 0, Blades = 0, Fist = 0, Spot = 0; bool bDown = false, bCalm = false, bLast = false, bLaid = false, bBegun = false, bLit = false, bOver = false, bWaits = false;
	double Foremost = 1e9, FellAt = 1e9; float AstrayT = -99; int32 Knocked = 0; bool bAstray = false, bGoalWas = false; FString GoalWas, SubWas; // how far you have come; where you fell, and how often there; whether you are walking back
	double StX = 0, StZ = 0; float Still = 0, NextUs = 0, CountT = 0; int32 Over = -1; // where you were last seen to move, for how long you have not; when the next of yours comes over the top; whoever is standing over you
	TArray<FFFLeft> Left; AFFFigure* Him = nullptr; UStaticMeshComponent* Form = nullptr; struct FSev { float T = 2, Aim = 0, C = 0, Vy = 0, Rest = 1; int32 Tg = -1, H = -1; double X = 0, Z = 0; bool bAt = false; }; FSev Sev[7]; TMap<AFFFigure*, int32> Bruise; AFFHerd* NearH = nullptr; int32 NearI = -1, NearL = -1; float NearT = -1;

	FFFoe* Also(AFFFigure* F) { TUniquePtr<FFFoe> E = MakeUnique<FFFoe>(); E->F = F; S.Foes.Add(MoveTemp(E)); return S.Foes.Last().Get(); }
	bool Up(int32 I) const { return S.Sq.IsValidIndex(I) && S.Sq[I]->bAlive; }
	double Far(double X, double Z) const { return FVector2D(X - S.Me->X, Z - S.Me->Z).Size(); }
	float Pan(double X, double Z) const { const double DX = X - S.Me->X, DZ = Z - S.Me->Z, L = FMath::Max(1., FVector2D(DX, DZ).Size()); return Cl(float((DX * FMath::Cos(S.Me->Yaw) - DZ * FMath::Sin(S.Me->Yaw)) / L), -.9f, .9f); }
	static float Tall(const AFFFigure* F) { return F->Pose == "cower" || F->Pose == "sit" || F->Pose == "sitsleep" ? 100 : F->Pose == "crouch" ? 130 : 178; }

	FFFHit Bullet(const FVector& P, const FVector& D, float Reach, bool bYours, bool bFlat = false) const
	{
		FFFHit B; B.K = Reach; if (!bFlat) for (float K = 120; K < Reach; K += 120) { const FVector Q = P + D * K; if (Q.Z > 700) break; if (Q.Z < S.Ground(Q.X / 100, Q.Y / 100) * 100 - 3) { B.K = K; B.What = FFFHit::MUD; break; } } // the mud stops it too, so a hole is worth having
		auto Try = [&](double X, double Y, double Z, float High, float Rad, bool bHelp, int32 W)
		{
			const double CX = X * 100 - P.X, CY = Z * 100 - P.Y, L = D.X * D.X + D.Y * D.Y; if (L < .02) return false; const double K = (CX * D.X + CY * D.Y) / L; if (K < 45 || K > B.K + (bHelp ? 260 : 20)) return false; if (bHelp) Rad += 6 + S.WideAim * 40 + K * .0035;
			if (FMath::Square(CX - D.X * K) + FMath::Square(CY - D.Y * K) > Rad * Rad) return false; if (!bFlat) { const double H = P.Z + D.Z * K - Y * 100, More = bHelp ? 14 + K * .003 : 2; if (H < -More || H > High + More) return false; } B = FFFHit(); B.K = K; B.What = W; return true;
		};
		for (AFFHerd* H : {S.Ours.Get(), S.Theirs.Get()}) if (H) for (const AFFHerd::FMan& M : H->Men) if (!M.bHid && !M.bDead && Try(M.X, M.Y, M.Z, 178 * M.Size, 24, bYours && H == S.Theirs, FFFHit::MAN)) { B.H = H; B.I = M.I; }
		for (const auto& E : S.Foes) if (!E->bDead && E->F->Shown() && Try(E->F->X, E->F->Y, E->F->Z, Tall(E->F), 25, bYours, FFFHit::FOE)) B.E = E.Get();
		for (const TArray<AFFFigure*>* L : {&S.Sq, &S.Posts, &S.Gunners}) for (AFFFigure* F : *L) if (F->bAlive && F->Shown() && Try(F->X, F->Y, F->Z, Tall(F), 24, bYours && L == &S.Gunners, FFFHit::KNOWN)) B.F = F;
		if (Him && Him->bAlive && Him->Shown() && Try(Him->X, Him->Y, Him->Z, 178, 25, bYours, FFFHit::KNOWN)) B.F = Him;
		if (!bYours && !bDown) { const AFFHero& M = *S.Me; Try(M.X, M.Y, M.Z, M.Eye * 100 * (1 - M.Low * .38f) + 12, 23, false, FFFHit::YOU); }
		B.At = P + D * FMath::Max(10.f, B.K - 13); return B;
	}

	void Wet(const FVector& At, const FVector& D, double X, double Z, int32 N = 18, AFFFigure* Of = nullptr)
	{
		const double Q = Far(X, Z); if (Q > 45) return; S.Blood(At, D, N); for (int32 i = 0; i < 3; i++) S.Stain(X + S.Rnd(-.35f, .35f), Z + S.Rnd(-.35f, .35f), S.Rnd(.10f, .24f)); // drops where he was hit, and the rest where he comes to lie (red patches lay on the slopes with nobody beside them: opening, 12-29)
		if (Of && !Of->bAlive) FFPool(&S, Of); else if (!Of) FFDrain(&S, X, Z);
 if (Q < 16) S.Sfx(TEXT("squelch"), Cl(1 - Q / 16, .1f, .7f), Pan(X, Z)); 
	}
	void Mud(const FVector& P) { for (int32 i = 0; i < 6; i++) { FFFPuff Q; Q.P = P; Q.V = FVector(S.Rnd(-80, 80), S.Rnd(-80, 80), S.Rnd(120, 360)); Q.S = 5; Q.Grow = 42; Q.Life = .55f; Q.A = .85f; Q.C = FLinearColor(.055f, .040f, .028f); Q.G = 700; Q.Seed = S.R.FRand(); S.Puff(Q); } }

	// what a bullet does when it gets there. By: nought one of theirs, one one of ours, two you
	void Land(const FFFHit& B, const FVector& D, int32 By_, double FX, double FZ, float Cost)
	{
		if (B.What == FFFHit::MAN) { AFFHerd::FMan& M = B.H->Men[B.I]; B.H->Fell(M, D.X * 1.3f, D.Y * 1.3f); Wet(B.At, D, M.X, M.Z); if (By_ == 2) { if (B.H == S.Ours) Sore(M.X, M.Z); else S.Hits++; } }
		else if (B.What == FFFHit::FOE) { if (By_ == 2) S.Hits++; if (By_ != 0) S.Struck(B.E); }
		else if (B.What == FFFHit::KNOWN) { if (By_ == 2 || B.F == Him) Felled(B.F, D, B.At); else if (B.F->bAlive && !B.F->bHold && S.Sq.Contains(B.F)) { Wet(B.At, D, B.F->X, B.F->Z, 8, B.F); B.F->Once(TEXT("MM_HitReact_Front_Med_01"), 1.2f); } }
		else if (B.What == FFFHit::YOU) Wounded(FX, FZ, Cost);
		else if (B.What == FFFHit::MUD && Far(B.At.X / 100, B.At.Y / 100) < 30) Mud(B.At);
	}

	// somebody with a name
	void Felled(AFFFigure* F, const FVector& D, const FVector& At)
	{
		if (!F || !F->bAlive) return; const bool bGunner = S.Gunners.Contains(F), bHung = F->Pose == "hang"; FFShot(&S, F, D); F->bLook = false; FString First, Rest; if (F->Name.Split(TEXT(" "), &First, &Rest)) S.Shut(First); // in the middle of a word
		if (bHung) F->bAlive = false; else { F->Die(); if (!bGunner) F->Y = S.Ground(F->X, F->Z); } Wet(At, D, F->X, F->Z, 28, F); if (bGunner) { const int32 I = S.Gunners.Find(F); if (S.Mg.IsValidIndex(I)) { S.Mg[I].bOn = false; S.Mg[I].T = 1e9f; } S.Hits++; F->Y = -1.8; return; }
		if (F == Him) { S.Roll(S.Name + TEXT(", 22")); return; } if (!F->Name.IsEmpty()) S.Roll(F->Name); if (const int32 I = S.Sq.Find(F); I != INDEX_NONE && !bHung) LeaveGun(F, I); Sore(F->X, F->Z);
	}

	void LeaveGun(AFFFigure* F, int32 I, const TCHAR* Label = nullptr, int32 K = PLAIN)
	{
		FFFLeft L; const double X = F->X + S.Rnd(-.5f, .5f), Z = F->Z + S.Rnd(-.5f, .5f); L.At = FFSpace::P(X, S.Ground(X, Z) + .04, Z); L.M = S.Put(K == LIGHTER ? TEXT("pistol") : TEXT("rifle"), L.At, FRotator(S.Rnd(-4, 4), S.Rnd(0, 360), 86)); L.Kind = K; L.Label = Label ? FString(Label) : FString(TEXT("Take the rifle")); Left.Add(L);
	}

	// you shot one of your own
	void Sore(double X, double Z)
	{
		static const bool bPeace = FParse::Param(FCommandLine::Get(), TEXT("FFPeace")); if (S.Me->bRobot || bPeace || Far(X, Z) > 24) return; Mine++; Cross = 10; if (S.Ours) for (AFFHerd::FMan& M : S.Ours->Men) if (!M.bHid && !M.bDead && FVector2D(M.X - X, M.Z - Z).Size() < 4.5) { const double DX = M.X - S.Me->X, L = FMath::Max(.3, FMath::Abs(DX)); M.KX += DX / L * 2.4; M.Stun = S.Rnd(.35f, .7f); }
		AFFFigure* N = nullptr; double D = 14; for (int32 i = 0; i < 7; i++) if (Up(i) && !S.Sq[i]->bHold && Far(S.Sq[i]->X, S.Sq[i]->Z) < D) { D = Far(S.Sq[i]->X, S.Sq[i]->Z); N = S.Sq[i]; } if (N) { N->Once(TEXT("MM_HitReact_Front_Med_01"), 1.3f); N->Face(S.Me->X, S.Me->Z); }
		if (Mine == 1) { if (Up(BRAM)) S.Call(TEXT("Bram"), TEXT("What the hell was that for?"), 0, S.Sq[BRAM]); } else if (Mine > 2) Owed = FMath::Min(3, Owed + 1);
		UE_LOG(LogTemp, Display, TEXT("541| you shot one of your own, %d now, %d owed"), Mine, Owed);
	}

	// ---- what it costs you
	void Wounded(double FX, double FZ, float Cost, bool bBlade = false)
	{
		AFFHero& M = *S.Me; if (bOver || bDown || Safe > 0 || !M.bOn || S.bSkips) return; Life -= Cost * (Downs > 1 ? .5f : 1) * (Mercy() ? .5f : 1); Heal = Downs > 1 ? 2.5f : 4; Safe = .8f; S.Hurts++; const double DX = FX - M.X, DZ = FZ - M.Z, L = FMath::Max(.2, FVector2D(DX, DZ).Size()); Arc = FMath::Atan2(DX, DZ); M.HitAt += (FVector2f(DX * FMath::Cos(M.Yaw) - DZ * FMath::Sin(M.Yaw), -DX * FMath::Sin(M.Yaw) - DZ * FMath::Cos(M.Yaw)).GetSafeNormal() - M.HitAt) * .8f; M.VX -= DX / L * (bBlade ? 3.4f : 1.6f); M.VZ -= DZ / L * (bBlade ? 3.4f : 1.6f); M.Blood = FMath::Clamp(M.Blood + .22f, .28f, .5f); M.Shake = FMath::Max(M.Shake, .55f); M.Kick = -.05f; M.Jolt = 1;
		S.Sfx(TEXT("squelch"), 1); S.Sfx(TEXT("gasp"), .8f); UE_LOG(LogTemp, Display, TEXT("541| hit from %.1f m %s, %.0f in a hundred left"), L, bBlade ? TEXT("with a bayonet") : TEXT("by a bullet"), FMath::Max(0.f, Life) * 100); if (Life <= 0) S.C.Run(Falls(&S, this, Arc));
	}

	// you go over backwards. No body and no hands of your own: the sky, whoever it was, your rifle beside you. Up again in two seconds, or sooner with W or a click
	static FFBeat Falls(AFFStage* S, FFFBrawl* B, float Way)
	{
		AFFHero& M = *S->Me; B->bDown = true; B->Downs++; M.bOn = false; M.VX = M.VZ = 0; const int32 Had = M.Hands; const float Y0 = M.WantYaw, Y1 = Y0 + FMath::FindDeltaAngleRadians(Y0, Way + PI), P0 = M.WantPitch; M.bSeated = true; S->bLying = true; if (M.Z < B->FellAt - 8) { B->FellAt = M.Z; B->Knocked = 0; } B->Knocked++; UE_LOG(LogTemp, Display, TEXT("541| you fall, time %d, at %.1f %.1f, %d here"), B->Downs, M.X, M.Z, B->Knocked);
		S->Self->Show(false); M.Hands = 0; const double FX = -FMath::Sin(Y1), FZ = -FMath::Cos(Y1); UStaticMeshComponent* Lost = nullptr; if (Had == 1) { const double X = M.X + FX * 1.0 - FZ * .62, Z = M.Z + FZ * 1.0 + FX * .62; FFFLeft L; L.At = FFSpace::P(X, S->Ground(X, Z) + .05, Z); L.M = S->Put(TEXT("rifle"), L.At, FRotator(0, FMath::RadiansToDegrees(-Y1) + 40, 86)); L.bGone = true; Lost = L.M; B->Left.Add(L); }
		double Up_ = 0; for (int32 i = 0; i < 8; i++) for (const double Q_ : {.5, 1., 1.5}) Up_ = FMath::Max(Up_, (S->Ground(M.X + FMath::Cos(i * PI / 4) * Q_, M.Z + FMath::Sin(i * PI / 4) * Q_) - S->Ground(M.X, M.Z)) * (Q_ < .8 ? 1 : Q_ < 1.2 ? .75 : .5)); const float Lie = FMath::Clamp(float(FFWater(M.X, M.Z) - S->Ground(M.X, M.Z)) + .17f, .44f + FMath::Min(.9f, float(Up_)), 1.34f); /* never with your eyes under the mud beside you, or under water */ for (AFFHerd* H : {S->Ours.Get(), S->Theirs.Get()}) for (AFFHerd::FMan& N : H->Men) if (N.bDead && !N.bHid && B->Far(N.X + FX * -.8, N.Z + FZ * -.8) < 2.3) H->Again(N); // nor with your face in somebody
		B->Over = -1; double Best = 13; for (const AFFHerd::FMan& E : S->Theirs->Men) if (!E.bHid && !E.bDead) { const double Q = B->Far(E.X, E.Z) + 4 * FMath::Abs(FMath::FindDeltaAngleRadians(Way, float(FMath::Atan2(E.X - M.X, E.Z - M.Z)))); if (Q < Best) { Best = Q; B->Over = E.I; } }
		co_await S->C.Tween(.45f, [Y0, Y1, P0, S, Lie](float K) { AFFHero& M = *S->Me; const float Q = K * K; M.Eye = Mix(1.62f, Lie, Q); M.WantYaw = M.Yaw = Mix(Y0, Y1, K); M.WantPitch = M.Pitch = Mix(P0, .24f, K); M.Tilt = .20f * FMath::Sin(K * PI) + .12f * K; }, false);
		S->Sfx(TEXT("thud"), 1); M.Shake = .4f; M.Blood = FMath::Max(M.Blood, .4f); const bool bFirst = B->Downs == 1; 
		co_await S->C.Sleep(.3f); co_await S->C.UntilOr([S] { const AFFHero& M = *S->Me; return M.Pressed(TEXT("W")) || M.Pressed(TEXT("Up")) || M.Pressed(TEXT("LeftMouseButton")); }, bFirst ? 1.1f : .7f);
		// whoever stood over you is not looking at anybody else
		if (S->Theirs->Men.IsValidIndex(B->Over)) if (AFFHerd::FMan& E = S->Theirs->Men[B->Over]; !E.bDead && !E.bHid && B->Far(E.X, E.Z) < 4) { S->Sfx(TEXT("shot"), .7f, B->Pan(E.X, E.Z)); const FVector D(FX, FZ, 0); S->Theirs->Fell(E, FX * 2.2f, FZ * 2.2f); B->Wet(FFSpace::P(E.X, E.Y + 1.3, E.Z), D, E.X, E.Z); } B->Over = -1;
		B->Life = 1; M.Blood = .2f; S->Sfx(TEXT("grab")); const float P1 = M.WantPitch, W1 = M.WantYaw, Onto = FMath::Atan2(float(M.X * .4), float(FMath::Max(1., 100 + M.Z))), W2 = FMath::FindDeltaAngleRadians(W1, M.Z > -90 && FMath::Abs(FMath::FindDeltaAngleRadians(Y0, Onto)) > .8f ? Onto : Y0); /* up again, and facing the way you were going; whoever had turned round in the smoke faces their trench (12-28, 7:11 AM: a test player got up the wrong way round, went back thirty metres and fell eighteen more times) */ co_await S->C.Tween(.4f, [S, P1, Lie, W1, W2](float K) { AFFHero& M = *S->Me; M.WantYaw = M.Yaw = W1 + W2 * K; M.Eye = Mix(Lie, 1.62f, K); M.Tilt = .12f * (1 - K); M.WantPitch = Mix(P1, -.02f, K); });
		S->Self->At(M.X + FMath::Sin(M.Yaw) * .22, M.Y, M.Z + FMath::Cos(M.Yaw) * .22, M.Yaw + PI); S->Self->Set(TEXT("idle"), 20); S->After(.3f, [S, B] { if (!B->bDown) S->Self->Show(true); }); S->bLying = false; M.bSeated = false; M.Tilt = 0; M.bOn = true; if (Lost) Lost->SetVisibility(false); if (Had == 1 || Had == 2) S->Hold(Had);
		B->bDown = false; B->Safe = 3.2f; for (AFFHerd::FMan& N : S->Theirs->Men) { if (N.Tg == HIM) { N.Tg = NONE; N.St = RUN; S->Theirs->Stand(N, false); } if (const double Q_ = B->Far(N.X, N.Z); !N.bHid && !N.bDead && Q_ < 2.6) { const double K = 1 / FMath::Max(.1, Q_); N.bSent = false; N.Stun = .9f; N.KX = (N.X - M.X) * K * 3.4; N.KZ = (N.Z - M.Z) * K * 3.4; } } // you come up swinging: whoever is on top of you goes back a step
	}


	// ---- somebody takes a shot at somebody
	void Shoot(double X, double Y, double Z, double TX, double TY, double TZz, float Off, bool bTheirs, float Cost)
	{
		const FVector P0 = FFSpace::P(X, Y + 1.42, Z); FVector D = (FFSpace::P(TX, TY, TZz) - P0).GetSafeNormal(); const FVector Rt = FVector(-D.Y, D.X, 0).GetSafeNormal(); D = (D + Rt * S.Rnd(-Off, Off) + FVector(0, 0, S.Rnd(-Off, Off) * .5f)).GetSafeNormal(); const FVector Mz = P0 + D * 78; const double Q = Far(X, Z);
		if (Q < 60) { S.Trace(Mz, D); FFFPuff F; const float Off_ = bTheirs ? Cl(float(Q - 12) / 30) : 0; /* 20 cm for one picture is nothing at 40 m */ F.P = Mz; F.S = 20 + 34 * Off_; F.Grow = 60; F.Life = .05f + .035f * Off_; F.A = 1; F.Glow = 34; F.Seed = -.01f - S.R.FRand(); S.Puff(F); FFFPuff G; G.P = Mz + D * 12; G.V = D * 160; G.S = 9; G.Grow = 100; G.Life = .7f; G.A = .15f; G.C = FLinearColor(.155f, .155f, .152f); G.Drag = 3; G.Seed = S.R.FRand(); S.Puff(G); if (Q < 22) S.Flash(Mz, FLinearColor(1, .62f, .24f), 70, 500, .05f); }
		if (S.T > Heard && Q < 50) { Heard = S.T + .05f; if (Q < 13) S.Sfx(TEXT("shot"), Cl(.75f - Q / 26, .2f, .7f), Pan(X, Z)); else S.Sfx(TEXT("shot_far"), Cl(.5f - Q / 120, .1f, .45f), Pan(X, Z)); }
		const FFFHit B = Bullet(Mz, D, 9000, false); if (bTheirs && B.What != FFFHit::YOU) { const FVector C = S.Me->EyeAt() - Mz; const double K = C | D; if (K > 0 && K < B.K + 100 && (C - D * K).Size() < 95) S.Sfx(TEXT("snap"), .5f, Pan(X, Z)); } // that one was for you
		if (!bTheirs && (B.What == FFFHit::YOU ? Cost <= 0 : B.What == FFFHit::KNOWN || (B.What == FFFHit::MAN && B.H == S.Ours))) return; Land(B, D, bTheirs ? 0 : 1, X, Z, Cost);
	}

	bool Where(int32 Tg, bool bTheirs, double& X, double& Y, double& Z) const // whoever he is after, if they are still there
	{
		if (Tg == HIM) { if (bDown || bCalm) return false; X = S.Me->X; Y = S.Me->Y; Z = S.Me->Z; return true; } if (Tg <= SEVEN) { const int32 I = SEVEN - Tg; if (!Up(I)) return false; X = S.Sq[I]->X; Y = S.Sq[I]->Y; Z = S.Sq[I]->Z; return true; }
		AFFHerd* H = bTheirs ? S.Ours.Get() : S.Theirs.Get(); if (Tg < 0 || !H || !H->Men.IsValidIndex(Tg)) return false; const AFFHerd::FMan& M = H->Men[Tg]; if (M.bHid || M.bDead) return false; X = M.X; Y = M.Y; Z = M.Z; return true;
	}
	int32 Nearest(double X, double Z, double Most, bool bTheirs, bool bYouToo) const
	{
		int32 B = NONE; double D = Most * Most; AFFHerd* H = bTheirs ? S.Ours.Get() : S.Theirs.Get(); for (const AFFHerd::FMan& M : H->Men) if (!M.bHid && !M.bDead && M.Z < 3 && !M.bSent) { const double Q = FMath::Square(M.X - X) + FMath::Square(M.Z - Z); if (Q < D) { D = Q; B = M.I; } }
		if (bTheirs) { for (int32 i = 0; i < 7; i++) if (Up(i) && !S.Sq[i]->bHold && S.Sq[i]->Z < 3) { const double Q = 1.6 * (FMath::Square(S.Sq[i]->X - X) + FMath::Square(S.Sq[i]->Z - Z)); if (Q < D) { D = Q; B = SEVEN - i; } } if (bYouToo && !bDown && !bCalm && S.Me->Z < 2.6) { const double Q = .4 * (FMath::Square(S.Me->X - X) + FMath::Square(S.Me->Z - Z)); if (Q < D) B = HIM; } } return B;
	}

	// bodies are solid: run into one, and one of you stumbles
	void Solid(AFFHerd::FMan& M)
	{
		const double DX = M.X - S.Me->X, DZ = M.Z - S.Me->Z, L = FMath::Sqrt(DX * DX + DZ * DZ); if (!S.bOut || FMath::Abs(M.Y - S.Me->Y) > 1.3) return;
		if (S.Going >= 3 && M.St == RUSH && M.Tg >= 0 && M.Tz < 0 && L < 1.8 && FVector2D(M.Tx - S.Me->X, M.Tz - S.Me->Z).Size() < 1.6) { M.Tx = M.X; M.Tz = M.Z; } // fix25: you stand where he was going: here will do. He leaned on you, stock still in the middle of a stride
		if (S.Going >= 3 && !bDown && (M.St == RUSH || M.St == LIES) && L < 1.55)
		{	// fix25: a comrade leans as he runs, and at .90 m his helmet was all you saw. He goes round you at an arm's length, on the side he is on
			const double UX = L > .02 ? DX / L : 1, UZ = L > .02 ? DZ / L : 0, Side = (UX * FMath::Cos(S.Me->Yaw) - UZ * FMath::Sin(S.Me->Yaw)) < 0 ? -1 : 1, Dt = S.GetWorld()->GetDeltaSeconds(), Out = (1.55 - L) * (1 - FMath::Exp(-12 * Dt));
			M.X += UX * Out + Side * FMath::Cos(S.Me->Yaw) * 2.2 * Dt; M.Z += UZ * Out - Side * FMath::Sin(S.Me->Yaw) * 2.2 * Dt; if (L > .98) return;
		}
		const double Least = M.Tg == HIM ? .98 : .90; /* even the one with the bayonet stays at the end of it */ if (L > Least || bDown) { const double Room = bDown ? 1.9 : 1.45; if (L < Room && (bDown || M.Tg != HIM)) { const double P = (Room - L) * (1 - FMath::Exp(-9 * S.GetWorld()->GetDeltaSeconds())); M.X += (L > .02 ? DX / L : 1) * P; M.Z += (L > .02 ? DZ / L : 0) * P; } return; } // nobody's face in yours, but for one who has come for you
		 const double UX = L > .02 ? DX / L : 1, UZ = L > .02 ? DZ / L : 0; M.X = S.Me->X + UX * Least; M.Z = S.Me->Z + UZ * Least; const float V = -(S.Me->VX * -UX + S.Me->VZ * -UZ); // how hard you are going at him
		if (S.Bump > 0 || V < 2.2f) return; S.Bump = .8f; S.Sfx(TEXT("shove"), .45f, Pan(M.X, M.Z)); if (S.Chance(.35f)) { S.Me->VX *= .15f; S.Me->VZ *= .15f; S.Me->Shake = FMath::Max(S.Me->Shake, .2f); } else { M.Stun = .5f; M.KX = UX * V * .7f; M.KZ = UZ * V * .7f; S.Me->VX *= .6f; S.Me->VZ *= .6f; }
	}
	bool Reels(AFFHerd::FMan& M, float Dt) { M.X += M.KX * Dt; M.Z += M.KZ * Dt; const float K = FMath::Exp(-5 * Dt); M.KX *= K; M.KZ *= K; if (M.Stun <= 0) return false; M.Stun -= Dt; M.Yaw += FMath::Sin(M.Stun * 14 + M.A) * 1.6f * Dt; return true; }
	// nobody on your side stays in front of a rifle if he can help it: which way he steps, and nought when he is not in the way
	double Aside(double X, double Z, double Wide) const { const AFFHero& M = *S.Me; if (bDown) return 0; const double FX = -FMath::Sin(M.Yaw), FZ = -FMath::Cos(M.Yaw), DX = X - M.X, DZ = Z - M.Z, Ahead = DX * FX + DZ * FZ, Off = DX * -FZ + DZ * FX; const bool bNear = Ahead > .3 && Ahead < 3.4 && FMath::Abs(Off) < .42 + Ahead * .24, bLine = M.Hands == 1 && Ahead > .4 && Ahead < 15 && FMath::Abs(Off) < Wide; return bNear || bLine ? (Off < 0 ? -1 : 1) : 0; } // (near: a gap in the backs, so there is always something to see)
	void Clear(double& X, double& Z, double Wide, double V, float Dt) const { if (const double K = Aside(X, Z, Wide)) { X += K * FMath::Cos(S.Me->Yaw) * V * Dt; Z -= K * FMath::Sin(S.Me->Yaw) * V * Dt; } }
	static void Look(AFFHerd::FMan& M, double X, double Z, float Dt) { M.Yaw += FMath::FindDeltaAngleRadians(M.Yaw, float(FMath::Atan2(X - M.X, Z - M.Z))) * (1 - FMath::Exp(-9 * Dt)); }

	// a man with a bayonet, or somebody you hit back: who is still standing afterwards
	void Stabs(AFFHerd& H, AFFHerd::FMan& M, bool bTheirs)
	{
		double X, Y, Z; if (!Where(M.Tg, bTheirs, X, Y, Z) || FVector2D(X - M.X, Z - M.Z).Size() > 1.75) return; if (M.Tg == HIM) { Wounded(M.X, M.Z, .34f, true); S.Sfx(TEXT("shove"), .9f, Pan(M.X, M.Z)); return; }
		const FVector D = FVector(X - M.X, Z - M.Z, 0).GetSafeNormal(); if (M.Tg <= SEVEN) { AFFFigure* F = S.Sq[SEVEN - M.Tg]; F->Once(TEXT("MM_HitReact_Front_Hvy_01"), 1.2f); if (S.Chance(.6f)) { H.Fell(M, -D.X, -D.Y); Wet(FFSpace::P(M.X, M.Y + 1.2, M.Z), -D, M.X, M.Z); } return; }
		AFFHerd& O = bTheirs ? *S.Ours : *S.Theirs; AFFHerd::FMan& Q = O.Men[M.Tg]; if (S.Chance(.45f)) { O.Fell(Q, D.X * 1.2f, D.Y * 1.2f); Wet(FFSpace::P(Q.X, Q.Y + 1.2, Q.Z), D, Q.X, Q.Z); } else { Q.Stun = .8f; Q.KX = D.X * 2; Q.KZ = D.Y * 2; } if (Far(X, Z) < 14) S.Sfx(TEXT("shove"), .3f, Pan(X, Z));
	}

	// what one man in a fight does this moment. False: he is not in one, let him run
	bool Fights(AFFHerd& H, AFFHerd::FMan& M, bool bTheirs, float Dt)
	{
		if (!M.bArmed) return false; /* nobody holds up a rifle he has not got */ M.StT -= Dt; double X = 0, Y = 0, Z = 0; const bool bAhead = !bTheirs && M.Z < S.Me->Z - 9 - M.I * 7 % 23; /* your own side does not win the war without you: those ahead stop and shoot */ const bool bThere = M.Tg != NONE && Where(M.Tg, bTheirs, X, Y, Z); const double L = bThere ? FVector2D(X - M.X, Z - M.Z).Size() : 1e9; if (M.bSent && !bThere) M.bSent = false; const bool bBlade = M.bMet || M.bSent || (bAhead ? M.I % 4 == 0 : M.I % (bTheirs ? 5 : 3) < 2); // (bMet: he has seen somebody too near to shoot)
		if (M.St == RUN)
		{
			if (M.StT <= 0 && !M.bSent) { M.StT = S.Rnd(.25f, .5f); const bool bHad = M.Tg == HIM; M.Tg = Nearest(M.X, M.Z, bTheirs ? 24 : bAhead ? 34 : 11, bTheirs, !Mercy() || Far(M.X, M.Z) < 2.5);
				// two of them at your throat is a fight; six in a ring, all in your face, was a queue (12-28, the pictures of 7:12 AM: from three metres on any number might come for you)
				if (M.Tg == HIM) { const double Q = Far(M.X, M.Z); const bool bHand = bBlade || Q < 4; if ((bHand ? Blades - (bHad ? 1 : 0) : Aimers) >= (bHand ? Spent_() || Q > 3 ? 1 : 2 : Spent_() ? 1 : 3)) M.Tg = Nearest(M.X, M.Z, 13, bTheirs, false); else if (!bHad) (bHand ? Blades : Aimers)++; } return false; }
			if (!bThere) return false; if (L < 1.45) { M.St = STAB; M.StT = M.Tg == HIM ? .52f : .40f; M.Swing = 0; H.Stand(M, true); return true; }
			if (bBlade || L < 4) { const double V = (M.Tg == HIM ? 4.5 : 4.1) * M.Sp; M.X += (X - M.X) / L * V * Dt; M.Z += (Z - M.Z) / L * V * Dt; Look(M, X, Z, Dt); return true; }
			if (M.bArmed && L < (bAhead ? 34 : 9 + M.I % 7 * 2)) { M.St = AIM; M.StT = S.Rnd(.8f, 1.4f) + (M.Tg == HIM ? .35f : 0); M.Hits = S.R.RandRange(1, 3); H.Stand(M, true); return true; } return false;
		}
		if (M.St == AIM)
		{
			if (!bThere || M.Hits <= 0) { if (M.StT > 0) return true; M.St = RUN; M.StT = S.Rnd(0, .3f); M.Tg = NONE; H.Stand(M, false); return false; } Look(M, X, Z, Dt); if (L < 2.6) { M.bMet = true; M.St = RUN; H.Stand(M, false); return true; }
			if (M.StT > 0) return true; const float Run = M.Tg == HIM ? FMath::Min(5.f, FVector2D(S.Me->VX, S.Me->VZ).Size()) : 2; Shoot(M.X, M.Y, M.Z, X, Y + (M.Tg == HIM ? S.Me->Eye * (1 - S.Me->Low * .38f) * .74 : 1.15), Z, M.Tg == HIM ? .028f + .006f * Run : bAhead ? .34f : .17f, bTheirs, .34f); if (Far(M.X, M.Z) < 20) S.Sfx(TEXT("bolt"), .16f, Pan(M.X, M.Z), .5f); M.Hits--; M.StT = S.Rnd(1.5f, 2.4f); return true;
		}
		if (M.St == STAB)
		{
			if (bThere) Look(M, X, Z, Dt); const float W0 = M.Swing; M.Swing += Dt; const float Wind = M.Tg == HIM ? .34f : .22f; if (M.Swing < Wind) { M.X -= FMath::Sin(M.Yaw) * .5 * Dt; M.Z -= FMath::Cos(M.Yaw) * .5 * Dt; } else if (M.Swing < Wind + .16f) { M.X += FMath::Sin(M.Yaw) * 4.2 * Dt; M.Z += FMath::Cos(M.Yaw) * 4.2 * Dt; } // back a little, then all of him behind it
			if (W0 < Wind + .10f && M.Swing >= Wind + .10f) Stabs(H, M, bTheirs); if (M.StT <= -.75f) { M.St = RUN; M.StT = 0; H.Stand(M, false); } return true;
		}
		return false;
	}

	// three times down in one place is enough: from there they run past you until you are eight metres on
	bool Mercy() const { return Knocked >= 3 && S.Me->Z > FellAt - 8; }
	// ================================================================ the ground between, and who can see whom across it
	// two lines, and nobody goes for a walk between them. Theirs stay down in their trench and shoot over the top of it; yours go from one hole to the next while the gun has stopped; so do you (his words, 12-28, 1:06 PM: "u just get from one trench to the next, u dont like run into each other")
	enum { CAMP = 20, WAITS, PASSES, CLIMBS, RUSH, LIES, DOWN, RISES };
	struct FPit { double X, Z, R; int32 N = 0; }; TArray<FPit> Pits; TArray<int32> Open; // the holes, and how many are in each; whoever is out of one just now
	float GunT = 1.2f, AimT = 2, SeenT = 0, UsT = 0; int32 Bursts = 0, Lost = 0; bool bFiring = false, bSeen = false; int32 Stay[2] = {-1, -1}; float StayT[2] = {.9f, 4.5f}, FoeT[16] = {}, FoeS[16] = {}; bool bFoeUp[16] = {}; int32 Slots = 0; float HuffT = -99; // nobody says the same thing twice in a row
	void Dig() { if (Pits.Num()) return; for (const FFLand::FHole& H : FFLand::Holes()) if (FMath::Abs(H.X) < 27 && H.Z < -5 && H.Z > -91) Pits.Add({H.X, H.Z, H.R}); }
	bool Sees(double X, double Y, double Z, double TX, double TY, double TZz) const { const int32 N = FMath::Max(2, int32(FVector2D(TX - X, TZz - Z).Size() / .7)); for (int32 i = 1; i < N; i++) { const double K = double(i) / N; if (S.Ground(FMath::Lerp(X, TX, K), FMath::Lerp(Z, TZz, K)) > FMath::Lerp(Y, TY, K)) return false; } return true; }
	bool Seen(double X, double Z) const { const AFFHero& M = *S.Me; return M.Z < -.3 && M.Z > -96.4 && !bDown && Sees(X, .46, Z, M.X, M.Y + M.Eye * (1 - M.Low * .38) - .10, M.Z); } // your head, from their parapet
	// a hole further on with room in it, and not the one you are in
	int32 Pit(double X, double Z, double Least_, double Most_, double Wide, double End, int32 Full) const { int32 B = -1; double Bd = 1e9; for (int32 i = 0; i < Pits.Num(); i++) { const FPit& P = Pits[i]; const double On = Z - P.Z, Sd = FMath::Abs(P.X - X); if (On < Least_ || On > Most_ || Sd > Wide || P.Z < End || P.N >= Full || Far(P.X, P.Z) < P.R + 2.2) continue; const double Q = On * .3 + Sd + S.R.FRand() * 7; if (Q < Bd) { Bd = Q; B = i; } } return B; }
	// standing still in a hole you get your head down without being told
	void Ducks() { AFFHero& M = *S.Me; const bool bField = S.Going >= 3 && M.Z < -3 && M.Z > -96 && M.bOn && !bDown; M.bDuck = false; if (!bField || M.Zoom > .3f || FMath::Abs(M.VX) + FMath::Abs(M.VZ) > .9f) return; const double G = S.Ground(M.X, M.Z); double Rim = -9; for (int32 i = 0; i < 5; i++) Rim = FMath::Max(Rim, S.Ground(M.X + (i - 2) * .5, M.Z - 1.6 - (i % 2) * .7)); M.bDuck = Rim - G > .42; }

	// nobody walks back to the tents. Whoever has turned round goes slower, and it is written down which way it is; nobody runs after him shouting it
	void Onward()
	{
		AFFHero& M = *S.Me; Ducks(); if (!S.bCharge || bDown || bOver || !M.bOn || M.Z > -2) return; Foremost = FMath::Min(Foremost, M.Z); const double Behind = M.Z - Foremost; /* back to the hole behind this one is nobody's business: they lie 8 to 14 m apart */ if (Behind > 16 && M.VZ > 0) M.VZ = FMath::Min(double(M.VZ), 4.5 * FMath::Max(0., 1 - (Behind - 16) / 5)); if (Behind > 21) M.Z = Foremost + 21;
		if (Behind > 16 && !bAstray) { bAstray = true; bGoalWas = S.W->bGoal; GoalWas = S.W->Goal; SubWas = S.W->Sub; S.Goal(TEXT("The other way."), TEXT("Their trench is under the two chimneys.")); UE_LOG(LogTemp, Display, TEXT("541| the wrong way, %.0f m back at %.0f"), Behind, M.Z); }
		if (bAstray && Behind < 9) { bAstray = false; if (S.W->Goal == TEXT("The other way.")) S.Goal(bGoalWas ? GoalWas : FString(), SubWas); }
	}
	bool Spent_() const { return Downs > 1 || (S.Ours && S.Ours->Up < 4); } // you have been down twice, or there is nobody left beside you: they shoot less

	// one of theirs with his rifle over the bags, and you or somebody else in the open
	void Aims(double X, double Y, double Z, float& Yaw_)
	{
		const AFFHero& M = *S.Me; if (AimT < 0 && bSeen && !bCalm && !Mercy() && FMath::Abs(X - M.X) < 24) { AimT = S.Rnd(1.3f, 2.5f) * (Spent_() ? 1.7f : 1); Yaw_ = float(FMath::Atan2(M.X - X, M.Z - Z)); Shoot(X, Y, Z, M.X, M.Y + M.Eye * (1 - M.Low * .38f) * .8, M.Z, .012f + .004f * FMath::Min(5.f, FVector2D(M.VX, M.VZ).Size()), true, .30f); return; }
		if (bCalm || !Open.Num()) return; const AFFHerd::FMan& Q = S.Ours->Men[Open[S.R.RandRange(0, Open.Num() - 1)]]; if (Q.bHid || Q.bDead) return; Yaw_ = float(FMath::Atan2(Q.X - X, Q.Z - Z)); Shoot(X, Y, Z, Q.X, Q.Y + 1.1, Q.Z, .026f, true, .3f);
	}
	void TheirStep(AFFHerd& H, float Dt)
	{
		if (S.Going < 1) return; const double PX = S.Me->X, PZ = S.Me->Z; if (!bBegun)
		{
			bBegun = true; int32 K = 0; for (AFFHerd::FMan& M : H.Men) { if (K >= 9) break; const double X = -13.2 + K * 3.3 + S.Rnd(-.8f, .8f); K++; /* before the works, where he looks all the way over; 5.6 m apart they stood left and right of the picture */ /* nine, and each of them somebody you can see: thirty shoulder to shoulder until 12-28, 4:05 PM */ if (FMath::Abs(X + 15) < 1.5 || FMath::Abs(X - 14) < 1.5) continue; M.Lx = float(X); Peek(H, M, S.Rnd(0, 2.5f)); }
		}
		static const bool bDropAll = FParse::Param(FCommandLine::Get(), TEXT("FFLaid")); static bool bDropped = false; if (bDropAll && !bDropped && PZ < -84) { bDropped = true; for (AFFHerd::FMan& M : H.Men) if (!M.bHid && !M.bDead) H.Fell(M, S.Rnd(-.6f, .6f), S.Rnd(-1.3f, 1.3f)); } // -FFLaid: a test, everybody on their step falls at once, to see how they come to lie
		if (PZ < -103) { S.bMeet = false; for (AFFHerd::FMan& M : H.Men) if (!M.bDead) M.bHid = true; return; }
		AimT -= Dt; if ((SeenT -= Dt) < 0) { SeenT = .12f; bSeen = S.bMeet && (Seen(PX * .5 - 9, -97.6) || Seen(PX * .5 + 9, -97.6)); }
		if (PZ < -84 && Stay[0] < 0) for (int32 k = 0; k < 2; k++) { double D = 1e9; for (const AFFHerd::FMan& M : H.Men) if (!M.bHid && !M.bDead && M.I != Stay[0]) { const double Q = FMath::Abs(M.X - (k ? 8.6 : -13.4)); if (Q < D) { D = Q; Stay[k] = M.I; } } if (Stay[k] < 0) Stay[k] = -2; } // two of them do not run
		Aimers = Blades = 0; for (const AFFHerd::FMan& M : H.Men) if (!M.bHid && !M.bDead && M.Tg == HIM) (M.St == AIM ? Aimers : Blades)++;
		for (AFFHerd::FMan& M : H.Men)
		{
			if (M.bHid) continue; if (M.bDead) { if (M.Down > 7 && PZ > -80 && Lost < 7 && S.Want > 0 && M.Lx != 0) { Lost++; const float X = M.Lx; H.Again(M); M.Lx = X; Peek(H, M, S.Rnd(1.5f, 6)); } continue; } // the next man along takes his place, while you are too far off to count
			if (const int32 K = M.I == Stay[0] ? 0 : M.I == Stay[1] ? 1 : -1; K >= 0)
			{	// down off the step, waiting for whoever comes over the bags; and the second gives the first his turn
				if (M.St >= CAMP) { M.St = RUN; M.StT = 0; M.Tg = NONE; M.Z = -99.3; M.X = K ? 8.6 : -13.4; H.Stand(M, true); } if (PZ > -97.9 || S.Me->Y > -1.2 || bDown || bCalm) { Look(M, PX, PZ, Dt); H.Stand(M, true); M.Y = -1.8; M.St = RUN; M.StT = 0; M.Tg = NONE; continue; }
				if ((StayT[K] -= Dt) > 0) continue; if (Reels(M, Dt)) { Solid(M); M.Z = FMath::Clamp(M.Z, -100.2, -98.3); continue; } M.Tg = HIM; if (!Fights(H, M, true, Dt)) Look(M, PX, PZ, Dt); M.Z = FMath::Clamp(M.Z, -100.2, -98.3); M.Y = FMath::Lerp(M.Y, S.Ground(M.X, M.Z), 1 - FMath::Exp(-14 * Dt)); Solid(M); continue;
			}
			if (PZ < -86) { M.Y -= 2.4 * Dt; if (M.Y < -2) M.bHid = true; continue; } // the others have gone down the trench by the time you are in it
			if ((M.StT -= Dt) < 0) { M.St = M.St == RISES ? DOWN : RISES; M.StT = M.St == RISES ? S.Rnd(2.2f, 5) : S.Rnd(.8f, 2.2f); M.Swing = S.Rnd(.7f, 1.6f); }
			M.Y = FMath::Lerp(M.Y, M.St == RISES ? -.56 : -1.95 /* his head and shoulders over the bags: at -1.02 whoever shot at you could not be seen (12-28, 1:41 PM) */, 1 - FMath::Exp(-7 * Dt)); if (M.St == RISES && S.bMeet && (M.Swing -= Dt) < 0) { M.Swing = S.Rnd(1.3f, 2.4f); Aims(M.X, M.Y, M.Z, M.Yaw); }
		}
	}
	void Peek(AFFHerd& H, AFFHerd::FMan& M, float In) { M.bHid = false; M.X = M.Lx; M.Z = -98.2; M.Y = -1.95; M.Yaw = 0; M.St = DOWN; M.StT = In; M.Tg = NONE; H.Hold(M, true); H.Stand(M, true); }

	// whether a dead man can get up as somebody else: far off, or behind you, or there so long that nobody counts. Without it whoever stood still ran both sides out of men in two minutes (12-28)
	bool Free(const AFFHerd::FMan& M, double Off) const { if (M.Down < 8) return false; const double DX = M.X - S.Me->X, DZ = M.Z - S.Me->Z, L = FMath::Sqrt(DX * DX + DZ * DZ); return L > Off || (L > 3 && (-DX * FMath::Sin(S.Me->Yaw) - DZ * FMath::Cos(S.Me->Yaw)) / L < .35) || (L > 11 && M.Down > 30); }
	static constexpr int32 ROOM = 54; static double Slot(int32 K) { return -22.7 + K * .86; } // along the front of our trench, shoulder to shoulder
	void OurStep(AFFHerd& H, float Dt)
	{
		const double PX = S.Me->X, PZ = S.Me->Z; const bool bBack = FMath::Cos(S.Me->Yaw) < -.1f; const int32 Most = S.Going == 0 ? S.Want : S.Going == 1 || S.Want <= 0 ? 0 : S.Going >= 3 && PZ < -13 ? 16 : 12; int32 N = H.Up; S.Bump -= Dt; NextUs -= Dt; Dig(); const bool bOver_ = S.Going >= 3 && PZ < -13; /* out there: from here on his own side is before him, not behind (12-28, the film of 9:51 PM: nobody in the picture for fifty seconds) */ if (!bLaid) { bLaid = true; Yesterday(H); Theirs_(); }
		if (S.Going && (CountT -= Dt) < 0) { CountT = 4; int32 Fore_ = 0, Heads_ = 0; for (const AFFHerd::FMan& M : H.Men) Fore_ += !M.bHid && !M.bDead && PZ - M.Z > 2.5 && PZ - M.Z < 28 && FMath::Abs(M.X - PX) < (PZ - M.Z) * .75; if (S.Theirs) for (const AFFHerd::FMan& M : S.Theirs->Men) Heads_ += !M.bHid && !M.bDead && M.St == RISES && FMath::Abs(M.X - PX) < (PZ - M.Z) * .6; UE_LOG(LogTemp, Display, TEXT("541| the field: %d of ours up, %d of theirs, you at %.0f, %s, burst %d; before you %d of ours, %d heads of theirs"), H.Up, S.Theirs ? S.Theirs->Up : 0, PZ, bSeen ? TEXT("in the open") : TEXT("under cover"), Bursts, Fore_, Heads_); }
		bool bFull[ROOM] = {}; for (FPit& P : Pits) P.N = 0; Open.Reset(); for (const AFFHerd::FMan& M : H.Men) { if (M.bHid || M.bDead) continue; if (M.St == WAITS && M.Hits >= 0 && M.Hits < ROOM) bFull[M.Hits] = true; if (M.St == RUSH || M.St == LIES) { if (Pits.IsValidIndex(M.Tg)) Pits[M.Tg].N++; if (M.St == RUSH || M.Tg < 0) Open.Add(M.I); } }
		auto Lane = [](const AFFHerd::FMan& M) { const int32 K = M.I % 50; const double Sd = M.Lx < 0 ? -1 : 1, Q = FMath::Abs(M.Lx); return K < 31 ? M.Lx * 4.1 : K < 44 ? Sd * (8.5 + Q * 1.6) : Sd * (13.9 + Q * 1.6); }; const double End = FMath::Max(PZ - 26, -86.0); const bool bLull = !bFiring || !S.bGuns;
		for (AFFHerd::FMan& M : H.Men)
		{
			if (M.bDead) { if (S.Going >= 2 && N < Most && M.Down > 8 && M.Z > PZ + 25) H.Again(M); continue; } /* never one ahead: he went and his blood stayed (12-29) */ if (bOver_ && !M.bHid && !bBack && M.Z > PZ + 17) { H.Again(M); N--; continue; } /* left behind, where nobody looks */
			if (M.bHid)
			{
				if (N >= Most || (S.Going && NextUs > 0)) continue; if (bOver_ && FMath::Cos(S.Me->Yaw) > .4f) { NextUs = .35f; const double Sd = S.Chance(.5f) ? -1 : 1; M.bHid = false; M.X = FMath::Clamp(PX + Sd * S.Rnd(4.2f, 11), -24., 24.); M.Z = FMath::Min(PZ + S.Rnd(6, 12), -.9); M.Y = S.Ground(M.X, M.Z); M.Yaw = PI; M.St = RUSH; M.Swing = 0; M.Tg = -1; M.Tx = M.Tz = 0; H.Stand(M, false); H.Hold(M, true); N++; continue; } /* from behind his back, past him on one side or the other */ if (S.Going >= 2) { NextUs = .32f; double X = S.Rnd(-24, 24); if (PZ > -14 && FMath::Abs(X - PX) < 5) X = PX + (X < PX ? -1 : 1) * S.Rnd(5, 15); M.bHid = false; M.X = X; M.Z = .62; M.Y = FFLand::Floor0; M.Yaw = PI; M.St = CLIMBS; M.Swing = 0; M.Tg = -1; H.Stand(M, false); H.Hold(M, true); N++; continue; } // whoever is left comes up out of our trench
				const bool bFirst = S.bBlown && !S.bOut; M.bHid = false; M.St = CAMP; M.VY = 0; M.Hits = -1; M.Tg = -1; M.Lx = H.R.FRandRange(-1, 1); M.Z = bFirst ? TZ + S.Rnd(-50, 40) : (S.bOut ? PZ : TZ) + (bBack ? S.Rnd(26, 60) : S.Rnd(8, 60)); if (bFirst && FMath::Abs(M.Z - TZ) < 5) M.Z += 11; const double L = Lane(M); M.X = M.Z > TZ - 3 && FMath::Abs(L) < 5 ? (M.Lx < 0 ? -1 : 1) * (2.9 + FMath::Abs(M.Lx) * 1.3) : L; M.Y = S.Ground(M.X, M.Z); M.Yaw = PI; H.Hold(M, true); H.Pace(M, M.Sp * 1.28f); N++; continue;
			}
			if (M.I == JudgeMan) { Look(M, PX, PZ, Dt); continue; } if (M.St < CAMP) { M.St = M.Z > .1 ? CAMP : RUSH; M.Tg = -1; M.Hits = -1; } if (Reels(M, Dt)) { M.Y = FMath::Lerp(M.Y, S.Ground(M.X, M.Z), 1 - FMath::Exp(-14 * Dt)); Solid(M); continue; }
			const double X0 = M.X; if (M.St == CAMP)
			{	// from the tents to the edge, and in
				if (S.Going && M.Z > 4) { M.bHid = true; continue; } if (S.Me->Y < -1 && M.Z < 9 && M.Y > -.9 && FMath::Abs(M.X - PX) < 2.1) { M.X += (M.X < PX ? -1 : 1) * 5 * Dt; if (M.Z < 2.9 && FMath::Abs(M.X - PX) < 1.7) { Solid(M); continue; } } /* nobody jumps down on your head */ const bool bIn = M.Z < 2.52; M.Z -= (bIn ? 2.6 : 4.9) * M.Sp * Dt; if (bIn) { M.Z = FMath::Max(M.Z, .9); M.VY -= 9.8f * Dt; M.Y += M.VY * Dt; if (M.Y > FFLand::Floor0) { Solid(M); continue; } M.Y = FFLand::Floor0; M.VY = 0; int32 B = -1; double Bd = 9; for (int32 k = 0; k < ROOM; k++) if (!bFull[k] && FMath::Abs(Slot(k) + 2.98) > .9 && FMath::Abs(Slot(k) - M.X) < Bd) { Bd = FMath::Abs(Slot(k) - M.X); B = k; } if (B >= 0) { bFull[B] = true; M.Hits = B; M.St = WAITS; M.StT = .25f + M.I % 23 * .12f; } else if (PZ > 14) M.bHid = true; else M.St = PASSES; continue; }
				double TX = Lane(M); const double Sd = M.Lx < 0 ? -1 : 1, Q = FMath::Abs(M.Lx); if (M.Z < 17) TX = FMath::Lerp(FMath::Clamp(TX * .95, -13.5, 13.5), TX, FFLand::Clamp((M.Z - 3.4) / 13)); if (FMath::Abs(TX) < 5 && M.Z > TZ - 3.4 && M.Z < TZ + 6) TX = Sd * (2.9 + Q * 1.3);
				M.X = FMath::Lerp(M.X, TX + FMath::Sin(M.Z * .4 + M.A) * .3, 1 - FMath::Exp(-1.8 * Dt)); M.Y = FMath::Lerp(M.Y, S.Ground(M.X, FMath::Max(M.Z, 2.6)), 1 - FMath::Exp(-14 * Dt)); M.Yaw += FMath::FindDeltaAngleRadians(M.Yaw, float(PI - Cl(float((M.X - X0) / FMath::Max(Dt, .001f) * .16), -.5f, .5f))) * (1 - FMath::Exp(-10 * Dt));
				for (const AFFFigure* F : S.Posts) if (F->bAlive && FMath::Abs(M.Z - F->Z) < 1.6 && FMath::Abs(M.X - F->X) < .8) M.X = F->X + (F->X > 0 ? -.8 : .8); Solid(M); continue;
			}
			if (M.St == WAITS)
			{	// his face to the boards, his rifle at his side, and nothing to say
				const double DX = Slot(M.Hits) - M.X, DZ = .66 - M.Z, L = FMath::Sqrt(DX * DX + DZ * DZ); if (L > .16 && Far(M.X, M.Z) > 1.2) { const double V = FMath::Min(L, 2.6 * Dt); M.X += DX / L * V; M.Z += DZ / L * V; if (L > .5) { Look(M, M.X + DX, M.Z + DZ, Dt); if (M.bWaits) H.Stand(M, false); } } if (L <= .5) { M.Yaw += FMath::FindDeltaAngleRadians(M.Yaw, PI + FMath::Sin(M.A) * .22f) * (1 - FMath::Exp(-5 * Dt)); H.Wait(M); }
				M.Y = FFLand::Floor0; if (S.Going >= 2 && (M.StT -= Dt) < 0) { M.St = CLIMBS; M.Swing = 0; M.Tz = M.Z; H.Stand(M, false); } else Solid(M); continue;
			}
			if (M.St == PASSES) { const double Sd = M.Lx < 0 ? -1 : 1; M.X += Sd * 2.9 * M.Sp * Dt; M.Z = FMath::Lerp(M.Z, 1.85 + (M.I % 5 - 2) * .10, 1 - FMath::Exp(-3 * Dt)); M.Y = FFLand::Floor0; Look(M, M.X + Sd, M.Z, Dt); if (FMath::Abs(M.X) > 25) { M.bHid = true; continue; } Solid(M); continue; } // no room for him here: he goes over further along, where you do not see it. With all of them two hundred stood round you in the field (12-28, 1:29 PM)
			if (M.St == CLIMBS)
			{	// up the boards on his hands and knees, over the lip, and some of them come straight back down
				M.Swing += Dt / 1.25f; const float K = Cl(M.Swing); M.Z = FMath::Lerp(M.Tz > 0 ? M.Tz : .62, .52, double(Cl(K * 3))); if (K > .5f) M.Z = FMath::Lerp(.52, -.85, double((K - .5f) * 2)); M.Y = FMath::Lerp(FFLand::Floor0, S.Ground(M.X, -.85), double(Cl(K * 1.5f))); M.Yaw += FMath::FindDeltaAngleRadians(M.Yaw, PI) * (1 - FMath::Exp(-9 * Dt)); if (K < 1) continue;
				M.St = RUSH; M.Tg = -1; M.Tx = M.Tz = 0; if (S.bGuns && bFiring && Far(M.X, M.Z) > 2.2 && S.Chance(.30f)) { H.Fell(M, S.Rnd(-.4f, .4f), 2.7f, 1.2f); Wet(FFSpace::P(M.X, M.Y + 1.3, M.Z), FVector(0, .8, .3), M.X, M.Z); } continue;
			}
			if (M.St == RUSH)
			{
				const bool bPast = bOver_ && M.Z > PZ - 5; if (bOver_ && (M.Tz >= 0 || M.Tg < 0)) { /* to where he will see him: a hole before him, left or right of the line he shoots along, or else the open ground there */ const double Least_ = FMath::Max(6., PZ - M.Z + 3); int32 P = -1, P0 = -1; double Bd = 1e9, B0 = 1e9; for (int32 i = 0; i < Pits.Num(); i++) { const FPit& H_ = Pits[i]; const double On = PZ - H_.Z, Sd = FMath::Abs(H_.X - PX); if (Sd + FMath::Abs(On - 10) < B0) { B0 = Sd + FMath::Abs(On - 10); P0 = i; } if (On < Least_ || On > 21 || Sd < FMath::Max(1.4, On * .15) || Sd > FMath::Min(9., On * .7) || H_.Z < End || H_.N >= 3) continue; const double Q = On * .3 + FMath::Abs(H_.X - M.X) * .5 + S.R.FRand() * 6; if (Q < Bd) { Bd = Q; P = i; } } const double On = FMath::Min(double(S.Rnd(7, 15)), FMath::Max(4., PZ + 87)); if (P >= 0 && S.Chance(.7f)) { M.Tg = P; Pits[P].N++; const double A = M.I * 2.4; M.Tx = Pits[P].X + FMath::Cos(A) * Pits[P].R * .55; M.Tz = Pits[P].Z - Pits[P].R * (.12 + .2 * FMath::Abs(FMath::Sin(A))); } else if (bPast && P0 >= 0) { M.Tg = P0; M.Tx = FMath::Clamp(PX + (M.X < PX ? -1 : 1) * On * S.Rnd(.18f, .55f), -24., 24.); M.Tz = PZ - On; } } if (M.Tz >= 0 || M.Tg < 0) { int32 P = bOver_ ? -1 : Pit(M.X, M.Z, 3.5, 15, 10, End, 4); if (P < 0 && !bOver_) P = Pit(M.X, M.Z, 2, 26, 17, End, 5); if (P < 0) { M.St = LIES; M.Tg = -1; M.Tz = M.Z; M.StT = S.Rnd(1.5f, 3); if (!bOver_ || !H.Kneel(M)) H.Stand(M, true); continue; } M.Tg = P; Pits[P].N++; const double A = M.I * 2.4; M.Tx = Pits[P].X + FMath::Cos(A) * Pits[P].R * .55; M.Tz = Pits[P].Z - Pits[P].R * (.12 + .2 * FMath::Abs(FMath::Sin(A))); }
				const double DX = M.Tx - M.X, DZ = M.Tz - M.Z, L = FMath::Max(.01, FMath::Sqrt(DX * DX + DZ * DZ)); if (L < .45) { M.St = LIES; M.StT = S.Rnd(2.2f, 6); M.Swing = S.Rnd(.7f, 2.2f); if (!H.Kneel(M)) H.Stand(M, true); continue; }
				const double V = (bPast ? 5.9 : 4.4) * M.Sp; M.X += DX / L * V * Dt; M.Z += DZ / L * V * Dt; Look(M, M.X + DX, M.Z + DZ, Dt); Clear(M.X, M.Z, .8, 2.6, Dt); M.Y = FMath::Lerp(M.Y, S.Ground(M.X, M.Z), 1 - FMath::Exp(-14 * Dt)); Solid(M); continue;
			}
			// in a hole with his head down and his rifle over the edge of it, until the gun stops
			M.Yaw += FMath::FindDeltaAngleRadians(M.Yaw, PI + FMath::Sin(M.A) * .16f) * (1 - FMath::Exp(-6 * Dt)); M.Y = FMath::Lerp(M.Y, S.Ground(M.X, M.Z) - (M.bKneels ? 0 : (M.Tg < 0 ? .25 : Far(M.X, M.Z) > 4.5 ? .50 : .16) + (bFiring ? .16 : 0)), 1 - FMath::Exp(-5 * Dt)); Solid(M);
			if (S.bMeet && !bCalm && (M.Swing -= Dt) < 0) { M.Swing = S.Rnd(1.8f, 3.6f); if (S.T > UsT) { UsT = S.T + .14f; const AFFHerd::FMan& Q = S.Theirs->Men[S.R.RandRange(0, FMath::Min(29, S.Theirs->Men.Num() - 1))]; if (!Q.bHid && !Q.bDead && Q.St == RISES) Shoot(M.X, M.Y + (M.bKneels ? -.42 : .3), M.Z, Q.X, .45, Q.Z, .022f, false, 0); } }
			if (bOver_) M.StT = FMath::Min(M.StT, M.Z > PZ - 5 ? .3f : 1.6f); /* they leave their holes when he does, and at once when he has caught up */ if ((M.StT -= Dt) < 0) { if (bLull && Pit(M.X, M.Z, 3.5, 26, 17, End, 4) >= 0) { M.St = RUSH; M.Tg = -1; H.Stand(M, false); } else M.StT = S.Rnd(.3f, 1.4f); }
		}
		H.Crowd(Dt);
	}

	// theirs is a paler coat than yours: in that sun everybody was the same brown, and nobody could tell whom he was shooting (12-28)
	void Theirs_() { const FLinearColor Pale(.084f, .109f, .174f); /* (.29, .345, .42 was as light as the fog: at 60 m theirs were 20% darker than what is beside them and ours 30; this one 29. 12-28, 5:20 PM) */ S.Theirs->Coat(Pale); for (const auto& E : S.Foes) AFFHerd::Dye(E->F->Body, Pale); for (AFFFigure* F : S.Gunners) AFFHerd::Dye(F->Body, Pale); }

	// the ones who went yesterday. They still have their rifles
	void Yesterday(AFFHerd& H)
	{
		static const FVector2D Known[] = {{.75, -2.6}, {-1.5, -4.4}, {2.3, -5.8}, {-3.1, -8.2}, {.9, -11.5}}; int32 K = 0; for (int32 i = H.Men.Num() - 1; i >= 0 && K < 26; i--) { AFFHerd::FMan& M = H.Men[i]; if (!M.bArmed || !M.bHid) continue; const FVector2D P = K < 5 ? Known[K] : FVector2D(S.Rnd(-15, 15), S.Rnd(-88, -13)); H.Lay(M, P.X, P.Y); { const FVector2D L_ = H.Lies(M); S.Stain(L_.X, L_.Y, S.Rnd(.7f, 1.3f)); } K++; }
	}

	// when you will not stop shooting them, one of them stops running
	void Judge(float Dt)
	{
		if ((Cross -= Dt) < 0) { Cross = 10; Mine = FMath::Max(0, Mine - 1); if (Mine < 3) Owed = 0; } if (JudgeMan < 0 && JudgeSq < 0)
		{
			if (Owed <= 0 || bDown || bCalm || S.Me->Z > 3 || S.Me->Z < -96) return; double D = 17; for (const AFFHerd::FMan& M : S.Ours->Men) { if (M.bHid || M.bDead || !M.bArmed || M.Stun > 0) continue; double Q = Far(M.X, M.Z); if (Q < 3 || Q > 17) continue; if ((FFSpace::P(M.X, S.Me->Y, M.Z) - FFSpace::P(S.Me->X, S.Me->Y, S.Me->Z)).GetSafeNormal().Dot(S.Me->Fwd()) < .4) Q += 8; if (Q < D) { D = Q; JudgeMan = M.I; } }
			if (JudgeMan < 0) for (int32 i = 0; i < 7; i++) if (Up(i) && !S.Sq[i]->bHold && Far(S.Sq[i]->X, S.Sq[i]->Z) < 17) { JudgeSq = i; break; } if (JudgeMan < 0 && JudgeSq < 0) { Owed = 0; return; } JudgeT = 1.5f; if (JudgeMan >= 0) S.Ours->Stand(S.Ours->Men[JudgeMan], true); UE_LOG(LogTemp, Display, TEXT("541| one of your own turns round")); return;
		}
		double X, Y, Z; if (JudgeMan >= 0) { AFFHerd::FMan& M = S.Ours->Men[JudgeMan]; if (M.bDead || M.bHid) { JudgeMan = -1; return; } X = M.X; Y = M.Y; Z = M.Z; } else { AFFFigure* F = S.Sq[JudgeSq]; if (!F->bAlive || F->bHold) { JudgeSq = -1; return; } X = F->X; Y = F->Y; Z = F->Z; F->Face(S.Me->X, S.Me->Z, Dt); F->Set(TEXT("aim"), 12); }
		if ((JudgeT -= Dt) > 0) return; Owed--; Shoot(X, Y, Z, S.Me->X, S.Me->Y + S.Me->Eye * .74, S.Me->Z, .012f, false, .6f); if (JudgeMan >= 0) { S.Ours->Stand(S.Ours->Men[JudgeMan], false); JudgeMan = -1; } else { Sev[JudgeSq].T = 3; JudgeSq = -1; }
	}

	// the seven you know go their own way across: ahead of you and off to one side, from hole to hole when the gun stops, and they stay there until you have caught up. Nobody keeps you company (his words, 12-28, 1:06 PM: "some guy is always like hovering around me")
	int32 Next_(int32 i, double FX, double FZ) const
	{
		static const double Off[] = {4.6, 2.6, -6.6, 8.4, -4.8, 6.4, -8.6}, On[] = {10, 7, 12, 14, 8, 11, 13}; int32 B = -1; double Bd = 26; for (int32 p = 0; p < Pits.Num(); p++) { const FPit& P = Pits[p]; if (P.Z > FZ - 2.5 || FZ - P.Z > 19 || Far(P.X, P.Z) < P.R + 2.8) continue; bool bHad = false; for (int32 k = 0; k < 7; k++) bHad |= k != i && Up(k) && Sev[k].H == p; if (bHad) continue; const double Q = FMath::Abs(P.X - (S.Me->X * .35 + Off[i])) + FMath::Abs(P.Z - (S.Me->Z - On[i])) * .7 + FMath::Abs(P.X - FX) * .3; if (Q < Bd) { Bd = Q; B = p; } } return B;
	}
	void Seven(float Dt)
	{
		if (!S.bCharge) return; Dig(); static const double Place[] = {-1.25, -2.55, -5.2, 3.4, -4.1, 1.9, .55}, Way[] = {2.6, -1.9, -3.4, 3.6, -2.7, 1.9, 3.1}; const double PX = S.Me->X, PZ = S.Me->Z; for (int32 i = 0; i < S.Sq.Num(); i++)
		{
			AFFFigure& F = *S.Sq[i]; if (F.Shown() && S.Me->bOn && !bDown && FMath::Abs(F.Y - S.Me->Y) < 1.2 && (F.Pose == "hang" || F.bAlive)) { const FVector Hd = F.Head() / 100; for (const FVector2D& O : {FVector2D(Hd.X, Hd.Y), FVector2D(F.X, F.Z)}) { const double OX = S.Me->X - O.X, OZ_ = S.Me->Z - O.Y, OL = FMath::Sqrt(OX * OX + OZ_ * OZ_); if (OL < .95) { S.Me->X = O.X + (OL > .02 ? OX / OL : 1) * .95; S.Me->Z = O.Y + (OL > .02 ? OZ_ / OL : 0) * .95; } } } // you go round him
			if (!F.bAlive || F.bHold || i == JudgeSq) continue; FSev& V = Sev[i]; const double X0 = F.X, Z0 = F.Z;
			if (F.Z > .1)
			{
				if (F.Z > 2.52) { const double Vz = (PZ - F.Z > 22 ? 3.6 : 5.3 + i * .12) * Dt; F.Z -= Vz; F.X = Damp(F.X, Way[i], 1.4f, Dt); F.Y = Damp(F.Y, S.Ground(F.X, FMath::Max(F.Z, 2.6)), 12, Dt); F.Set(TEXT("charge"), 9); F.Face(F.X + (F.X - X0) * 2, F.Z - 1, Dt); V.Vy = 0; continue; } // to the trench ahead of you, on his own side of the lane
				if (F.Y > FFLand::Floor0) { V.Vy += 9.8f * Dt; F.Y = FMath::Max(FFLand::Floor0, F.Y - V.Vy * Dt); F.Z = FMath::Max(.9, F.Z - 2.4 * Dt); continue; }
				if (S.Going < 2 || (V.T -= Dt) > 0) { const double DX = Place[i] - F.X, DZ = .70 - F.Z, L = FMath::Sqrt(DX * DX + DZ * DZ); if (S.Going < 2) V.T = .5f + i * .33f; if (L > .12) { const double Q = FMath::Min(L, 3.1 * Dt); F.X += DX / L * Q; F.Z += DZ / L * Q; } if (L > .5) { F.Set(TEXT("charge"), 9); F.Face(Place[i], .70, Dt); } else { F.Set(TEXT("crouch"), 7); F.Face(F.X, F.Z - 3, Dt); } continue; }
				V.C += Dt / 1.3f; const float K = Cl(V.C); F.Set(TEXT("charge"), 9); F.Face(F.X, F.Z - 3, Dt * 2); F.Y = FMath::Lerp(FFLand::Floor0, S.Ground(F.X, -.9), double(Cl(K * 1.5f))); F.Z = K < .5f ? .60 : FMath::Lerp(.60, -.9, double((K - .5f) * 2)); if (K >= 1) { F.Z = -.9; V.H = -1; V.bAt = false; } continue;
			}
			V.T -= Dt; double X, Y, Z; if (V.Aim > 0) { if (!Where(V.Tg, false, X, Y, Z)) { V.Aim = 0; V.T = 1; } else { F.Face(X, Z, Dt); F.Set(TEXT("aim"), 14); F.Y = Damp(F.Y, S.Ground(F.X, F.Z), 12, Dt); if ((V.Aim -= Dt) <= 0) { Shoot(F.X, F.Y, F.Z, X, .45, Z, .022f, false, 0); V.Rest = S.Rnd(2.5f, 5); } continue; } }
			if (V.H < 0 && !V.bAt) { V.H = Next_(i, F.X, F.Z); if (V.H >= 0) { V.X = Pits[V.H].X + (i % 2 ? .3 : -.3) * Pits[V.H].R; V.Z = Pits[V.H].Z - .15 * Pits[V.H].R; } else { V.bAt = true; V.T = S.Rnd(1, 2); } }
			if (!V.bAt)
			{
				const double DX = V.X - F.X, DZ = V.Z - F.Z, L = FMath::Max(.01, FMath::Sqrt(DX * DX + DZ * DZ)), Sp = F.Z > PZ - 3 ? 5.6 : 4.7; if (L < .35) { V.bAt = true; V.T = S.Rnd(1.2f, 2.6f); V.Rest = S.Rnd(.6f, 2); } F.X += DX / L * FMath::Min(L, Sp * Dt); F.Z += DZ / L * FMath::Min(L, Sp * Dt);
				if (const double QX = F.X - PX, QZ = F.Z - PZ, Q = FMath::Sqrt(QX * QX + QZ * QZ); Q < 2.6 && Q > .02) F.X += (QX < 0 ? -1 : 1) * 3.4 * Dt; /* round you, not through you */ F.Y = Damp(F.Y, S.Ground(F.X, F.Z), 10, Dt); F.Set(TEXT("charge"), 9, 1); if (F.Anim) F.Anim->RB = Cl(float(Sp / 3.7), .7f, 1.45f); F.Face(F.X + DX, F.Z + DZ, Dt); continue;
			}
			F.Y = Damp(F.Y, S.Ground(F.X, F.Z), 10, Dt); F.Set(TEXT("crouch"), 8); F.Face(F.X, F.Z - 4, Dt); V.Rest -= Dt; if (V.T < 0 && (!bFiring || !S.bGuns) && F.Z > PZ - 6.5 && F.Z > -86) { V.bAt = false; V.H = -1; } // you have caught up with him: on he goes
			else if (S.bMeet && !bCalm && !bFiring && V.Rest <= 0) { V.Rest = 1; const int32 Q = S.R.RandRange(0, FMath::Min(29, S.Theirs->Men.Num() - 1)); const AFFHerd::FMan& E = S.Theirs->Men[Q]; if (!E.bHid && !E.bDead && E.St == RISES) { V.Tg = Q; V.Aim = S.Rnd(.6f, 1); } }
			(void)Z0;
		}
	}

	// the machine guns: both of them for three seconds, then neither of them for three, and everybody on your side lives by that. A burst starts beside you and walks towards you, so there is time to get into a hole; the first one after you are over the top only shows you what it does
	void Sweep(float Dt)
	{
		const double PX = S.Me->X, PZ = S.Me->Z; if (!S.bGuns || bCalm) { bFiring = false; for (FFFGun& G : S.Mg) if (G.T < 1e8f) G.bOn = false; return; } int32 Left_ = 0; for (const FFFGun& G : S.Mg) Left_ += G.T < 1e8f; if (!Left_) { bFiring = false; return; }
		if ((GunT -= Dt) < 0) { bFiring = !bFiring; GunT = bFiring ? S.Rnd(2.7f, 3.5f) : S.Rnd(3.1f, 4.2f); if (bFiring) { if (S.Going >= 3 && PZ < -8) { int32 K = 0; for (const int32 I : Open) { const AFFHerd::FMan& Q = S.Ours->Men[I]; const double On = PZ - Q.Z; if (K >= 2) break; if (Q.bHid || Q.bDead || Q.St != RUSH || On < 4 || On > 24 || FMath::Abs(Q.X - PX) > On * .6) continue; S.After(.35f + .6f * K++, [this, I] { AFFHerd::FMan& Q = S.Ours->Men[I]; if (Q.bHid || Q.bDead || Q.St != RUSH) return; S.Ours->Fell(Q, S.Rnd(-.5f, .5f), 2.4f, 1.f); Wet(FFSpace::P(Q.X, Q.Y + 1.3, Q.Z), FVector(0, .8, .3), Q.X, Q.Z); }); } } /* what the gun does is to be seen, not only heard */ Bursts += S.Going >= 3; for (int32 i = 0; i < S.Mg.Num(); i++) { FFFGun& G = S.Mg[i]; G.S = S.Chance(.5f) ? 1 : -1; G.A = float(FMath::Atan2(PX - G.X, PZ - G.Z)) - G.S * (i ? .58f : .36f); G.N = i * .35f; } } }
		for (FFFGun& G : S.Mg)
		{
			G.bOn = bFiring && G.T < 1e8f; if (!G.bOn) continue; const double To = FMath::Atan2(PX - G.X, PZ - G.Z), L = FVector2D(PX - G.X, PZ - G.Z).Size(), Off = FMath::Abs(FMath::FindDeltaAngleRadians(float(To), G.A)) * L; G.A += G.S * (Off < 2.2 ? .15f : .34f) * Dt; if ((G.N -= Dt) >= 0) continue; G.N = .072f;
			const double A = G.A + S.Rnd(-.008f, .008f); const FVector D = FVector(FMath::Sin(A), FMath::Cos(A), -.004 + S.Rnd(-.006f, .006f)).GetSafeNormal(), P = FFSpace::P(G.X, G.Y, G.Z); S.Trace(P + D * 200, D); S.Sfx(TEXT("shot_far"), .30f, Pan(G.X, G.Z)); S.Flash(P + D * 90, FLinearColor(1, .6f, .22f), 420, 700, .05f); { FFFPuff Q; Q.P = P + D * 90; Q.S = 34; Q.Grow = 40; Q.Life = .06f; Q.A = 1; Q.Glow = 30; Q.Seed = -.01f - S.R.FRand(); S.Puff(Q); }
			if (S.Chance(.3f)) { const FFFHit B = Bullet(P + D * 200, D, 9800, false, true); if (B.What == FFFHit::MAN && B.H == S.Ours) { const int32 St = B.H->Men[B.I].St; if ((St == RUSH || St == CLIMBS || (St == LIES && B.H->Men[B.I].Tg < 0)) && S.Chance(.6f)) Land(B, D, 0, G.X, G.Z, .45f); } }
			if (Off < .7) { const bool bYou = Seen(G.X, G.Z); S.Sfx(TEXT("snap"), bYou ? .55f : .3f, Pan(G.X, G.Z)); if (bYou && Bursts > 1 && S.Chance(.5f)) Wounded(G.X, G.Z, .46f); }
			if (Off < 3.4 && S.Chance(.55f)) { const double Q = S.Rnd(-1.2f, 2.6f), X = PX + (G.X - PX) / L * Q + S.Rnd(-.7f, .7f) + FMath::Sin(G.A - To) * L, Z = PZ + (G.Z - PZ) / L * Q; Mud(FFSpace::P(X, S.Ground(X, Z), Z)); } // it walks across the mud to you
		}
	}

	// the ones you can see best along the top of their trench: up, a shot, and down again
	void Parapet(float Dt)
	{
		if (S.Going < 1 || S.Me->Z < -88) return; for (int32 i = 0; i < FMath::Min(9, S.Foes.Num()); i++) { FFFoe* E = S.Foes[i].Get(); if (!E || E->bDead || !E->F->Shown()) continue; AFFFigure& F = *E->F; if ((FoeT[i] -= Dt) < 0) { bFoeUp[i] = !bFoeUp[i]; FoeT[i] = bFoeUp[i] ? S.Rnd(2.4f, 4.6f) : S.Rnd(.8f, 2.2f); FoeS[i] = S.Rnd(.7f, 1.6f); } F.Y = Damp(F.Y, bFoeUp[i] ? -.56f : -1.95f, 7, Dt); if (bFoeUp[i] && S.bMeet && (FoeS[i] -= Dt) < 0) { FoeS[i] = S.Rnd(1.3f, 2.4f); float Y = F.Ry; Aims(F.X, F.Y, F.Z, Y); F.Face(F.X + FMath::Sin(Y), F.Z + FMath::Cos(Y)); F.Once(TEXT("MM_Rifle_Fire"), 1); } }
	}

	// ================================================================ what is in your hands
	int32 State() { return bOver ? 0 : 1 | (bFiring && S.bGuns ? 2 : 0) | (Works_() ? 0 : 4); }
	bool Works_() const { return S.Me->Hands == 1 && !S.bStuck && S.Rounds + Mags * 5 > 0 && Kind != FORM; }
	void Nearby() // the nearest rifle anybody has finished with
	{
		if (NearT == S.T) return; NearT = S.T; NearH = nullptr; NearI = NearL = -1; const AFFHero& M = *S.Me; if (bOver || bDown || !S.bOut || M.Z < -108 || M.Z > 3.5) return; const FVector E = FFSpace::P(M.X, M.Y, M.Z) + M.Fwd().GetSafeNormal2D() * 45; double D = 235;
		for (int32 i = 0; i < Left.Num(); i++) if (!Left[i].bGone) { const double Q = FVector::Dist2D(Left[i].At, E); if (Q < D && (Left[i].Kind || !Works_())) { D = Q; NearL = i; } } if (NearL >= 0 || (Works_() && S.Rounds + Mags * 5 > 1)) return;
		for (AFFHerd* H : {S.Ours.Get(), S.Theirs.Get()}) for (const AFFHerd::FMan& Q : H->Men) if (Q.bDead && Q.bArmed && !Q.bHeld && !Q.bTaken && !Q.bHid && Q.Down > .5f) { const double L = FVector::Dist2D(Q.GunAt, E); if (L < D) { D = L; NearH = H; NearI = Q.I; } }
	}
	void Take()
	{
		Nearby(); int32 K = PLAIN; if (NearL >= 0) { K = Left[NearL].Kind; Left[NearL].bGone = true; if (Left[NearL].M) Left[NearL].M->SetVisibility(false); } else if (NearH) NearH->Rob(NearH->Men[NearI]); else return; NearT = -1; Kind = K; bLit = false; if (Form) { Form->DestroyComponent(); Form = nullptr; } S.Flame->SetVisibility(false); S.Lamp->SetIntensity(0); S.bStuck = false; S.Sfx(TEXT("grab")); Since = 0; if (!S.Again && S.Me->Z > -66) S.Goal(TEXT("Get across."), TEXT("Run when their gun stops. When it starts again, be in a hole.")); else if (!S.Again && S.Me->Z > -88) S.Goal(TEXT("Get into their trench.")); else S.Goal(FString()); /* never without knowing where to and who is who (his words, 12-28: "running against soldiers and nothing happens") */
		if (K == LIGHTER) { S.Hold(2); return; } S.Petals = K == FLOWER ? 11 : 0; if (S.Petals) S.Daisy->SetStaticMesh(S.Thing(TEXT("daisy11"))); S.Hold(1); S.Rounds = 5; Mags = K == FLOWER ? 3 : 1; S.Cool = .25f; if (K != FORM && !Took++) S.Hint(TEXT("Click to fire. Right button to aim."), 4); UE_LOG(LogTemp, Display, TEXT("541| takes a rifle, kind %d, number %d, at z %.1f"), K, Took, S.Me->Z);
	}
	// after every round: the first one you find works three times
	void Spent()
	{
		Since++; if (Took == 1 && Since >= 3 && Kind == PLAIN) { S.bStuck = true; S.Me->Jolt = 1; S.Sfx(TEXT("jam"), 1, 0, .35f); S.After(.4f, [this] { S.Call(TEXT(""), TEXT("It has jammed."), 1.4f); }); return; }
		if (S.Rounds > 0) { S.Sfx(TEXT("bolt"), 1, 0, .32f); return; } if (Mags > 0) { Mags--; S.Rounds = 5; S.Cool = 1.9f; S.Sfx(TEXT("bolt"), 1, 0, .6f); S.Sfx(TEXT("bolt"), 1, 0, 1.2f); }
	}

	// a click is a shot, the butt of the rifle, or a fist
	void Click()
	{
		AFFHero& M = *S.Me; if (!M.bOn || bDown || Swing > 0 || bOver) return; if (!M.Hands && !M.Prompt.IsEmpty()) return; if (M.Hands == 2) { if (!bLit) { bLit = true; S.Sfx(TEXT("flick")); S.Flame->SetVisibility(true); S.Lamp->SetIntensity(.7f); } else Melee(); return; }
		if (M.Hands == 1 && Works_()) { if (S.Cool <= 0) { S.Fire(); return; } if (!OnYou()) { bWaits = true; return; } } if (M.Hands == 1 && Kind == FORM && !Form) { S.Sfx(TEXT("dry")); Form = S.Put(TEXT("form"), FVector(61, 0, 13), FRotator(0, 90, 0), 1.15f, S.Arms->Gun); S.Sfx(TEXT("flap"), .5f); UStaticMeshComponent* F = Form; S.Go(.4f, [this, F](float K) { if (F == Form) F->SetRelativeScale3D(FVector(1, 1, .05f + .95f * K)); }); }
		else if (M.Hands == 1 && !Works_() && S.Cool <= 0) S.Sfx(TEXT("dry"), .7f); if (M.Z < 3.4 || S.bOut) Melee();
	}

	bool OnYou() const { const FVector2D Fw = FVector2D(S.Me->Fwd().X, S.Me->Fwd().Y).GetSafeNormal(); for (const AFFHerd::FMan& Q : S.Theirs->Men) if (!Q.bHid && !Q.bDead) { const FVector2D D(Q.X - S.Me->X, Q.Z - S.Me->Z); if (D.Size() < 2.3 && (D.GetSafeNormal() | Fw) > .5) return true; } return false; }
	void Melee()
	{
		AFFHero& M = *S.Me; const bool bRifle = M.Hands == 1; Swing = bRifle ? .58f : .42f; S.Sfx(TEXT("whoosh"), .45f, 0, 0, bRifle ? .8f : 1.2f);
		if (bRifle) S.Go(.30f, [this](float K) { S.Me->Recoil = -3.f * FMath::Sin(K * PI); }); else if (M.Hands == 0 || M.Hands == 3) { Fist = 1 - Fist; const int32 H = Fist; const float Sd = H ? 1 : -1; S.Grip(H, FVector(30, 15 * Sd, -17), FVector(1, 0, .1), FVector(0, -Sd, -.2), 1, true, 40); S.After(.07f, [this, H, Sd] { if (S.Me->Hands == 3 || !S.Me->Hands) S.Grip(H, FVector(60, 3 * Sd, -8), FVector(1, 0, .1), FVector(0, -Sd, -.2), 1, true, 34); }); S.After(.26f, [this, H] { if (S.Me->Hands == 3) S.Ungrip(H); else S.Arms->Let(H); }); }
		S.After(bRifle ? .13f : .12f, [this, bRifle] { Lands(bRifle); });
	}
	void Lands(bool bRifle)
	{
		AFFHero& M = *S.Me; if (bDown) return; const FVector2D P(M.X, M.Z), Fw = FVector2D(M.Fwd().X, M.Fwd().Y).GetSafeNormal(); double Best = bRifle ? 2.15 : 1.75; AFFHerd* BH = nullptr; int32 BI = -1; FFFoe* BE = nullptr; AFFFigure* BF = nullptr;
		auto Try = [&](double X, double Y, double Z, bool bTheirs) { const FVector2D D = FVector2D(X, Z) - P; double L = D.Size(); if (FMath::Abs(Y - M.Y) > 1.6 || L > (bRifle ? 2.15 : 1.75) || (D.GetSafeNormal() | Fw) < .5) return false; if (!bTheirs) L = L * .5 + 1; if (L > Best) return false; Best = L; BH = nullptr; BE = nullptr; BF = nullptr; return true; };
		for (AFFHerd* H : {S.Theirs.Get(), S.Ours.Get()}) for (const AFFHerd::FMan& Q : H->Men) if (!Q.bHid && !Q.bDead && Try(Q.X, Q.Y, Q.Z, H == S.Theirs)) { BH = H; BI = Q.I; } for (const auto& E : S.Foes) if (!E->bDead && E->F->Shown() && Try(E->F->X, E->F->Y, E->F->Z, true)) BE = E.Get(); for (const TArray<AFFFigure*>* L : {&S.Sq, &S.Posts}) for (AFFFigure* F : *L) if (F->bAlive && F->Shown() && Try(F->X, F->Y, F->Z, false)) BF = F; if (Him && Him->bAlive && Try(Him->X, Him->Y, Him->Z, true)) BF = Him;
		if (!BH && !BE && !BF) return; const FVector D(Fw.X, Fw.Y, .15); M.Shake = FMath::Max(M.Shake, .22f); S.Sfx(TEXT("thud"), 1); if (bRifle) S.Sfx(TEXT("crack"), .35f);
		if (BH) { AFFHerd::FMan& Q = BH->Men[BI]; UE_LOG(LogTemp, Display, TEXT("541| hits one of %s with %s"), BH == S.Theirs ? TEXT("theirs") : TEXT("ours"), bRifle ? TEXT("the rifle") : TEXT("a fist")); Q.Knocks += bRifle ? 2 : 1; if (Q.Knocks > (BH == S.Ours ? 3 : 1)) { BH->Fell(Q, Fw.X * 1.8f, Fw.Y * 1.8f); Wet(FFSpace::P(Q.X, Q.Y + 1.55, Q.Z), D, Q.X, Q.Z, 9); if (BH == S.Ours) Sore(Q.X, Q.Z); else S.Hits++; } else { Q.Stun = 1.1f; Q.KX = Fw.X * 3; Q.KZ = Fw.Y * 3; if (BH == S.Theirs) { Q.St = RUN; Q.StT = 0; BH->Stand(Q, false); } else if (Q.Knocks < 3 && S.T > HuffT + 40) { HuffT = S.T; S.Call(TEXT("Somebody"), TEXT("Mind out!"), 1); } } return; }
		AFFFigure* F = BE ? BE->F : BF; int32& Knocks = Bruise.FindOrAdd(F); Knocks += bRifle ? 2 : 1; UE_LOG(LogTemp, Display, TEXT("541| hits %s with %s"), BE ? TEXT("one in their trench") : *F->Name, bRifle ? TEXT("the rifle") : TEXT("a fist")); if (Knocks > (BE || F == Him ? 1 : 3)) { if (BE) S.Struck(BE); else Felled(F, D, FFSpace::P(F->X, F->Y + 1.5, F->Z)); } else { if (F->Pose != "hang") F->Once(TEXT("MM_HitReact_Front_Hvy_01"), 1.2f); if (F == S.Sq[BRAM] && F->bAlive) S.Call(TEXT("Bram"), TEXT("What the hell was that for?"), 0, F); }
	}

	// something to take is there only while there is one within reach
	void Reachable()
	{
		Nearby(); const bool bIs = NearL >= 0 || NearH; if (bIs == (Spot != 0)) return; if (!bIs) { S.Me->Forget(Spot); Spot = 0; return; }
		Spot = S.Me->Item([this] { Nearby(); return NearL >= 0 ? Left[NearL].At : NearH ? NearH->Men[NearI].GunAt : FVector(0, 0, -99999); }, [this] { return NearL >= 0 ? Left[NearL].Label : FString(TEXT("Take the rifle")); }, [this] { Take(); }, 3.4f, .95f);
	}
	void Begin() // once the camp is behind you
	{
		S.Me->OnClick = [this] { Click(); };
		S.Route.Reset(); // the way out of the camp is behind you
		S.Me->Mark = [this](FVector& At) // whoever a person would aim at: the nearest of theirs in front of you with nobody of yours in between
		{
			if (bOver || bDown || !S.Theirs) return false; const FVector E = S.Me->EyeAt(); const double FX = -FMath::Sin(S.Me->Yaw), FZ = -FMath::Cos(S.Me->Yaw); TArray<TPair<double, FVector>, TInlineAllocator<48>> L_;
			auto See = [&](double X, double Y, double Z) { const double DX = X - S.Me->X, DZ = Z - S.Me->Z, L = FMath::Sqrt(DX * DX + DZ * DZ); if (L > .5 && L < 80 && (DX * FX + DZ * FZ) / L > .2) L_.Emplace(L, FFSpace::P(X, Y + 1.15, Z)); };
			for (const AFFHerd::FMan& M : S.Theirs->Men) if (!M.bHid && !M.bDead && (M.St == RISES || M.St < CAMP)) See(M.X, M.Y, M.Z); for (const AFFFigure* F : S.Gunners) if (F->bAlive) See(F->X, F->Y, F->Z);
			for (const auto& F : S.Foes) if (!F->bDead && F->F->Shown() && F->F->Pose != "cower") See(F->F->X, F->F->Y, F->F->Z);
			L_.Sort([](const TPair<double, FVector>& A, const TPair<double, FVector>& B) { return A.Key < B.Key; });
			for (int32 i = 0; i < FMath::Min(8, L_.Num()); i++) { const FFFHit B = Bullet(E, (L_[i].Value - E).GetSafeNormal(), 9000, true); if ((B.What == FFFHit::MAN && B.H == S.Theirs) || B.What == FFFHit::FOE || (B.What == FFFHit::KNOWN && S.Gunners.Contains(B.F))) { At = L_[i].Value; return true; } } return false;
		};
		S.Every([this](float Dt) { if (S.Me->Z < OZ - 14) bOver = true; if (bOver) { if (Spot) S.Me->Forget(Spot); Spot = 0; return; } Swing -= Dt; Safe -= Dt; if (bWaits && S.Cool <= 0) { bWaits = false; if (!bDown && S.Me->bOn && S.Me->Hands == 1 && Works_()) S.Fire(); } if (!bDown) { if ((Heal -= Dt) < 0) Life = FMath::Min(1.f, Life + Dt * .16f); if (Life < .95f) S.Me->Blood = FMath::Max(S.Me->Blood, (1 - Life) * .3f); } Judge(Dt); Parapet(Dt); Reachable(); });
	}
};

void AFFStage::HerdStep(AFFHerd& H, float Dt) { if (!Br) Br = MakeShared<FFFBrawl>(*this); Br->OurStep(H, Dt); }
void AFFStage::FoeStep(AFFHerd& H, float Dt) { if (Br) Br->TheirStep(H, Dt); }
void AFFStage::Guns(float Dt) { if (Br) { Br->Onward(); Br->Sweep(Dt); } }
void AFFStage::Follow(float Dt) { if (Br) Br->Seven(Dt); }
void AFFStage::Hold(int32 K) { AFFHero& M = *Me; M.Hands = K; bArmed = K == 1; if (K == 1) Arms->Give(Rifle, FVector(28, 0, -5), FRotator::ZeroRotator); if (K == 2) Arms->Give(Thing(TEXT("pistol")), FVector(-3.2f, -4, -1.2f), FRotator::ZeroRotator); if (K) M.Lean = 1; Daisy->SetVisibility(K == 1 && Petals > 0); }

// somebody whose fall is chosen and not drawn by lot: where he lies is part of the story
static TWeakObjectPtr<AFFFigure> Chosen; static int32 ChosenWay = -1;
// what runs out of a man runs out where he lies, not where he stood: once he is down, from under him, on the side towards you. Where says whether he still lies there, and where
void FFRuns(AFFStage* S, float After, TFunction<bool(FVector2D&)> Where)
{
	S->After(After, [S, Where]
	{
		FVector2D C; if (!S->Me || !Where(C)) return; auto At = [S](FVector2D C) { return C + FVector2D(S->Me->X - C.X, S->Me->Z - C.Y).GetSafeNormal() * .14; }; const FVector2D P = At(C); const float Rad = S->Rnd(1.05f, 1.35f);
		if (FVector2D(P.X - S->Me->X, P.Y - S->Me->Z).Size() > 20) { S->Stain(P.X, P.Y, Rad); return; } // too far off to see it run
		double Deep = 0; const FQuat Lie = FFSlope(S, P.X, P.Y, Rad, Deep);
		UMaterialInstanceDynamic* M = UMaterialInstanceDynamic::Create(S->Look(TEXT("M_Stain")), S); M->SetScalarParameterValue(TEXT("Seed"), (S->R.RandRange(0, 3) + .5f) / 4); M->SetVectorParameterValue(TEXT("Colour"), FLinearColor(.030f, .0047f, .0037f)); M->SetScalarParameterValue(TEXT("Gloss"), .012f); M->SetScalarParameterValue(TEXT("Mud"), S->GetWorld()->GetMapName().Contains(TEXT("Set")) ? 1.f : 0.f);
		UDecalComponent* D = UGameplayStatics::SpawnDecalAtLocation(S, M, FVector(FMath::Min(90., Deep + 7), 6, 6), FFSpace::P(P.X, S->Ground(P.X, P.Y), P.Y), Lie.Rotator()); if (!D) return; D->SetFadeScreenSize(.002f);
		static TArray<TWeakObjectPtr<UDecalComponent>> Ran; Ran.RemoveAll([](const TWeakObjectPtr<UDecalComponent>& Q) { return !Q.IsValid(); }); if (Ran.Num() >= 60) { Ran[0]->DestroyComponent(); Ran.RemoveAt(0); } Ran.Add(D);
		S->Go(8.f, [S, Where, At, D_ = TWeakObjectPtr<UDecalComponent>(D), Rad, Was = -1.f](float K) mutable { if (!D_.IsValid() || (K < 1 && K - Was < .012f)) return; Was = K; if (FVector2D C; K < .1f && Where(C)) { const FVector2D P = At(C); D_->SetWorldLocation(FFSpace::P(P.X, S->Ground(P.X, P.Y), P.Y)); } /* he may still be settling */ const float G = 6 + (Rad * 62 - 6) * FMath::Sqrt(K); D_->DecalSize = FVector(D_->DecalSize.X, G, G); D_->MarkRenderStateDirty(); });
	});
}
// the man of the crowd who was hit at X, Z this very moment: false if there is none
bool FFDrain(AFFStage* S, double X, double Z)
{
	for (AFFHerd* H : {S->Ours.Get(), S->Theirs.Get()}) if (H) for (int32 i = 0; i < H->Men.Num(); i++) if (const AFFHerd::FMan& M = H->Men[i]; M.bDead && !M.bHid && M.Down < .1f && FMath::Abs(M.X - X) + FMath::Abs(M.Z - Z) < .02)
	{
		if (H == S->Theirs && S->Me->Z > -80) return true; // he gets up again as the next man (Enemies), and his blood would stay without him
		FFRuns(S, 1.5f, [W = TWeakObjectPtr<AFFHerd>(H), i](FVector2D& C) { const AFFHerd* H = W.Get(); if (!H || !H->Men.IsValidIndex(i) || !H->Men[i].bDead || H->Men[i].bHid) return false; C = H->Lies(H->Men[i]); return true; }); return true;
	}
	return false;
}
void FFPool(AFFStage* S, AFFFigure* F) { FFRuns(S, 1.7f, [W = TWeakObjectPtr<AFFFigure>(F)](FVector2D& At) { const AFFFigure* F = W.Get(); if (!F || F->bAlive || !F->Shown()) return false; const FVector C = F->Body->GetSocketLocation(F->Bone(TEXT("Spine2"))) / 100; At = FVector2D(C.X, C.Y); return true; }); }
void AFFStage::Struck(FFFoe* E) { if (!E || E->bDead) return; E->bDead = true; AFFFigure& F = *E->F; const bool bDeep = F.Z < -97.6 && F.Z > -100.6; /* whoever stood in the trench falls to its floor, however high he stood (12-28, 2:12 PM) */ const bool bHad = F.Gun->IsVisible() && Br && !bDeep; const FTransform Was = F.Gun->GetComponentTransform(); FFShot(this, &F, F.GetActorLocation() - Me->EyeAt()); F.Die(Chosen.Get() == &F && ChosenWay >= 0 ? ChosenWay : FMath::RandRange(0, 1) ? 1 : -1); if (bHad) { Br->LeaveGun(&F, 0); if (UStaticMeshComponent* G = Br->Left.Last().M) { const FTransform End = G->GetComponentTransform(); G->SetWorldTransform(Was); Go(.42f, [G, Was, End](float K) { if (!IsValid(G)) return; FTransform At; At.Blend(Was, End, K * K); G->SetWorldTransform(At); }); } } /* his rifle falls out of his hands and lies there; it was gone the moment he was hit (12-28, 4:55 PM) */ if (!bDeep) { F.Y = Ground(F.X, F.Z); Blood(FFSpace::P(F.X, F.Y + 1.25, F.Z), FVector(0, .8f, .3f), 30); for (int32 i = 0; i < 5; i++) Stain(F.X + Rnd(-.4f, .4f), F.Z + Rnd(-.4f, .4f), Rnd(.10f, .24f)); /* drops where he was hit, and the rest where he lies */ if (const float Q = FVector2D(F.X - Me->X, F.Z - Me->Z).Size(); Q < 16) Sfx(TEXT("squelch"), FMath::Clamp(1 - Q / 16, .1f, .7f), FMath::Clamp(float(F.X - Me->X) / 6, -1.f, 1.f)); FFPool(this, &F); } else { Blood(FFSpace::P(F.X, .4, FMath::Max(F.Z, -98.2)), FVector(0, -1, 0), 22); Stain(F.X, F.Z, 1.3f); Sfx(TEXT("squelch"), .6f); } if (E->OnHit) E->OnHit(); }

bool AFFStage::Fire()
{
	Cool = .95f; Rounds--; Shots++; AFFHero& M = *Me; M.Recoil = 1; M.Kick = .05f; M.Shake = FMath::Max(M.Shake, .25f); Sfx(TEXT("shot")); M.Flash->SetIntensityUnits(ELightUnits::Candelas); M.Flash->SetIntensity(170); Arms->Once(TEXT("MM_Rifle_Fire"), 1);
	const FVector E = M.EyeAt(), D = M.Fwd(), Mz = Arms->Gun ? Arms->Gun->GetComponentTransform().TransformPosition(FVector(62, 0, 5.1)) : E + D * 125 + M.Cam->GetRightVector() * 6 - FVector(0, 0, 8); /* the muzzle itself */ const float Thin = M.Zoom > .5f ? .33f : 1; /* with the sights up he has to see what he hit */ for (int32 i = 0; i < 4; i++) { FFFPuff Q; Q.P = Mz + D * i * 9; Q.V = D * Rnd(80, 420) + FVector(Rnd(-30, 30), Rnd(-30, 30), Rnd(-10, 50)); Q.S = 11; Q.Grow = 130; Q.Life = Rnd(.5f, .95f); Q.A = .17f * Thin; Q.C = FLinearColor(.155f, .155f, .152f); Q.Drag = 3; Q.Seed = R.FRand(); Q.Roll = Rnd(0, 6.28f); Puff(Q); } { FFFPuff Q; Q.P = Mz; Q.S = 24; Q.Grow = 90; Q.Life = .05f; Q.A = 1; Q.Glow = 40; Q.Seed = -.01f - R.FRand(); Puff(Q); }
	if (Petals > 0) { Petals = FMath::Max(0, Petals - 2); if (Petals) Daisy->SetStaticMesh(Thing(*FString::Printf(TEXT("daisy%d"), Petals | 1))); else Daisy->SetVisibility(false); }
	if (!Br) return false; bool bOn_ = false; if (M.bHands && M.Mark) { FVector At; bOn_ = M.Mark(At) && FVector::DotProduct((At - E).GetSafeNormal(), D) > .9994; } const FFFHit B = Br->Bullet(E, D, 9000, true); static const TCHAR* const Of[] = {TEXT("nobody"), TEXT("a man"), TEXT("one in their trench"), TEXT("somebody with a name"), TEXT("you"), TEXT("the mud")}; UE_LOG(LogTemp, Display, TEXT("541| your %sbullet stops in %s%s after %.0f m"), bOn_ ? TEXT("aimed ") : TEXT(""), B.F && !B.F->Name.IsEmpty() ? *B.F->Name : Of[B.What], B.What == FFFHit::MAN ? (B.H == Ours ? TEXT(" of ours") : TEXT(" of theirs")) : TEXT(""), B.K / 100); Br->Land(B, D, 2, E.X / 100, E.Y / 100, 0); Br->Spent(); return B.What == FFFHit::MAN || B.What == FFFHit::FOE;
}

// he comes running the other way with nothing in his hands but a cigarette, and he has your face
static FFBeat Cheers(AFFStage* S, FFFBrawl* B)
{
	AFFHero& M = *S->Me; AFFFigure* F = S->Fig(TEXT("blue_Male_Adult_06"), FMath::Clamp(M.X + 2.5, -9., 9.), FMath::Max(M.Z - 34, -96.), 0, TEXT("run")); F->Tired = .3f; B->Him = F; UStaticMeshComponent* Cig = S->Put(TEXT("cigarette"), FVector::ZeroVector, FRotator::ZeroRotator, 1, F->GetRootComponent()); TSharedRef<int32> K = MakeShared<int32>(0);
	const double LX = FMath::Clamp(F->X, M.X - 2.2, M.X + 2.2); S->Every([S, B, F, K, Cig, LX](float Dt)
	{
		if (!F->Shown()) return; if (F->bAlive) { const double TX = LX, TZz = *K == 1 ? F->Z : F->Z + 4, DX = TX - F->X, DZ = TZz - F->Z, L = FMath::Max(.01, FMath::Sqrt(DX * DX + DZ * DZ)), V = *K == 1 ? 0. : B->Far(F->X, F->Z) > 20 || *K == 2 ? 3.4 : 1.7; F->X += DX / L * V * Dt; F->Z += DZ / L * V * Dt; F->Y = Damp(F->Y, S->Ground(F->X, F->Z), 12, Dt); F->Set(V > 1.1 ? TEXT("run") : TEXT("idle"), 12); if (*K == 1) F->Face(S->Me->X, S->Me->Z, Dt * 2); else F->Face(F->X + DX, F->Z + DZ, Dt); if (*K == 2 && F->Z > S->Me->Z + 34) F->Show(false); }
		else { Cig->SetVisibility(false); return; } const FVector A = FVector(FMath::Sin(F->Ry), FMath::Cos(F->Ry), 0); Cig->SetWorldLocationAndRotation((F->Body->GetSocketLocation(F->Bone(TEXT("LEye"))) + F->Body->GetSocketLocation(F->Bone(TEXT("REye")))) * .5 + A * 4.5 - FVector(0, 0, 6.6), FRotator(-6, FMath::RadiansToDegrees(-F->Ry), 0));
	});
	auto Near = [F, B](double L) { return B->Far(F->X, F->Z) < L; }; co_await S->C.UntilOr([F, Near] { return !F->bAlive || Near(16); }, 9); if (F->bAlive) S->Goal(TEXT("One of theirs."), TEXT("No rifle, no trousers. He overslept as well.")); B->bCalm = true; co_await S->C.UntilOr([F, Near, B] { return !F->bAlive || (Near(7.5) && !B->bDown); }, 11);
	// (whoever keeps running is past him in a second and a half: he speaks as you come, not behind your back. 12-28, 4 PM)
	auto Gone_ = [S, F] { return !F->bAlive || S->Me->Z < F->Z - 2; }; if (F->bAlive && Near(8.5)) { if (M.bRobot) S->Turn(F->Head(), .2f); *K = 1; F->LookAt = [S] { return S->Me->EyeAt(); }; F->bLook = true; F->bWake = true; if (S->Me->Hands == 2) { co_await S->C.UntilOr([Gone_, B] { return Gone_() || B->bLit; }, 3.5f); if (F->bAlive && B->bLit) { F->Tired = 0; co_await S->Say(TEXT("Him"), TEXT("Oh. Cheers."), 1.5f, F); S->Smoke(F->Head() + FVector(0, 10, 0), 5, .4f, FLinearColor(.4f, .4f, .42f)); } }
		S->Goal(FString()); F->Cold = 1; if (F->bAlive && Near(12)) co_await S->Say(TEXT("Him"), TEXT("Laundry?"), 1.1f, F); if (F->bAlive && Near(16)) co_await S->Say(TEXT("You"), TEXT("Thursday."), 1.1f); if (F->bAlive) { if (Near(20)) S->Call(TEXT("Him"), TEXT("Same!"), 1.2f, F); F->bLook = false; F->Cold = 0; *K = 2; } }
	F->Cold = 0; S->Goal(FString()); B->bCalm = false; if (!F->bAlive) { co_await S->C.Sleep(.9f); S->Call(TEXT(""), TEXT("He had your face."), 2.4f); } else *K = 2;
}

// one of yours, from where he is to there, on his own feet
static FFBeat Goes(AFFStage* S, AFFFigure* F, double X, double Z, double V, const TCHAR* Then, bool bUp = false)
{
	const double AX = F->X, AZ = F->Z; F->bHold = true; F->Set(TEXT("charge"), 9); co_await S->C.Tween(FMath::Max(.2f, float(FVector2D(X - AX, Z - AZ).Size() / V)), [S, F, AX, AZ, X, Z, bUp, Then](float K) { if (!F->bAlive) return; F->X = FMath::Lerp(AX, X, double(K)); F->Z = FMath::Lerp(AZ, Z, double(K)); F->Y = S->Ground(F->X, F->Z); if (bUp && K > .52f) { F->Set(Then, 14); F->Face(S->Me->X, S->Me->Z, FApp::GetDeltaTime() * 3); } /* what you first see of him is the rifle, and it is on you */ else if (K < .97f) F->Face(X, Z); }, false); if (F->bAlive) F->Set(Then, 8);
}

// the shot of somebody who has his rifle on you, as whoever stands before it sees it: a star, a light, and what hangs in the air after it
static void Blaze(AFFStage* S, AFFFigure* F)
{
	const FVector Mz = F->Gun->GetComponentTransform().TransformPosition(FVector(62, 0, 5.6)), To = (S->Me->EyeAt() - Mz).GetSafeNormal(), Sd(To.Y, -To.X, 0); F->Once(TEXT("MM_Rifle_Fire"), 1); S->Flash(Mz + To * 6, FLinearColor(1, .62f, .24f), 420, 1300, .07f);
	{ FFFPuff Q; Q.P = Mz + To * 9; Q.S = S->Rnd(20, 28); Q.Grow = 90; Q.Life = .07f; Q.A = 1; Q.Glow = S->Rnd(24, 32); Q.Seed = -S->Rnd(.08f, .96f); Q.Roll = S->Rnd(0, 6.28f); S->Puff(Q); }
	for (int32 i = 0; i < 7; i++) { FFFPuff Q; Q.P = Mz + To * i * 4 + Sd * S->Rnd(-2, 2); Q.V = To * S->Rnd(40, 220) + Sd * S->Rnd(-60, 60) + FVector(0, 0, S->Rnd(-8, 34)); Q.S = 2.5f + i * .6f; Q.Grow = S->Rnd(34, 70); Q.Life = S->Rnd(.5f, 1.1f); Q.A = .09f; Q.C = FLinearColor(.21f, .205f, .195f); Q.Drag = 3; Q.Seed = S->Rnd(0, 1); Q.Roll = S->Rnd(0, 6.28f); S->Puff(Q); }
}

// somebody in the works is still at it: two shots at you as you come in out of the light, and then he is gone, out of the back. So you have your rifle up when the next one comes out of the smoke (his words, 12-28, 1:06 PM: "why do i shoot the construction worker")
void FFEnough(AFFStage* S);
FFBeat FFStillThere(AFFStage* S, TSharedRef<bool> bGone)
{
	FFFBrawl* B = S->Br.Get(); AFFHero& M = *S->Me; if (!B || S->Again) { *bGone = true; co_return; } AFFFigure* F = S->Fig(TEXT("enemy_Military_Male_05"), -11.62, OZ - 9.55, 0, TEXT("level"), true); F->Y = 0; F->LookAt = [S] { return S->Me->EyeAt(); }; F->bLook = true; /* in the only doorway there is: the wall behind this room runs from -10.7 to -4 */ AFFHerd::Dye(F->Body, FLinearColor(.084f, .109f, .174f)); FFFoe* Q = B->Also(F);
	co_await S->C.Until([S] { return S->Me->Z < OZ - .8; }); const int32 Smokes = S->Every([S](float Dt) { if (S->Chance(Dt * 9)) S->Smoke(FFSpace::P(-11.7 + S->Rnd(-.7f, .7f), S->Rnd(.3f, 1.7f), OZ - 10.9 + S->Rnd(-.7f, .7f)), 36, .24f, FLinearColor(.10f, .088f, .074f), 4.5f); });
	co_await S->C.Sleep(.45f); for (int32 n = 0; n < 2 && !Q->bDead; n++)
	{
		F->Face(M.X, M.Z); Blaze(S, F); S->Sfx(TEXT("shot"), 1, B->Pan(F->X, F->Z)); S->Sfx(TEXT("snap"), .9f, B->Pan(F->X, F->Z)); B->Shoot(F->X, 0, F->Z, M.X + (n ? .34 : -.62), M.Y + M.Eye - .05, M.Z, .002f, true, 0); M.Shake = FMath::Max(M.Shake, .5f); S->Bits(FFSpace::P(M.X + (n ? .9 : -1.1), 1.7, M.Z + .7), 9, 2, 2, false); if (!n) S->Goal(TEXT("Somebody in here is shooting at you.")); co_await S->C.UntilOr([Q] { return Q->bDead; }, n ? .9f : 1.5f);
	}
	if (!Q->bDead) { Q->bDead = true; for (int32 i = 0; i < 7; i++) S->Sfx(TEXT("step_hard"), .8f - i * .1f, .4f, i * .21f); co_await Goes(S, F, -11.35, OZ - 10.7, 4.2, TEXT("charge")); co_await Goes(S, F, -4.7, OZ - 10.7, 5.4, TEXT("charge")); F->Show(false); co_await S->C.Sleep(.5f); } /* back through it and off behind the wall */ S->After(9, [S, Smokes] { S->Stop(Smokes); }); *bGone = true;
}
// Emil. One of theirs, in their coat and under their helmet, with a rifle; and he shoots first. Out of the doorway, one or two at you, and back behind the wall for a breath; and out again, until one of you has had enough. It is a fight: nobody pulls your trigger, and if you will not, your own side's bomb does it
// (his words, 12-28, 4:07 PM: "it's still stupid that we r forced to shoot the guy ... make him be like an enemy like why r we shooting our own person")
float FFRifleDown = 0; // seconds the rifle still stays low (FFHero)
bool FFHoldFire = false; // the film's player shoots once Emil has: one bullet, two seconds, and nobody had seen who it was (12-28, the film of 9:51 PM)
FFBeat FFEmil(AFFStage* S)
{
	FFHoldFire = true;
	FFFBrawl* B = S->Br.Get(); AFFHero& M = *S->Me; if (!B) co_return; const bool bHis = FPackageName::DoesPackageExist(TEXT("/Game/People/enemy_Emil/enemy_Emil")); const double DX = -11.62, DZ = OZ - 9.55, HX = -9.3, HZ = OZ - 10.95; /* the doorway, and the dark behind the wall beside it */ AFFFigure* F = S->Fig(bHis ? TEXT("enemy_Emil") : TEXT("enemy_Military_Male_05"), HX, HZ, 0, TEXT("level"), true); F->Y = 0; F->bHold = true; AFFHerd::Dye(F->Body, FLinearColor(.084f, .109f, .174f)); F->Show(false); F->LookAt = [S] { return S->Me->EyeAt(); }; F->bLook = true; F->bWake = true; /* he looks at you while he aims at you */ FFFoe* Q = B->Also(F);
	// how he will lie: on his back, always. Of his eight falls only the third ends that way (every bone measured, 12-29), and it throws him 1.8 m sideways, where the brick wall is. So his hips are led from where he stands into the middle of the passage, whatever the rest of him does
	Chosen = F; ChosenWay = 2; const int32 Drawn = S->Every([F, Q, T = 0.f, R0 = 0.f, H0 = FVector::ZeroVector](float Dt) mutable { if (!Q->bDead || T > 4) return; const FVector Hp = F->Body->GetSocketLocation(F->Bone(TEXT("Pelvis"))), Of = Hp - FFSpace::P(F->X, F->Y, F->Z); if (T <= 0) { H0 = Hp; R0 = F->Ry; } T += Dt; const float K = FMath::SmoothStep(0.f, 1.5f, T), Ry = R0 + FMath::FindDeltaAngleRadians(R0, .52f) * K; const FVector To = FMath::Lerp(H0, FFSpace::P(-11.60, 0, OZ - 9.95), K) - FQuat(FVector::UpVector, F->Ry - Ry).RotateVector(Of); F->Ry = Ry; F->X = To.X / 100; F->Z = To.Y / 100; });
	auto Coat = [F] { return FMath::Lerp(F->Body->GetSocketLocation(F->Bone(TEXT("Spine2"))), F->Head(), .3); }; // his coat, towards the face
	auto Sees = [S, Coat] { const FVector E = S->Me->EyeAt(), At = Coat(); if (((At - E).GetSafeNormal() | S->Me->Fwd()) < .86) return false; const double Wall = (OZ - 9) * 100; if (E.Y <= Wall || At.Y >= Wall) return true; const double X = FMath::Lerp(E.X, At.X, (E.Y - Wall) / (E.Y - At.Y)); return X > -1262 && X < -1078; }; // before the eyes, and through the doorway (-12.7 to -10.7) and not through the wall
	co_await S->C.Until([S] { return S->Me->Z < OZ - .8; }); if (!B->Works_()) { B->Kind = FFFBrawl::PLAIN; S->bStuck = false; S->Hold(1); } S->Rounds = 5; B->Mags = FMath::Max(3, B->Mags); B->bCalm = false; S->Goal(FString()); const int32 Smokes = S->Every([S](float Dt) { if (S->Chance(Dt * 5)) S->Smoke(FFSpace::P(-9.4 + S->Rnd(-.9f, .9f), S->Rnd(.3f, 1.7f), OZ - 11.4 + S->Rnd(-.5f, .5f)), 36, .16f, FLinearColor(.10f, .088f, .074f), 4.5f); });
	co_await S->C.UntilOr([S] { return S->Me->Z < OZ - 2.2; }, 1.6f); const float T0 = S->Film; int32 Shots_ = 1; auto Out = [Q] { return Q->bDead; };
	// he begins it, always: out of the dark of the doorway, past your ear, before there is anything of him to hit (a quick hand had him down in one second with not a shot of his fired, 12-28, 4:37 PM)
	S->Flash(FFSpace::P(DX + .35, 1.45, DZ - .9), FLinearColor(1, .62f, .24f), 1100, 1500, .08f); S->Sfx(TEXT("shot"), 1, B->Pan(DX, DZ)); B->Shoot(DX + .35, 0, DZ - .9, M.X + .72, M.Y + M.Eye - .25, M.Z, .002f, true, 0); M.Shake = FMath::Max(M.Shake, .5f); S->Bits(FFSpace::P(M.X + 1.1, 1.7, M.Z + .7), 9, 2, 2, false); S->Goal(TEXT("Somebody is shooting at you."), TEXT("In the doorway.")); co_await S->C.Sleep(.45f);
	for (int32 n = 0; !Q->bDead; n++)
	{
		F->Y = 0; const int32 Seen = S->Every([F, Q, DX](float) { if (!Q->bDead) F->Show(FMath::Abs(F->X - DX) < .85); }); /* behind the wall there is nobody to hit: a bullet found him through it, and he lay where nobody saw him (12-28, 4:38 PM) */ co_await Goes(S, F, DX, DZ, 3.1, TEXT("level"), true); S->Stop(Seen); if (Q->bDead) break; F->Show(true); const int32 Face_ = S->Every([S, F, Q](float Dt) { if (!Q->bDead) F->Face(S->Me->X, S->Me->Z, Dt); }); // he has to find you first, and you see him look
		for (int32 k = 0; k < 2 && !Q->bDead; k++)
		{
			co_await S->C.UntilOr(Out, n + k ? 1.15f : 1.2f); co_await S->C.UntilOr([B, Q] { return Q->bDead || !B->bDown; }, 6); if (Q->bDead) break; Blaze(S, F); S->Sfx(TEXT("shot"), 1, B->Pan(F->X, F->Z));
			const float Off = .030f + .008f * FMath::Min(5.f, FVector2D(M.VX, M.VZ).Size()); B->Shoot(F->X, 0, F->Z, M.X, M.Y + M.Eye - .25, M.Z, Off, true, .30f); if (++Shots_ >= 3) FFHoldFire = false;
		}
		S->Stop(Face_); if (Q->bDead) break; co_await S->C.UntilOr(Out, .55f); if (Q->bDead) break;
		if (S->Film - T0 > 50) { S->Sfx(TEXT("thud"), .8f, B->Pan(F->X, F->Z)); co_await S->C.UntilOr(Out, 1.1f); if (!Q->bDead) { S->Boom(DX, DZ - .8, .45f, false); S->Struck(Q); } break; } // somebody of yours has thrown one in by the other door
		{ const int32 Gone = S->Every([F, Q, DX](float) { if (!Q->bDead) F->Show(FMath::Abs(F->X - DX) < .85); }); co_await Goes(S, F, HX, HZ, 3.4, TEXT("level")); S->Stop(Gone); } if (Q->bDead) break; F->Show(false); co_await S->C.UntilOr(Out, S->Rnd(.9f, 1.7f));
	}
	FFHoldFire = false; UE_LOG(LogTemp, Display, TEXT("541| Emil is down after %.0f s: %d shots of his, %d falls of yours"), S->Film - T0, Shots_, B->Downs); F->Show(true); FFEnough(S); S->Stop(Smokes); S->Goal(FString()); S->Hush(TEXT("machines"));
	// who it was, for whoever goes and looks. Nobody turns your head
	const float T1 = S->Film; bool bTold = false; if (M.bRobot) S->Route = {FVector2D(-10.9, OZ - 7.4)}; if (M.bHands) { /* up to him, with the eyes on him all the while: the line about his clothes was read to a bare wall */ M.bOn = false; const double Xs_ = M.X, Zs_ = M.Z; const int32 Ey_ = S->Every([S, Coat](float) { S->Me->Look(Coat() + FVector(0, 35, -10)); }); /* a little before him: so his coat lies above the muzzle and not behind it */ const double Ze_ = DZ + 1.45; co_await S->C.Tween(1.9f, [S, Xs_, Zs_, DX, Ze_](float V) { S->Me->X = FMath::Lerp(Xs_, DX + .12, double(V)); S->Me->Z = FMath::Lerp(Zs_, Ze_, double(V)); }); { const FVector At = Coat(); UE_LOG(LogTemp, Display, TEXT("541| Emil lies with his coat at x %.2f z %.2f, the lens at x %.2f z %.2f: %s, %s"), At.X / 100, At.Y / 100 - OZ, S->Me->X, S->Me->Z - OZ, Sees() ? TEXT("seen") : TEXT("NOT SEEN"), F->Body->GetSocketLocation(F->Bone(TEXT("LEye"))).Z + F->Body->GetSocketLocation(F->Bone(TEXT("REye"))).Z > 2 * F->Body->GetSocketLocation(F->Bone(TEXT("Head"))).Z + 6 ? TEXT("face up") : TEXT("FACE DOWN")); } bTold = true; co_await S->Say(TEXT(""), TEXT("Under the coat he has his working clothes on. WORKS No. 4, SHELL FILLING."), 4.2f); co_await S->C.Sleep(.6f); S->Stop(Ey_); M.bOn = true; } while (!bTold && S->Film - T1 < (B->Far(F->X, F->Z) < 3.0 ? 16 : 9)) { if (B->Far(F->X, F->Z) < 3.0 && (M.bRobot || Sees())) { bTold = true; co_await S->C.Sleep(.7f); co_await S->Say(TEXT(""), TEXT("Under the coat he has his working clothes on. WORKS No. 4, SHELL FILLING."), 4.2f); } else co_await S->C.Sleep(.1f); }
	S->Stop(Drawn); Chosen = nullptr; S->Goal(TEXT("Get out."), TEXT("Your own guns think this is still theirs.")); for (int32 i : {0, 1}) S->After(.6f + i * 3.8f, [S] { if (S->Me->Z > OZ + .5) return; S->Sfx(TEXT("boom"), 1.3f); S->Me->Shake = FMath::Max(S->Me->Shake, .8f); for (int32 k = 0; k < 7; k++) S->Smoke(FFSpace::P(S->Me->X + S->Rnd(-2.4f, 2.4f), 2.9, S->Me->Z + S->Rnd(-2.4f, 2.4f)), 24, .20f, FLinearColor(.20f, .185f, .165f), 2.2f); });
	if (M.bRobot || M.bHands) S->Route = {FVector2D(-10.6, -117.2), FVector2D(-8.2, -114), FVector2D(-8.2, -108)}; co_await S->C.Until([S] { return S->Me->Z > OZ + 1.1; }); M.PupilWant = 1.f; S->Goal(FString()); S->Route.Reset(); S->bArmed = false; co_await S->C.Sleep(1.4f);
}
void FFEnough(AFFStage* S) { if (S->Br) S->Br->bOver = true; } // from here on it is not a fight

// Everything that happens to somebody happens when you get there or when they have waited long enough; and only if he is still alive for it to happen to
// for the player in the film (-FFReel): 1 there is a battle on, 2 their gun is firing now, 4 what you hold is good for nothing
static TWeakPtr<FFFBrawl> Latest; int32 FFFire() { const TSharedPtr<FFFBrawl> B = Latest.Pin(); return B ? B->State() : 0; }
FFBeat AFFStage::RunGuns()
{
	AFFHero& M = *Me; const double Z0 = M.Z; auto Skip = [Z0](double Z) { return Z0 < Z; }; if (!Br) Br = MakeShared<FFFBrawl>(*this); FFFBrawl* B = Br.Get(); B->Begin(); Latest = Br; if (M.bRobot || M.bHands) for (const FVector2D& Q : {FVector2D(-2.6, -8.2), FVector2D(-3.4, -17), FVector2D(-3.6, -29.6), FVector2D(-2.9, -40.6), FVector2D(1.8, -46.5), FVector2D(2.6, -51.6), FVector2D(-4.6, -58.7), FVector2D(-5.2, -72.6), FVector2D(-1, -80), FVector2D(-2.4, -88), FVector2D(-3.0, -93)}) if (Q.Y < M.Z - 1) Route.Add(Q); if (FParse::Param(FCommandLine::Get(), TEXT("FFAlone"))) After(.2f, [this] { for (AFFFigure* F : Sq) if (F->bAlive) Kill(F, TEXT("shot")); }); /* a test: not one of the seven lives to say his line */
	if (Skip(-59.2)) { B->Kind = FFFBrawl::FLOWER; B->Mags = 3; B->Took = 2; Petals = 11; Rounds = 5; Hold(1); } else if (Skip(-20)) { B->Kind = FFFBrawl::PLAIN; B->Mags = 3; B->Took = 1; Rounds = 5; Hold(1); Goal(TEXT("Get across."), TEXT("Run when their gun stops. When it starts again, be in a hole.")); } else if (!Again) Goal(TEXT("Find a gun."), TEXT("When theirs starts, be in a hole. When it stops, run.")); if (Me->Z > -91) bGuns = true;
	auto There = [this, B](double Z, float Sec) { return C.UntilOr([this, B, Z, Sec, From0 = T] { return !B->bDown && (Me->Z < Z || T - From0 > Sec); }, Sec + 20); };
	if (!Skip(-5.2))
	{
		co_await There(-1.2, 1.2f); if (B->Up(CORIN)) { Call(TEXT("Corin"), TEXT("Keep your spacing. Keep your—"), 0, Sq[CORIN]); co_await Said(TEXT("Corin"), .12f, 2.6f); } if (B->Up(CORIN)) { Kill(Sq[CORIN], TEXT("shot")); B->LeaveGun(Sq[CORIN], CORIN, TEXT("Take Corin’s rifle")); }
	}
	if (!Skip(-29.5)) { co_await There(-28, 20); if (B->Up(JORY)) { bool bTalk_ = false; for (const auto& Q_ : Voices) bTalk_ |= Q_.Value.End > Film; if (!bTalk_) C.Run(Say(TEXT("Jory"), TEXT("Oh! That’s what they make!"), 0, Sq[JORY])); /* now or not at all: he is dead right after it (12-29) */ co_await Said(TEXT("Jory"), .06f, 2.8f); if (B->Up(JORY)) { const bool bClose = B->Far(Sq[JORY]->X, Sq[JORY]->Z) < 7; Kill(Sq[JORY], TEXT("shell")); if (bClose) { M.Blood = FMath::Max(M.Blood, .4f); Sfx(TEXT("gasp"), .6f); } } } }
	if (!Skip(-33))
	{
		co_await There(-32, 14); if (AFFFigure* O = Sq[OSRIC]; O->bAlive)
		{
			O->bHold = true; const double AX = O->X, AZ = O->Z, X = FMath::Clamp(M.X + (M.X > 0 ? -1.6 : 1.6), -7., 7.), Z = -37.2; O->Set(TEXT("charge"), 9); O->Face(X, Z); co_await C.Tween(Cl(FVector2D(X - AX, Z - AZ).Size() / 5.4, .5f, 4), [this, O, AX, AZ, X, Z](float K) { if (!O->bAlive) return; O->X = FMath::Lerp(AX, X, double(K)); O->Z = FMath::Lerp(AZ, Z, double(K)); O->Y = Ground(O->X, O->Z); }, false);
			if (O->bAlive) { O->Drop(); O->Set(TEXT("hang"), 9); O->At(X, Ground(X, Z) + .28, Z, .9f); O->Rx = .45f; Put(TEXT("coil"), FFSpace::P(X + .6, Ground(X, Z) - .08, Z), FRotator(0, 7, 0)); B->LeaveGun(O, OSRIC, TEXT("Take Osric’s rifle"), FFFBrawl::FORM); After(14, [this, O] { if (O->bAlive) { O->bAlive = false; Roll(O->Name); } }); }
		}
	}
	if (!Skip(-45.5)) { co_await There(-44, 16); if (B->Up(TEODOR)) { { Kill(Sq[TEODOR], TEXT("shot")); B->LeaveGun(Sq[TEODOR], TEODOR, TEXT("Take Teodor’s pistol"), FFFBrawl::LIGHTER); } } }
	if (!Skip(-59.2)) { co_await There(-59.2, 12); if (B->Up(PAVO)) { Kill(Sq[PAVO], TEXT("sit")); B->LeaveGun(Sq[PAVO], PAVO, TEXT("Take Pavo’s rifle"), FFFBrawl::FLOWER); if (M.bHands && Sq[PAVO]->Z < M.Z - 1) Route.Insert(FVector2D(Sq[PAVO]->X, Sq[PAVO]->Z), 0); /* the film goes by way of the daisy: he found it by luck only (12-28) */ } }
	C.Run([](AFFStage* S, FFFBrawl* B) -> FFBeat { co_await S->C.Until([S, B] { return !B->bDown && S->Me->Z < -79; }); /* the end of them waits for you: until then they keep coming, up to the wire */ S->Want = 0; for (AFFHerd::FMan& Q : S->Ours->Men) if (!Q.bDead && !Q.bHid) { const int32 I = Q.I; S->After(S->Rnd(.3f, 5), [S, I] { AFFHerd::FMan& Q = S->Ours->Men[I]; if (Q.bDead || Q.bHid) return; S->Ours->Fell(Q, S->Rnd(-.4f, .4f), 2.f, .8f); if (FMath::Abs(Q.Z - S->Me->Z) < 26) S->Spill(Q.X, Q.Y, Q.Z); }); } S->Hush(TEXT("feet")); S->Hush(TEXT("murmur")); }(this, B)); co_await C.Until([this, B] { return !B->bDown && Me->Z < -66; });
	co_await C.Sleep(1.5f); if (B->Up(MILO)) { Kill(Sq[MILO], TEXT("shot")); B->LeaveGun(Sq[MILO], MILO); Sfx(TEXT("shot_far")); } if (!Again && From > -80) Goal(TEXT("Get into their trench."));
	if (Again && B->Up(BRAM))
	{
		AFFFigure* Br_ = Sq[BRAM]; C.Run(Goes(this, Br_, .4, -86.8, 4.6, TEXT("stagger"))); co_await C.Until([this] { return Me->Z < -80; }); TSharedRef<bool> bGot = MakeShared<bool>(false); const int32 It = M.Item([Br_] { return FFSpace::P(Br_->X, Br_->Y + 1.1, Br_->Z); }, [] { return FString(TEXT("Pull Bram down")); }, [bGot] { *bGot = true; }, 5, 1.1f); Goal(TEXT("It’s about here."), TEXT("E.")); if (M.bRobot) After(1.2f, [bGot] { *bGot = true; }); co_await C.Until([this, bGot, Br_] { return *bGot || Me->Z < -89 || !Br_->bAlive; }); M.Forget(It); Goal(FString());
		if (*bGot && Br_->bAlive) { bBram = true; Br_->bHold = true; Br_->Set(TEXT("crouch"), 14); M.Shake = .6f; for (FFFGun& G : Mg) if (G.T < 1e6f) { G.bOn = true; G.T = 2; } Sfx(TEXT("shot")); Sfx(TEXT("shot"), 1, 0, .1f); if (M.bHands) { M.bOn = false; Turn(Br_->Head() - FVector(0, 0, 45), .5f); } /* he had looked away before Bram said a word (film, 49, 12-29) */ co_await Say(TEXT("Bram"), TEXT("What the hell was that for?"), 0, Br_); co_await Say(TEXT("Bram"), TEXT("Oh."), 0, Br_); if (M.bHands) M.bOn = true; }
	}
}

// ---- nobody is pushing you now ----
FFBeat AFFStage::Trench()
{
	AFFHero& M = *Me; FFFBrawl* K = Br.Get(); co_await C.Until([this] { return Me->Z < -86; }); M.PupilWant = 1.1f; Inside(true); co_await C.Until([this, K] { return Me->Z < -88 && !K->bDown; }); bGuns = false; K->bLast = true; for (AFFFigure* F : Gunners) if (F->bAlive) { Boom(F->X, -97.3, .7f, false); F->Die(); F->Y = -1.8; } /* somebody got a bomb that far */ M.Bob = 1; M.Stride = 3.1f; M.Speed = 3.4f; if (Again) Goal(TEXT("Nobody is pushing you now.")); AFFFigure* B = Sq[BRAM];
	if (B->bAlive && !bBram)
	{
		// he got there before you, and has stopped on top of the bags to tell you so
		K->bCalm = true; if (B->Z > -78) { const double X = Me->X + (Me->X > 0 ? -13 : 13); B->At(X, Ground(X, -88), -88, PI); } /* left behind, he has been running along the wire: he comes in from the side, he is not suddenly there */ co_await Goes(this, B, -1.3, -95.2, 5.4, TEXT("stagger")); B->LookAt = [this] { return Me->EyeAt(); }; B->bLook = true; const int32 By = Every([this, B](float Dt) { if (B->bAlive) B->Face(Me->X, Me->Z, Dt); }); const int32 Eb_ = M.bHands ? Every([this, B](float) { Me->bOn = false; const FVector H = B->Head(), E = Me->EyeAt(); FVector S_ = FVector::CrossProduct(FVector::UpVector, H - E).GetSafeNormal(); if ((S_ | FVector(FMath::Cos(Me->Yaw), -FMath::Sin(Me->Yaw), 0)) < 0) S_ = -S_; Me->Look(H + S_ * FMath::Min(34., FVector::Dist(H, E) * .16) - FVector(0, 0, 14)); }) : 0; /* the film's player looks at who speaks to him, till he is down (12-28, the film of 9:51 PM) */
		// he turns round and comes to you: to two steps in front of your eyes, on the side the rifle is not on (he said it from six metres off, behind its muzzle: 12-28, 10:34 PM)
		auto Spot = [this, B] { const FVector2D P(Me->X, Me->Z), F(-FMath::Sin(Me->Yaw), -FMath::Cos(Me->Yaw)), U = (FVector2D(B->X, B->Z) - P).GetSafeNormal(); return (U | F) > .25 ? P + F * 1.7 + FVector2D(F.Y, -F.X) * .45 : P + U * 1.8; };
		B->bHold = true; B->Set(TEXT("walk"), 8, 1.35f); const int32 Wk_ = Every([this, B, K, Spot](float Dt) { if (!B->bAlive || K->Far(B->X, B->Z) < 1.75) return; const FVector2D P(B->X, B->Z), G = Spot(), L = G - P; const double N = FMath::Min(L.Size(), 2.5 * Dt); if (L.Size() < .02) return; const FVector2D Q = P + L.GetSafeNormal() * N; B->X = Q.X; B->Z = Q.Y; B->Y = Ground(B->X, B->Z); });
		co_await C.UntilOr([K, B, Spot] { return !B->bAlive || K->Far(B->X, B->Z) < 1.8 || FVector2D::Distance(Spot(), FVector2D(B->X, B->Z)) < .15 || K->S.Me->Z < -97.9; }, 7); Stop(Wk_); if (B->bAlive) B->Set(TEXT("idle"), 6);
		if (B->bAlive) { if (M.bRobot) M.Look(FFSpace::P(B->X, B->Y + 1.45, B->Z)); C.Run(Say(TEXT("Bram"), TEXT("We made it. We actually— have you got something on your…"), 3, B)); co_await C.UntilOr([this, K, B] { if (B->bAlive && K->Far(B->X, B->Z) < 4) FFRifleDown = .15f; const FVoice* V = Voices.Find(TEXT("Bram")); return !B->bAlive || K->Far(B->X, B->Z) > 8 || (V && Film > V->End - .75f); }, 9); /* .75 s before the end of the recording he is inside the word "your" (V_41cba78d: "on" ends at 6.7 s, "your" goes from 7.3 to 8.0 of 8.2). Leave him behind and he does not get to finish */ Shut(TEXT("Bram")); if (B->bAlive) { Sfx(TEXT("shot_far")); Kill(B, TEXT("shot")); } FFRifleDown = 0; Hush(TEXT("murmur")); co_await C.Sleep(.6f); if (M.bHands) co_await C.Sleep(.7f); } if (Eb_) { Stop(Eb_); M.bOn = true; } Stop(By);
	}
	else if (!bBram) { co_await Say(TEXT(""), TEXT("You made it. There is nobody to say it to."), 2.8f); }
	K->bCalm = false; if (Again || M.Z > -97) Goal(Again ? TEXT("You know where he is.") : TEXT("Get into their trench."), Again ? FString() : FString(TEXT("Some of them are still in it."))); if (M.bRobot || M.bHands) Route = {FVector2D(-3.4, -95.5), FVector2D(-3.4, -99.0)}; FFFoe *A = Foes[4].Get(), *Boy = Foes[2].Get(); for (int32 i = 0; i < 9; i++) { FFFoe* E = Foes[i].Get(); if (E == A || E == Boy || E->bDead) continue; if (Chance(.5f)) Struck(E); else { E->bDead = true; E->F->Show(false); } } if (!A->bDead) { A->F->At(3.4, -1.8, -99.2, 0); A->F->Set(TEXT("idle")); } if (!Boy->bDead) { Boy->F->At(-9.4, -1.8, -99.7, 0); Boy->F->Set(TEXT("cower")); }
	co_await C.Until([this] { return Me->Z < -97.9; }); bShelling = false; for (int32 n = 0; n < 3 && !A->bDead; n++) { A->F->LookAt = [this] { return Me->EyeAt(); }; A->F->bLook = true; A->F->Face(M.X, M.Z); A->F->Set(TEXT("level"), 12); co_await C.UntilOr([this, A] { A->F->Face(Me->X, Me->Z, .02f); return A->bDead; }, n ? 1.7f : 1.9f); if (!A->bDead && !K->bDown) K->Shoot(A->F->X, A->F->Y, A->F->Z, M.X, M.Y + 1.2, M.Z, .035f, true, .4f); } if (!A->bDead) A->F->Set(TEXT("cower"));
	if (!Again) { Goal(TEXT("Clear the trench.")); co_await C.UntilOr([this, K] { if (Me->Z < -100.9) return true; for (int32 I : K->Stay) if (I >= 0 && !Theirs->Men[I].bDead) return false; return true; }, 26); } co_await C.Until([K] { return !K->bDown; }); if (!K->Works_()) { Sfx(TEXT("grab")); K->Kind = FFFBrawl::PLAIN; K->Took = 2; K->Mags = 1; bStuck = false; Rounds = 5; Petals = 0; if (K->Form) { K->Form->DestroyComponent(); K->Form = nullptr; } Flame->SetVisibility(false); Lamp->SetIntensity(0); Hold(1); Call(TEXT(""), TEXT("They have left plenty lying about."), 2); }
	// down here all there is to see is a wall: which way is written down, and your head is your own
	Goal(Again ? TEXT("You know where he is.") : TEXT("Clear the works."), Again ? TEXT("The way up is on your left, by the lamp.") : TEXT("That is where the shells come from. The way up is on your left, by the lamp.")); Hush(TEXT("guns")); Loop(TEXT("wind"), .35f); Loop(TEXT("machines"), .35f); if (M.bRobot || M.bHands) Route = {FVector2D(-3.4, -99.0), FVector2D(-3.4, -102.5), FVector2D(-8.2, -109.5), FVector2D(-8.2, -114.0), FVector2D(-10.6, -117.4)};
}
