// What joins one death to the next: the eye of whoever has just died, with the last thing they saw still on it, and the way in.
#include "FFStage.h"
#include "FFHero.h"
#include "Camera/CameraComponent.h"
#include "Components/SceneCaptureComponent2D.h"
#include "Engine/TextureRenderTarget2D.h"
#include "Materials/MaterialInstanceDynamic.h"

static UTextureRenderTarget2D* Sight = nullptr; // it has to outlast the world it was seen in, and so do all the others: they are what is behind each eye on the way back up
TArray<FFFAbove>& AFFStage::Upstairs() { static TArray<FFFAbove> U; return U; }

// somebody has started to die: keep what they are looking at
void AFFStage::Remember(const TCHAR* Who, FLinearColor Iris, FLinearColor Skin, float Grime)
{
	{ Sight = NewObject<UTextureRenderTarget2D>(GetTransientPackage()); Sight->AddToRoot(); Sight->RenderTargetFormat = RTF_RGBA8; Sight->TargetGamma = 2.2f; Sight->ClearColor = FLinearColor::Black; Sight->InitAutoFormat(1152, 648); Sight->UpdateResourceImmediate(true); }
	Upstairs().Add({Who, FPlatformTime::Seconds(), Iris, Skin, Grime, true, GetWorld()->GetMapName(), Sight});
	USceneCaptureComponent2D* See = NewObject<USceneCaptureComponent2D>(this); See->SetupAttachment(RootComponent); See->TextureTarget = Sight; See->CaptureSource = ESceneCaptureSource::SCS_FinalColorLDR; See->bCaptureEveryFrame = false; See->bCaptureOnMovement = false; See->bUseRayTracingIfEnabled = true; See->FOVAngle = Me->Cam->FieldOfView;
	FPostProcessSettings& Q = See->PostProcessSettings; Q.bOverride_DynamicGlobalIlluminationMethod = true; Q.DynamicGlobalIlluminationMethod = EDynamicGlobalIlluminationMethod::Lumen; See->ShowFlags.SetMotionBlur(false); See->RegisterComponent(); See->SetWorldLocationAndRotation(Me->Cam->GetComponentLocation(), Me->Cam->GetComponentRotation()); See->CaptureScene(); After(1, [See] { See->DestroyComponent(); });
}

// all of them are still up there, and it is hardly any later
TArray<FString> AFFStage::StillUp() const
{
	const TArray<FFFAbove>& U = Upstairs(); TArray<FString> L; double Slow = 6; for (int32 i = U.Num() - 1; i >= 0; i--) { L.Insert(FString::Printf(TEXT("%s   5:41:%06.3f"), *U[i].Who, FMath::Min(58.0, (FPlatformTime::Seconds() - U[i].Since) / Slow)), 0); Slow *= 24; } return L;
}

FFBeat AFFStage::Dive(float Held)
{
	const TArray<FFFAbove>& U = Upstairs(); UMaterialInstanceDynamic* D = Me->Dive; if (U.IsEmpty() || !D) co_return; const FFFAbove Who = U.Last(); Held = FMath::Min(Held, U.Num() < 2 ? 3.f : 1.1f); /* long the first time, short after that: nine and a half seconds of nothing at the start of thirty lives, 12-28 */
	struct FEye { float Z = 2.7f, Pr = .3f, Open = .02f, Base = .3f, Op = .80f, Jolt = 0, Hb = .9f, Rate = 1.1f, Sc = 0, Refl = 1; FVector2D Sac = FVector2D::ZeroVector, Sx = FVector2D::ZeroVector; bool bBeat = true, bFree = false; }; TSharedRef<FEye> E = MakeShared<FEye>(); E->Refl = Sight && Who.bSeen ? 1 : 0;
	if (Sight) D->SetTextureParameterValue(TEXT("Last"), Sight); D->SetVectorParameterValue(TEXT("Iris"), Who.Iris); D->SetVectorParameterValue(TEXT("Skin"), Who.Skin); D->SetScalarParameterValue(TEXT("Grime"), Who.Grime);
	const int32 Run = Every([this, E, D](float Dt)
	{
		auto To = [Dt](double A, double B, double K) { return FMath::Lerp(A, B, 1 - FMath::Exp(-K * Dt)); }; if ((E->Sc -= Dt) < 0) { E->Sc = Rnd(.5f, 1.8f); E->Sx = FVector2D(Rnd(-.09f, .09f), Rnd(-.05f, .05f)); } E->Sac = FVector2D(To(E->Sac.X, E->Sx.X, 26), To(E->Sac.Y, E->Sx.Y, 26));
		if (E->bBeat && (E->Hb -= Dt) < 0) { E->Hb = E->Rate; E->Rate *= 1.10f; Sfx(TEXT("heart"), 1.1f); E->Jolt = 1; E->Base = FMath::Min(.60f, E->Base + .035f); } E->Jolt = To(E->Jolt, 0, 4); if (!E->bFree) { E->Pr = To(E->Pr, E->Base + E->Jolt * .05f, 7); E->Open = To(E->Open, E->Op - E->Jolt * .06f, 9); }
		for (const auto& [N, V] : {TPair<const TCHAR*, float>(TEXT("Z"), E->Z), TPair<const TCHAR*, float>(TEXT("Pr"), E->Pr), TPair<const TCHAR*, float>(TEXT("Open"), E->Open), TPair<const TCHAR*, float>(TEXT("Refl"), E->Refl)}) Me->Dive->SetScalarParameterValue(N, V); D->SetVectorParameterValue(TEXT("Sac"), FLinearColor(E->Sac.X, E->Sac.Y, 0)); W->Roll = StillUp();
	});
	Under(true); co_await C.Wait(.1f); W->Black = 0; Loop(TEXT("wind"), .25f); co_await C.Sleep(Held);
	// it opens right up, and there is somebody else in there
	E->bBeat = false; E->bFree = true; Sfx(TEXT("horn")); Sfx(TEXT("dive")); { const float P0 = E->Pr, O0 = E->Open; Go(1.2f, [E, P0, O0](float K) { E->Pr = FMath::Lerp(P0, .90f, K); E->Open = FMath::Lerp(O0, 1.04f, K); }); } co_await C.Sleep(.43f);
	co_await C.Tween(Held < 2 ? 1.f : 1.97f, [E, Seen = E->Refl](float K) { E->Z = 2.7f * FMath::Pow(.80f / 2.7f, K * K); E->Refl = Seen * FMath::Square(FMath::Max(0.f, 1 - K / .6f)); /* by the way gone, not by pictures: at thirty a second four tenths of the last life lay over the next room (film, 12-29) */ }, false); W->Black = 1; Stop(Run); Under(false); Hush(TEXT("wind"));
}
void AFFStage::Under(bool bOn) { auto& A = Me->Cam->PostProcessSettings.WeightedBlendables.Array; if (A.Num() > 1) A[1].Weight = bOn ? 1 : 0; }
