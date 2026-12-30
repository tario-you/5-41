#include "FFEye.h"
#include "FFFigure.h"
#include "Engine/SkeletalMesh.h"
#include "Engine/StaticMesh.h"
#include "Camera/CameraActor.h"
#include "Camera/CameraComponent.h"
#include "Components/LightComponent.h"
#include "Components/SkyLightComponent.h"
#include "Engine/Light.h"
#include "Engine/PostProcessVolume.h"
#include "Engine/SkyLight.h"
#include "FFHero.h"
#include "EngineUtils.h"
#include "Engine/World.h"
#include "GameFramework/PlayerController.h"
#include "HAL/PlatformMisc.h"
#include "Misc/CommandLine.h"
#include "Misc/Parse.h"
#include "UnrealClient.h"
#include "AssetCompilingManager.h"
#include "ShaderCompiler.h"

void UFFEye::OnWorldBeginPlay(UWorld& W)
{
	Super::OnWorldBeginPlay(W);
	bOn = FParse::Value(FCommandLine::Get(), TEXT("FFShot="), Path);
	FParse::Value(FCommandLine::Get(), TEXT("FFAfter="), After);
	FString C; if (FParse::Value(FCommandLine::Get(), TEXT("FFCams="), C, false)) C.ParseIntoArray(Cams, TEXT(","));
	if (!Cams.Num()) Cams.Add(FString());
	if (FParse::Param(FCommandLine::Get(), TEXT("FFSquad"))) Squad();
}

// four of them, stood outside the tent the way the script has them
void UFFEye::Squad()
{
	struct FOne { const TCHAR* Body; double X, Z; float Ry; const TCHAR* Pose; }; static const FOne S[] = {{TEXT("soldier_Military_Male_01"), -.62, 58.9, .9f, TEXT("orate")}, {TEXT("soldier_Military_Male_02"), .30, 59.4, -1.f, TEXT("point")}, {TEXT("soldier_Military_Male_05"), 1.15, 58.5, -1.7f, TEXT("idle")}, {TEXT("soldier_Military_Female_01"), -1.45, 58.1, 1.2f, TEXT("idle")}};
	UStaticMesh* Rifle = LoadObject<UStaticMesh>(nullptr, TEXT("/Game/Props/rifle/rifle.rifle"), nullptr, LOAD_Quiet | LOAD_NoWarn);
	for (const FOne& O : S)
	{
		USkeletalMesh* M = LoadObject<USkeletalMesh>(nullptr, *FString::Printf(TEXT("/Game/People/%s/%s.%s"), O.Body, O.Body, O.Body)); AFFFigure* F = GetWorld()->SpawnActor<AFFFigure>(); if (!M || !F) { UE_LOG(LogTemp, Warning, TEXT("541| no body %s"), O.Body); continue; }
		F->Wear(M, FString::Printf(TEXT("/Game/People/%s/Moves"), O.Body)); if (Rifle) F->Give(Rifle, FVector(28, 0, -5), FRotator::ZeroRotator); F->At(O.X, .25, O.Z, O.Ry); F->Set(O.Pose, 99);
	}
	UE_LOG(LogTemp, Display, TEXT("541| four outside, rifle %d"), Rifle != nullptr);
}

void UFFEye::Aim(int32 I)
{
	APlayerController* P = GetWorld()->GetFirstPlayerController(); if (!P) return;
	// "eyes" or "x/y/z/turn/tip" in the script's metres, then, if you like, "@film/lamps/sky" to try a light without building the place again
	FString Who = Cams[I], Try; Who.Split(TEXT("@"), &Who, &Try); TArray<FString> Q; auto At = [&Q](int32 i, float D) { return Q.IsValidIndex(i) ? FCString::Atof(*Q[i]) : D; };
	if (Try.ParseIntoArray(Q, TEXT("/")) > 0)
	{
		for (TActorIterator<APostProcessVolume> A(GetWorld()); A; ++A) A->Settings.AutoExposureBias = At(0, A->Settings.AutoExposureBias);
		for (TActorIterator<ALight> A(GetWorld()); A; ++A) { ULightComponent* L = A->GetLightComponent(); if (!L) continue; L->SetMobility(EComponentMobility::Movable); L->SetIntensity(Was.FindOrAdd(A->GetFName(), L->Intensity) * At(1, 1)); }
		for (TActorIterator<ASkyLight> A(GetWorld()); A; ++A) A->GetLightComponent()->SetIntensity(At(2, A->GetLightComponent()->Intensity));
	}
	if (Who.ParseIntoArray(Q, TEXT("/")) > 2) { ACameraActor* C = GetWorld()->SpawnActor<ACameraActor>(FFSpace::P(At(0, 0), At(1, 0), At(2, 0)), FRotator(FMath::RadiansToDegrees(At(4, 0)), FFSpace::Yaw(At(3, 0)), 0)); C->GetCameraComponent()->SetFieldOfView(100.3f); C->GetCameraComponent()->SetConstraintAspectRatio(false); P->SetViewTarget(C); return; }
	for (TActorIterator<ACameraActor> A(GetWorld()); A; ++A)
		if (Who.IsEmpty() || A->ActorHasTag(FName(*Who))) { P->SetViewTarget(*A); return; }
}

void UFFEye::Tick(float Dt)
{
	if (!bOn) return;
	int32 Left = 0;
#if WITH_EDITOR
	Left = FAssetCompilingManager::Get().GetNumRemainingAssets();
	if (GShaderCompilingManager) Left += GShaderCompilingManager->GetNumRemainingJobs();
#endif
	if (N == 0) Aim(Shot);
	if (Left > 0 && N < 2) { N = 1; if (GFrameCounter % 200 == 0) UE_LOG(LogTemp, Display, TEXT("541| waiting for %d shaders and shapes"), Left); return; }
	++N;
	if (N == After / 2) T0 = FPlatformTime::Seconds();
	if (N == After)
	{
		const double S = FPlatformTime::Seconds() - T0; const FString F = Cams.Num() > 1 ? Path.Replace(TEXT(".png"), *FString::Printf(TEXT("-%02d.png"), Shot)) : Path;
		UE_LOG(LogTemp, Display, TEXT("541| %s: %.1f frames a second"), *F, (After - After / 2) / S);
		FScreenshotRequest::RequestScreenshot(F, false, false);
	}
	if (N == After + 12) { if (++Shot < Cams.Num()) N = 0; else { UE_LOG(LogTemp, Display, TEXT("541| done")); FPlatformMisc::RequestExit(false); } }
}
