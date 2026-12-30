// Four minutes, seen from where you have been standing all this time. Nobody is any good at this
#include "FFCountry.h"
#include "FFStage.h"
#include "FFHero.h"
#include "Camera/CameraComponent.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Components/PointLightComponent.h"
#include "Misc/CommandLine.h"
#include "Misc/Parse.h"

using namespace Realm; using FKingdom = Realm::FCountry; static constexpr double TL = FFFCountry::TL;
static double Ss(double A, double B, double V) { const double K = FMath::Clamp((V - A) / (B - A), 0., 1.); return K * K * (3 - 2 * K); }

// ---------------------------------------------------------------- the cloud: a ring that keeps turning inside out, a stem that feeds it, and what it drags along the ground
void FFFCountry::Hit(double Tx_, double Tz, double Size, FRandomStream& R)
{
	FShroom Q; Q.P = FVector(Tx_, Tz, 0) * TL; Q.K = Size; for (int32 I = 0; I < 250; I++) { const float V = I / 250.f; FShroom::FBit B; B.Kind = V < .60f ? 0 : V < .84f ? 1 : 2; B.A = R.FRandRange(0, 6.283f); B.B = R.FRandRange(0, 6.283f); B.M = FMath::Sqrt(R.FRandRange(.12f, 1)); B.F = R.FRand() < .22f ? R.FRandRange(.15f, .7f) : R.FRandRange(.85f, 1.08f); B.H = R.FRand(); B.S = R.FRandRange(.72f, 1.3f); B.R = R.FRandRange(0, 6.283f); B.W = R.FRandRange(-.12f, .12f); Q.L.Add(B); } Clouds.Add(MoveTemp(Q)); while (Clouds.Num() > 10) Clouds.RemoveAt(0);
}
void FFFCountry::Boil(AFFStage* St, float Dt)
{
	UInstancedStaticMeshComponent* I = CloudM.Get(); if (BlastL.IsValid()) { BlastL->SetWorldLocation(BlastAt); BlastL->SetIntensity(Blast * 900000); } if (!I) return; if (!Clouds.Num()) { if (I->GetInstanceCount()) I->ClearInstances(); return; }
	struct FOne { FVector P; float S, Dist; float Dd[7]; }; TArray<FOne> L; auto E = [](double Tq, double V) { return 1 - FMath::Exp(-Tq * V); }; const FVector Eye = St->Me->EyeAt(), F = St->Me->Cam->GetForwardVector(), Rt = St->Me->Cam->GetRightVector(), U = St->Me->Cam->GetUpVector();
	for (FShroom& C : Clouds)
	{
		C.T += Dt; const double Tm = C.T, Kk = C.K, H = Kk * (8.6 * E(Tm, .40) + .30 * Tm), Rr = Kk * (.7 + 2.9 * E(Tm, .42) + .06 * Tm), M = Kk * (.7 + 1.35 * E(Tm, .5)), Hot = FMath::Exp(-Tm * .55), Low = FMath::Exp(-Tm * .2);
		for (const FShroom::FBit& B : C.L)
		{
			FVector P; double Sz, Heat, Al = .92; if (B.Kind == 0) { const double V = B.B - 3.4 * E(Tm, .3) - Tm * .10, Cb = FMath::Cos(V), Sb = FMath::Sin(V), Q = Rr * B.F + M * B.M * Cb; P = FVector(FMath::Cos(B.A) * Q, FMath::Sin(B.A) * Q, H + M * B.M * .82 * Sb); Sz = Kk * (1.0 + 1.25 * E(Tm, .5)) * B.S; Heat = Hot * (1.5 - B.M * .8) + (Sb < 0 ? .22 * Low : 0); }
			else if (B.Kind == 1) { const double A = B.A + Tm * .25 + B.H * 2, Q = Kk * (.42 + .6 * B.H * B.H * B.H + .6 * FMath::Pow(1 - B.H, 4.)) * (.5 + .5 * B.M); P = FVector(FMath::Cos(A) * Q, FMath::Sin(A) * Q, H * B.H * .95); Sz = Kk * (.72 + .85 * E(Tm, .22)) * B.S; Heat = Hot * 1.05 + .16 * Low * (1 - B.H); }
			else { const double Q = Kk * (.6 + 5.2 * E(Tm, .5) * (.55 + .45 * B.M)); P = FVector(FMath::Cos(B.A) * Q, FMath::Sin(B.A) * Q, Kk * (.18 + .5 * B.H * E(Tm, .5))); Sz = Kk * (.6 + 1.2 * E(Tm, .4)) * B.S; Heat = Hot * .7; Al = .62 * FMath::Exp(-Tm * .05); }
			FOne O; O.P = C.P + P * TL; O.S = float(Sz * TL); O.Dist = float(FVector::DotProduct(O.P - Eye, F)); const float G = FMath::Min(1.f, float(Heat)); const float V[7] = {.40f + .5f * G, .345f + .1f * G, .31f, float(Al * FMath::Min(1., Tm * 9 + .3)), FMath::Frac(B.R), float(B.R + Tm * B.W), 26.f * FMath::Pow(G, 1.7f)}; FMemory::Memcpy(O.Dd, V, sizeof V); L.Add(O);
		}
	}
	L.Sort([](const FOne& A, const FOne& B) { return A.Dist > B.Dist; }); if (I->GetInstanceCount() != L.Num()) { I->ClearInstances(); TArray<FTransform> Xf; Xf.Init(FTransform(FQuat::Identity, FVector(0, 0, -9000), FVector(.0001)), L.Num()); I->AddInstances(Xf, false, true); }
	TArray<FTransform> Xf; Xf.Reserve(L.Num()); for (int32 Q = 0; Q < L.Num(); Q++) { const FOne& O = L[Q]; const float Cr = FMath::Cos(O.Dd[5]), Sr = FMath::Sin(O.Dd[5]); Xf.Add(FTransform(FMatrix(Rt * Cr + U * Sr, Rt * Sr - U * Cr, -F, FVector::ZeroVector).ToQuat(), O.P, FVector(O.S * 2 / 100))); I->SetCustomData(Q, MakeArrayView(O.Dd, 7), false); } I->BatchUpdateInstancesTransforms(0, Xf, true, false, true);
}

bool FFPlaysWell(int32 Day); // FFGood.cpp
// ---------------------------------------------------------------- who does it
void AFFStage::Launch(int32 I)
{
	FFFCountry& K = *Cn; if (K.Busy() || !(K.S.Store[Warhead] > 0)) return; const FNation& Nt = K.S.Nations[I]; const FString Nn = Tx(Nt.Name); FFFTable T_; T_.Title = FString::Printf(TEXT("One warhead, addressed to %s"), *Nn); T_.Body = Nt.Nukes ? FString::Printf(TEXT("They have %d. They will see it coming, and they will have four minutes, and they will use them."), Nt.Nukes) : FString(TEXT("They have none. They will just look up.")); T_.Ways = {{TEXT("Send an officer to turn the key"), TEXT("You will be the officer.")}, {TEXT("Put it back"), TEXT("It will still be there in the morning. That is the point of it.")}};
	T_.Then = [this, I, Nn](int32 Q)
	{
		if (Q) return; FFFCountry& Kk = *Cn; const FPerson P = *Kk.S.Ensure("officer"); FFFTable B; B.Title = TEXT("Both keys"); B.From = FString::Printf(TEXT("%s, %d, officer"), *Tx(P.Name), P.Age); B.Body = TEXT("There are two keyholes, too far apart for one person. The other one has already turned theirs, and is looking at you, and has something in their teeth."); B.Ways = {{TEXT("Turn it"), TEXT("It turns very easily. They oil it every Sunday.")}, {TEXT("Do not"), TEXT("Say the key is stiff. Keys are, sometimes.")}}; B.Secs = 24; B.Late = 1;
		B.Then = [this, I, Nn, Who = Tx(P.Name)](int32 Z) { FFFCountry& K3 = *Cn; if (Z) { K3.Slip(FString::Printf(TEXT("%s did not turn the key. %s will never know."), *Who, *Nn), 0, 18); return; } K3.S.Store[Warhead] = FMath::Max(0., K3.S.Store[Warhead] - 1); C.Run(Burn(I, true, K3.S.Nations[I].Nukes > 0)); }; Kk.Ask(MoveTemp(B)); Sfx(TEXT("key"), .8f);
	}; K.Ask(MoveTemp(T_));
}
void AFFStage::Incoming(int32 I)
{
	FFFCountry& K = *Cn; if (K.Busy() || K.bBurning || !K.bOn) return; Sfx(TEXT("siren"), .8f); const FNation& Nt = K.S.Nations[I]; const FString Nn = Tx(Nt.Name); const bool bHave = K.S.Store[Warhead] > 0; FFFTable T_; T_.Title = FString::Printf(TEXT("%s has fired"), *Nn); T_.Body = FString::Printf(TEXT("%d warhead%s. They land in four minutes. Nobody else in the country knows."), Nt.Nukes, Nt.Nukes == 1 ? TEXT("") : TEXT("s")); T_.Ways = {{TEXT("Fire everything back"), bHave ? TEXT("It will not save anyone. It will be fair.") : TEXT("You have nothing to fire."), !bHave}, {TEXT("Don’t tell anybody"), TEXT("Let them have the four minutes.")}, {TEXT("Ring them"), TEXT("It takes three minutes to connect.")}}; T_.Secs = 22; T_.Late = 1;
	T_.Then = [this, I, Nn](int32 Q) { FFFCountry& Kk = *Cn; if (Q == 2 && ((FFPlaysWell(Kk.Plan) && Kk.Plan < 5) || Chance(float(.3 + Kk.S.Lucid / 200)))) /* in the film they always pick up, until the last day: burned on the third there was nothing left to show of the fourth and the fifth */ { FNation& X = Kk.S.Nations[I]; X.Rel = FMath::Min(100., X.Rel + 20); Kk.S.Tension = 30; Kk.Slip(FString::Printf(TEXT("They picked up. It was geese again. %s %s was crying. You both were."), *Tx(X.Title), *Tx(X.Leader)), 0, 25); Kk.S.Log.push_back(X.Name + " nearly ended the world over some geese."); return; } if (Q == 0) Kk.S.Store[Warhead] = 0; C.Run(Burn(I, Q == 0, true)); }; K.Ask(MoveTemp(T_));
}

// ---------------------------------------------------------------- what it looks like
void FFStraight(AFFStage* S); // FFUp.cpp: a cut, not a blink
FFBeat AFFStage::Burn(int32 I, bool bUs, bool bThem)
{
	FFFCountry& K = *Cn; FKingdom& S = K.S; AFFHero& M = *Me; if (K.bBurning) co_return; K.bBurning = true; const FString Nn = Tx(S.Nations[I].Name); K.bOn = false; K.Slips.Reset(); K.Tool = -1; Hush(); Music(nullptr); struct FEyeWas { double X, Z, D, Yaw; } Was{K.X, K.Z, K.D, K.Yaw}; auto Boomed = [this](float V, float Late) { After(Late, [this, V] { Sfx(TEXT("boom"), V); Me->Shake = FMath::Max(Me->Shake, V * .75f); }); }; auto Flare = [this](float V, float Sec) { Cn->Blast = V; Go(Sec, [this, V](float Q) { Cn->Blast = V * FMath::Square(1 - Q); }); };
	auto White = [this](float V, float Sec) { W->White = V; Go(Sec, [this, V](float Q) { W->White = V * FMath::Square(1 - Q); }); }; K.X = K.CX = -2; K.Z = K.CZ = 2; K.D = K.CD = bUs ? 48 : 52; K.Yaw = K.CY = .03; K.Pit = .185; K.Up = 7.4; Loop(TEXT("wind"), .5f); Sfx(TEXT("siren"), .7f); FFStraight(this); co_await C.Sleep(.7f);
	if (bUs)
	{
		FVector G(0, 0, 0); for (const auto& B : S.Bs) if (B->T == Silo) G = FVector((B->X + B->W / 2. - Realm::N / 2) * TL, (B->Y + B->H / 2. - Realm::N / 2) * TL, 0); C.Run(Say(TEXT(""), TEXT("It goes up very neatly. There’s a sort of cheer, and then there isn’t."), 3.6f)); Sfx(TEXT("dive"), .8f); K.BlastAt = G + FVector(3, 5, 5) * TL;
		co_await C.Tween(3.4f, [this, G](float Q) { const double Y = .5 + 38 * FMath::Pow(Q, 2.6f); Cn->Blast = .05f * FMath::Pow(1 - Q, 1.5f); for (int32 J = 0; J < 4; J++) { FFFPuff P; P.P = G + FVector(Rnd(-.1f, .1f), Rnd(-.1f, .1f), Y - Rnd(0, 1.4f)) * TL; P.S = .42f * TL; P.Grow = .5f * TL; P.Life = 3.6f; P.A = .8f; P.C = FLinearColor(.62f, .60f, .57f); P.Seed = R.FRand(); P.Roll = Rnd(0, 6.28f); Puff(P); } if (Q < .3f) for (int32 J = 0; J < 3; J++) { const float A = Rnd(0, 6.28f); FFFPuff P; P.P = G + FVector(0, 0, .3 * TL); P.V = FVector(FMath::Cos(A), FMath::Sin(A), 0) * 5 * TL; P.Drag = 1.4f; P.S = .6f * TL; P.Grow = .9f * TL; P.Life = 3; P.A = .6f; P.C = FLinearColor(.5f, .46f, .42f); P.Seed = R.FRand(); P.Roll = Rnd(0, 6.28f); Puff(P); } FFFPuff F; F.P = G + FVector(0, 0, Y * TL); F.S = .7f * TL; F.Life = .12f; F.A = 1; F.Glow = 60; F.Seed = -1; F.C = FLinearColor(1, .6f, .24f); Puff(F); }); K.Blast = 0; co_await C.Sleep(1.6f);
		K.BlastAt = FVector(0, -70, 16) * TL; static const double Px[] = {-46, 34, -8, 64}, Pz[] = {-168, -176, -190, -160}; for (int32 J = 0; J < 4; J++) { White(.7f, .9f); K.Hit(Px[J], Pz[J], Rnd(3.4f, 4.4f), R); Flare(.6f, 2.4f); Boomed(.5f, 2.2f); co_await C.Sleep(.95f); } co_await Say(TEXT(""), Nn + TEXT(" has gone very bright. You can read by it."), 3.8f); co_await C.Sleep(.8f);
	}
	if (bThem)
	{
		co_await Say(TEXT(""), Chance(.5f) ? TEXT("Four minutes. You can hear a dog, and somebody’s radio.") : TEXT("Four minutes. Somebody down there has started to make a sandwich."), 3.8f); co_await C.Sleep(1); TArray<FVector2D> Spots; for (int32 J = 0; J < 6; J++) { if (S.Bs.empty() || J > 4) Spots.Add(FVector2D(Rnd(-20, 20), Rnd(-20, 20))); else { const auto& B = S.Bs[size_t(R.RandRange(0, int32(S.Bs.size()) - 1))]; Spots.Add(FVector2D(B->X + B->W / 2. - Realm::N / 2, B->Y + B->H / 2. - Realm::N / 2)); } }
		const int32 Fire = Every([this](float Dt) { if (!Cn->Burning) return; for (const auto& Q : Cn->Built) if (Q.Value.At.IsValid()) { const FVector At_ = Q.Value.At->GetComponentLocation(); if (Chance(Dt * 18)) { FFFPuff P; const float Up = R.FRand(); P.P = At_ + FVector(Rnd(-.75f, .75f), Rnd(-.75f, .75f), .15f + Up * .8f) * TL; P.S = FMath::Lerp(.46f, .18f, Up) * TL * Rnd(.8f, 1.2f); P.Grow = -.22f * TL; P.Life = Rnd(.35f, .75f); P.A = .75f; P.V = FVector(Rnd(-.1f, .3f), Rnd(-.2f, .2f), Rnd(.6f, 1.5f)) * TL; P.Glow = 9; P.C = FLinearColor(.10f, .042f, .02f); P.Seed = R.FRand(); P.Roll = Rnd(0, 6.28f); P.Spin = Rnd(-2.f, 2.f); Puff(P); } if (Chance(Dt * 1.4f)) { FFFPuff P; P.P = At_ + FVector(Rnd(-.4f, .4f), Rnd(-.4f, .4f), 1.1f) * TL; P.S = .28f * TL; P.Grow = .55f * TL; P.Life = Rnd(1.8f, 2.8f); P.A = .42f; P.V = FVector(.35f, 0, Rnd(.9f, 1.6f)) * TL; P.C = FLinearColor(.035f, .030f, .026f); P.Seed = R.FRand(); P.Roll = Rnd(0, 6.28f); Puff(P); } } for (const FVector2D& Q : Cn->Smoulder) if (Chance(Dt * 7)) { FFFPuff P; const float Up = R.FRand(); P.P = FVector(Q.X, Q.Y, 0) + FVector(Rnd(-.35f, .35f), Rnd(-.35f, .35f), .35f + Up * .8f) * TL; P.S = FMath::Lerp(.36f, .14f, Up) * TL * Rnd(.8f, 1.2f); P.Grow = -.18f * TL; P.Life = Rnd(.35f, .75f); P.A = .75f; P.V = FVector(Rnd(-.1f, .3f), Rnd(-.2f, .2f), Rnd(.6f, 1.5f)) * TL; P.Glow = 9; P.C = FLinearColor(.10f, .042f, .02f); P.Seed = R.FRand(); P.Roll = Rnd(0, 6.28f); P.Spin = Rnd(-2.f, 2.f); Puff(P); } for (const FVector2D& Q : Cn->Smoulder) if (Chance(Dt * .8f)) { FFFPuff P; P.P = FVector(Q.X, Q.Y, .3 * TL); P.S = .3f * TL; P.Grow = .4f * TL; P.Life = 3; P.A = .5f; P.V = FVector(40, 0, Rnd(.6f, 1.4f) * TL); P.C = FLinearColor(.05f, .045f, .04f); P.Seed = R.FRand(); P.Roll = Rnd(0, 6.28f); Puff(P); } });
		Spots[0] = FVector2D(Rnd(-3, 3), Rnd(-3, 3)); /* the first one is for the middle of the town: in the film of 12-29 it stood half outside the picture */
		for (int32 J = 0; J < 6; J++)
		{
			const FVector G = FVector(Spots[J].X, Spots[J].Y, 0) * TL; K.BlastAt = G + FVector(2, 4, 8) * TL; co_await C.Tween(.34f, [this, G](float Q) { for (int32 A = 0; A < 3; A++) { FFFPuff P; P.P = G + FVector(7 * (1 - Q), -9 * (1 - Q), 1 + 34 * (1 - Q)) * TL; P.S = .3f * TL; P.Life = .5f; P.A = .9f; P.Glow = 40; P.Seed = -1; P.C = FLinearColor(1, .85f, .66f); Puff(P); } }); W->White = 1; co_await C.Sleep(.09f); K.Hit(Spots[J].X, Spots[J].Y, J ? Rnd(.75f, 1.15f) : 1.35f, R); Flare(1, 3); Boomed(1.3f, .85f + J * .05f);
			if (J == 2) { const double Pop = S.Pop; std::vector<FBld*> Gone_; for (const auto& B : S.Bs) if (B->T != Ministry && S.Chance(.45)) Gone_.push_back(B.get()); for (FBld* B : Gone_) S.Kill(B); S.bAsh = true; S.Pop *= .25; S.Rev++; co_await C.Sleep(.05f); S.Pop = Pop; K.Burning = 1; Loop(TEXT("fire"), .6f); } White(1, J == 0 ? 1.3f : 1); const float Rest = J == 0 ? 3.4f : J > 2 ? .7f : 1.5f; co_await C.Tween(Rest, [this](float) { Cn->D = FMath::Max(43., Cn->D - .012); });
		}
		const double D0 = K.D; co_await C.Tween(7, [this, D0](float Q) { Cn->D = FMath::Lerp(D0, D0 - 6, double(Q)); }); K.Burning = 0; Stop(Fire);
	}
	Hush(TEXT("fire")); co_await Lids(1, 1.6f); K.Clouds.Reset(); K.Blast = 0; K.X = Was.X; K.Z = Was.Z; K.D = K.CD = Was.D; K.Yaw = Was.Yaw; K.Pit = -1; K.Up = 0;
	// what it came to
	{ FNation& Nt = S.Nations[I]; if (bUs) { Nt.Ash = true; Nt.Army = 0; Nt.Nukes = 0; Nt.War = false; S.Log.push_back("You burned " + Nt.Name + "."); } if (bThem) { Nt.Nukes = 0; const double D = FMath::RoundToDouble(S.Pop * .93); S.Pop -= D; S.Killed += D; S.Cap = FMath::Max(4000., S.Cap * .2); S.Belief = 12; S.Hunger = 70; S.Health = 14; S.Tension = 6; std::vector<int> L; for (int Q = 0; Q < int(S.People.size()); Q++) if (S.People[Q].Alive) L.push_back(Q); for (size_t Q = 0; Q < L.size() * .55; Q++) S.Die(S.People[L[Q]], "at 4:09, looking up"); S.Log.push_back(Nt.Name + " burned you. " + Ut(Many(D)) + " people."); co_await Card(Many(D), TEXT("That took about as long as reading it."), bUs ? FString::Printf(TEXT("It is the same number in %s, give or take."), *Nn) : FString::Printf(TEXT("%s is having its breakfast."), *Nn), 5); } if (bUs && !bThem) S.Tension = 70; }
	Loop(TEXT("wind"), .2f); Music(S.bAsh ? TEXT("ash") : TEXT("warm")); K.Fresh++; K.bOn = true; K.bBurning = false; co_await Lids(0, 1.4f);
}

// ---------------------------------------------------------------- nobody is watching: somebody runs it all the same
bool FFPlaysWell(int32 Day); FFBeat FFGoodDay(AFFStage* S, int32 Day); // FFGood.cpp: somebody who is good at it, for the film
FFBeat AFFStage::Overseer()
{
	if (FFPlaysWell(Cn->Plan)) { co_await FFGoodDay(this, Cn->Plan); co_return; }
	FFFCountry& K = *Cn; FKingdom& S = K.S; const auto Lay = [&K](int32 Tool, int32 X, int32 Y, int32 Dir) { K.Tool = Tool; K.Dir = Dir; K.Finger = FIntPoint(X, Y); }; co_await C.Wait(4); K.Speed = 4;
	// the first place each of these will go, near the middle
	const int32 Wants[] = {Farm, Mill, Bakery, Logger, Power}; for (int32 T_ : Wants) { if (!K.Has(UTF8_TO_TCHAR(Def(T_).Key))) continue; bool bDone = false; for (int32 Rn = 4; Rn < 22 && !bDone; Rn++) for (int32 Y = 26 - Rn; Y <= 26 + Rn && !bDone; Y++) for (int32 X = 26 - Rn; X <= 26 + Rn && !bDone; X++) { const FDef& D = Def(T_); if (FMath::Max(FMath::Abs(X - 26), FMath::Abs(Y - 26)) != Rn || !S.CanPlace(T_, X - (D.W - 1) / 2, Y - (D.H - 1) / 2).empty()) continue; Lay(T_, X, Y, 0); K.X = X - 27; K.Z = Y - 27; K.D = 24; bDone = true; } co_await C.Wait(1.2f); if (bDone) { const FDef& D = Def(T_); S.Place(T_, K.Finger->X - (D.W - 1) / 2, K.Finger->Y - (D.H - 1) / 2, 0); Sfx(TEXT("stamp"), .7f); } co_await C.Wait(.5f); }
	K.Tool = -1; K.Finger.Reset(); K.X = 1; K.Z = 4; K.D = 40; co_await C.Wait(5); for (int32 I = 0; I < 5; I++) { K.Tab = I; co_await C.Wait(3); } K.Tab = -1; for (const auto& B : S.Bs) if (B->T == Bakery) { K.Look = B->Id; K.X = B->X - 26; K.Z = B->Y - 26; K.D = 13; break; } co_await C.Wait(4); K.Look = 0; K.D = 34; K.Tab = 3; co_await C.Wait(1); if (!K.Busy()) K.Legislate(TEXT("Nobody may die on a Thursday."), false, nullptr); co_await C.WaitOr([&K] { return K.Table.IsSet(); }, 45); co_await C.Wait(4); if (K.Table) K.Choose(0); K.Tab = 2; co_await C.Wait(1.5f); if (!K.Busy()) { K.Ring(0); co_await C.Wait(2); K.Speak(TEXT("We have bread to sell. Please be kind.")); co_await C.WaitOr([&K] { return K.Call && !K.Call->bWait; }, 40); co_await C.Wait(5); K.HangUp(); } K.Tab = -1;
	K.D = 55; K.Yaw = 1.2; co_await C.Wait(6); if (FParse::Param(FCommandLine::Get(), TEXT("FFBurn"))) { if (K.Table) K.Choose(0); C.Run(Burn(0, true, true)); } while (true) { co_await C.Wait(3); if (K.Table) K.Choose(K.Table->Title == TEXT("Midnight") && FParse::Param(FCommandLine::Get(), TEXT("FFBrief")) ? 0 : R.RandRange(0, K.Table->Ways.Num() - 1)); K.Yaw += .15; }
}
