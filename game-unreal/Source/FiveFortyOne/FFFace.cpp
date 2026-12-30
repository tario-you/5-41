#include "FFFace.h"
#include "Dom/JsonObject.h"
#include "Misc/Base64.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"
#include "Serialization/JsonReader.h"
#include "Serialization/JsonSerializer.h"

struct FFFForced { float M[5]; int32 Feel, Do; };

const TCHAR* const FFFPull::Names[FFFPull::BoneN] = {TEXT("LMouthCorner"), TEXT("RMouthCorner"), TEXT("MUpperLip"), TEXT("MBottomLip"), TEXT("LUpperlip"), TEXT("RUpperlip"), TEXT("LMouthBottom"), TEXT("RMouthBottom"), TEXT("LCheek"), TEXT("RCheek"), TEXT("LCaninus"), TEXT("RCaninus"), TEXT("MNose"), TEXT("LOuterEyebrow"), TEXT("ROuterEyebrow"), TEXT("LInnerEyebrow"), TEXT("RInnerEyebrow"), TEXT("LEyeBlinkBottom"), TEXT("REyeBlinkBottom"), TEXT("MMiddleEyebrow")};

const FFFTrack* FFFTrack::Find(const FString& Voice)
{
	static TMap<FString, FFFTrack> All; static bool bRead = false;
	if (!bRead)
	{
		bRead = true; FString More; FParse::Value(FCommandLine::Get(), TEXT("FFMouths="), More); /* tracks made after the pack was: the film's program reads them from a file (12-29) */
		const bool bShort_ = FCString::Strifind(FCommandLine::Get(), TEXT("-FFShort=")) != nullptr; FString Own_ = FPaths::ProjectContentDir() / TEXT("Data/short.json"); FParse::Value(FCommandLine::Get(), TEXT("FFShorts="), Own_);
		for (const FString& From : {FPaths::ProjectContentDir() / TEXT("Data/faces.json"), More, bShort_ ? Own_ : FString()}) /* (the short without words: its five faces, Tools/port/short.py) */
		{
		if (From.IsEmpty()) continue; FString S; TSharedPtr<FJsonObject> J; if (!FFileHelper::LoadFileToString(S, *From) || !FJsonSerializer::Deserialize(TJsonReaderFactory<>::Create(S), J)) { UE_LOG(LogTemp, Warning, TEXT("541| no faces in %s"), *From); continue; }
		for (const auto& L : J->GetObjectField(TEXT("lines"))->Values)
		{
			const TSharedPtr<FJsonObject> O = L.Value->AsObject(); FFFTrack K; FBase64::Decode(O->GetStringField(TEXT("m")), K.M); K.N = K.M.Num() / 5; if (K.N < 2) continue; { FString Xs; if (O->TryGetStringField(TEXT("x"), Xs)) FBase64::Decode(Xs, K.X); if (K.X.Num() < K.N * AcN) K.X.Reset(); }
			for (const auto& Row : O->GetArrayField(TEXT("f"))) { const auto& V = Row->AsArray(); FFeel Q; Q.T = V[0]->AsNumber(); for (int32 I = 0; I < FeelN && I + 1 < V.Num(); I++) Q.V[I] = V[I + 1]->AsNumber(); K.Feel.Add(Q); }
			for (const auto& Row : O->GetArrayField(TEXT("e"))) { const auto& V = Row->AsArray(); FDone Q; Q.T = V[0]->AsNumber(); Q.Kind = FMath::Clamp(int32(V[1]->AsNumber()), 0, DoN - 1); Q.Len = V[2]->AsNumber(); K.Done.Add(Q); }
			All.Add(FString(*L.Key).ToLower(), MoveTemp(K));
		}
		}
		UE_LOG(LogTemp, Display, TEXT("541| %d lines have a face"), All.Num());
	}
	return All.Find(Voice.RightChop(2).ToLower());
}

// -FFFaces : what each of the heads in the row is told to do (FFFigure.cpp); empty in the game
TMap<const FFFFace*, FFFForced>& FFForced() { static TMap<const FFFFace*, FFFForced> All; return All; }

static float To(float A, float B, float Rate, float Dt) { return FMath::Lerp(B, A, FMath::Exp(-Rate * Dt)); }
static float Drift(float T, float S) { return FMath::PerlinNoise1D(T + S); }

void FFFFace::Step(const FIn& I, FOut& O)
{
	const float Dt = I.Real, Slow = I.Dt; T += Dt; float Want[5] = {0, .5f, 0, 0, 0}, Fl[FeelN] = {}; const bool bWords = Now != nullptr;
	if (Now)
	{
		At += Dt; const float Fr = At * 30; const int32 A = FMath::Min(FMath::FloorToInt(Fr), Now->N - 1), B = FMath::Min(A + 1, Now->N - 1); for (int32 C = 0; C < 5; C++) Want[C] = FMath::Lerp(Now->M[A * 5 + C], Now->M[B * 5 + C], FMath::Frac(Fr)) / 255.f;
		for (const FFFTrack::FFeel& Q : Now->Feel) if (Q.T <= At) FMemory::Memcpy(Fl, Q.V, sizeof Fl);
		for (; Moment < Now->Done.Num() && Now->Done[Moment].T <= At; Moment++) { const FFFTrack::FDone& Q = Now->Done[Moment]; DoT[Q.Kind] = 0; DoLen[Q.Kind] = FMath::Max(.35f, Q.Len); }
		if (At > Now->Len() + .1f) Now = nullptr; Mood = To(Mood, 1, 6, Dt);
	}
	else Mood = To(Mood, 0, .45f, Dt); // it takes a while to go off a face again
	{ // the whole face, where there is one. Words over, the mouth goes to rest at once and the brows take their time
		const bool bX = Now && Now->X.Num(); float Wx[AcN] = {}; if (bX) { const float Fr = FMath::Max(0.f, At * 30); const int32 A = FMath::Min(FMath::FloorToInt(Fr), Now->N - 1), B = FMath::Min(A + 1, Now->N - 1); for (int32 C = 0; C < AcN; C++) { const float V = FMath::Lerp(float(Now->X[A * AcN + C]), float(Now->X[B * AcN + C]), FMath::Frac(Fr)); Wx[C] = C >= AcAside ? (V - 128) / 127 : V / 255; } }
		const auto Lasts = [](int32 C) { return (C >= AcInL && C <= AcKnit) || (C >= AcWidenL && C <= AcCheekR) || C >= AcPitch; }; for (int32 C = 0; C < AcN; C++) X[C] = bX ? To(X[C], Wx[C], C >= AcPitch ? 16 : Lasts(C) ? 22 : 40, Dt) : To(X[C], 0, Lasts(C) ? .6f : 12, Dt); Acts = To(Acts, bX ? 1 : bWords ? 0 : Acts, 9, Dt); if (!bX) Acts = To(Acts, 0, .35f, Dt);
	}
	for (int32 K = 0; K < FeelN; K++) F[K] = bWords ? To(F[K], Fl[K], 5, Dt) : To(F[K], 0, .55f, Dt);
	for (int32 K = 0; K < DoN; K++) { Do[K] = 0; if (DoLen[K] > 0) { DoT[K] += Dt; const float Q = DoT[K] / DoLen[K]; if (Q >= 1) DoLen[K] = 0; else Do[K] = K == DoGasp || K == DoWince || K == DoCough ? FMath::Min(1.f, Q * 7) * FMath::Square(1 - Q * .75f) : FMath::Sin(Q * PI); } }
	if (bWords) for (int32 C = 0; C < 5; C++) M[C] = Want[C]; else { M[0] = To(M[0], 0, 14, Dt); M[1] = To(M[1], .5f, 9, Dt); for (int32 C : {2, 3, 4}) M[C] = To(M[C], 0, 14, Dt); }
	if (FFForced().Num()) if (const FFFForced* Q = FFForced().Find(this)) { FMemory::Memcpy(M, Q->M, sizeof M); if (Q->Feel >= 0) for (int32 K = 0; K < FeelN; K++) F[K] = K == Q->Feel; if (Q->Do >= 0) Do[Q->Do] = 1; }
	Say = To(Say, bWords || I.Mouth > 0 ? 1 : 0, 4, Dt); const float Anger = F[FeelAnger], Fear = F[FeelFear], Grief = F[FeelGrief], Warm = F[FeelWarmth], Fun = F[FeelAmusement], Ugh = F[FeelDisgust], Worn = F[FeelTired], Hush_ = F[FeelWhisper], Loud = F[FeelShout], Huh = F[FeelWonder];
	const float Wave = FMath::Square(FMath::Sin(T * 16.5f)), W = FMath::Max(0.f, M[1] * 2 - 1), Rd = FMath::Max(0.f, 1 - M[1] * 2);

	// the mouth: what the words need, as big as he is speaking
	float J = FMath::Pow(FMath::Max(0.f, M[0] - .03f) / .97f, .72f) * FMath::Clamp(.80f + .42f * Loud + .16f * Anger - .22f * Hush_ - .10f * Worn, .42f, 1.2f);
	if (!bWords && I.Mouth > 0) J = .10f + .45f * FMath::Abs(FMath::Sin(T * 13.1f) * FMath::Sin(T * 7.3f + 1)); else if (!bWords) J = FMath::Max(J, I.bAlive ? (I.bCharge ? .3f : 0) : .22f);
	J = FMath::Max(J, FMath::Max3(Do[DoSigh] * .20f, Do[DoLaugh] * (.20f + .24f * Wave), FMath::Max(Do[DoGasp] * .60f, Do[DoCough] * .45f))); Jaw = To(Jaw, J, bWords ? 38 : 18, Dt); O.Jaw = Jaw;
	const float Up = FMath::Clamp(Warm * .45f + Fun * .95f + Do[DoLaugh] * .8f + Do[DoScoff] * .5f - Grief * .4f - Anger * .5f - Fear * .3f, 0.f, 1.15f) * (1 - .6f * Rd); O.SmileL = Up * (1 + Lop * (1 + Ugh)); O.SmileR = Up * (1 - Lop * (1 + Ugh));
	O.Frown = FMath::Clamp(Grief * .90f + Anger * .60f + Ugh * .75f + Fear * .45f + Do[DoWince] * .7f - Fun * .5f, 0.f, 1.15f) * (1 - .4f * FMath::Max(W, Rd)); O.Funnel = FMath::Clamp(Rd * 1.15f + Do[DoSigh] * .20f, 0.f, 1.15f);

	// brows and lids
	O.BrowUp = FMath::Clamp(Grief * 1.25f + Fear * 1.15f + Huh * .85f + Do[DoGasp] * 1.1f + Do[DoSigh] * .4f + M[4] * .40f + .06f - Anger * .6f, 0.f, 1.4f); const float Down = FMath::Clamp(Anger * 1.4f + Ugh * .8f + Loud * .35f + Do[DoWince] * 1.2f + Do[DoCough] * .8f - Huh * .3f - Grief * .2f, 0.f, 1.4f); O.BrowDownL = Down * (1 + Lop); O.BrowDownR = Down * (1 - Lop);
	O.Wide = FMath::Clamp(Fear + Huh * .65f + Loud * .45f + Anger * .40f + Do[DoGasp] * 1.1f - Worn * .6f, 0.f, 1.2f);
	const float Narrow = FMath::Clamp(Anger * .14f + Ugh * .36f + Fun * .20f + Warm * .08f + Do[DoLaugh] * .42f + Do[DoWince] * .90f + Do[DoCough] * .75f + Do[DoSigh] * .45f + Worn * .34f + Do[DoSwallow] * .35f, 0.f, .95f);

	// eyes: they get there first and the head follows; they never rest long, and people who are ashamed or thinking look away
	if (I.bAlive) if ((Hold -= Slow) < 0)
	{
		static const bool bStill = FCString::Strifind(FCommandLine::Get(), TEXT("-FFShort=")) != nullptr; /* there the eyes are told where to go */ const float Shy = .10f + .25f * FMath::Max3(Grief, Fear * .6f, Hush_ * .4f); if (bStill) { GoY = FMath::FRandRange(-.012f, .012f); GoP = FMath::FRandRange(-.010f, .010f); Hold = FMath::FRandRange(.35f, 1.4f); } else if (I.bSees && !(bWords && FMath::FRand() < Shy)) { GoY = FMath::FRandRange(-.055f, .055f); GoP = FMath::FRandRange(-.045f, .03f); Hold = FMath::FRandRange(.22f, 1.3f); }
		else if (I.bSees) { GoY = FMath::FRandRange(.16f, .36f) * (FMath::RandBool() ? 1 : -1); GoP = FMath::FRandRange(-.24f, .06f); Hold = FMath::FRandRange(.3f, .85f); } else { GoY = FMath::FRandRange(-.30f, .30f); GoP = FMath::FRandRange(-.16f, .07f); Hold = FMath::FRandRange(.5f, 2.6f); }
	}
	const float Ey = FMath::Clamp((I.bSees ? I.LookY - Y : 0) + GoY, -.58f, .58f), Ep = FMath::Clamp((I.bSees ? I.LookP - P : 0) + GoP, -.40f, .34f); if (I.bAlive) { EyeY = To(EyeY, Ey, 42, Slow); EyeP = To(EyeP, Ep, 42, Slow); }
	O.Lid = I.bLidHeld ? I.LidWant : FMath::Clamp(FMath::Max(I.LidWant, Narrow) + (I.bAlive ? FMath::Max(0.f, -EyeP) * .75f : 0) - O.Wide * .25f, 0.f, 1.f);

	// the head, on the words that matter
	const float Live = Say * I.bAlive; P = To(P, -M[4] * (.055f + .05f * Loud + .03f * Anger) * Live - Grief * .07f - Worn * .06f + Huh * .03f - Do[DoSigh] * .09f + Do[DoGasp] * .10f + Do[DoLaugh] * (.05f + .05f * Wave) - Do[DoThroat] * .07f - Do[DoCough] * .16f - Do[DoSwallow] * .05f + Drift(T * .55f, Seed) * .035f * Live, 11, Dt);
	Y = To(Y, Drift(T * .47f, Seed + 31) * (.075f + .06f * Fun) * Live + Do[DoWince] * .12f + Do[DoScoff] * .13f, 6, Dt); R = To(R, Drift(T * .39f, Seed + 67) * .07f * Live + Huh * .06f * (Lop > 0 ? 1 : -1) + Grief * .04f, 5, Dt); O.NodP = P; O.NodY = Y; O.NodR = R;

	// and the skin itself
	auto& B = O.Pull.Move; for (FVector3f& V : B) V = FVector3f::ZeroVector; const float Pr = M[2], Te = M[3], Open = FMath::Min(1.f, M[0]), Sn = FMath::Clamp(Ugh * .95f + Anger * .55f + Do[DoWince] * .9f + Do[DoSniff] * .7f, 0.f, 1.f), Ch = Up * .8f + Do[DoWince] * .7f; using E = FFFPull;
	const auto Two = [&B](int32 L, int32 R_, float X, float Y_, float Z) { B[L] += FVector3f(X, Y_, Z); B[R_] += FVector3f(-X, Y_, Z); };
	Two(E::LCorner, E::RCorner, W * .62f - Rd * .62f + Fear * .22f + Up * .34f, -W * .14f + Rd * .30f - Up * .20f, W * .08f + Up * .52f); Two(E::LCheek, E::RCheek, Ch * .08f, Ch * .26f, Ch * .50f); Two(E::LCanine, E::RCanine, 0, .05f * Sn, Sn * .55f + Open * .10f); Two(E::LUpLip, E::RUpLip, 0, -Pr * .12f + Rd * .24f, Sn * .34f + Open * .12f - Pr * .14f + Te * .12f - Rd * .14f);
	B[E::UpLip] += FVector3f(0, -Pr * .14f + Rd * .40f, Open * .10f - Pr * .18f + Te * .16f + Sn * .10f - Rd * .20f); B[E::LowLip] += FVector3f(0, -Pr * .14f - Te * .40f + Rd * .40f, Pr * .28f + Te * .40f - W * Open * .12f + Rd * .16f - Anger * .10f); Two(E::LLow, E::RLow, 0, -Pr * .10f - Te * .24f + Rd * .22f, Pr * .18f + Te * .24f + Rd * .10f); B[E::Nose].Z += Sn * .16f;
	Two(E::LOutBrow, E::ROutBrow, 0, 0, Huh * .55f + Do[DoGasp] * .55f + M[4] * .14f - Grief * .30f + Anger * .16f); Two(E::LInBrow, E::RInBrow, -Anger * .22f, 0, Grief * .14f - Anger * .26f); B[E::MidBrow] += FVector3f(0, Anger * .10f, -Anger * .22f - Sn * .10f); Two(E::LLowLid, E::RLowLid, 0, 0, FMath::Min(1.f, Up * .5f + Narrow * .5f) * .36f);
	if (Acts > .004f) // the same shapes and the same bones, from the actor's own face
	{
		const float K = Acts, Sh = X[AcShut], Rn = FMath::Max(X[AcFunnel], X[AcPurse]), SqL = X[AcSquintL] * .55f + X[AcCheekL] * .40f, SqR = X[AcSquintR] * .55f + X[AcCheekR] * .40f, WdL = X[AcWideL], WdR = X[AcWideR], Di = X[AcDimple]; const auto Mx = [K](float& V, float W) { V = FMath::Lerp(V, W, K); };
		if (bWords) { const float Jx = FMath::Clamp(X[AcJaw] * 1.18f * (1 - .86f * Sh), 0.f, 1.1f); Jaw = FMath::Lerp(Jaw, Jx, K); O.Jaw = Jaw; }
		Mx(O.SmileL, FMath::Clamp(X[AcSmileL] * 1.1f + Di * .25f, 0.f, 1.15f)); Mx(O.SmileR, FMath::Clamp(X[AcSmileR] * 1.1f + Di * .25f, 0.f, 1.15f)); Mx(O.Frown, FMath::Clamp((X[AcFrownL] + X[AcFrownR]) * .62f + X[AcChin] * .30f, 0.f, 1.15f)); Mx(O.Funnel, FMath::Clamp(X[AcFunnel] * .95f + X[AcPurse] * .65f, 0.f, 1.15f));
		Mx(O.BrowUp, FMath::Clamp((X[AcInL] + X[AcInR]) * .62f, 0.f, 1.3f)); Mx(O.BrowDownL, FMath::Clamp(X[AcDownL] * 1.1f + X[AcKnit] * .45f, 0.f, 1.3f)); Mx(O.BrowDownR, FMath::Clamp(X[AcDownR] * 1.1f + X[AcKnit] * .45f, 0.f, 1.3f)); Mx(O.Wide, FMath::Clamp((X[AcWidenL] + X[AcWidenR]) * .6f, 0.f, 1.2f));
		if (!I.bLidHeld) { const float Bl = FMath::Max((X[AcBlinkL] + X[AcBlinkR]) * .5f, FMath::Clamp((SqL + SqR) * .32f, 0.f, .55f)); Mx(O.Lid, FMath::Clamp(FMath::Max(I.LidWant, Bl) + (I.bAlive ? FMath::Max(0.f, -EyeP) * .75f : 0) - O.Wide * .25f, 0.f, 1.f)); }
		Mx(O.NodP, X[AcPitch] * .42f + (I.bAlive ? Drift(T * .55f, Seed) * .012f : 0)); Mx(O.NodY, X[AcYaw] * .42f); Mx(O.NodR, X[AcRoll] * .36f); P = O.NodP; Y = O.NodY; R = O.NodR;
		FVector3f Was[E::BoneN]; FMemory::Memcpy(Was, B, sizeof Was); for (FVector3f& V : B) V = FVector3f::ZeroVector; const auto One = [&B](int32 N_, float X_, float Y_, float Z) { B[N_] += FVector3f(X_, Y_, Z); }; const float Op = FMath::Min(1.f, X[AcJaw]), Tt = X[AcTeeth], Nw = X[AcNose];
		One(E::LCorner, WdL * .50f - Rn * .62f + X[AcSmileL] * .36f + Di * .14f, -WdL * .12f + Rn * .30f - X[AcSmileL] * .22f, X[AcSmileL] * .55f - X[AcFrownL] * .34f + X[AcAside] * .10f); One(E::RCorner, -(WdR * .50f - Rn * .62f + X[AcSmileR] * .36f + Di * .14f), -WdR * .12f + Rn * .30f - X[AcSmileR] * .22f, X[AcSmileR] * .55f - X[AcFrownR] * .34f - X[AcAside] * .10f);
		for (int32 N_ : {E::LCorner, E::RCorner, E::UpLip, E::LowLip, E::LUpLip, E::RUpLip, E::LLow, E::RLow}) B[N_].X += X[AcAside] * .34f;
		One(E::LCheek, X[AcCheekL] * .06f, X[AcCheekL] * .24f + X[AcSmileL] * .16f, X[AcCheekL] * .46f + X[AcSmileL] * .22f); One(E::RCheek, -X[AcCheekR] * .06f, X[AcCheekR] * .24f + X[AcSmileR] * .16f, X[AcCheekR] * .46f + X[AcSmileR] * .22f); One(E::LCanine, 0, .05f * Nw, X[AcUpL] * .30f + Nw * .34f); One(E::RCanine, 0, .05f * Nw, X[AcUpR] * .30f + Nw * .34f);
		One(E::LUpLip, 0, Rn * .24f - Sh * .10f, X[AcUpL] * .40f + Op * .10f - Sh * .16f - Rn * .12f); One(E::RUpLip, 0, Rn * .24f - Sh * .10f, X[AcUpR] * .40f + Op * .10f - Sh * .16f - Rn * .12f); One(E::UpLip, 0, Rn * .40f - Sh * .12f, (X[AcUpL] + X[AcUpR]) * .17f + Op * .08f - Sh * .20f - Rn * .16f);
		One(E::LowLip, 0, Rn * .40f - Tt * .40f - Sh * .12f, Sh * .34f + Tt * .42f - X[AcLow] * .42f + X[AcChin] * .26f + Rn * .12f); for (int32 N_ : {E::LLow, E::RLow}) One(N_, 0, Rn * .22f - Tt * .24f - Sh * .08f, Sh * .22f + Tt * .24f - X[AcLow] * .30f + X[AcChin] * .16f + Rn * .08f); One(E::Nose, 0, 0, Nw * .18f);
		One(E::LOutBrow, 0, 0, X[AcOutL] * .62f - X[AcDownL] * .14f); One(E::ROutBrow, 0, 0, X[AcOutR] * .62f - X[AcDownR] * .14f); One(E::LInBrow, -X[AcKnit] * .20f - X[AcDownL] * .10f, 0, (X[AcInL] - X[AcInR]) * .30f + X[AcInL] * .12f - X[AcDownL] * .24f); One(E::RInBrow, X[AcKnit] * .20f + X[AcDownR] * .10f, 0, (X[AcInR] - X[AcInL]) * .30f + X[AcInR] * .12f - X[AcDownR] * .24f); One(E::MidBrow, 0, X[AcKnit] * .10f, -(X[AcDownL] + X[AcDownR]) * .10f - Nw * .10f); One(E::LLowLid, 0, 0, FMath::Min(1.f, SqL) * .36f); One(E::RLowLid, 0, 0, FMath::Min(1.f, SqR) * .36f);
		for (int32 N_ = 0; N_ < E::BoneN; N_++) B[N_] = FMath::Lerp(Was[N_], B[N_], K);
	}
	O.Pull.Eye = FQuat4f(FVector3f::UpVector, EyeY) * FQuat4f(FVector3f::XAxisVector, EyeP); O.Pull.bOn = true;
}
