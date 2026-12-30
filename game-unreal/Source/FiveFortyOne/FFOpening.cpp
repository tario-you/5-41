// How it starts. Boots, a zip, and then you are running, because everybody is.
#include "FFStage.h"
#include "FFFigure.h"
#include "FFHerd.h"
#include "FFHero.h"
#include "FFLand.h"
#include "Animation/AnimSequence.h"
#include "Camera/CameraComponent.h"
#include "Components/DecalComponent.h"
#include "Components/PoseableMeshComponent.h"
#include "Components/DirectionalLightComponent.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "HAL/IConsoleManager.h"
#include "Components/SceneCaptureComponent2D.h"
#include "Engine/TextureRenderTarget2D.h"
#include "ProceduralMeshComponent.h"
#include "Components/PointLightComponent.h"
#include "EngineUtils.h"
#include "Engine/StaticMeshActor.h"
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

static const double TZ = 64, GY = .25, TL = 1.8, WL = 42, OZ = -112;
double FFWater(double X, double Z); // FFFight.cpp
static float Damp(float A, float B, float K, float Dt) { return FMath::Lerp(A, B, 1 - FMath::Exp(-K * Dt)); }
static float Cl(float V, float A = 0, float B = 1) { return FMath::Clamp(V, A, B); }
static float Mix(float A, float B, float K) { return FMath::Lerp(A, B, K); }

// the other seven. Where each of them runs, beside you
struct FFFMate { const TCHAR* Body; const TCHAR* First; const TCHAR* Last; int32 Age; float Ox, Oz; };
static const FFFMate Mates[] = {
	{TEXT("soldier_Military_Male_04"), TEXT("Bram"), TEXT("Holloway"), 19, 1.2f, -1.7f}, {TEXT("soldier_Military_Male_01"), TEXT("Corin"), TEXT("Ashby"), 44, 1.9f, -2.6f}, {TEXT("soldier_Military_Male_02"), TEXT("Jory"), TEXT("Pell"), 23, -1.9f, -3.4f}, {TEXT("soldier_Military_Male_06"), TEXT("Osric"), TEXT("Vane"), 31, 3.1f, -1.4f},
	{TEXT("soldier_Military_Male_05"), TEXT("Pavo"), TEXT("Lindqvist"), 20, -2.8f, -.8f}, {TEXT("soldier_Military_Male_24"), TEXT("Teodor"), TEXT("Marsh"), 27, -1.3f, -2.2f}, {TEXT("soldier_Military_Female_01"), TEXT("Milo"), TEXT("Quill"), 18, -3.3f, -1.9f}};
enum { BRAM, CORIN, JORY, OSRIC, PAVO, TEODOR, MILO };
// where the fallen lie: on the boards of their trench. The slope by the ladder is there for your feet alone, and a dead man lay on it in the air, right beside the way up (12-28, 2:12 PM)
static double Rests(double X, double Z) { return Z <= -97.8 && Z > -100.5 ? -1.8 : FFLand::Run(X, Z); }
static const TCHAR* Theirs7[] = {TEXT("enemy_Military_Male_02"), TEXT("enemy_Military_Male_12"), TEXT("enemy_Military_Male_05"), TEXT("enemy_Military_Male_14"), TEXT("enemy_Military_Male_13"), TEXT("enemy_Military_Male_06"), TEXT("enemy_Military_Male_11")};   // three in masks, four with faces (Tools/port/heads.txt)

// a place measured from somebody: to his left, up, and in front of him
static FVector By(const AFFFigure* F, double X, double Y, double Z) { const double S = FMath::Sin(F->Ry), K = FMath::Cos(F->Ry); return FFSpace::P(F->X + X * K + Z * S, F->Y + Y, F->Z - X * S + Z * K); }
static FFFBody Body(const TCHAR* B, std::initializer_list<const TCHAR*> Runs)
{
	FFFBody O; O.Mesh = LoadObject<USkeletalMesh>(nullptr, *FString::Printf(TEXT("/Game/People/%s/%s.%s"), B, B, B)); auto Add = [&](const TCHAR* N) { if (UAnimSequence* S = LoadObject<UAnimSequence>(nullptr, *FString::Printf(TEXT("/Game/People/%s/Moves/%s.%s"), B, N, N))) O.Moves.Add(S); };
	for (const TCHAR* N : Runs) Add(N); for (const TCHAR* N : {TEXT("MM_Fall_01"), TEXT("MM_Fall_02"), TEXT("MM_Fall_03"), TEXT("MM_Fall_04"), TEXT("MM_Fall_05"), TEXT("MM_Fall_06"), TEXT("MM_Fall_07"), TEXT("MM_Fall_08")}) Add(N); return O;
}

// ================================================================ who and what is there before you open your eyes
static TAutoConsoleVariable<float> Behind(TEXT("ff.Behind"), 3.f, TEXT("how much of the sky behind you falls on the backs in front of you"));
// the planks that lay across our trench are gone: nobody runs over it, everybody goes down into it (12-28)
static void Unbridge(UWorld* World)
{
	int32 N = 0; const FBox Over(FFSpace::P(-2.6, .02, -.7), FFSpace::P(2.6, .5, 3.3)); for (TActorIterator<AActor> A(World); A; ++A)
	{
		TInlineComponentArray<UStaticMeshComponent*> L(*A); for (UStaticMeshComponent* Q : L)
		{
			if (!Q->GetStaticMesh()) continue; const FString Nm = Q->GetStaticMesh()->GetName(); if (!Nm.StartsWith(TEXT("plank")) && !Nm.StartsWith(TEXT("beam"))) continue; const FBox B = Q->GetStaticMesh()->GetBoundingBox(); UInstancedStaticMeshComponent* I = ::Cast<UInstancedStaticMeshComponent>(Q); if (!I) { if (Over.IsInside(B.TransformBy(Q->GetComponentTransform()).GetCenter())) { Q->SetVisibility(false); N++; } continue; }
			TArray<int32> Out; for (int32 K = 0; K < I->GetInstanceCount(); K++) { FTransform X; if (I->GetInstanceTransform(K, X, true)) { const FBox W = B.TransformBy(X); if (Over.IsInside(W.GetCenter()) && W.GetExtent().Z < 30) Out.Add(K); } } if (Out.Num()) { N += Out.Num(); I->RemoveInstances(Out); }
		}
	}
	UE_LOG(LogTemp, Display, TEXT("541| %d planks taken off our trench"), N);
}

void FFHoleThere(AFFStage* S, double Oz); // FFWorker.cpp
void AFFStage::BuildCamp()
{
	Me->DarkBase = .64f; // in a hole the mud was as good as black under a white sky, 31 of 255 (12-28, the film of 8:55 PM): the dark comes up, the sky stays
	Unbridge(GetWorld()); Me->Walls.Add(FVector4f(-46, 46, -.05f, .25f)); Me->WallTop.Add(0); Me->Walls.Add(FVector4f(-46, 46, 2.4f, 2.8f)); Me->WallTop.Add(0); // its two sides, once you are down there
	{ const FVector A = FFSpace::P(-2.44, .24, -.42); Put(TEXT("oillamp"), A, FRotator(0, 70, 0), .5f); UPointLightComponent* L = NewObject<UPointLightComponent>(this); L->SetupAttachment(RootComponent); L->SetMobility(EComponentMobility::Movable); L->SetIntensityUnits(ELightUnits::Candelas); L->SetLightColor(FLinearColor(1, .50f, .17f)); L->SetIntensity(16); L->SetAttenuationRadius(520); L->SetSourceRadius(2); L->RegisterComponent(); L->SetWorldLocation(A + FVector(0, 30, 26)); } // at the head of the ladder
	// the sun is in your eyes, so everybody ahead of you shows you their dark side: the half of the sky that is behind you, falling on them. Not in the tent and not under a roof
	{ UDirectionalLightComponent* L = NewObject<UDirectionalLightComponent>(this); L->SetupAttachment(RootComponent); L->SetMobility(EComponentMobility::Movable); L->SetCastShadows(false); L->SetIntensity(0); L->SetLightColor(FLinearColor(.93f, .93f, .90f)); L->SetSpecularScale(.15f); L->SetVolumetricScatteringIntensity(0); L->SetIndirectLightingIntensity(0); L->SetAtmosphereSunLight(false); L->SetForwardShadingPriority(-1); L->RegisterComponent(); L->SetWorldRotation(FVector(.25, -1, -.45).Rotation()); Keep.Add(L);
		Every([this, Lit = TWeakObjectPtr<UDirectionalLightComponent>(L)](float) { if (Lit.IsValid()) Lit->SetIntensity(Behind.GetValueOnGameThread() * FMath::SmoothStep(-106., -98., Me->Z) * (1 - FMath::SmoothStep(60.5, 63., Me->Z))); }); }
	// nobody waits for a thing to be fetched in the middle of a battle
	for (const TCHAR* B : {TEXT("undressed_Male_Adult_06"), TEXT("blue_Male_Adult_06"), TEXT("worker_Construction_Male_03"), TEXT("soldier_Military_Male_01"), TEXT("soldier_Military_Male_02"), TEXT("soldier_Military_Male_04"), TEXT("soldier_Military_Male_05"), TEXT("soldier_Military_Male_06"), TEXT("soldier_Military_Female_01"), TEXT("soldier_Military_Male_24"), Theirs7[0], Theirs7[1], Theirs7[2], Theirs7[3], Theirs7[4], Theirs7[5], Theirs7[6]}) { Keep.Add(LoadObject<USkeletalMesh>(nullptr, *FString::Printf(TEXT("/Game/People/%s/%s.%s"), B, B, B))); for (const TCHAR* N : {TEXT("MF_Pistol_Idle_ADS"), TEXT("MF_Rifle_Idle_ADS"), TEXT("MF_Rifle_Jog_Fwd"), TEXT("MF_Rifle_Walk_Fwd"), TEXT("MF_Unarmed_Jog_Fwd"), TEXT("MF_Unarmed_Walk_Fwd"), TEXT("MM_Fall_01"), TEXT("MM_Fall_02"), TEXT("MM_Fall_03"), TEXT("MM_Fall_04"), TEXT("MM_Fall_05"), TEXT("MM_Fall_06"), TEXT("MM_Fall_07"), TEXT("MM_Fall_08"), TEXT("MM_HitReact_Front_Hvy_01"), TEXT("MM_Rifle_Fire")}) if (UObject* A = LoadObject<UAnimSequence>(nullptr, *FString::Printf(TEXT("/Game/People/%s/Moves/%s.%s"), B, N, N), nullptr, LOAD_Quiet | LOAD_NoWarn)) Keep.Add(A); }
	for (const TCHAR* N : {TEXT("veil"), TEXT("blanketup"), TEXT("form"), TEXT("coil"), TEXT("cigarette"), TEXT("clock41"), TEXT("clockpeek"), TEXT("tag"), TEXT("dud"), TEXT("ruin"), TEXT("daisy11"), TEXT("daisy9"), TEXT("daisy7"), TEXT("daisy5"), TEXT("daisy3"), TEXT("daisy1")}) Keep.Add(Thing(N)); for (const TCHAR* N : {TEXT("M_Stain"), TEXT("M_Scorch"), TEXT("M_Tape")}) Keep.Add(Look(N));
	AFFFigure::Floor = [](double X, double Z) { return Rests(X, Z); };
	BuildDoor(); AFFHero& M = *Me; M.Ground = [](float X, float Z) { return float(FFLand::Run(X, Z)); };
	{ FString S; TSharedPtr<FJsonObject> J; if (FFileHelper::LoadFileToString(S, *(FPaths::ProjectContentDir() / TEXT("Data/walls.json"))) && FJsonSerializer::Deserialize(TJsonReaderFactory<>::Create(S), J)) for (const auto& V : J->GetArrayField(TEXT("walls"))) { const auto& A = V->AsArray(); if (A[2]->AsNumber() > -5) continue; M.Walls.Add(FVector4f(A[0]->AsNumber(), A[1]->AsNumber(), A[2]->AsNumber(), A[3]->AsNumber())); M.WallTop.Add(A[4]->AsNumber()); } UE_LOG(LogTemp, Display, TEXT("541| %d walls"), M.Walls.Num()); }
	FFHoleThere(this, OZ); // the wall between the store and the hall has been open since ten past five: that is why there is a man in the doorway
	Self = Fig(TEXT("undressed_Male_Adult_06"), .84, TZ - .66, PI, TEXT("lie")); Self->Tired = 0; Self->Hide(TEXT("Head")); Self->Hide(TEXT("LUpperArm")); Self->Hide(TEXT("RUpperArm"));
	Arms = Fig(TEXT("undressed_Male_Adult_06"), 0, 0, 0, TEXT("idle"), true); Arms->bHeld = true; Arms->Hide(TEXT("Head")); Arms->Hide(TEXT("LThigh")); Arms->Hide(TEXT("RThigh")); Arms->AttachToComponent(M.Rig, FAttachmentTransformRules::KeepRelativeTransform); Arms->Body->SetCastShadow(false); Arms->Gun->SetCastShadow(false); Arms->Show(false);
	Twin = Fig(TEXT("undressed_Male_Adult_06"), .84, TZ - .66, PI, TEXT("lie")); Twin->Tired = .55f; Twin->Body->SetVisibleInSceneCaptureOnly(true); Twin->Body->SetCastHiddenShadow(true); Self->Body->SetHiddenInSceneCapture(true); Arms->Body->SetHiddenInSceneCapture(true); Self->Body->SetCastShadow(false); GlassAt = FFSpace::P(-.56, 1.58, 62.318); GlassQ = FQuat(FVector::XAxisVector, .10f); if (From > 900) BuildGlass();
	// what only appears later on, fetched now: the sheet off the line was the engine's own grey squares for the second it is on your face (12-28, 5:54 AM)
	for (const TCHAR* N : {TEXT("veil"), TEXT("blanketup"), TEXT("clock41"), TEXT("clockpeek"), TEXT("tag"), TEXT("dud"), TEXT("form"), TEXT("cigarette"), TEXT("coil")}) if (UStaticMesh* Q = Thing(N)) Keep.Add(Q);
	Every([this, Was = -1.f](float) mutable { const float Q = Cl(float(TZ - Me->Z) / 110); if (FMath::Abs(Q - Was) < .02f) return; const bool bNew = Was < 0; Was = Q; for (int32 k = 0; k < 3; k++) if (AFFFigure* F = k == 2 ? Twin : k ? Self : Arms) for (int32 i = 0; i < F->Body->GetNumMaterials(); i++) if (UMaterialInstanceDynamic* D = F->Body->CreateDynamicMaterialInstance(i)) { D->SetScalarParameterValue(TEXT("Grime"), FMath::Lerp(.35f, k ? 1.7f : 4.2f, Q)); if (bNew) D->SetVectorParameterValue(TEXT("Cloth"), FLinearColor(.40f, 1.1f, 1.2f)); } }); // the field gets on him as he crosses it: his hands were as clean in the works as in his tent; and flannel that has been washed is not the red of a toy (12-28)
	Bolt = Put(TEXT("riflebolt"), FVector::ZeroVector, FRotator::ZeroRotator, 1, Arms->Gun); Daisy = Put(TEXT("daisy11"), FVector(61, 0, 5), FRotator(38, 0, 0), 1.5f, Arms->Gun); Daisy->SetVisibility(false); Bolt->SetCastShadow(false); Daisy->SetCastShadow(false);
	for (int32 i = 0; i < 7; i++) { const FFFMate& Q = Mates[i]; AFFFigure* F = Fig(Q.Body, 0, TZ, 0, TEXT("idle"), true); F->Name = FString::Printf(TEXT("%s %s, %d"), Q.First, Q.Last, Q.Age); F->Ox = Q.Ox; F->Oz = Q.Oz; F->Show(false); Sq.Add(F); }
	for (int32 i = 0; i < 7; i++) { AFFFigure* F = Fig(Theirs7[i % 7], 60 + i, -40, 0, TEXT("charge"), true); F->Show(false); Pool.Add(F); }
	for (int32 i = 0; i < 9; i++) { const double X = -20 + i * 5 + Rnd(-1, 1); AFFFigure* F = Fig(Theirs7[i % 7], X, -98.25, 0, TEXT("aim"), true); F->Y = -1.02; TUniquePtr<FFFoe> E = MakeUnique<FFFoe>(); E->F = F; Foes.Add(MoveTemp(E)); }
	for (const double X : {-15.0, 14.0}) { FFFGun Q; Q.X = X; Q.Y = .3; Q.Z = -96.6; Q.T = X < 0 ? 1.1f : 0; Mg.Add(Q); AFFFigure* F = Fig(Theirs7[X < 0], X, -97.9, 0, TEXT("aim")); F->Y = -1.1; Gunners.Add(F); UStaticMeshComponent* B = Put(TEXT("rifle"), FFSpace::P(X, .38, -96.5), FRotator(0, 90, 0), 1.5f); (void)B; }
	for (const TPair<const TCHAR*, FVector>& Q : {TPair<const TCHAR*, FVector>(TEXT("cook_Chef_Female_01"), FVector(3.75, 31.4, -HALF_PI)), TPair<const TCHAR*, FVector>(TEXT("chaplain_Male_Adult_18"), FVector(-3.25, 9.4, HALF_PI))}) { AFFFigure* F = Fig(Q.Key, Q.Value.X, Q.Value.Y, Q.Value.Z, Q.Value.X > 0 ? TEXT("point") : TEXT("plead")); F->Y = Ground(F->X, F->Z); F->Tired = .5f; F->LookAt = [this] { return Me->EyeAt(); }; F->bLook = true; Posts.Add(F); }
	{ const FVector A = FFSpace::P(-2.25, Ground(-2.25, -101.35), -101.35); Put(TEXT("oillamp"), A, FRotator(0, 40, 0), .5f); UPointLightComponent* L = NewObject<UPointLightComponent>(this); L->SetupAttachment(RootComponent); L->SetMobility(EComponentMobility::Movable); L->SetIntensityUnits(ELightUnits::Candelas); L->SetLightColor(FLinearColor(1, .50f, .17f)); L->SetIntensity(24); L->SetAttenuationRadius(800); L->SetSourceRadius(2); L->SetVolumetricScatteringIntensity(2); L->RegisterComponent(); L->SetWorldLocation(A + FVector(-6, 6, 24)); Every([this, L](float) { L->SetIntensity(24 + 3 * FMath::Sin(T * 7.3f) + 2 * FMath::Sin(T * 17.1f + 1)); }); }
	Wood = Put(TEXT("rifle")); Wood->SetVisibility(false); Pistol = Put(TEXT("pistol")); Pistol->SetVisibility(false);
	Flame = NewObject<UStaticMeshComponent>(this); Flame->SetStaticMesh(LoadObject<UStaticMesh>(nullptr, TEXT("/Engine/BasicShapes/Sphere.Sphere"))); Flame->SetMaterial(0, Look(TEXT("M_Glow"))); Flame->SetMobility(EComponentMobility::Movable); Flame->SetCollisionEnabled(ECollisionEnabled::NoCollision); Flame->SetupAttachment(Arms->Gun); Flame->RegisterComponent(); Flame->SetRelativeScale3D(FVector(.012f, .012f, .034f)); Flame->SetRelativeLocation(FVector(16.2f, 0, 10)); Flame->SetVisibility(false); Lamp = NewObject<UPointLightComponent>(this); Lamp->SetupAttachment(Flame); Lamp->SetMobility(EComponentMobility::Movable); Lamp->SetIntensityUnits(ELightUnits::Candelas); Lamp->SetLightColor(FLinearColor(1, .55f, .2f)); Lamp->SetIntensity(0); Lamp->SetAttenuationRadius(300); Lamp->RegisterComponent();
	// what light there is in the works: one bulb nobody turned off, and the hole in the roof
	Bulb = NewObject<UPointLightComponent>(this); Bulb->SetupAttachment(RootComponent); Bulb->SetMobility(EComponentMobility::Movable); Bulb->SetIntensityUnits(ELightUnits::Candelas); Bulb->SetLightColor(FLinearColor(1, .46f, .15f)); Bulb->SetIntensity(46); Bulb->SetAttenuationRadius(1100); Bulb->SetSourceRadius(2.5f); Bulb->SetVolumetricScatteringIntensity(1.6f); Bulb->RegisterComponent(); BulbM = NewObject<UStaticMeshComponent>(this); BulbM->SetStaticMesh(LoadObject<UStaticMesh>(nullptr, TEXT("/Engine/BasicShapes/Sphere.Sphere"))); BulbM->SetMaterial(0, Look(TEXT("M_Glow"))); BulbM->SetMobility(EComponentMobility::Movable); BulbM->SetCollisionEnabled(ECollisionEnabled::NoCollision); BulbM->SetCastShadow(false); BulbM->SetupAttachment(Bulb); BulbM->RegisterComponent(); BulbM->SetRelativeScale3D(FVector(.055f));
	Hole = NewObject<USpotLightComponent>(this); Hole->SetupAttachment(RootComponent); Hole->SetMobility(EComponentMobility::Movable); Hole->SetIntensityUnits(ELightUnits::Candelas); Hole->SetLightColor(FLinearColor(1, .74f, .50f)); Hole->SetIntensity(300); Hole->SetAttenuationRadius(1500); Hole->SetOuterConeAngle(31); Hole->SetInnerConeAngle(19); Hole->SetSourceRadius(30); Hole->SetVolumetricScatteringIntensity(5); Hole->RegisterComponent(); { const FVector A = FFSpace::P(-6.6, 8.2, OZ - 3.2), B = FFSpace::P(-9.8, 0, OZ - 6.4); Hole->SetWorldLocationAndRotation(A, (B - A).Rotation()); } Inside(false); Every([this](float) { if (Bulb->IsVisible()) Bulb->SetWorldLocation(FFSpace::P(-8.6 + FMath::Sin(T * 1.7f) * .16, 2.66, OZ - 10.6 + FMath::Sin(T * 1.3f + 1) * .09)); });
	Gloom = [](const FVector& P) { const double X = P.X / 100, Z = P.Y / 100; return Z < OZ + .2 && Z > OZ - 20 && FMath::Abs(X) < 13 ? .14f : Z < -97 && Z > OZ ? .42f : Z > TZ - 1.8 && Z < TZ + 2 && FMath::Abs(X) < 1.5 ? .4f : 1.f; };
	Muster(); M.OnClick = [this] { if (Cool > 0 || !Me->bOn) return; if (Trig) Trig(); else if (bArmed) Fire(); };
	Every([this](float Dt) { OwnBody(Dt); Follow(Dt); Guns(Dt); if (bShelling && (BangT -= Dt) <= 0) { BangT = Rnd(4.5f, 9); /* one at a time, and you can tell where: every second or two until 12-28, 4:05 PM */ const double A = Rnd(0, 6.28f), Q = Rnd(11, 34), X_ = Me->X + FMath::Cos(A) * Q, Z_ = FMath::Clamp(Me->Z - 8 + FMath::Sin(A) * Q, -95.0, -4.0); const float K_ = Rnd(.6f, 1.1f); if (Q < 20) { Sfx(TEXT("incoming"), .55f, FMath::Clamp(float(X_ - Me->X) / 30, -1.f, 1.f)); After(.8f, [this, X_, Z_, K_] { if (bShelling) Boom(X_, Z_, K_); }); } else Boom(X_, Z_, K_); } /* the near ones are heard coming */ });
	Every([this](float Dt) { if (Chance(Dt * 9)) Smoke(FFSpace::P(4.45, 1.55, 32.6), 14, .22f, FLinearColor(.5f, .48f, .45f), 1.6f); });
	// what four hundred pairs of boots do to a field, and what breath does in the cold
	Every([this](float Dt) { if (!bBlown || Want < 50) return; for (int32 i = 0; i < 3; i++) { if (!Chance(Dt * 22)) continue; const AFFHerd::FMan& Q = Ours->Men[R.RandRange(0, Ours->Men.Num() - 1)]; if (Q.bHid || Q.bDead) continue; const double D = FVector2D(Q.X - Me->X, Q.Z - Me->Z).Size(); if (D > 26 || D < 1.6) continue; FFFPuff P; P.P = FFSpace::P(Q.X, Q.Y + .08, Q.Z); P.V = FVector(Rnd(-30, 30), Rnd(20, 90), Rnd(20, 90)); P.S = 16; P.Grow = 60; P.Life = Rnd(.9f, 1.9f); P.A = .16f; P.C = FLinearColor(.16f, .125f, .095f); P.Drag = 1.6f; P.Seed = R.FRand(); P.Roll = Rnd(0, 6.28f); P.Spin = Rnd(-.6f, .6f); Puff(P); } });
	Every([this](float Dt) { for (auto& E : Foes) { if (!E->bRuns || E->bDead) continue; AFFFigure& F = *E->F; const double DX = Me->X + .1 - F.X, DZ = Me->Z - F.Z, L = FMath::Max(.01, FMath::Sqrt(DX * DX + DZ * DZ)); F.Face(Me->X, Me->Z); if (L > 1) { F.X += DX / L * 3.2 * Dt; F.Z += DZ / L * 3.2 * Dt; F.Y = Damp(F.Y, Ground(F.X, F.Z), 10, Dt); } else { E->bDead = true; Sfx(TEXT("shove"), 1.4f); Hurt(false, true); F.Die(); F.Y = Ground(F.X, F.Z); } } });
}

void AFFStage::Inside(bool bLit) { Bulb->SetVisibility(bLit, true); Hole->SetVisibility(bLit); }

void AFFStage::Muster()
{
	USkinnedAsset* Gun = LoadObject<USkeletalMesh>(nullptr, TEXT("/Game/Props/riflefar_sk/riflefar_sk.riflefar_sk")); UMaterialInterface* K = nullptr; // (its own walnut and steel since gun_in.py)
	TArray<FFFBody> A; for (const TCHAR* N : {TEXT("masked_Military_Male_02"), TEXT("muffled_Military_Male_04"), TEXT("soldier_Military_Male_11"), TEXT("soldier_Military_Male_12"), TEXT("soldier_Military_Male_13"), TEXT("soldier_Military_Male_14"), TEXT("soldier_Military_Male_15"), TEXT("soldier_Military_Male_16"), TEXT("soldier_Military_Male_17"), TEXT("soldier_Military_Male_18"), TEXT("soldier_Military_Male_20"), TEXT("soldier_Military_Male_21"), TEXT("soldier_Military_Male_22"), TEXT("soldier_Military_Male_23")}) A.Add(Body(N, {TEXT("MF_Rifle_Jog_Fwd"), TEXT("MF_Unarmed_Jog_Fwd")}));
	TArray<FFFBody> B; for (const TCHAR* N : Theirs7) B.Add(Body(N, {TEXT("MF_Rifle_Jog_Fwd"), TEXT("MF_Unarmed_Jog_Fwd")}));
	Ours = GetWorld()->SpawnActor<AFFHerd>(); Ours->Muster(A, 420, 2, 541, Gun, K); Theirs = GetWorld()->SpawnActor<AFFHerd>(); Theirs->Armed = 1; Theirs->Muster(B, 140, 2, 145, Gun, K); for (AFFHerd::FMan& Q : Theirs->Men) Q.Yaw = 0;
	Ours->Ground = Theirs->Ground = [](double X, double Z) { return Rests(X, Z); }; Ours->Step = [this](AFFHerd& H, float Dt) { HerdStep(H, Dt); }; Theirs->Step = [this](AFFHerd& H, float Dt) { FoeStep(H, Dt); };
}

// a mirror is a window with somebody behind it. The camera stands where you would be standing if the wall were not there, and looks out through the frame
void AFFStage::BuildGlass()
{
	GlassT = NewObject<UTextureRenderTarget2D>(this); GlassT->RenderTargetFormat = RTF_RGBA16f; GlassT->ClearColor = FLinearColor::Black; GlassT->InitAutoFormat(GlassS.X > 40 ? 600 : 400, GlassS.X > 40 ? 716 : 434); GlassT->UpdateResourceImmediate(true);
	Glass = NewObject<USceneCaptureComponent2D>(this); Glass->SetupAttachment(RootComponent); Glass->SetMobility(EComponentMobility::Movable); Glass->TextureTarget = GlassT; Glass->CaptureSource = ESceneCaptureSource::SCS_SceneColorHDR; Glass->bCaptureEveryFrame = false; Glass->bCaptureOnMovement = false; Glass->bAlwaysPersistRenderingState = true; Glass->bUseCustomProjectionMatrix = true; Glass->bUseRayTracingIfEnabled = true;
	FPostProcessSettings& Q = Glass->PostProcessSettings; Q.bOverride_DynamicGlobalIlluminationMethod = true; Q.DynamicGlobalIlluminationMethod = EDynamicGlobalIlluminationMethod::Lumen; Glass->ShowFlags.SetMotionBlur(false); Glass->ShowFlags.SetBloom(false); Glass->ShowFlags.SetLumenReflections(false); Glass->ShowFlags.SetVolumetricFog(false); Glass->ShowFlags.SetAmbientOcclusion(false); Q.bOverride_LumenFinalGatherQuality = true; Q.LumenFinalGatherQuality = .5f; /* a small misted glass shows none of that, and before it the chip needed 19 ms a frame (12-28, 2:56 PM) */ Glass->RegisterComponent();
	const FVector Rt = GlassQ.RotateVector(FVector(1, 0, 0)), Up = GlassQ.RotateVector(FVector(0, 0, 1)), N = GlassQ.RotateVector(FVector(0, 1, 0)); TArray<FVector> P; TArray<FVector2D> UV; TArray<FVector> Nn; for (int32 j = 0; j < 2; j++) for (int32 i = 0; i < 2; i++) { P.Add(GlassAt + Rt * ((i - .5) * GlassS.X) + Up * ((.5 - j) * GlassS.Y)); UV.Add(FVector2D(i, j)); Nn.Add(N); }
	Pane = NewObject<UProceduralMeshComponent>(this); Pane->SetupAttachment(RootComponent); Pane->SetCollisionEnabled(ECollisionEnabled::NoCollision); Pane->RegisterComponent(); Pane->CreateMeshSection_LinearColor(0, P, {0, 1, 3, 0, 3, 2}, Nn, UV, {}, {}, false); Pane->SetCastShadow(false); if (UMaterialInterface* K = Look(TEXT("M_Mirror"))) { UMaterialInstanceDynamic* I = UMaterialInstanceDynamic::Create(K, this); I->SetTextureParameterValue(TEXT("Glass"), GlassT); Pane->SetMaterial(0, I); }
}

UMaterialInstanceDynamic* AFFStage::Mist() const { return ::Cast<UMaterialInstanceDynamic>(Pane->GetMaterial(0)); } // what has settled on the glass

static TAutoConsoleVariable<int32> MirrorHow(TEXT("ff.Mirror"), 1, TEXT("the picture in the glass: 0 every frame, 1 every second frame, 3 none")), MirrorSize(TEXT("ff.MirrorSize"), 100, TEXT("how fine it is, percent of 600x716")), MirrorGlow(TEXT("ff.MirrorGlow"), 1, TEXT("bounced light in it")), MirrorShade(TEXT("ff.MirrorShade"), 1, TEXT("shadows in it"));
void AFFStage::Reflect()
{
	if (!Glass) return; if (bOut) { Glass->DestroyComponent(); Glass = nullptr; Pane->DestroyComponent(); return; }
	const FVector Rt = GlassQ.RotateVector(FVector(1, 0, 0)), Up = GlassQ.RotateVector(FVector(0, 0, 1)), N = GlassQ.RotateVector(FVector(0, 1, 0)), E = Me->EyeAt() - GlassAt; const double D = E | N; if (D < 4 || E.Size() > 520) return;
	{ const double Half = FMath::Atan(FMath::Tan(FMath::DegreesToRadians(double(Me->Cam->FieldOfView)) / 2) * 1.2), Rad = FMath::Asin(FMath::Min(1., GlassS.Size() / 2 / E.Size())); if (FMath::Acos(FMath::Clamp(double(Me->Fwd() | (GlassAt - Me->EyeAt()).GetSafeNormal()), -1., 1.)) > Half + Rad) return; } // a second whole picture of the room, as dear as the first (12-28: 15 ms): only while some of the glass is on the screen
	// and only as often as it is worth: a mirror five metres off, seen along the wall, is a sliver, and the bunk room ran at 38 frames a second for it (12-28, 2:55 PM). By how much of your sight it fills: all of it when you stand before it, every second or sixth picture from further away
	{ const double Fills = GlassS.X * GlassS.Y * D / FMath::Cube(E.Size()); static uint32 Turn = 0; Turn++; const int32 How = MirrorHow.GetValueOnGameThread(); const uint32 Each_ = Fills > .10 ? (How == 1 ? 2 : 1) : Fills > .03 ? 2 : 6; if (Turn % Each_ || How == 3) return; Glass->PostProcessSettings.DynamicGlobalIlluminationMethod = MirrorGlow.GetValueOnGameThread() ? EDynamicGlobalIlluminationMethod::Lumen : EDynamicGlobalIlluminationMethod::None; Glass->ShowFlags.SetDynamicShadows(MirrorShade.GetValueOnGameThread() != 0); const int32 Fine_ = MirrorSize.GetValueOnGameThread(), Gw = (GlassS.X > 40 ? 600 : 400) * Fine_ / 100, Gh = (GlassS.X > 40 ? 716 : 434) * Fine_ / 100; if (GlassT->SizeX != Gw) GlassT->ResizeTarget(Gw, Gh); }
	// out through the frame, off to one side as much as you are
	const FVector Rr = Up ^ N; const double S = Rt | Rr, X = -(E | Rt) * S, Y = -(E | Up), L = X - GlassS.X / 2, R0 = X + GlassS.X / 2, B = Y - GlassS.Y / 2, U = Y + GlassS.Y / 2; FMatrix M(ForceInitToZero); M.M[0][0] = 2 * D / (R0 - L); M.M[1][1] = 2 * D / (U - B); M.M[2][0] = -(R0 + L) / (R0 - L); M.M[2][1] = -(U + B) / (U - B); M.M[2][3] = 1; M.M[3][2] = D + .3;
	Glass->CustomProjectionMatrix = M; Glass->SetWorldLocationAndRotation(GlassAt + E - N * 2 * D, FRotationMatrix::MakeFromXZ(N, Up).ToQuat()); Glass->CaptureScene();
}

// what you see of yourself when you look down, and what you are holding
void AFFStage::OwnBody(float Dt)
{
	{ static TArray<USceneComponent*> On; On.Reset(); if (USceneComponent* Q = Arms ? Arms->GetRootComponent() : nullptr) { Q->GetChildrenComponents(true, On); On.Add(Q); } for (USceneComponent* Q : On) if (UPrimitiveComponent* P = ::Cast<UPrimitiveComponent>(Q); P && P->bReceivesDecals) P->SetReceivesDecals(false); } // what lies on the ground is not painted on his hands: deep in a hole the pool of blood lay over rifle, hand and sleeve in one red (12-28, the film of 9:03 PM)
	AFFHero& M = *Me; if (Dt <= 0 && !M.bSeated) Dt = GetWorld()->GetDeltaSeconds(); /* on his feet, whoever he is: 12-28, the cleaner, the owner, the senator, the planner and the politician all stood still under a head that turned */ const float V = FMath::Sqrt(M.VX * M.VX + M.VZ * M.VZ); const bool bEmpty = M.Hands == 0 && (M.bRun || (bCharge && M.bOn)) && V > 2, bOwn = Arms->Reaching(), bHands = M.Hands > 0 || bEmpty || bOwn;
	if (!bLying) { const float Y = M.Yaw; if (Dt > 0) Self->Ry = Y + PI - FMath::Clamp(FMath::FindDeltaAngleRadians(Self->Ry, Y + PI) * FMath::Exp(-9 * Dt), -.45f, .45f); /* never further behind the head than a neck allows, or he sees his own collar from the side. OwnBody(0): sitting, the body stays as it sits */ const float Bend = .22f + .15f * FMath::Clamp((-M.Pitch - .45f) / .55f, 0.f, 1.f); Self->X = M.X + FMath::Sin(Self->Ry - PI) * Bend; Self->Z = M.Z + FMath::Cos(Self->Ry - PI) * Bend; Self->Y = M.Y + M.Eye - 1.62; if (!M.bSeated) Self->Set(V > 3 ? TEXT("run") : V > .3f ? TEXT("walk") : TEXT("idle"), 9, V > 3 ? V / 3.7f : 1); if (Self->Anim) Self->Anim->RB = V > 3 ? V / 3.7f : V > .3f ? V / 1.5f : 1; }
	/* whoever sits was put there by hand, and comes out up to 5 % taller or shorter: the neck stays fifteen centimetres under the eye, or it lies across the lens (28, 12-28, 11:45 PM) */ if (bLying && M.bSeated && Self->Shown()) { const FVector Nk = Self->Body->GetSocketLocation(Self->Bone(TEXT("Neck"))), Ey = M.EyeAt(); if (const double Up = Nk.Z - Ey.Z + 15; Up > 0 && FVector::Dist2D(Nk, Ey) < 22) Self->Y -= Up * .005; }
	if (bHid != bHands) { bHid = bHands; for (const TCHAR* B : {TEXT("LUpperArm"), TEXT("RUpperArm")}) Self->Hide(B, bHands); }
	if (Twin) { Twin->At(Self->X, Self->Y, Self->Z, Self->Ry); Twin->Rx = Self->Rx; if (Twin->Pose != Self->Pose && !Self->Pose.IsNone()) Twin->Set(Self->Pose, 12); if (Twin->Anim && Self->Anim) { Twin->Anim->TB = Self->Anim->TB; Twin->Anim->RB = Self->Anim->RB; } if (Twin->Shown() != Self->Shown()) Twin->Show(Self->Shown()); Twin->bLook = true; if (!Twin->LookAt) Twin->LookAt = [this] { return Me->EyeAt() + Me->Fwd() * 300; }; Reflect(); }
	Arms->Show(bHands); if (!bHands) { if (Bolt) Bolt->SetVisibility(false); return; } /* (the bolt is not his hand's: it hung in the air) */ Arms->Set(bEmpty ? TEXT("run") : M.Hands == 2 ? TEXT("pistol") : TEXT("idle"), bEmpty ? 99 : 12); if (Arms->Anim) Arms->Anim->RB = bEmpty ? V / 3.6f : 1 + V * .25f;
	// your eyes are where his eyes are, moved over a little so that the rifle is in the way of less
	const FTransform A = Arms->GetActorTransform(); const FVector E = (A.InverseTransformPosition(Arms->Body->GetSocketLocation(Arms->Bone(TEXT("LEye")))) + A.InverseTransformPosition(Arms->Body->GetSocketLocation(Arms->Bone(TEXT("REye"))))) * .5f; const FQuat Q(FVector::UpVector, -HALF_PI); static FVector Was = FVector::ZeroVector; static TWeakObjectPtr<AFFFigure> Whose_; if (Whose_.Get() != Arms) { Whose_ = Arms; Was = FVector::ZeroVector; } /* another life, other eyes: the owner sat for a hundred seconds with the lens in his own neck (12-28) */ Was = Was.IsZero() || FVector::Dist(Was, E) > 30 ? E : FMath::Lerp(Was, E, 1 - FMath::Exp(-5 * (Dt > 0 ? Dt : GetWorld()->GetDeltaSeconds())));
	// A rifle lies the way you carry one you mean to use: its muzzle where you look, both hands on it, and with the right button its sights before your eye. As it was recorded it pointed thirty degrees past everybody it hit (12-28)
	// Until 12-28, 12:45 PM the whole body went out with it, and his own collar stood in the corner of the picture: the body stays behind the eye now, and only the arms reach
	static bool bHad = false; static float Rise = 1, Low_ = 0; static FVector Mine[2]; const bool bGun = M.Hands == 1 && Arms->Gun && Arms->Gun->IsVisible(); M.Zoom = Damp(M.Zoom, bGun && M.bOn && M.Key(TEXT("RightMouseButton")) ? 1 : 0, 11, Dt); auto Free_ = [this](int32 I) { return Arms->Anim && (Arms->Anim->Hand[I].Want <= 0 || Arms->Anim->Hand[I].To.Equals(Mine[I], .01)); };
	const float Work = Cool > 0 && Cool < .75f ? 1 - Cool / .75f : 0, Turned = FMath::SmoothStep(.20f, .30f, Work) * (1 - FMath::SmoothStep(.70f, .80f, Work)), Back = Work > .28f && Work < .72f ? FMath::Sin((Work - .28f) / .44f * PI) : 0; /* the handle up, the bolt back and home, the handle down */
	if (bGun)
	{
		if (!bHad) { bHad = true; Rise = 0; Low_ = 0; } Rise = FMath::Min(1.f, Rise + Dt / .38f); Low_ = Damp(Low_, V > 3.4f && Cool <= 0 ? 1 : 0, 6, Dt); const float Up_ = FMath::SmoothStep(0.f, 1.f, M.Zoom) * (1 - FMath::SmoothStep(.02f, .20f, Work) * (1 - FMath::SmoothStep(.74f, 1.f, Work))) /* down from the eye while the bolt is worked: at the eye that hand was the whole picture (12-28, 1:29 PM) */, Dn_ = Low_ * (1 - Up_), In_ = 1 - FMath::SmoothStep(0.f, 1.f, Rise);
		FTransform G(FQuat::Slerp(FRotator(1.4f - 3 * Dn_ - 22 * In_, -2.4f - 6 * Dn_, 4 + 5 * Dn_).Quaternion(), FRotator(.5f, 0, 0).Quaternion(), Up_), FMath::Lerp(FVector(62 - 3 * Dn_, 11.5f - 2 * Dn_, -17.5f - 2 * Dn_ - 26 * In_), FVector(40, 0, -8.3f), Up_));
		// with earth right before him the muzzle goes up and comes back: at the foot of a steep hole his left hand and half the barrel were inside the mud (12-28, the film, 121 s)
		{ static float Over_ = 0; float Ov = 0; if (M.Ground) { const FVector Ey = M.EyeAt(); for (float d = .55f; d < .2f + 1.15f * FMath::Cos(M.Pitch); d += .1f) { const double Hg = double(M.Ground(M.X - FMath::Sin(M.Yaw) * d, M.Z - FMath::Cos(M.Yaw) * d)) * 100 + 9 - Ey.Z; Ov = FMath::Max(Ov, float(FMath::Atan2(Hg + 18 * FMath::Cos(M.Pitch), d * 100. - 28)) - M.Pitch); } } Over_ = Damp(Over_, FMath::Clamp(Ov, 0.f, .85f), 9, Dt); if (const float Ov_ = Over_ * (1 - Up_); Ov_ > .004f) { const FVector P0 = G.TransformPosition(FVector(-34, 0, -.3)); G = G * FTransform(-P0) * FTransform(FRotator(FMath::RadiansToDegrees(Ov_), 0, 0)) * FTransform(P0 + FVector(-9 * Ov_, 0, 0)); } }
		Arms->SetActorRelativeRotation(Q); Arms->SetActorRelativeLocation(-Q.RotateVector(Was) + FVector(-5, 0, -6)); Arms->bGunAt = true; Arms->GunAt = G.GetRelativeTransform(Arms->GetRootComponent()->GetRelativeTransform()); Arms->Gun->SetRelativeTransform(Arms->GunAt);
		// the left goes round the wood under the barrel; the right lies behind the trigger, and after each shot it works the bolt
		const float Go_ = FMath::SmoothStep(0.f, .18f, Work) * (1 - FMath::SmoothStep(.82f, 1.f, Work)); const double Ar = FMath::DegreesToRadians(-40.5 + 62 * Turned); const FVector Ball(-22.5 - 7.8 * Back, 4.47 * FMath::Cos(Ar), 5.07 + 4.47 * FMath::Sin(Ar)), At_[2] = {FVector(15, -.6, 3.9), FMath::Lerp(FVector(-34, 0, -.3), Ball, double(Go_))}, F_[2] = {FVector(.62, .77, .10), FMath::Lerp(FVector(.78, -.05, -.62), FVector(.25, -.85, .30), double(Go_))}, N_[2] = {FVector(0, .12, 1), FMath::Lerp(FVector(0, -1, 0), FVector(-.75, -.10, -.65), double(Go_))};
		for (int32 I : {0, 1}) if (Free_(I)) { Mine[I] = G.TransformPosition(At_[I]); Arms->Reach(I, Mine[I], G.TransformVectorNoScale(F_[I]), G.TransformVectorNoScale(N_[I]), I ? .85f - .30f * Go_ : .8f, true, 60); }
		static const bool bSay_ = FParse::Param(FCommandLine::Get(), TEXT("FFGrip")); static float Told_ = 0; if (bSay_ && (Told_ -= Dt) < 0) { Told_ = 1; const FTransform Rg = M.Rig->GetComponentTransform(); FString S_; for (const TCHAR* B : {TEXT("Neck"), TEXT("Head"), TEXT("LUpperArm"), TEXT("LForeArm"), TEXT("LHand"), TEXT("RUpperArm"), TEXT("RForeArm"), TEXT("RHand")}) { const FVector L_ = Rg.InverseTransformPosition(Arms->Body->GetSocketLocation(Arms->Bone(B))); S_ += FString::Printf(TEXT(" %s %.0f,%.0f,%.0f"), B, L_.X, L_.Y, L_.Z); } const FTransform Gr = Arms->Gun->GetComponentTransform().GetRelativeTransform(Rg); UE_LOG(LogTemp, Display, TEXT("541| gun at %s, points %s, up at his eye %.2f;%s"), *Gr.GetLocation().ToCompactString(), *Gr.Rotator().ToCompactString(), M.Zoom, *S_); }
	}
	else if (bHad) { bHad = false; Arms->bGunAt = false; for (int32 I : {0, 1}) if (Free_(I)) Arms->Let(I); }
	if (!bGun) { Arms->SetActorRelativeRotation(Q); Arms->SetActorRelativeLocation(-Q.RotateVector(Was) + (bEmpty ? FVector(9, 0, 7) : M.Hands == 2 ? FVector(4, 5, -7) : FVector(-5, 0, -6))); }
	if (Bolt) { const FQuat R_ = FRotator(0, 0, -62 * Turned).Quaternion(); const FVector Ax(0, 0, 5.07); Bolt->SetVisibility(M.Hands == 1); Bolt->SetRelativeLocationAndRotation(Ax - R_.RotateVector(Ax) + FVector(-7.8f * Back - (bStuck ? 4.6f : 0), 0, 0), R_); }
}

// ================================================================ the one who plays it when nobody is watching
void AFFStage::Robot(float Dt)
{
	AFFHero& M = *Me; RobotT += Dt; M.RobotX = FMath::Sin(RobotT * .5f) * 1.1f; if (Route.Num() && !M.bRun && !M.bSeated && M.bOn) { const FVector2D D(Route[0].X - M.X, Route[0].Y - M.Z); if (D.Size() < .45) Route.RemoveAt(0); else M.WantYaw = M.Yaw + FMath::FindDeltaAngleRadians(M.Yaw, float(FMath::Atan2(-D.X, -D.Y))); } M.bGo = Route.Num() > 0;
	if (!M.bOn || (!bArmed && !Trig)) return; FFFoe* B = nullptr; float Bd = 30; for (auto& E : Foes) { if (E->bDead || !E->F->Shown() || E->F->Pose == "cower" || (!E->bRuns && M.Z > -97)) continue; const float D = FVector2D(E->F->X - M.X, E->F->Z - M.Z).Size(); if (D < Bd) { Bd = D; B = E.Get(); } } if (B) { M.Look(FFSpace::P(B->F->X, B->F->Y + 1.3, B->F->Z)); if (!B->bRuns && Bd < 17 && !bStuck) M.bGo = false; /* with a jammed rifle he goes on: he stood at the edge of their trench for three minutes and pulled a dead trigger (12-28, 7:55 PM) */ } if (Cool <= 0 && FMath::Fmod(RobotT, .75f) < Dt && (!B || Bd < 17)) if (M.OnClick) M.OnClick();
}

// ================================================================ the opening
static constexpr int32 CROWD = 34; /* 420 until 12-28, 4:05 PM: "nothing makes sense graphics wise bro" */ int32 FFDown(); void FFMoment(int32 Down, float At); // FFStage.cpp, FFKeep.cpp
FFBeat FFNight(AFFStage* S, FString N); // FFNight.cpp: the short, the shots over the river
FFBeat AFFStage::Opening()
{
	if (FString Sh; FParse::Value(FCommandLine::Get(), TEXT("FFShort="), Sh)) { Self->Show(false); Arms->Show(false); co_await FFNight(this, Sh); co_return; }
	AFFHero& M = *Me; if (Round(TEXT("Set")) > 0 || FParse::Param(FCommandLine::Get(), TEXT("FFAgain"))) { Again = 1 + FCString::Atoi(*Past().FindRef(TEXT("again"))); From = -60; W->White = 1; Go(.7f, [this](float K) { W->White = 1 - K; }); Call(TEXT("Clock"), Again > 1 ? TEXT("Five thirty-six. Same mud.") : TEXT("Five thirty-six. You know this mud.")); } // the same morning, and this time you know where he is
	if (From > 900 && FFUntitled() && !M.bRobot && !FParse::Param(FCommandLine::Get(), TEXT("FFStraight"))) { TSharedRef<bool> bGo = MakeShared<bool>(false); co_await Title(bGo); if (!*bGo) co_return; co_await C.Wait(.4f); }
	if (!Again) { FFMoment(FFDown(), From); TSharedRef<int32> N = MakeShared<int32>(0); static const float At_[] = {58, 8, -1.2f, -45, -84, -106}; while (*N < 6 && At_[*N] >= From) (*N)++; Every([this, N](float) { if (*N < 6 && bOut && Me->Z < At_[*N]) FFMoment(FFDown(), At_[(*N)++]); }); } // where it opens tomorrow
	if (From > 900) co_await Wake();
	else { bLying = false; Zip(1.92f); bZipped = bBlown = bOut = true; Want = CROWD; M.X = 0; M.Z = From; M.Y = Ground(0, From); M.Lid = 0; W->Black = 0; Self->Show(true); if (From > 6) for (AFFHerd::FMan& Q : Ours->Men) if (Q.I < CROWD) { Q.bHid = false; Q.Lx = Rnd(-1, 1); Q.Z = From + Rnd(-64, 50); const int32 K = Q.I % 50; if (Q.Z < 3) { Q.bHid = true; continue; } Q.X = K < 31 ? Q.Lx * 4.1 : Q.Lx * 14; Q.Y = Ground(Q.X, Q.Z); Ours->Hold(Q, true); Ours->Pace(Q, Q.Sp * 1.28f); } else {} else for (AFFHerd::FMan& Q : Ours->Men) if (Q.I < 12 && From > -88) { Q.bHid = false; Q.Lx = Rnd(-1, 1); Q.Z = From + Rnd(-40, 30); Q.X = Q.Lx * 19; Q.Y = Ground(Q.X, Q.Z); Ours->Hold(Q, true); } }
	co_await RunFirst(); co_await RunGuns(); co_await Trench(); co_await Works(); if (Again) co_return; co_await Dud(); co_await TheEnd();
}

// three men and a boy, on the canvas
FFBeat AFFStage::Talk()
{
	auto Line = [](AFFStage* S, int32 I, const TCHAR* Text, const TCHAR* Pose) -> FFBeat { co_await S->C.Until([S] { return S->T > S->Busy || S->bBlown; }); if (S->bBlown) co_return; if (Pose) S->Sq[I]->Set(Pose); co_await S->Say(Mates[I].First, Text, 0, S->Sq[I]); if (!S->bBlown) S->Sq[I]->Set(TEXT("idle")); co_await S->C.Sleep(S->Rnd(.25f, .7f)); };
	co_await C.Sleep(1.2f); co_await Line(this, JORY, TEXT("What do they make in there, anyway?"), TEXT("point")); co_await Line(this, CORIN, TEXT("Works Number Four. Whatever that is that keeps landing on us."), nullptr); co_await Line(this, PAVO, TEXT("So if we take it, it stops."), TEXT("plead")); co_await Line(this, CORIN, TEXT("If we take it, it goes the other way. That’s called winning."), TEXT("orate")); co_await C.Sleep(3); bTalked = true; // (seven more lines until 12-28, 4:05 PM: "so many voices going on bro")
}

// ---- on your feet: you can walk, look and leave from the first second, and they go on talking outside whatever you do ----
FFBeat AFFStage::Wake()
{
	AFFHero& M = *Me; struct FSpot { int32 I; double X, Z; float Ry; }; static const FSpot Spots[] = {{CORIN, -.62, -5.1, .9f}, {JORY, .30, -4.6, -1.f}, {PAVO, 1.15, -5.5, -1.7f}, {MILO, -1.45, -5.9, 1.2f}}; for (const FSpot& S : Spots) { AFFFigure* F = Sq[S.I]; F->At(S.X, Ground(S.X, TZ + S.Z), TZ + S.Z, S.Ry); F->bHold = true; F->Show(true); }
	auto Tell = [this](const FString& S, float Sec = 0) { const float L = Sec > 0 ? Sec : S.Len() * .055f + 1.3f; Busy = T + L; return Say(TEXT(""), S, L); };
	Loop(TEXT("room"), .3f); Loop(TEXT("wind"), .25f); Want = 6; for (AActor* A : Tagged(TEXT("blanket"))) A->SetActorHiddenInGame(true); Put(TEXT("blanketup"), FFSpace::P(0, GY, TZ)); bLying = false;
	M.X = .06; M.Y = GY; M.Z = TZ + .30; M.Yaw = M.WantYaw = -.10f; M.Pitch = M.WantPitch = -.06f; M.Tilt = 0; M.Eye = 1.25f; M.Fov = 70; M.Lid = 0; M.LidWant = -1; M.bLimYaw = false; M.Ground = [](float, float) { return float(GY); }; M.bBounds = true; M.X0 = -.40f; M.X1 = .40f; M.Z0 = TZ - TL + .34; M.Z1 = TZ + 1.15; M.Speed = 1.9f; M.Block(.27f, TZ + .95f, .42f, .46f, 2); M.bSeated = false; M.bOn = true; Self->Show(true); Self->Rx = 0; Self->Set(TEXT("idle"), 30); Go(.8f, [this](float K) { W->Black = 1 - K; Me->Eye = Mix(1.25f, 1.62f, K); }); C.Run(Talk()); After(1.2f, [this] { if (!bBlown) Hint(TEXT("W A S D to walk.  Tab to jump in time"), 6); });
	// everything you own
	TSharedRef<int32> Strap_ = MakeShared<int32>(0); auto See = [this, Tell](FVector P, const TCHAR* L, TArray<FString> S, TSharedPtr<int32> K0 = nullptr) { TSharedRef<int32> K = K0 ? K0.ToSharedRef() : MakeShared<int32>(0); const FString Lb(L); Me->Item([P] { return P; }, [Lb] { return Lb; }, [Tell, S, K, this] { C.Run(Tell(S[FMath::Min((*K)++, S.Num() - 1)])); }, 1.75f); };
	See(At(.28, .47, .93), TEXT("Your alarm clock"), {TEXT("There is a clean ring where it stood. You sold it for cigarettes."), TEXT("You don’t smoke.")}); See(At(-.30, 1.88, .95), TEXT("Your uniform"), {TEXT("It is at the laundry. READY THURSDAY."), TEXT("It is Tuesday.")}); See(At(-.78, 1.30, .72), TEXT("Your rifle"), {TEXT("REPOSSESSED. You were ₥900 behind on it."), TEXT("You have paid for the strap.")}, Strap_);
	if (M.bHands) { Go(1.3f, [this](float V) { Me->Fov = Mix(70, 48, V); }); After(13.6f, [this] { if (!bZipped) Go(1.f, [this](float V) { Me->Fov = Mix(48, 70, V); }); }); } // the film: nearer to the few things there are
	if (M.bRobot) C.Run(Tour());
	// the zip: a tap, or just walk at it. One pull, and it goes the whole way by itself (12-28: "I can't press my long-pressure button")
	auto Pull = [this](float Dt) { if (bZipped) return; const float H0 = ZipH, H = FMath::Min(1.92f, H0 + Dt * 1.45f); if ((ZipS -= H - H0) < 0) { ZipS = .030f; static const TCHAR* Z[] = {TEXT("zip_a"), TEXT("zip_b"), TEXT("zip_c"), TEXT("zip_d")}; Sfx(Z[FMath::Clamp(int32(H / 1.92f * 4), 0, 3)]); } Zip(H); if (H > 1.88f) bZipped = true; };
	TSharedRef<bool> Off = MakeShared<bool>(false); M.Item([this] { return At(0, Cl(ZipH, .75f, 1.45f), -TL); }, [] { return FString(TEXT("Unzip")); }, nullptr, 2.4f, .10f, [Off](float) { *Off = true; }); Every([this, Pull, Off](float Dt) { if (bOut || bZipped) return; if (Me->bOn && Me->Key(TEXT("W")) && Me->Z < TZ - TL + .60 && FMath::Cos(Me->Yaw) > .55f) *Off = true; if (*Off) Pull(Dt); });
	if (M.bHands) See(At(-.78, 1.30, .72), TEXT("Your rifle"), {TEXT("REPOSSESSED. You were ₥900 behind on it."), TEXT("You have paid for the strap.")}, Strap_); // the film's player goes round by the clock: a fourth place in his round, or he turns back to the bed for a second and then to the strap again (12-28)
	// the whistle: when he starts on the zip, or when they have run out of things to say
	co_await C.UntilOr([this] { return ZipH > .25f || bTalked; }, 40); bBlown = true; W->LineT = 0; Sfx(TEXT("whistle")); if (!bZipped) Goal(TEXT("Get out of the tent.")); Hush(TEXT("room")); for (const FSpot& S : Spots) { AFFFigure* F = Sq[S.I]; F->bLook = false; TSharedRef<float> Dl = MakeShared<float>(Rnd(.1f, .5f)); Every([this, F, Dl](float Dt) { if (bOut || (*Dl -= Dt) > 0 || !F->Shown()) return; F->Set(TEXT("charge")); F->Face(F->X * .8, F->Z - 3, Dt); F->Z -= 4.6 * Dt; F->Y = Ground(F->X, F->Z); if (F->Z < TZ - 46) F->Show(false); }); }
	Want = CROWD; C.Run(Shoulder()); co_await C.UntilOr([this] { return bZipped; }, 11); if (!bZipped) { const float H = ZipH; co_await C.Tween(.6f, [this, H](float K) { Zip(Mix(H, 1.92f, K)); if (Chance(.5f)) Sfx(TEXT("zip_b")); }); ZipH = 1.92f; bZipped = true; }
	M.Drop(); if (M.bHands) M.Fov = 70; M.Speed = 3.2f; M.X0 = -.34f; M.X1 = .34f; M.Z0 = TZ - 5; if (M.bRobot || M.bHands) Route = {FVector2D(0, TZ - TL - 1.5)}; co_await C.UntilOr([this] { return Me->Z < TZ - TL - .30; }, 7); if (M.Z > TZ - TL - .3) { Sfx(TEXT("shove")); const double A0 = M.Z; co_await C.Tween(.5f, [this, A0](float K) { Me->Z = FMath::Min(Me->Z, FMath::Lerp(A0, TZ - TL - .5, double(K))); }); } Route.Reset();
}

// what somebody would look at first, for when nobody is playing
FFBeat AFFStage::Tour()
{
	co_await C.Sleep(.5f); for (const FVector& P : {FVector(-.98, .47, -.05), FVector(-.78, 1.30, .72), FVector(.28, .47, .93), FVector(-.30, 1.88, .95)}) { if (bBlown) break; Turn(At(P.X, P.Y, P.Z), .7f); co_await C.UntilOr([this] { return bBlown; }, P.X < -.9 ? 1.6f : 3.4f); }
	Turn(At(0, 1.2, -TL), .6f); co_await C.Sleep(.7f); Route = {FVector2D(0, TZ - .55)}; co_await C.UntilOr([this] { return !Route.Num() || bZipped; }, 3); Route.Reset(); Every([this](float) { if (!bZipped && !bOut) Me->Look(At(0, Cl(ZipH, .75f, 1.45f), -TL)); });
}

FFBeat AFFStage::Shoulder() { co_await C.Sleep(2.2f); if (bOut) co_return; Sfx(TEXT("flap"), 1.4f); Sfx(TEXT("shove"), .9f, -.7f); Me->Shake = FMath::Max(Me->Shake, .45f); }

// ---- and you are running ----
FFBeat AFFStage::RunFirst()
{
	AFFHero& M = *Me; const double Z0 = M.Z; auto Skip = [Z0](double Z) { return Z0 < Z; }; bOut = true; bLying = false; M.Drop(); M.Ground = [](float X, float Z) { return float(FFLand::Run(X, Z)); }; M.bBounds = false; M.Speed = 4.0f; M.Fast = 1.45f; M.Stride = 2.5f; Goal(FString());
	M.OnStep = [this](bool, float V) { const double L = FFWater(Me->X, Me->Z); if (L - Ground(Me->X, Me->Z) < .05) return; const FVector D = Me->Fwd(); Drops(FFSpace::P(Me->X, L + .03, Me->Z) + FVector(D.X, D.Y, 0) * 55, 9 + int32(V * 3), FLinearColor(.30f, .27f, .23f)); Sfx(TEXT("slosh"), .22f); }; // through a pool: it splashes
	Going = Skip(2.5) ? 3 : 0; if (Going) bMeet = true; Every([this](float Dt) { AFFHero& M = *Me; if (M.Z < -91.5 || !bCharge) { M.Carry = 0; if (M.Z < -91.5 && M.Z > -96) { M.X0 = -26; M.X1 = 26; M.Z0 = OZ - 8.9; M.Z1 = 2.3f; } return; } const double Z = M.Z; const float B = Going >= 3 ? 26 : Z > 3 ? 4.5f : 8.6f; M.bBounds = true; M.X0 = -B; M.X1 = B; M.Z0 = -400; M.Z1 = Going >= 3 ? -.42f : 400; const float V = FMath::Sqrt(M.VX * M.VX + M.VZ * M.VZ); M.Fov = Damp(M.Fov, V > 5 ? 77 : 72, 3, Dt); 
		// the crowd takes you along as far as the edge of our trench, and in. After that it is up to you
		M.Carry = (Want < 50 || Going ? 0 : Z > 44 ? 3.0f : Z > 12 ? 2.5f : Z > 2.5 ? 2.7f : 0) * Push; });
	// shoved
	static const double Way[] = {2.6, -1.9, -3.4, 3.6, -2.7, 1.9, 3.1}; for (int32 i = 0; i < 7; i++) { AFFFigure* F = Sq[i]; const bool bLong = i == CORIN || i == JORY || i == PAVO || i == MILO; const double X = M.X * (Going ? 1 : 0) + Way[i] * (Going ? 2 : 1), Z = M.Z - (Going ? 6 + i : bLong ? 10 + i : 4.5 + i * .5); F->Show(true); F->bHold = false; F->At(X, Ground(X, Z), Z, PI); F->Set(TEXT("charge"), 20); } bCharge = true; Sfx(TEXT("shove"), 1.2f, .5f); Sfx(TEXT("gasp"), .6f); M.bRun = false; M.bSeated = false; M.bOn = true; M.VX = -2.6f; M.VZ = -2; M.Shake = .5f; if (M.bRobot || M.bHands) { Route.Reset(); for (const FVector2D& Q : {FVector2D(0, 52), FVector2D(.4, 38), FVector2D(-.6, 24), FVector2D(0, 10), FVector2D(-.8, 1.4)}) if (Q.Y < M.Z - 1) Route.Add(Q); } if (!Again && From > 20) { if (W->Who.IsEmpty()) W->LineT = FMath::Min(W->LineT, .3f); /* what you read in the tent stays in the tent */ Goal(TEXT("Run with the others.")); } if (Again) Goal(TEXT("Bram."), TEXT("He gets as far as the wire. He turns round to say something.")); if (!Again) After(1.1f, [this] { C.Run(Card(TEXT("Somewhere, some morning or other"), Name, TEXT("22. Soldier. ₥900 behind on a rifle."), 3.6f)); });
	// the washing
	if (!Skip(WL + .55))
	{
		// you go under it: a third of a second of cloth, and it stays on its line. It clung to his face for more than a second, running, and that is a blindfold and no joke (12-28, 6:54 AM)
		co_await C.Until([this] { return Me->Z < WL + .55; }); UStaticMeshComponent* V = Put(TEXT("veil"), FVector(46, 0, 4), FRotator(0, 90, 0), 1, M.Cam); V->SetCastShadow(false); const TArray<AActor*> Sh = Tagged(TEXT("sheet")); for (AActor* A : Sh) A->SetActorHiddenInGame(true); Sfx(TEXT("sheet"), 1.2f);
		co_await C.Tween(.34f, [V](float K) { V->SetRelativeLocationAndRotation(FVector(46 - 8 * K, 7 * K, 4 + 104 * K * K), FRotator(0, 90, 24 * K)); }); V->DestroyComponent(); co_await C.Sleep(.5f); for (AActor* A : Sh) if (IsValid(A)) A->SetActorHiddenInGame(false);
	}
	if (!Skip(14)) { co_await C.Until([this] { return Me->Z < 14; }); Call(TEXT("Chaplain"), TEXT("Go with— where are your trousers?"), 0, Posts[1]); }
	co_await C.Until([this] { return Me->Z < 5; }); Loop(TEXT("guns"), .8f); Loop(TEXT("wind"), .35f); bShelling = true; if (Skip(2.5)) co_return;
	// ---- down in our own trench, with everybody else, waiting to be told ----
	co_await C.Until([this] { return Me->Z < 2.5; }); Going = 1; Hush(TEXT("feet")); Goal(FString()); Route.Reset(); co_await C.UntilOr([this] { return Me->Y < -1.8; }, 2); Sfx(TEXT("thud"), .8f); Sfx(TEXT("gasp"), .5f); M.Shake = .5f; M.Speed = 3.0f; if (M.bRobot || M.bHands) Route = {FVector2D(-1.9, 1.55)}; Goal(TEXT("Wait for the whistle."), TEXT("This trench is ours. Theirs is a hundred metres on."));
	auto Near = [this](double Off) { const double X = Me->X + Off; Boom(X, -4.6, .75f, false); for (int32 i = 0; i < 5; i++) Bits(FFSpace::P(Me->X + Rnd(-1.6f, 1.6f), .35, Rnd(0, .4f)), 5, .6f, .7f, false); Me->Shake = FMath::Max(Me->Shake, .6f); }; // and some of it comes down on you
	co_await C.Sleep(1.5f); Near(3.5); co_await C.Sleep(3.2f); // nobody says anything. It is the longest wait of the morning
	// ---- the whistle ----
	Sfx(TEXT("whistle"), 1.1f); Going = 2; bMeet = bGuns = true; Goal(TEXT("Up the ladder."), TEXT("It is by the lamp."));
	C.Run([](AFFStage* S, AFFFigure* F) -> FFBeat { F->bHold = true; co_await S->C.Sleep(.7f); const double AX = F->X, AZ = F->Z; F->Set(TEXT("charge"), 9); F->Face(-2.98, -6); co_await S->C.Tween(1.6f, [S, F, AX, AZ](float K) { F->X = FMath::Lerp(AX, -2.98, double(Cl(K * 4))); F->Z = K < .55f ? FMath::Lerp(AZ, .56, double(Cl(K * 4))) : FMath::Lerp(.56, -1.0, double((K - .55f) / .45f)); F->Y = FMath::Lerp(FFLand::Floor0, S->Ground(-2.98, -1), double(Cl(K * 1.45f))); }, false); co_await S->C.Tween(.9f, [S, F](float K) { F->X = FMath::Lerp(-2.98, -1.5, double(K)); F->Z = FMath::Lerp(-1.0, -4.3, double(K)); F->Y = S->Ground(F->X, F->Z); }, false); F->Set(TEXT("orate"), 7); F->LookAt = [S] { return S->Me->EyeAt(); }; F->bLook = true; for (; F->bAlive && S->Me->Z > -9;) { F->Face(-2.98, -.8, .02f); co_await S->C.Sleep(.02f); } }(this, Sq[CORIN]));
	TSharedRef<bool> bUp = MakeShared<bool>(false); const int32 It = M.Item([] { return FFSpace::P(-2.98, -.55, .5); }, [] { return FString(TEXT("Climb")); }, [bUp] { *bUp = true; }, 2.3f, .22f), At_ = Every([this, bUp](float) { if (Me->bOn && FMath::Abs(Me->X + 2.98) < .6 && Me->Z < 1.3 && (Me->Key(TEXT("W")) || Me->Key(TEXT("Up")) || Me->bRobot) && FMath::Cos(Me->Yaw) > .4) *bUp = true; }); if (M.bRobot || M.bHands) After(1.8f, [this] { Route = {FVector2D(-2.98, 1.5), FVector2D(-2.98, .8)}; });
	co_await C.Until([bUp] { return *bUp; }); M.Forget(It); Stop(At_); Route.Reset(); M.bOn = false; M.bSeated = true; M.VX = M.VZ = 0; Goal(FString()); Turn(FFSpace::P(-2.98, .9, -4), .35f); { const double AX = M.X, AY = M.Y, AZ = M.Z; co_await C.Tween(.3f, [this, AX, AY, AZ](float K) { Me->X = FMath::Lerp(AX, -2.98, double(K)); Me->Y = FMath::Lerp(AY, FFLand::Floor0, double(K)); Me->Z = FMath::Lerp(AZ, 1.02, double(K)); }); }
	for (int32 i = 0; i < 4; i++) { const int32 H = i % 2; const float Sd = H ? 1 : -1; const double AY = M.Y, AZ = M.Z; Sfx(TEXT("step_hard"), .5f); if (i % 2) Sfx(TEXT("pant"), .3f); co_await C.Tween(.31f, [this, H, Sd, AY, AZ](float K) { Grip(H, FVector(41, 15 * Sd, 13 - 34 * K), FVector(.8, 0, .6), FVector(.5, 0, -.8), .85f, true, 22); Me->Y = AY + .49 * K; Me->Z = AZ - .10 * K; Me->Tilt = Sd * .035f * FMath::Sin(K * PI); }); }
	{ const double AY = M.Y, AZ = M.Z, BY = Ground(-2.98, -.8); Sfx(TEXT("gasp"), .5f); co_await C.Tween(.5f, [this, AY, AZ, BY](float K) { Me->Y = FMath::Lerp(AY, BY, double(Cl(K * 1.4f))); Me->Z = FMath::Lerp(AZ, -.8, double(K)); Me->WantPitch = -.03f * K; }); } Ungrip(); M.Hands = 0; M.Tilt = 0; M.bSeated = false; M.bOn = true; M.Speed = 4.0f; Going = 3;
}

// ---- the man with something in his hand ----
FFBeat FFStillThere(AFFStage* S, TSharedRef<bool> bGone); void FFEnough(AFFStage* S); FFBeat FFEmil(AFFStage* S); // FFFight.cpp
FFBeat AFFStage::Works()
{
	AFFHero& M = *Me; C.Run([](AFFStage* S) -> FFBeat { co_await S->C.Until([S] { return S->Me->Z < OZ - .6; }); S->Me->PupilWant = 1.5f; S->Hush(TEXT("wind")); S->Loop(TEXT("room"), .9f); S->Goal(FString()); }(this)); if (!Again) { co_await FFEmil(this); co_return; } // the first time he is one of theirs, and he shoots first
	// the same second, again. By now you know who it is: a shell filler, a soldier until six. He does what he did, he fires first; and then it is your turn, and there is time
	const bool bHis = FPackageName::DoesPackageExist(TEXT("/Game/People/enemy_Emil/enemy_Emil")); AFFFigure* V = Fig(bHis ? TEXT("enemy_Emil") : TEXT("enemy_Military_Male_05"), -9.3, OZ - 10.95, 0, TEXT("level"), true); V->Y = 0; V->Tired = .4f; V->bHold = true; AFFHerd::Dye(V->Body, FLinearColor(.084f, .109f, .174f)); Bandage(V); V->Show(false);
	co_await C.Until([this] { return Me->Z < OZ - 3.0 && FVector2D(Me->X + 11.7, Me->Z - OZ + 9).Size() < 6; }); FFEnough(this); Goal(FString()); Music(nullptr); V->Show(true); V->LookAt = [this] { return Me->EyeAt(); }; V->bLook = true; V->bWake = true;
	co_await C.UntilOr([this, V, St = 0.f]() mutable { const float Dt = FMath::Min(.05f, GetWorld()->GetDeltaSeconds()); const FVector2D D(-11.62 - V->X, OZ - 9.55 - V->Z); const double L = D.Size(), Vv = 2.6 * Dt; if ((St -= Dt) < 0) { St = .36f; Sfx(TEXT("step_hard"), .7f); } if (L <= Vv) return true; V->X += D.X / L * Vv; V->Z += D.Y / L * Vv; V->Face(V->X + D.X, V->Z + D.Y, Dt * 2); return false; }, 4);
	Turn(FFSpace::P(V->X, 1.42, V->Z), .5f); const int32 Eyes = Every([this, V](float Dt) { if (V->bAlive) V->Face(Me->X, Me->Z, Dt * 3); }); co_await C.Sleep(.85f); { const FVector Mz = V->Gun->GetComponentTransform().TransformPosition(FVector(62, 0, 5.6)), To = (Me->EyeAt() - Mz).GetSafeNormal(), Sd(To.Y, -To.X, 0); V->Once(TEXT("MM_Rifle_Fire"), 1); Flash(Mz, FLinearColor(1, .62f, .24f), 210, 1100, .06f); Sfx(TEXT("shot"), 1.1f); Sfx(TEXT("snap"), .9f); M.Shake = FMath::Max(M.Shake, .6f); { const FVector At = FFSpace::P(M.X + 1.0, 1.7, M.Z + .7); Bits(At, 9, 2, 2, false); for (int32 i = FMath::Max(0, Bitten.Num() - 9); i < Bitten.Num(); i++) { Bitten[i].S = Rnd(.004f, .014f); Bitten[i].P = At + (Bitten[i].P - At) * .15f; } } { FFFPuff Q; Q.P = Mz + To * 9; Q.S = Rnd(19, 27); Q.Grow = 90; Q.Life = .06f; Q.A = 1; Q.Glow = Rnd(24, 32); Q.Seed = -Rnd(.08f, .96f); Q.Roll = Rnd(0, 6.28f); Puff(Q); } for (int32 i = 0; i < 7; i++) { FFFPuff Q; Q.P = Mz + To * i * 4 + Sd * Rnd(-2, 2); Q.V = To * Rnd(40, 220) + Sd * Rnd(-60, 60) + FVector(0, 0, Rnd(-8, 34)); Q.S = 2.5f + i * .6f; Q.Grow = Rnd(34, 70); Q.Life = Rnd(.5f, 1.1f); Q.A = .09f; Q.C = FLinearColor(.21f, .205f, .195f); Q.Drag = 3; Q.Seed = R.FRand(); Q.Roll = Rnd(0, 6.28f); Puff(Q); } }
	co_await C.Sleep(.35f); if (M.Hands != 1) { bStuck = false; Hold(1); } Cool = 0; Rounds = FMath::Max(2, Rounds); SetRate(.14f); Hint(TEXT("Click to fire. Press Q to lower it."), 2); TSharedRef<bool> bShot = MakeShared<bool>(false), bLow = MakeShared<bool>(false); const TFunction<void()> Old = M.OnClick; M.OnClick = [bShot] { *bShot = true; }; const bool bRob = M.bRobot, bWill = FParse::Param(FCommandLine::Get(), TEXT("FFShoot")); if (bRob) bArmed = false; /* or its trigger finger answers for it */ const float R0 = Film;
	co_await C.WaitOr([this, bShot, bLow, bRob, bWill, R0] { if (Me->Pressed(TEXT("Q"))) *bLow = true; if (bRob && Film - R0 > .4f) (bWill ? *bShot : *bLow) = true; return *bShot || *bLow; }, 14); M.OnClick = Old; Route.Reset(); if (!*bShot) { bArmed = false; SetRate(1); co_await Spared(V, nullptr); Stop(Eyes); co_return; } // whoever does nothing has not fired either
	Fire(); SetRate(.3f); Kill(V, TEXT("shot")); { /* along the passage, in the doorway: he lay behind the wall, where nobody saw him */ const float F0 = Film; Every([this, V, F0](float Dt) { if (Film - F0 > 2.2f) return; V->X += (-11.74 - V->X) * (1 - FMath::Exp(-3 * Dt)); const FVector H = V->Head() - FFSpace::P(V->X, 0, V->Z); if (H.Size2D() < 22) return; const float A = FMath::Atan2(H.Y, H.X), To = A > 0 ? HALF_PI : -HALF_PI; V->Ry -= FMath::FindDeltaAngleRadians(A, To) * (1 - FMath::Exp(-5 * Dt)); }); } co_await C.Sleep(.3f); SetRate(1); bArmed = false; Stop(Eyes); co_await Regardless(V, nullptr);
}

// where a leg was: what is left of it (muscle drawn back round the bone, fat, torn skin: flesh_things.py), and some of what was in it round the edge
void AFFStage::Stump(AFFFigure* F, const TCHAR* Cut, const TCHAR* Left)
{
	const FTransform J = F->Joint(Cut, Left); const FVector P = J.GetLocation(), Ax = P.GetSafeNormal(); FVector U, V; Ax.FindBestAxisVectors(U, V); F->Hide(Cut); { const FVector At = F->Body->GetSocketTransform(F->Bone(Left)).TransformPosition(P - Ax * 5); Wound(F, Left, At + FVector(0, 0, 12), FVector(0, 0, -1), .17f); } // what it has done to the cloth
	auto Add = [&](const TCHAR* N, FVector At, FQuat Q, FVector S) { UStaticMeshComponent* B = NewObject<UStaticMeshComponent>(this); B->SetStaticMesh(Thing(N)); B->SetMobility(EComponentMobility::Movable); B->SetCollisionEnabled(ECollisionEnabled::NoCollision); B->SetupAttachment(F->Body, F->Bone(Left)); B->RegisterComponent(); B->SetRelativeTransform(FTransform(Q, At, S)); };
	const float W0 = Rnd(0, 6.283f); Add(TEXT("stump"), P - Ax * 1.6f, FRotationMatrix::MakeFromZX(Ax, U * FMath::Cos(W0) + V * FMath::Sin(W0)).ToQuat(), FVector(1.06f, 1.06f, 1));
	static const TCHAR* K[] = {TEXT("meat3"), TEXT("meat1"), TEXT("meat0")}; for (int32 i = 0; i < 6; i++) { const float A = W0 + i * 1.05f + Rnd(-.3f, .3f); const FVector O = U * FMath::Cos(A) + V * FMath::Sin(A); Add(K[i % 3], P + O * Rnd(4.6f, 6.0f) + Ax * Rnd(-3.0f, -.6f), FRotationMatrix::MakeFromXZ((Ax * Rnd(.5f, 1.f) + O * Rnd(.1f, .7f)).GetSafeNormal(), O).ToQuat(), FVector(i % 3 ? Rnd(.24f, .40f) : Rnd(.40f, .66f))); }
}

// ---- what he made ----
// what stands close in front of him goes with the shell: a sheet of roofing iron hid whoever came for him (12-28, 6:03 AM). Whole walls stay
static void Cleared(UWorld* World, const FVector& At, const FVector& Fw, double Far)
{
	int32 N = 0; const FVector Sd(-Fw.Y, Fw.X, 0); auto Close = [&](const FBox& B) { const FVector E = B.GetExtent(), O = B.GetCenter() - At; const double A = O | Fw, S = FMath::Abs(O | Sd); return E.GetMax() < 170 && O.Z + E.Z > 22 && O.Z - E.Z < 160 && A > -40 && A < Far && S < 90 + A * .6; };
	for (TActorIterator<AActor> A(World); A; ++A)
	{
		if (!A->IsA<AStaticMeshActor>() && !A->ActorHasTag(TEXT("lying"))) continue; TInlineComponentArray<UStaticMeshComponent*> L(*A);
		for (UStaticMeshComponent* Q : L)
		{
			if (!Q->GetStaticMesh() || !Q->IsVisible()) continue; UInstancedStaticMeshComponent* I = ::Cast<UInstancedStaticMeshComponent>(Q); if (!I) { if (Close(Q->Bounds.GetBox())) { Q->SetVisibility(false); N++; } continue; }
			TArray<int32> Out; const FBox B = Q->GetStaticMesh()->GetBoundingBox(); for (int32 K = 0; K < I->GetInstanceCount(); K++) { FTransform X; if (I->GetInstanceTransform(K, X, true) && Close(B.TransformBy(X))) Out.Add(K); } if (Out.Num()) { N += Out.Num(); I->RemoveInstances(Out); }
		}
	}
	UE_LOG(LogTemp, Display, TEXT("541| the shell took %d things with it"), N);
}
class UPoseableMeshComponent* FFLoose(AFFStage* S, AFFFigure* F, const TCHAR* Limb, const TCHAR* Tip); void FFLay(UPoseableMeshComponent* K, const FTransform& From, const FVector& Cut, const FQuat& Turn, const FVector& To); // FFMedic.cpp
FFBeat AFFStage::Dud()
{
	AFFHero& M = *Me; M.bOn = false; FVector F = M.Fwd(); F.Z = 0; F.Normalize(); double X = M.X + F.X * 2.5, Z = M.Z + F.Y * 2.5; if (Z < OZ + 1.6) { X = M.X; Z = M.Z + 2.6; } const float Yw = FMath::RadiansToDegrees(-FMath::Atan2(M.X - X, M.Z - Z)); UStaticMeshComponent* S = Put(TEXT("dud"), FFSpace::P(X, 9, Z), FRotator(5, Yw, -9)); Sfx(TEXT("whoosh")); Turn(FFSpace::P(X, .55, Z), .5f); co_await C.Sleep(.55f); co_await C.Tween(.09f, [S, X, Z](float K) { S->SetWorldLocation(FFSpace::P(X, FMath::Lerp(9.0, -.03, double(K)), Z)); }, false); { const FVector D(X - M.X, Z - M.Z, 0); Cleared(GetWorld(), FFSpace::P(M.X, 0, M.Z), D.GetSafeNormal(), D.Size() * 100 + 70); } /* a sheet of roofing iron stood in front of what is written on it (12-28, 9:59 AM) */ Sfx(TEXT("thud"), 1.6f); M.Shake = .9f; Bits(FFSpace::P(X, .1, Z), 16, 4, 2, false); for (int32 i = 0; i < 9; i++) Smoke(FFSpace::P(X + Rnd(-.3f, .3f), .15, Z + Rnd(-.3f, .3f)), 18, .4f, FLinearColor(.07f, .055f, .04f), 1.4f);
	const int32 Sm = Every([this, X, Z](float Dt) { if (Chance(Dt * 16)) Smoke(FFSpace::P(X, .9, Z), 13, .16f); }); co_await C.Sleep(.7f); Go(1.4f, [this](float K) { Me->Fov = Mix(70, 44, K); }); C.Run(Say(TEXT(""), TEXT("It doesn’t go off. Somebody has drawn on it."), 3)); co_await C.Sleep(2.5f); W->LineT = 0; W->White = 1; Sfx(TEXT("boom"), 1.4f); Sfx(TEXT("boom"), 1.2f, 0, .05f); Boom(X, Z, 1.4f, false); co_await C.Wait(.12f); M.Lid = M.LidWant = 1; Hush(); Stop(Sm); S->DestroyComponent(); M.Fov = 74; W->White = 0; W->Black = 1;
	// the rest of you
	const float Y = M.Yaw; M.bBlinks = false; M.bSeated = true; M.Y = 0; M.Eye = .70f; M.PupilWant = 1.45f; M.WantPitch = M.Pitch = .55f; M.X -= F.X * 1.6; M.Z = FMath::Max(OZ + 5.4, M.Z - F.Y * 1.6 + 3.6); bLying = true; const FVector2D Bk(FMath::Sin(Y), FMath::Cos(Y)), Sd(FMath::Cos(Y), -FMath::Sin(Y)); Cleared(GetWorld(), FFSpace::P(M.X + Bk.X * 1.8, 0, M.Z + Bk.Y * 1.8), FVector(-Bk.X, -Bk.Y, 0), 830); Self->Show(true); Self->Pose = NAME_None; Self->Set(TEXT("prop"), 99); Self->Rx = 0;
	for (int32 i : {0, 1}) // and there they lie, a little further on
	{
		const TCHAR *Cf = i ? TEXT("RCalf") : TEXT("LCalf"), *Fo = i ? TEXT("RFoot") : TEXT("LFoot"); const FVector K0 = Self->Body->GetSocketLocation(Self->Bone(Cf)), Ax = (Self->Body->GetSocketLocation(Self->Bone(Fo)) - K0).GetSafeNormal(); const double Fd = i ? 1.75 : 2.45, Sw = i ? .50 : -.46, PX = M.X - Bk.X * Fd + Sd.X * Sw, PZ = M.Z - Bk.Y * Fd + Sd.Y * Sw, An = i ? 1.1 : -2.0; const FVector Way(FMath::Cos(An), FMath::Sin(An), 0);
		if (UPoseableMeshComponent* K = FFLoose(this, Self, Cf, Fo)) { FFLay(K, K->GetComponentTransform(), K0, FQuat(Way, i ? 1.2 : -.7) * FQuat::FindBetweenNormals(Ax, Way), FFSpace::P(PX, Ground(PX, PZ) + .065, PZ)); Stain(PX, PZ, .5f); }
	}
	Stump(Self, TEXT("LCalf"), TEXT("LThigh")); Stump(Self, TEXT("RCalf"), TEXT("RThigh")); Every([this, Bk, Y](float) { Self->At(Me->X - Bk.X * 1.20, -.02, Me->Z - Bk.Y * 1.20, Y + PI); });
	auto Plant = [this, Bk, Sd](double Ahead) { for (int32 S : {0, 1}) { const double D = S ? 1 : -1; Self->Reach(S, FFSpace::P(Me->X - Bk.X * Ahead + Sd.X * .37 * D, .035, Me->Z - Bk.Y * Ahead + Sd.Y * .37 * D), FVector(-Bk.X + Sd.X * .55 * D, -Bk.Y + Sd.Y * .55 * D, -.1).GetSafeNormal(), FVector(0, 0, -1), .22f, false, 15); } }; Plant(.20); Bits(FFSpace::P(M.X - Bk.X * 2, .4, M.Z - Bk.Y * 2), 26, 5, 2.4f); for (int32 i = 0; i < 5; i++) Stain(M.X - Bk.X * i * .5 + Rnd(-.4f, .4f), M.Z - Bk.Y * i * .5 + Rnd(-.4f, .4f), Rnd(.8f, 1.7f));
	co_await C.Wait(1.5f); for (const TCHAR* L : {TEXT("LThigh"), TEXT("RThigh")}) { const FVector K = (Self->Body->GetSocketTransform(Self->Bone(L)) * FTransform::Identity).TransformPosition(Self->Joint(L[0] == 'L' ? TEXT("LCalf") : TEXT("RCalf"), L).GetLocation()), Bw(Bk.X, Bk.Y, 0); Wound(Self, L, K + FVector(0, 0, 9), FVector(0, 0, -1), .15f); Wound(Self, L, K + Bw * 13 + FVector(0, 0, 9), FVector(0, 0, -1), .20f); } W->Black = 0; Loop(TEXT("wind"), .16f); const int32 Red = Every([this](float) { Me->Blood = FMath::Max(Me->Blood, .35f); }); C.Run(Lids(0, 2.2f)); M.Double = .5f; M.Blur = .3f; co_await C.Sleep(1.6f); Go(2.4f, [this](float K) { Me->WantPitch = Mix(.55f, -.66f, K); Me->Double = .5f - K * .47f; Me->Blur = .3f - K * .28f; }); co_await C.Sleep(2.6f); M.bOn = true; M.bLimYaw = true; M.WantYaw = M.Yaw = Y; M.YawLo = Y - 1.1f; M.YawHi = Y + 1.1f; Goal(TEXT("Get up.")); Hint(TEXT("W"), 2.5f);
	TSharedRef<FIntPoint> N = MakeShared<FIntPoint>(0, 0); const int32 Drag = Every([this, N, Plant, Bk](float) { if (N->Y || !(Me->Pressed(TEXT("W")) || Me->Pressed(TEXT("S")) || Me->Pressed(TEXT("SpaceBar")) || Me->bRobot)) return; N->Y = 1; N->X++; Sfx(TEXT("squelch")); Sfx(TEXT("gasp"), .6f); const double X0 = Me->X, Z0 = Me->Z; Plant(-.12); Stain(X0 - Bk.X * 1.0, Z0 - Bk.Y * 1.0, 1.1f); Go(.62f, [this, X0, Z0, Bk](float K0) { const float K = Cl(K0 * 1.3f - .3f); Me->X = X0 + Bk.X * .36 * K; Me->Z = Z0 + Bk.Y * .36 * K; Me->Eye = .70f - FMath::Sin(K * PI) * .11f; Me->Tilt = FMath::Sin(K * PI) * .09f; }); After(.9f + N->X * .12f, [N] { N->Y = 0; }); }); co_await C.UntilOr([N] { return N->X >= 5; }, 13); co_await C.Sleep(.6f); Stop(Drag); Goal(FString()); (void)Red;
}

void FFBear(AFFFigure* F, AFFFigure* B, UStaticMeshComponent* Bed, FVector2D PF, FVector2D PB, double High, float Sway); // FFMedic.cpp
// ---- 5:41 ----
FFBeat AFFStage::TheEnd()
{
	AFFHero& M = *Me; const float Y = M.Yaw; const double Ahead = (FMath::Cos(Y) > 0 ? -1 : 1) * FMath::Max(1.9, FMath::Abs(FMath::Cos(Y)) * 2.4); AFFFigure *B1 = Fig(TEXT("soldier_Military_Male_02"), M.X + 9, M.Z + Ahead, -HALF_PI, TEXT("walk")), *B2 = Fig(TEXT("soldier_Military_Male_05"), M.X + 11.56, M.Z + Ahead + .16, -HALF_PI, TEXT("walk")); B1->Tired = B2->Tired = .8f; const double SX = M.X - FMath::Sin(Y) * 2.4 + .3; TSharedRef<bool> bHalt = MakeShared<bool>(false); UStaticMeshComponent* Bed = Put(TEXT("stretcher"), FVector::ZeroVector, FRotator(0, 90, 0));
	Every([this, B1, B2, bHalt, Bed](float Dt) { const double Go_ = *bHalt ? 0 : 1.5 * Dt; const FVector2D PF(B1->X - Go_, B1->Z), PB(B2->X - Go_, B2->Z), Md = (PF + PB) / 2; FFBear(B1, B2, Bed, PF, PB, Ground(Md.X, Md.Y) + .80, *bHalt ? 0 : FMath::Sin(T * 5.4f) * 1.1f); });
	// it takes about fifteen seconds
	TSharedRef<FVector2D> Dy = MakeShared<FVector2D>(0, 0); const int32 Dim = Every([this, Dy](float Dt) { Dy->X += Dt; Dy->Y = FMath::Max(0.0, Dy->Y - Dt * .5); if (Me->Pressed(TEXT("F"))) Dy->Y = FMath::Min(.6, Dy->Y + .22); const float K = Cl(Dy->X / 15); const float L = Cl(K * K * .9f + .34f * K * FMath::Pow(FMath::Max(0.f, FMath::Sin(Dy->X * 1.35f)), 3.f) - float(Dy->Y) * (1 - K)); Me->Lid = Me->LidWant = K >= 1 ? 1 : L; Me->Blur = .02f + K * .68f; Me->Double = .03f + K * .57f; }); TSharedRef<float> Hb = MakeShared<float>(0); Every([this, Hb, Dy](float Dt) { if ((*Hb -= Dt) < 0 && Dy->X < 15) { *Hb = .8f + Dy->X * .06f; Sfx(TEXT("heart"), 1); } }); After(9.5f, [this] { C.Run(Say(TEXT(""), TEXT("Somebody drew a face on it."), 3.4f)); });
	co_await C.UntilOr([B1, SX] { return B1->X < SX + 1.2; }, 7); *bHalt = true; for (AFFFigure* F : {B1, B2}) { F->Set(TEXT("idle")); F->LookAt = [this] { return Me->EyeAt(); }; F->bLook = true; } Turn(FFSpace::P(B1->X, 1.5, B1->Z), .8f); co_await C.Sleep(.9f); co_await Say(TEXT("Bearer"), TEXT("Not him."), 1.6f, B1); co_await C.Sleep(.7f); *bHalt = false; for (AFFFigure* F : {B1, B2}) { F->Set(TEXT("walk")); F->bLook = false; }
	co_await C.Until([Dy] { return Dy->X >= 15; }); Stop(Dim); M.bOn = false; W->Black = 1; Remember(TEXT("Ansel Halloran, 22"), FLinearColor(.069f, .144f, .174f), FLinearColor(.50f, .29f, .18f), .75f); Hush(); Sfx(TEXT("tock"), 2); co_await C.Wait(.5f); W->Big = TEXT("5:41"); for (int32 i = 1; i <= 16; i++) { W->BigA = i / 16.f; co_await C.Wait(.03f); } Roll(FString::Printf(TEXT("%s, 22"), *Name)); co_await C.Wait(3.2f); for (int32 i = 14; i >= 0; i--) { W->BigA = i / 14.f; co_await C.Wait(.03f); } UE_LOG(LogTemp, Display, TEXT("541| it is over: %d shots, %d hits, hurt %d times"), Shots, Hits, Hurts); co_await C.Wait(.1f); Leave();
}
