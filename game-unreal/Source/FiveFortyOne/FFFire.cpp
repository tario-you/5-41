#include "FFFire.h"
#include "FFStage.h"
#include "FFHero.h"
#include "Components/PointLightComponent.h"

void FFFFire::Build(AFFStage* S)
{
	for (UPointLightComponent*& L : Glow) { L = NewObject<UPointLightComponent>(S); L->SetupAttachment(S->GetRootComponent()); L->SetMobility(EComponentMobility::Movable); L->SetIntensityUnits(ELightUnits::Candelas); L->SetLightColor(FLinearColor(1, .32f, .07f)); L->SetIntensity(0); L->SetAttenuationRadius(950); L->SetSourceRadius(18); L->SetVolumetricScatteringIntensity(1.6f); L->RegisterComponent(); }
}

float FFFFire::Tick(AFFStage* S, float Dt)
{
	if (!At.Num()) return 99; T += Dt; const FVector Me0(S->Me->X, 0, S->Me->Z); float Nr = 99;
	if (bSpreads && (Since += Dt) > Each && At.Num() < Most) { Since = 0; Each = FMath::Max(1.f, Each * .93f); const FVector P = At[S->R.RandRange(0, At.Num() - 1)].P; At.Add({FVector(FMath::Clamp(P.X + S->Rnd(-1.9f, 1.9f), X0, X1), 0, FMath::Clamp(P.Z - S->Rnd(.2f, 2.2f), Z0, Z1)), S->Rnd(.8f, 1.4f), 0}); }
	for (FFFBurn& B : At)
	{
		B.A = FMath::Min(1.f, B.A + Dt * .5f); Nr = FMath::Min(Nr, float((B.P - Me0).Size()) - B.S * B.A * .5f);
		if (S->Chance(Dt * 26 * B.A)) { FFFPuff U; U.P = FFSpace::P(B.P.X + S->Rnd(-.35f, .35f) * B.S, S->Rnd(0, .2f), B.P.Z + S->Rnd(-.35f, .35f) * B.S); U.V = FVector(S->Rnd(-20, 20), S->Rnd(-20, 20), S->Rnd(120, 260)); U.S = S->Rnd(14, 36) * B.S; U.Grow = -14; U.Life = S->Rnd(.45f, 1); U.A = .85f; U.C = FLinearColor(.12f, .05f, .02f); U.Glow = S->Rnd(2, 5); /* at 8 to 20 every flame was a white ball (the film, 12-29) */ U.Seed = S->R.FRand(); U.Roll = S->Rnd(0, 6.28f); U.Spin = S->Rnd(-1, 1); U.Drag = .6f; S->Puff(U); }
		if (S->Chance(Dt * 4 * B.A)) S->Smoke(FFSpace::P(B.P.X, 1.3, B.P.Z), 40 * B.S, .34f, FLinearColor(.05f, .045f, .04f), 3);
	}
	TArray<FFFBurn> Q = At; Q.Sort([&Me0](const FFFBurn& A, const FFFBurn& B) { return (A.P - Me0).SizeSquared() < (B.P - Me0).SizeSquared(); });
	for (int32 i = 0; i < 3; i++) if (const FFFBurn* B = Q.IsValidIndex(i * 2) ? &Q[i * 2] : Q.IsValidIndex(i) ? &Q[i] : nullptr) { Glow[i]->SetWorldLocation(FFSpace::P(B->P.X, .8, B->P.Z)); Glow[i]->SetIntensity((60 + 13 * FMath::Sin(T * (11 + i * 3)) + 6 * FMath::Sin(T * 27)) * B->A * B->S); }
	return Nr;
}

void FFFFire::Out() { At.Reset(); for (UPointLightComponent* L : Glow) if (L) L->SetIntensity(0); }
