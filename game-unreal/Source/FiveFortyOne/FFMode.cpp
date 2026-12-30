#include "FFMode.h"
#include "FFHero.h"
#include "FFStage.h"
#include "FFLives.h"
#include "Engine/Engine.h"
#include "Engine/GameViewportClient.h"
#include "Engine/World.h"
#include "Kismet/GameplayStatics.h"
#include "TimerManager.h"
#if WITH_EDITOR
#include "AssetCompilingManager.h"
#endif
#include "GameFramework/PlayerController.h"
#include "Misc/DelayedAutoRegister.h"
#include "HAL/IConsoleManager.h"
#include "Misc/CommandLine.h"
#include "Misc/Parse.h"

AFFMode::AFFMode() { DefaultPawnClass = nullptr; HUDClass = nullptr; }

// a setting by its name: typed commands are for the console, and the finished app has none
static void Turn(const TCHAR* Name, int32 To) { if (IConsoleVariable* V = IConsoleManager::Get().FindConsoleVariable(Name)) V->Set(To, ECVF_SetByConsole); }
// the engine cleans up a frame on the side, and waits there on a list of tasks the next frame is already writing anew: now and then it reads one that is gone, and the game is gone with it (12-28, 6:54 PM, in the charge). Written in turn, that list stays empty
static FDelayedAutoRegisterHelper FFInTurn(EDelayedRegisterRunPhase::EndOfEngineInit, [] { const TCHAR* N = TEXT("r.Nanite.MaterialBuffers.AsyncUpdates"); Turn(N, 0); IConsoleVariable* V = IConsoleManager::Get().FindConsoleVariable(N); UE_LOG(LogTemp, Display, TEXT("541| %s = %s"), N, V ? *V->GetString() : TEXT("no such setting")); });
// What is worked out anew every frame (bounced light, mirrors, shadows) on the engine's own step for sixty frames a second; its top step is made for thirty. -FFSteps=3 is how it was before 12-28
static void Steps(UWorld* World)
{
	int32 N = 2; FParse::Value(FCommandLine::Get(), TEXT("FFSteps="), N); if (N < 0 || !GEngine) return;
	static bool bOnce = false; if (!bOnce) for (const TCHAR* G : {TEXT("Reflection"), TEXT("Shadow"), TEXT("AntiAliasing")}) Turn(*FString::Printf(TEXT("sg.%sQuality"), G), N); bOnce = true;
	// bounced light goes by the place: under the open sky a step lower looks the same beside the dearer one and saves 1.6 ms of 13.6 (4:22 AM; the chip's own ray tracing costs nothing on top, so it stays on); in the works the warm glow on floor and walls went grey, so indoors keeps it (pictures of 12-28, 3:44 to 3:59 AM). -FFLight= and -FFRays= try another.
	// Only ever between two places: swapped in the middle of a play it stopped the engine in the bedroom, whose mirror was drawing (12-28, 3:39 AM)
	const bool bSky = N == 2 && UGameplayStatics::GetCurrentLevelName(World) == TEXT("Set"); int32 Light = bSky ? 1 : N, Rays = 1; FParse::Value(FCommandLine::Get(), TEXT("FFLight="), Light); FParse::Value(FCommandLine::Get(), TEXT("FFRays="), Rays);
	static int32 WasLight = -1, WasRays = -1; if (Light != WasLight) Turn(TEXT("sg.GlobalIlluminationQuality"), WasLight = Light); if (Rays != WasRays) Turn(TEXT("r.Lumen.HardwareRayTracing"), WasRays = Rays);
	// under a sky full of cloud nobody sees an edge in a shadow: one step softer out there, 0.6 ms of 19.2 (12-28, 6:47 AM, at the size of his screen). Everywhere else they keep their edge: the country from above lives by them
	static int32 WasSoft = -1; int32 Soft = bSky ? 1 : 0; FParse::Value(FCommandLine::Get(), TEXT("FFSoft="), Soft); if (Soft != WasSoft) Turn(TEXT("r.Shadow.Virtual.ResolutionLodBiasDirectional"), WasSoft = Soft);
	// where a crowd is, all of it is drawn once for the picture and once more for every lamp (12-29, at the size of his screen: 25 ms a frame in One note). So there its triangles are twice as coarse, a pixel or two in a picture that is filled out threefold;
	// and its shadows come from coarser figures; in the two squares also on half as fine a grain (in the Senate that saved .1 ms and gave the capitals teeth). -FFMany=0: as it was
	static int32 WasMany = -1; const FString Here = UGameplayStatics::GetCurrentLevelName(World); int32 Many = N != 2 ? 0 : Here == TEXT("Rally") || Here == TEXT("Note") || Here == TEXT("Senate") ? 1 : 0; FParse::Value(FCommandLine::Get(), TEXT("FFMany="), Many);
	if (Many != WasMany) { WasMany = Many; Turn(TEXT("r.Nanite.MaxPixelsPerEdge"), Many ? 2 : 1); Turn(TEXT("r.Shadow.NaniteLODBias"), Many ? 3 : 1); Turn(TEXT("r.Shadow.Virtual.ResolutionLodBiasLocal"), Many && Here != TEXT("Senate") ? 1 : 0); }
	UE_LOG(LogTemp, Display, TEXT("541| the light here: step %d, rays %d, shadows a step softer %d, a crowd %d"), Light, Rays, Soft, Many);
}

void AFFMode::StartPlay()
{
#if UE_BUILD_SHIPPING
	// a test player that asks for another place on its command line: the finished app always begins at its first one, so it goes there from here, once
	static bool bWent = false; if (!bWent) { bWent = true; FString Ask; const TCHAR* L = FCommandLine::Get(); while (FParse::Token(L, Ask, false) && !Ask.StartsWith(TEXT("/Game/Maps/"))) {} /* wherever it stands: our scripts say -notraceserver first */ FString Name; if (Ask.StartsWith(TEXT("/Game/Maps/")) && Ask.Split(TEXT("/"), nullptr, &Name, ESearchCase::IgnoreCase, ESearchDir::FromEnd) && Name != UGameplayStatics::GetCurrentLevelName(this)) { UE_LOG(LogTemp, Display, TEXT("541| asked for %s"), *Name); UGameplayStatics::OpenLevel(this, *Ask); return; } }
#endif
	if (FFPathGoes(this)) return; // -FFPath=NAME
	Super::StartPlay(); Steps(GetWorld()); if (FParse::Param(FCommandLine::Get(), TEXT("FFStill"))) return;
	AFFHero* H = GetWorld()->SpawnActor<AFFHero>(); H->bRobot = FParse::Param(FCommandLine::Get(), TEXT("FFRobot")); H->bHands = FParse::Param(FCommandLine::Get(), TEXT("FFHands"));
	FString Only; if (float Gl = 0; H->bRobot && FParse::Value(FCommandLine::Get(), TEXT("FFGlance="), Gl) && (!FParse::Value(FCommandLine::Get(), TEXT("FFGlanceIn="), Only) || UGameplayStatics::GetCurrentLevelName(this) == Only)) FWorldDelegates::OnWorldPreActorTick.AddWeakLambda(H, [H, Gl](UWorld* W, ELevelTick, float) { if (W == H->GetWorld() && !H->bOn) { H->OffY = Gl; H->OffT = 0; } }); // -FFGlance=1.2 (test runs only): it looks to one side (less than nought: left) while a scene holds it, at whoever sits beside you
	if (APlayerController* P = GetWorld()->GetFirstPlayerController()) { P->bAutoManageActiveCameraTarget = false; P->Possess(H); P->SetViewTarget(H); 
		// the robot has no hands: whoever owns this Mac keeps their mouse
		if (H->bRobot || H->bHands) { if (H->bRobot) { P->DisableInput(P); H->DisableInput(P); } if (UGameViewportClient* V = GetWorld()->GetGameViewport()) { V->SetMouseCaptureMode(EMouseCaptureMode::NoCapture); V->SetMouseLockMode(EMouseLockMode::DoNotLock); V->SetHideCursorDuringCapture(false); V->SetIgnoreInput(true); } }
		else { P->SetInputMode(FInputModeGameOnly()); P->bShowMouseCursor = false; } }
	// the place begins when somebody can see it: the engine still read its own list of files for ten seconds after this, and the first words were spoken to a blank screen (12-28, 4:15 AM).
	// whatever was changed since this Mac last drew it is made ready in the same breath, or the first seconds are grey and stop and start (3:03 AM)
	UGameViewportClient* Glass = GetWorld()->GetGameViewport(); if (Glass) Glass->bDisableWorldRendering = true;
	GetWorld()->GetTimerManager().SetTimerForNextTick(FTimerDelegate::CreateWeakLambda(this, [this]
	{
		const double T0 = FPlatformTime::Seconds(); GetWorld()->SpawnActor<AFFStage>(); int32 N = 0;
#if WITH_EDITOR
		N = FAssetCompilingManager::Get().GetNumRemainingAssets(); if (N > 0) FAssetCompilingManager::Get().FinishAllCompilation();
#endif
		if (UGameViewportClient* V = GetWorld()->GetGameViewport()) V->bDisableWorldRendering = false;
		UE_LOG(LogTemp, Display, TEXT("541| begins now, with %d things made ready, in %.1f s"), N, FPlatformTime::Seconds() - T0);
	}));
}
