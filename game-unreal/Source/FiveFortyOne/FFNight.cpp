// FFNight.cpp : the short without words (movie/short/shots.md), the shots over the river: -FFShort=s02, s08, s15, s21 (one place, one lens, one night) and s10 (dawn on the near bank).
// What is far off, sky, bank, window, water, is one surface round the eye (M_Night, M_Dawn: Tools/place/short/*.hlsl); near by are real things: a trench's edge, a man, a match
#include "FFStage.h"
#include "FFFigure.h"
#include "FFHerd.h"
#include "FFHero.h"
#include "FFLand.h"
#include "Camera/CameraComponent.h"
#include "Components/ExponentialHeightFogComponent.h"
#include "Components/LightComponentBase.h"
#include "Components/PointLightComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "EngineUtils.h"
#include "Kismet/GameplayStatics.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Misc/CommandLine.h"
#include "Misc/Parse.h"

static float Cl5(float V, float A = 0, float B = 1) { return FMath::Clamp(V, A, B); }
static float Ss(float A, float B, float X) { return FMath::SmoothStep(A, B, X); }
struct FFFShort { UMaterialInstanceDynamic* Far = nullptr; float T = -1; TFunction<void(float)> Does; };
static const double X5 = 600; static constexpr float Up5 = 1.9f; // far from everything that stands in the field; how high the eye is over the ground there
static FVector By(double Right, double Up, double On) { return FFSpace::P(X5 + Right, Up5 + Up, -On); } // seen from the eye: right, up, away from it, in metres
static UPointLightComponent* Lit5(AFFStage* S, FVector P, FLinearColor C, float Cd, float Rad, float Soft) { UPointLightComponent* L = NewObject<UPointLightComponent>(S); L->SetMobility(EComponentMobility::Movable); L->SetupAttachment(S->GetRootComponent()); L->SetIntensityUnits(ELightUnits::Candelas); L->SetIntensity(Cd); L->SetLightColor(C); L->SetAttenuationRadius(Rad); L->SetSourceRadius(Soft); L->SetCastShadows(true); L->RegisterComponent(); L->SetWorldLocation(P); return L; }
static UStaticMeshComponent* Mesh5(AFFStage* S, const TCHAR* Path, FVector P, FRotator R, FVector Sc, UMaterialInterface* M = nullptr)
{
	UStaticMeshComponent* C = NewObject<UStaticMeshComponent>(S); C->SetStaticMesh(LoadObject<UStaticMesh>(nullptr, Path)); C->SetMobility(EComponentMobility::Movable); C->SetCollisionEnabled(ECollisionEnabled::NoCollision); C->SetupAttachment(S->GetRootComponent()); if (M) for (int32 i = 0; i < FMath::Max(1, C->GetNumMaterials()); i++) C->SetMaterial(i, M); C->RegisterComponent(); C->SetWorldLocationAndRotation(P, R); C->SetWorldScale3D(Sc); return C;
}
static UStaticMeshComponent* Bit5(AFFStage* S, const TCHAR* N, FVector P, FRotator R, float Sc = 1) { return Mesh5(S, *FString::Printf(TEXT("/Game/Look/Set/Things/%s.%s"), N, N), P, R, FVector(Sc)); }
static UMaterialInstanceDynamic* Glow5(AFFStage* S, FLinearColor C, float B) { UMaterialInstanceDynamic* D = UMaterialInstanceDynamic::Create(S->Look(TEXT("M_Glow")), S); D->SetVectorParameterValue(TEXT("Colour"), C); D->SetScalarParameterValue(TEXT("Bright"), B); S->Keep.Add(D); return D; }

// the edge of the trench: bags, stakes, a wire. The lamp's light on the water stays clear of it
static void Edge5(AFFStage* S)
{
	FRandomStream R(541); for (int32 Row = 0; Row < 2; Row++) for (int32 i = 0; i < 13; i++) { static const TCHAR* const B[] = {TEXT("bag0"), TEXT("bag1"), TEXT("bag2"), TEXT("bag3")}; const double X = -3.1 + i * .50 + Row * .24 + R.FRandRange(-.04f, .04f); if (Row && (i == 7 || i == 8 || i == 11)) continue; Bit5(S, B[R.RandRange(0, 3)], By(X, -.98 + Row * .155 + R.FRandRange(-.015f, .015f), 4.4 + R.FRandRange(-.06f, .06f)), FRotator(R.FRandRange(-5, 5), R.FRandRange(-9, 9) + (Row ? 0 : 0), R.FRandRange(-4, 4))); }
	struct FP { double X, Z, Tall, Lean; }; static const FP Ps[] = {{-2.35, 6.6, 1.05, -7}, {-.62, 7.3, .92, 5}, {2.75, 6.9, 1.0, 9}}; FVector Tops[3]; UMaterialInterface* Wd = LoadObject<UMaterialInterface>(nullptr, TEXT("/Game/Look/Set/MI_timber.MI_timber")); UMaterialInterface* Ir = LoadObject<UMaterialInterface>(nullptr, TEXT("/Game/Look/Set/MI_wire.MI_wire"));
	for (int32 i = 0; i < 3; i++) { const FVector F = By(Ps[i].X, -1.45, Ps[i].Z), U = FRotator(0, 0, Ps[i].Lean).RotateVector(FVector::UpVector); Mesh5(S, TEXT("/Engine/BasicShapes/Cylinder.Cylinder"), F + U * Ps[i].Tall * 50, FRotator(0, 0, Ps[i].Lean), FVector(.052, .052, Ps[i].Tall), Wd); Tops[i] = F + U * (Ps[i].Tall * 100 - 9); }
	for (int32 i = 0; i < 2; i++) for (int32 w = 0; w < 2; w++) { const FVector A = Tops[i] - FVector(0, 0, w * 30), B = Tops[i + 1] - FVector(0, 0, w * 26); const int32 N = 26; for (int32 k = 0; k < N; k++) { auto At = [&](double V) { return FMath::Lerp(A, B, V) - FVector(0, 0, (w ? 15 : 22) * 4 * V * (1 - V)); }; const FVector P = At(double(k) / N), Q = At(double(k + 1) / N); Mesh5(S, TEXT("/Engine/BasicShapes/Cylinder.Cylinder"), (P + Q) / 2, FRotationMatrix::MakeFromZ(Q - P).Rotator(), FVector(.0035, .0035, (Q - P).Size() / 100), Ir); if (k % 2) for (int32 b = 0; b < 2; b++) Mesh5(S, TEXT("/Engine/BasicShapes/Cylinder.Cylinder"), P, FRotator(b ? 48 : -40, R.FRandRange(0, 180), R.FRandRange(-60, 60)), FVector(.0028, .0028, .038), Ir); } } // barbs
	for (const auto& T : {TPair<const TCHAR*, FVector>(TEXT("tuft0"), By(-1.7, -1.06, 5.2)), TPair<const TCHAR*, FVector>(TEXT("tuft1"), By(1.55, -1.06, 5.4)), TPair<const TCHAR*, FVector>(TEXT("tuft2"), By(2.3, -1.04, 5.0)), TPair<const TCHAR*, FVector>(TEXT("tuft1"), By(.5, -1.10, 5.7))}) Bit5(S, T.Key, T.Value, FRotator(0, R.FRandRange(0, 360), 0), 1.0f);
}

FFBeat FFTownShows(AFFStage* S, FString N); // FFTown.cpp: t_river, t_his, t_hers, t_seen, t_cellar, the place of the new story
FFBeat FFNight(AFFStage* S, FString N)
{
	if (N.StartsWith(TEXT("t_"))) { co_await FFTownShows(S, N); co_return; }
	AFFHero& M = *S->Me; UWorld* Wd = S->GetWorld(); S->W->Black = 1; M.bBlinks = false; M.bOn = false; M.bSeated = true; M.Bob = M.Sway = 0; M.PupilWant = M.Pupil = 0; S->Hush(); const bool bDawn = N == TEXT("s10");
	for (TActorIterator<AActor> I(Wd); I; ++I) { if (*I == S || *I == &M) continue; TArray<ULightComponentBase*> Ls; I->GetComponents(Ls); for (ULightComponentBase* L : Ls) L->SetVisibility(false); TArray<UExponentialHeightFogComponent*> Fs; I->GetComponents(Fs); for (UExponentialHeightFogComponent* F : Fs) F->SetVisibility(false); if (I->FindComponentByClass<UPrimitiveComponent>()) I->SetActorHiddenInGame(true); } { TArray<ULightComponentBase*> Ls; M.GetComponents(Ls); for (ULightComponentBase* L : Ls) L->SetVisibility(false); }
	const TSharedRef<FFFShort> K = MakeShared<FFFShort>(); { const TCHAR* Nm = bDawn ? TEXT("/Game/Look/Short/M_Dawn.M_Dawn") : TEXT("/Game/Look/Short/M_Night.M_Night"); K->Far = UMaterialInstanceDynamic::Create(LoadObject<UMaterialInterface>(nullptr, Nm), S); S->Keep.Add(K->Far); }
	UStaticMeshComponent* Ball = Mesh5(S, TEXT("/Engine/BasicShapes/Sphere.Sphere"), By(0, 0, 0), FRotator::ZeroRotator, FVector(1600), K->Far); Ball->SetCastShadow(false); Ball->SetAffectDynamicIndirectLighting(false); Ball->SetAffectDistanceFieldLighting(false); Ball->SetVisibleInRayTracing(false); Ball->SetBoundsScale(4);
	auto Far = [K](const TCHAR* P, float V) { K->Far->SetScalarParameterValue(P, V); }; float Gain = bDawn ? 1.f : 1.f; FParse::Value(FCommandLine::Get(), TEXT("FFGain="), Gain); Far(TEXT("Gain"), Gain);
	float Yaw = -.025f, Pit = -.045f, Fov = 32; const float Secs = N == TEXT("s02") ? 6 : N == TEXT("s08") ? 8 : N == TEXT("s15") ? 5 : N == TEXT("s21") ? 10 : 9; if (!bDawn) Edge5(S); else { Yaw = .02f; Pit = .075f; Fov = 30; }
	// a moon that is not in the picture, from behind the edge, only for the rims
	UPointLightComponent* Moon = bDawn ? nullptr : Lit5(S, By(-5.5, 3.2, 10.5), FLinearColor(.52f, .70f, 1), 1.1f, 3000, 30); UPointLightComponent* Fl = nullptr; UPointLightComponent* Fire = nullptr; if (!bDawn) { Fire = Lit5(S, By(2.4, .5, 14), FLinearColor(1, .46f, .16f), 0, 4000, 60); }
	AFFFigure* He = nullptr; if (!bDawn && N != TEXT("s02")) { He = S->Fig(TEXT("undressed_Male_Adult_06"), X5 - .34, -1.85, PI, TEXT("idle"), false, TEXT("ShortAnsel")); He->bHold = true; He->Y = Up5 - 1.66f; He->Glow = 0; He->Tired = .2f; He->bLook = true; He->LookAt = [] { return By(24, -.2, 235); }; He->Show(true); }
	if (N == TEXT("s08"))
	{	// a match, struck, held up, carried from left to right. Over there the lamp goes out, and on, twice
		Fl = Lit5(S, By(0, 0, 2), FLinearColor(1, .50f, .17f), 0, 700, .8f); UStaticMeshComponent* Stick = Mesh5(S, TEXT("/Engine/BasicShapes/Cube.Cube"), By(0, 0, 2), FRotator::ZeroRotator, FVector(.0022, .0022, .046), LoadObject<UMaterialInterface>(nullptr, TEXT("/Game/Look/Set/MI_deal.MI_deal"))); UMaterialInstanceDynamic *Go = Glow5(S, FLinearColor(1, .46f, .13f), 0), *Co = Glow5(S, FLinearColor(1, .74f, .38f), 0); UStaticMeshComponent *Out = Mesh5(S, TEXT("/Engine/BasicShapes/Sphere.Sphere"), By(0, 0, 2), FRotator::ZeroRotator, FVector(.010, .010, .030), Go), *In = Mesh5(S, TEXT("/Engine/BasicShapes/Sphere.Sphere"), By(0, 0, 2), FRotator::ZeroRotator, FVector(.006, .006, .017), Co); for (UStaticMeshComponent* Q : {Out, In}) Q->SetCastShadow(false);
		K->Does = [S, He, Fl, Stick, Out, In, Go, Co, Far](float T)
		{
			const float Up = Ss(1.5f, 2.3f, T), Go_ = Ss(2.7f, 4.5f, T), Lit = T < .75f ? 0 : T > 7.25f ? 0 : 1; const float Fk = 1 + .10f * FMath::PerlinNoise1D(S->T * 9) + .06f * FMath::PerlinNoise1D(S->T * 23), Fr = 1 + 2.2f * FMath::Exp(-FMath::Max(0.f, T - .75f) * 5); const FVector P = By(FMath::Lerp(-.16, .10, double(Go_)) - .02 * (1 - Up), FMath::Lerp(-.335, -.075, double(Up)) + .012 * FMath::Sin(PI * Go_), 2.30); const FVector Ln(-(T > 2.7f && T < 4.5f ? .35f : .06f) + .10f * FMath::PerlinNoise1D(S->T * 5), 0, 1);
			He->Reach(1, P + FVector(3.4, 4.0, -7.2), FVector(-.28, -.30, .9).GetSafeNormal(), FVector(-.9, -.35, -.1).GetSafeNormal(), .78f, false, 40); Stick->SetWorldLocationAndRotation(P - FVector(0, 0, 2.3), FRotator(0, 0, 3)); const FVector C = P + Ln * 1.5f; const float H = Lit * Fk * FMath::Min(1.35f, .85f + .22f * Fr); Out->SetWorldLocationAndRotation(C, FRotationMatrix::MakeFromZ(Ln).Rotator()); In->SetWorldLocationAndRotation(C - FVector(0, 0, .35), FRotationMatrix::MakeFromZ(Ln).Rotator()); Out->SetWorldScale3D(FVector(.0095, .0095, .031 * H)); In->SetWorldScale3D(FVector(.0058, .0058, .018 * H)); Out->SetVisibility(Lit > 0); In->SetVisibility(Lit > 0); Go->SetScalarParameterValue(TEXT("Bright"), 5 * Fr * Fk); Co->SetScalarParameterValue(TEXT("Bright"), 16 * Fr); Fl->SetWorldLocation(C + FVector(0, 0, 1.5)); Fl->SetIntensity(Lit * .34f * Fr * Fk);
			if (T > .74f && T < .80f) for (int32 i = 0; i < 5; i++) { FFFPuff Q; Q.P = P; Q.V = FVector(S->Rnd(-50, 70), S->Rnd(-30, 30), S->Rnd(-30, 70)); Q.S = .22f; Q.Grow = 0; Q.Life = S->Rnd(.12f, .30f); Q.A = 1; Q.Glow = 20; Q.G = 300; S->Puff(Q); } if (T > .78f && T < 1.3f && S->Chance(.5f)) S->Smoke(P + FVector(0, 0, 3), 3, .05f, FLinearColor(.10f, .08f, .07f), 1.4f);
			Far(TEXT("Lamp"), 1.05f * (1 - (Ss(5.00f, 5.05f, T) - Ss(5.52f, 5.62f, T)) - (Ss(6.05f, 6.10f, T) - Ss(6.57f, 6.67f, T))));
		};
	}
	if (N == TEXT("s21")) K->Does = [S, Far, Fire, &M](float T) { const float B = T - 4.15f, I = B < 0 ? 0 : Cl5(B * 30) * (FMath::Exp(-B * 2.6f) + .10f * FMath::Exp(-B * .55f)); Far(TEXT("Boom"), B < 0 ? -1 : B); Fire->SetIntensity(I * 150); if (B > .68f && B < 1.6f) M.Shake = FMath::Max(M.Shake, .30f * (1.6f - B)); };
	if (bDawn) K->Does = [Far, &M](float T) { const float B = T - 3.6f; Far(TEXT("Boom"), B < 0 ? -1 : B); Far(TEXT("S"), T); if (B > .40f && B < 1.5f) M.Shake = FMath::Max(M.Shake, .34f * (1.5f - B)); };
	const int32 Ev = S->Every([S, K, Far, Yaw, Pit, Fov, N, Secs, &M](float Dt)
	{
		if (K->T >= 0) K->T += Dt; const float T = FMath::Max(0.f, K->T), Lp = (N == TEXT("s21") ? 2.1f : 1.05f) * (1 + .05f * FMath::PerlinNoise1D(S->T * 1.7f) + .03f * FMath::PerlinNoise1D(S->T * 5.3f)); Far(TEXT("Lamp"), Lp); if (K->Does) K->Does(T);
		M.X = X5; M.Z = 0; M.Y = 0; M.Eye = Up5; M.VX = M.VZ = 0; M.Tilt = 0; M.Fov = Fov - (N == TEXT("s15") ? .9f : N == TEXT("s10") ? .8f : .35f) * T / Secs; M.Yaw = M.WantYaw = Yaw; M.Pitch = M.WantPitch = Pit; M.Sync(); static float Sea = N == TEXT("s10") ? 1 : 40; Sea += Dt; Far(TEXT("T"), Sea); FVector2D Vp(1920, 1080); if (GEngine && GEngine->GameViewport) GEngine->GameViewport->GetViewportSize(Vp); Far(TEXT("Px"), 2 * FMath::Tan(FMath::DegreesToRadians(M.Fov / 2)) / FMath::Max(1., Vp.X));
	});
	co_await S->C.Wait(1.6f); K->T = 0; co_await S->C.Wait(.05f); S->W->Black = 0; UE_LOG(LogTemp, Display, TEXT("541| short begins")); co_await S->C.Wait(Secs); S->W->Black = 1; co_await S->C.Wait(.3f); S->Stop(Ev); UE_LOG(LogTemp, Display, TEXT("541| short over")); co_await S->C.Wait(60);
}
