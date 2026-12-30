// The Clock, moving. The first game's, joint for joint (sleep-of-nations/public/js/clock.js)
#include "FFTock.h"
#include "FFHero.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"

static FQuat About(float X, float Y, float Z) { return FQuat(FVector::XAxisVector, -X) * FQuat(FVector::UpVector, -Y) * FQuat(FVector::YAxisVector, -Z); } // turned the way the first game says it: x, then y (up), then z
static float Near(float A, float B, float K, float Dt) { return FMath::Lerp(A, B, 1 - FMath::Exp(-K * Dt)); }

AFFTock::AFFTock() { PrimaryActorTick.bCanEverTick = true; RootComponent = CreateDefaultSubobject<USceneComponent>(TEXT("Root")); Case = CreateDefaultSubobject<USceneComponent>(TEXT("Case")); Case->SetupAttachment(RootComponent); }

UStaticMeshComponent* AFFTock::Part(const TCHAR* N, USceneComponent* On, FVector P)
{
	UStaticMesh* M = LoadObject<UStaticMesh>(nullptr, *FString::Printf(TEXT("/Game/Night/%s.%s"), N, N), nullptr, LOAD_Quiet | LOAD_NoWarn); if (!M) UE_LOG(LogTemp, Warning, TEXT("541| the clock has no %s"), N);
	UStaticMeshComponent* C = NewObject<UStaticMeshComponent>(this); C->SetupAttachment(On); C->SetStaticMesh(M); C->SetMobility(EComponentMobility::Movable); C->SetCollisionEnabled(ECollisionEnabled::NoCollision); C->RegisterComponent(); C->SetRelativeLocation(P); return C;
}

void AFFTock::Stand(double PX, double PY, double PZ, float Ry, float Size)
{
	SetActorTransform(FTransform(FQuat(FVector::UpVector, -Ry), FFSpace::P(PX, PY, PZ), FVector(Size))); if (Eyes.Num()) return; T = FMath::FRandRange(0.f, 9.f);
	Part(TEXT("tock_case"), Case); Hammer = Part(TEXT("tock_hammer"), Case, FVector(0, 0, 114)); for (int32 S : {1, -1}) { const FVector P(S * 33, 33, 20); Part(TEXT("tock_socket"), Case, P); Eyes.Add(Part(TEXT("tock_eye"), Case, P)); Lids.Add(Part(TEXT("tock_lid"), Case, P)); } Hands.Add(Part(TEXT("tock_hour"), Case, FVector(0, 40, 0))); Hands.Add(Part(TEXT("tock_minute"), Case, FVector(0, 42, 0))); Hub = Part(TEXT("tock_hub"), Case, FVector(0, 42, 0)); if (!bTime) { HandY = -20; HandS = 1; }
}

void AFFTock::Tick(float Dt)
{
	Super::Tick(Dt); if (!Eyes.Num()) return; T += Dt; Talk = FMath::Max(0.f, Talk - Dt); Rung = FMath::Max(0.f, Rung - Dt); const float M = Talk > 0 ? FMath::Sin(T * 15) * .3f + FMath::Sin(T * 6.3f) * .22f : 0, A = FMath::Lerp(1.95f, 1.18f, FMath::Clamp(Mood * .5f + .5f, 0.f, 1.f)); Hand[0] = Near(Hand[0], A + M, 16, Dt); Hand[1] = Near(Hand[1], -A - M * .8f, 16, Dt);
	if (bTime) { Hand[0] = -float(FMath::Fmod(Hour, 12.) + Minute / 60) * PI / 6; Hand[1] = -float(Minute) * PI / 30; } HandY = Near(HandY, bTime ? 0 : -20, 9, Dt); HandS = Near(HandS, bTime ? 1.3f : 1, 9, Dt); for (int32 I : {0, 1}) { Hands[I]->SetRelativeLocationAndRotation(FVector(0, 40 + I * 2, HandY), About(0, 0, Hand[I])); Hands[I]->SetRelativeScale3D(FVector(1, 1, HandS)); } Hub->SetRelativeLocation(FVector(0, 42, HandY));
	const bool bBlink = FMath::Frac(T * .27f) < .025f; const float L = bBlink || (bShut && !bPeek) ? 0 : FMath::Max(bWide ? 1.f : 0.f, Lid + FMath::Sin(T * .5f) * .06f);
	for (int32 I : {0, 1})
	{
		Open[I] = Near(Open[I], L, 14, Dt); Lids[I]->SetRelativeRotation(About(FMath::Lerp(.62f, -.52f, Open[I]), 0, 0)); float X = FMath::Sin(T * .4f) * .15f, Y = FMath::Sin(T * .29f) * .25f; const FVector P(I ? -33 : 33, 33, 20);
		if (LookAt) { const FVector W = Case->GetComponentTransform().InverseTransformPosition(LookAt()); Y = FMath::Clamp(FMath::Atan2(W.X - P.X, W.Y), -.7, .7); X = FMath::Clamp(-FMath::Atan2(W.Z - P.Z, FMath::Sqrt(W.X * W.X + W.Y * W.Y)), -.5, .5); } Turn[I] = Near(Turn[I], Y, 8, Dt); Tilt[I] = Near(Tilt[I], X, 8, Dt); Eyes[I]->SetRelativeRotation(About(Tilt[I], Turn[I], 0));
	}
	const float K = Rung > 0 ? 1 : 0; Hammer->SetRelativeRotation(About(0, 0, K * FMath::Sin(T * 70) * .5f)); Case->SetRelativeLocationAndRotation(FVector(0, 0, 136 + (Talk > 0 ? FMath::Abs(FMath::Sin(T * 5)) * 3 : 0)), About(Tip, 0, K * FMath::Sin(T * 60) * .06f + FMath::Sin(T * 1.1f) * .012f + (Talk > 0 ? FMath::Sin(T * 5) * .02f : 0)));
}
