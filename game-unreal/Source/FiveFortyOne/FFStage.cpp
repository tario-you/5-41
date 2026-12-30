#include "FFStage.h"
#include "FFLives.h"
#include "Misc/PackageName.h"
#include "FFCast.h"
#include "FFCountry.h"
#include "FFFigure.h"
#include "FFHerd.h"
#include "FFHero.h"
#include "FFTock.h"
#include "FFLand.h"
#include "FFMix.h"
#include "AssetRegistry/AssetRegistryModule.h"
#include "Camera/CameraComponent.h"
#include "Components/AudioComponent.h"
#include "Components/DecalComponent.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "UObject/UObjectIterator.h"
#include "PrimitiveSceneProxy.h"
#include "Rendering/SkeletalMeshRenderData.h"
#include "PipelineStateCache.h"
#include <sys/resource.h>
#include "Components/InstancedSkinnedMeshComponent.h"
#include "Components/PointLightComponent.h"
#include "Components/SkeletalMeshComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/Engine.h"
#include "Engine/GameViewportClient.h"
#include "Engine/SkeletalMesh.h"
#include "Engine/PostProcessVolume.h"
#include "Engine/StaticMesh.h"
#include "EngineUtils.h"
#include "HAL/PlatformMisc.h"
#include "Kismet/GameplayStatics.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Misc/App.h"
#include "Misc/CommandLine.h"
#include "Misc/ConfigCacheIni.h"
#include "Misc/FileHelper.h"
#include "Misc/Parse.h"
#include "DynamicRHI.h"
#include "ProceduralMeshComponent.h"
#include "RenderTimer.h"
#include "Sound/SoundAttenuation.h"
#include "Sound/SoundWave.h"
#include "UnrealClient.h"
#include "Widgets/SWeakWidget.h"

static float C01(float V) { return FMath::Clamp(V, 0.f, 1.f); }
static const int32 PUFFS = 1400, TRACES = 90, BITS = 120;

// a line's voice is filed under its own words
static uint32 Stamp(const FString& S) { FTCHARToUTF8 U(*S); uint32 H = 2166136261u; for (int32 i = 0; i < U.Length(); i++) { H ^= uint8(U.Get()[i]); H *= 16777619u; } return H; }

AFFStage::AFFStage()
{
	PrimaryActorTick.bCanEverTick = true; PrimaryActorTick.bTickEvenWhenPaused = true; RootComponent = CreateDefaultSubobject<USceneComponent>(TEXT("Root"));
	auto Many = [this](const TCHAR* N, bool bShadow) { UInstancedStaticMeshComponent* I = CreateDefaultSubobject<UInstancedStaticMeshComponent>(N); I->SetupAttachment(RootComponent); I->SetCollisionEnabled(ECollisionEnabled::NoCollision); I->SetCastShadow(bShadow); I->SetMobility(EComponentMobility::Movable); I->bNeverDistanceCull = true; I->SetAffectDynamicIndirectLighting(false); I->SetAffectDistanceFieldLighting(false); I->SetVisibleInRayTracing(false); return I; }; // (smoke, tracers and flying dirt light nothing: the engine took a picture of each of them for its bounced light on every frame, 12-28, 7:55 AM)
	PuffM = Many(TEXT("Puffs"), false); PuffM->SetNumCustomDataFloats(7); TraceM = Many(TEXT("Traces"), false); Teeth = Many(TEXT("Teeth"), true); Slide = Many(TEXT("Slide"), true);
	Door = CreateDefaultSubobject<UProceduralMeshComponent>(TEXT("Door")); Door->SetupAttachment(RootComponent); Door->SetCollisionEnabled(ECollisionEnabled::NoCollision); Door->bUseAsyncCooking = false;
	for (int32 i = 0; i < 9; i++) BitM.Add(Many(*FString::Printf(TEXT("Bits%d"), i), true));
	for (int32 i = 0; i < 8; i++) { UPointLightComponent* L = CreateDefaultSubobject<UPointLightComponent>(*FString::Printf(TEXT("Lamp%d"), i)); L->SetupAttachment(RootComponent); L->SetIntensityUnits(ELightUnits::Candelas); L->SetIntensity(0); L->SetCastShadows(i < 3); L->SetVolumetricScatteringIntensity(2); Lamps.Add(L); }
	LampT.Init(0, 8); LampS.Init(1, 8); LampI.Init(0, 8);
}

static bool bField = false; // this is the war
void FFQuietRadio(); // FiveFortyOne.cpp
UStaticMesh* AFFStage::Thing(const TCHAR* N) { UStaticMesh* M = LoadObject<UStaticMesh>(nullptr, *FString::Printf(TEXT("/Game/Props/%s/%s.%s"), N, N, N), nullptr, LOAD_Quiet | LOAD_NoWarn); if (!M) UE_LOG(LogTemp, Warning, TEXT("541| no such thing: %s"), N); return M; }
// a place may have its own of a thing (the smoke of a grey morning is not the smoke of an orange one)
UMaterialInterface* AFFStage::Look(const TCHAR* N) { const FString Own = FString::Printf(TEXT("/Game/Look/%s/%s"), *UGameplayStatics::GetCurrentLevelName(this), N); if (FPackageName::DoesPackageExist(Own)) if (UMaterialInterface* I = LoadObject<UMaterialInterface>(nullptr, *(Own + TEXT(".") + N))) return I; return LoadObject<UMaterialInterface>(nullptr, *FString::Printf(TEXT("/Game/Look/%s.%s"), N, N)); }

UStaticMeshComponent* AFFStage::Put(const TCHAR* N, FVector P, FRotator Rot, float S, USceneComponent* On)
{
	UStaticMeshComponent* M = NewObject<UStaticMeshComponent>(this); M->SetStaticMesh(Thing(N)); M->SetMobility(EComponentMobility::Movable); M->SetCollisionEnabled(ECollisionEnabled::NoCollision); M->SetupAttachment(On ? On : RootComponent.Get()); M->RegisterComponent(); M->SetRelativeLocationAndRotation(P, Rot); M->SetRelativeScale3D(FVector(S)); Keep.Add(M); return M;
}

TArray<AActor*> AFFStage::Tagged(const TCHAR* N) { TArray<AActor*> O; for (TActorIterator<AActor> A(GetWorld()); A; ++A) if (A->ActorHasTag(FName(N))) O.Add(*A); return O; }

double AFFStage::Ground(double X, double Z) const { return Land ? Land(X, Z) : FFLand::Run(X, Z); }

// the book from front to back (Book/game-map.md, 12-29): chapters 1 to 12 down, 13 to 15 the bottom (the silo twice, a second apart), then up: Maud's kitchen, and Maud's kitchen again two years later. A place that has not been built yet is stepped over
static const TCHAR* const Book_[] = {TEXT("Set"), TEXT("Works"), TEXT("Ward"), TEXT("Limbo"), TEXT("Night"), TEXT("Bakery"), TEXT("News"), TEXT("Room"), TEXT("Land"), TEXT("Night"), TEXT("Senate"), TEXT("Rally"), TEXT("Hall"), TEXT("Road"), TEXT("Land"), TEXT("Night"), TEXT("Table"), TEXT("Count"), TEXT("Bed"), TEXT("Silo"), TEXT("Plan"), TEXT("Top"), TEXT("Silo"), TEXT("Kitchen"), TEXT("Kitchen"), TEXT("End")};
// ... and since 12-29, 5:32 PM, the thread of seven lives instead of it (FFLives.h): whoever opens the game is on that; everything below counts along whichever of the two it is
static const TArray<const TCHAR*>& Way_() { static const TArray<const TCHAR*> Q = [] { TArray<const TCHAR*> L; if (FFOnPath()) for (int32 I = 0; I < FFSeven; I++) L.Add(FFLifeAt(I) ? FFLifeAt(I)->Map : TEXT("(not written)")); else L.Append(Book_, UE_ARRAY_COUNT(Book_)); return L; }(); return Q; }
bool FFInStory(const FString& Map) { for (const TCHAR* D : Way_()) if (Map == D) return true; return false; } // a place the book has no use for is not on the list of moments either
static bool Films = false; static FString FilmTo; // -FFReel
static int32 Fallen = 0; // how far down that we are, from one map to the next
bool FFSolved(int32 Now = -1); // FFKeep.cpp
int32 AFFStage::Round(const TCHAR* Map) { int32 K = 0; if (FFOnPath()) return 0; /* there a place is a life, not a round: the first and the seventh share the map Night */ for (int32 I = 0; I < Fallen; I++) K += FCString::Strcmp(Way_()[I], Map) == 0; return K; }
void AFFStage::Order(TArray<FFFAbove>& Dead)
{
	static const FFFAbove All[] = {{TEXT("Ansel Halloran, 22"), 0, FLinearColor(.069f, .144f, .174f), FLinearColor(.50f, .29f, .18f), .75f, false, TEXT("Set")}, {TEXT("Emil Tarn, 41"), 0, FLinearColor(.102f, .069f, .023f), FLinearColor(.40f, .213f, .112f), .75f, false, TEXT("Works")}, {TEXT("Asha Varma, 34"), 0, FLinearColor(.050f, .026f, .012f), FLinearColor(.30f, .155f, .085f), .5f, false, TEXT("Ward")}, {TEXT("Helmi Lindqvist, 49"), 0, FLinearColor(.12f, .22f, .30f), FLinearColor(.55f, .34f, .24f), .3f, false, TEXT("Bakery")}, {TEXT("Ambrose Vell, 47"), 0, FLinearColor(.10f, .16f, .09f), FLinearColor(.52f, .32f, .22f), .1f, false, TEXT("News")}, {TEXT("Clement Aldous, 36"), 0, FLinearColor(.14f, .13f, .11f), FLinearColor(.48f, .30f, .21f), .1f, false, TEXT("Room")}, {TEXT("Maud Halloran, 91"), 0, FLinearColor(.10f, .17f, .20f), FLinearColor(.55f, .38f, .29f), 0, false, TEXT("Kitchen")}, {TEXT("Wilf Quayle, 44"), 0, FLinearColor(.16f, .15f, .10f), FLinearColor(.50f, .31f, .22f), .6f, false, TEXT("Hall")}, {TEXT("Lucian Ferrar, 52"), 0, FLinearColor(.09f, .055f, .025f), FLinearColor(.52f, .33f, .22f), .4f, false, TEXT("Road")}, {TEXT("Inge Calloway, 38"), 0, FLinearColor(.055f, .028f, .013f), FLinearColor(.56f, .36f, .26f), .4f, false, TEXT("Count")}, {TEXT("Hector Sallow, 58"), 0, FLinearColor(.16f, .19f, .21f), FLinearColor(.54f, .34f, .25f), .1f, false, TEXT("Table")}, {TEXT("A lift attendant"), 0, FLinearColor(.102f, .069f, .023f), FLinearColor(.52f, .33f, .23f), .35f, false, TEXT("Lift")}, {TEXT("Somebody down a mine"), 0, FLinearColor(.069f, .144f, .174f), FLinearColor(.52f, .33f, .23f), .35f, false, TEXT("Mine")}, {TEXT("A ticket inspector"), 0, FLinearColor(.13f, .13f, .12f), FLinearColor(.52f, .33f, .23f), .35f, false, TEXT("Train")}, {TEXT("A telephonist"), 0, FLinearColor(.050f, .026f, .012f), FLinearColor(.36f, .20f, .115f), .35f, false, TEXT("Exchange")}, {TEXT("A statue"), 0, FLinearColor(.102f, .069f, .023f), FLinearColor(.25f, .115f, .030f), .35f, false, TEXT("Statue")}, {TEXT("A hangman"), 0, FLinearColor(.069f, .144f, .174f), FLinearColor(.52f, .33f, .23f), .35f, false, TEXT("Gallows")}, {TEXT("Mrs Aske, 81"), 0, FLinearColor(.13f, .13f, .12f), FLinearColor(.55f, .38f, .29f), .35f, false, TEXT("Queue")}, {TEXT("Juno Pryce, 31"), 0, FLinearColor(.030f, .015f, .007f), FLinearColor(.155f, .078f, .045f), .05f, false, TEXT("Pitch")}, {TEXT("Cornelius Thrale, 61"), 0, FLinearColor(.13f, .17f, .19f), FLinearColor(.53f, .35f, .27f), 0, false, TEXT("Office")}, {TEXT("Theodora Marchbanks, 57"), 0, FLinearColor(.11f, .19f, .22f), FLinearColor(.55f, .37f, .28f), .1f, false, TEXT("Senate")}, {TEXT("Gideon Stroud, 52"), 0, FLinearColor(.10f, .16f, .20f), FLinearColor(.52f, .33f, .24f), .1f, false, TEXT("Rally")}, {TEXT("Rémy Achard, 36"), 0, FLinearColor(.050f, .026f, .012f), FLinearColor(.28f, .145f, .085f), .6f, false, TEXT("Note")}, {TEXT("Ivo Castellan, 49"), 0, FLinearColor(.09f, .13f, .16f), FLinearColor(.50f, .33f, .24f), 0, false, TEXT("Plan")}, {TEXT("Osgood Fenn, 46"), 0, FLinearColor(.12f, .15f, .13f), FLinearColor(.50f, .32f, .23f), .1f, false, TEXT("Silo")}, {TEXT("Merle Joseph, 64"), 0, FLinearColor(.045f, .024f, .012f), FLinearColor(.24f, .125f, .075f), .2f, false, TEXT("Top")}};
	Dead.Reset(); if (FFOnPath()) return; /* nobody is listed there */ for (int32 I = 0; I < Fallen; I++) for (const FFFAbove& A : All) if (A.Map == Way_()[I]) { Dead.Add(A); Dead.Last().Since = FPlatformTime::Seconds() - 9; }
}
TMap<FName, FString>& AFFStage::Past() { static TMap<FName, FString> M; return M; } // what you did as somebody else
void AFFStage::Afresh() { for (FFFAbove& A : Upstairs()) if (A.Saw) { A.Saw->RemoveFromRoot(); A.Saw = nullptr; } Upstairs().Reset(); Past().Reset(); FFFCountry::Kept(true); Fallen = Way_().Num() - 1; } // nobody has died yet
static FString Alone; static bool bTitled = false; // one life by itself, picked off the list; and whether the eye has been looked at yet
bool FFUntitled() { const bool b = !bTitled; bTitled = true; return b; }
static int32 Laps = 0; int32 FFLaps() { return Laps; } bool FFAlone(const TCHAR* Map) { return Alone == Map; }
void FFFallTo(int32 I) { Fallen = I; Alone.Empty(); bTitled = true; }
void AFFStage::Fallen0() { Fallen = Laps = 0; Alone.Empty(); }
FString AFFStage::Doing(int32 Down) { if (FFOnPath()) return FFLifeCalled(Down > FFSeven ? Fallen : Down); const FString M(Way_()[FMath::Clamp(Down, 0, int32(Way_().Num()) - 1)]); return M == TEXT("Land") ? TEXT("the country") : M == TEXT("Night") ? TEXT("midnight") : M == TEXT("Limbo") ? TEXT("the way down") : M == TEXT("Set") ? TEXT("that morning") : M == TEXT("Up") ? TEXT("the way back up") : M == TEXT("End") ? TEXT("the end") : FString(FFJobOf(M)); }
FString FFShotOf(bool bRow); // FFShort.inl
void AFFStage::Restore() { int32 D = 0; bTitled = true; if (!Reread(D)) { Discard(); Afresh(); D = 0; bTitled = false; } Fallen = FMath::Clamp(D, 0, int32(Way_().Num()) - 1); UGameplayStatics::OpenLevel(this, *(FString(TEXT("/Game/Maps/")) + Way_()[Fallen])); }
void AFFStage::Only(const FString& Map) { Afresh(); Fallen = 0; while (Fallen < Way_().Num() - 1 && Map != Way_()[Fallen]) Fallen++; Alone = Map; Order(Upstairs()); UGameplayStatics::OpenLevel(this, *(FString(TEXT("/Game/Maps/")) + Map)); }
// ---- any moment there is: Tab, and pick one ("make it so that i can jump in time ... i dont want to replay the whole story each time", 12-28, 4:07 PM). And the last one you were in is where it opens tomorrow
static float Jump_ = -1e9f; int32 FFDown() { return Fallen; } void FFMoment(int32 Down, float At); bool FFMomentKept(int32& Down, float& At); // FFKeep.cpp
void FFJump(AFFStage* S, int32 Down, float At)
{
	Fallen = FMath::Clamp(Down, 0, int32(Way_().Num()) - 1); Alone.Empty(); bTitled = true; for (FFFAbove& A : AFFStage::Upstairs()) if (A.Saw) A.Saw->RemoveFromRoot(); AFFStage::Order(AFFStage::Upstairs()); Jump_ = At; FFMoment(Fallen, At); UE_LOG(LogTemp, Display, TEXT("541| jumps to %s, %d down, from %.0f"), Way_()[Fallen], Fallen, At); UGameplayStatics::OpenLevel(S, *(FString(TEXT("/Game/Maps/")) + Way_()[Fallen]));
}
void FFJump(AFFStage* S, const FString& Map, float At) { int32 I = 0; while (I < Way_().Num() - 1 && Map != Way_()[I]) I++; FFJump(S, I, At); }
bool FFCarryOn(AFFStage* S) // the first key of the day
{
	int32 D = 0, K = -1; float At = 1000; if (!FFMomentKept(D, At)) { if (AFFStage::Kept().IsEmpty()) return false; S->Restore(); return true; } if (D == 0 && At > 900) return false;
	if (!AFFStage::Kept().IsEmpty() && !AFFStage::Reread(K)) { AFFStage::Discard(); AFFStage::Afresh(); K = -1; } if (K != D) { FFJump(S, D, At); return true; } bTitled = true; Alone.Empty(); Fallen = D; Jump_ = At; UGameplayStatics::OpenLevel(S, *(FString(TEXT("/Game/Maps/")) + Way_()[Fallen])); return true;
}
void FFJotLand(int32 Down, int32 Laps_, int32 Day); bool FFRereadLand(int32& Down, int32& Laps_);
static void JotLand() { if (Alone != TEXT("Land")) return; int32 D = 0; for (int32 I = 0; I <= Fallen; I++) D += FCString::Strcmp(Way_()[I], TEXT("Land")) == 0; FFJotLand(Fallen, Laps, D + Laps); } // a country somebody picked off the list is still theirs tomorrow
void FFBackToLand(AFFStage* S) { int32 D = 0, L = 0; if (!FFRereadLand(D, L)) { S->Only(TEXT("Land")); return; } Alone = TEXT("Land"); Laps = L; Fallen = FMath::Clamp(D, 0, int32(Way_().Num()) - 1); AFFStage::Order(AFFStage::Upstairs()); UGameplayStatics::OpenLevel(S, *(FString(TEXT("/Game/Maps/")) + Way_()[Fallen])); }
void AFFStage::ToTitle() { JotLand(); Afresh(); Fallen0(); bTitled = false; UGameplayStatics::OpenLevel(this, TEXT("/Game/Maps/Set")); }
static bool Wanted(const TCHAR* M) { static FString L; static const bool b = FParse::Value(FCommandLine::Get(), TEXT("FFOnly="), L, false); TArray<FString> A; if (b) L.ParseIntoArray(A, TEXT(",")); return !b || A.Contains(M); } // -FFOn -FFOnly=News,Room: these lives and no others, one after another, and then it closes (a test)
void AFFStage::Leave(int32 Back)
{
	if (!Alone.IsEmpty() && !Back)
	{
		if (Alone != TEXT("Land")) { ToTitle(); return; } // the country by itself goes on for as long as anybody will have it: a day, a midnight, a day
		auto Is = [](int32 I, const TCHAR* M) { return FCString::Strcmp(Way_()[I], M) == 0; }; const int32 Num = Way_().Num(); int32 To = Fallen + 1; while (To < Num && !Is(To, TEXT("Land")) && !Is(To, TEXT("Night"))) To++; if (To >= Num) { Laps++; To = Num - 1; while (To > 1 && !(Is(To - 1, TEXT("Land")) && Is(To, TEXT("Night")))) To--; To--; } Fallen = To; JotLand(); UGameplayStatics::OpenLevel(this, *(FString(TEXT("/Game/Maps/")) + Way_()[Fallen])); return;
	}
	Fallen -= Back;	if (!Me->bRobot || FParse::Param(FCommandLine::Get(), TEXT("FFOn"))) { int32 I = Fallen + 1; const FString Maps(TEXT("/Game/Maps/")); while (I < Way_().Num() && (!FPackageName::DoesPackageExist(Maps + Way_()[I]) || !Wanted(Way_()[I]))) I++; if (I >= Way_().Num() && !Wanted(TEXT(""))) { FPlatformMisc::RequestExit(false); return; } Fallen = I < Way_().Num() ? I : 0; if (!Fallen && Films) { UE_LOG(LogTemp, Display, TEXT("541| the film is over")); FPlatformMisc::RequestExit(false); return; } if (!Fallen) { bTitled = false; Discard(); if (FFOnPath()) FFSolved(1); } else if (Alone.IsEmpty() && !FFOnPath() && !FParse::Param(FCommandLine::Get(), TEXT("nullrhi"))) Jot(Fallen); if (FFOnPath()) { UE_LOG(LogTemp, Display, TEXT("541| the thread goes on: %s"), Fallen ? FFLifeCalled(Fallen) : TEXT("it is over, the first screen")); if (!Fallen) { if (Me->bRobot) { FPlatformMisc::RequestExit(false); return; } ToTitle(); return; } } UGameplayStatics::OpenLevel(this, *(Maps + Way_()[Fallen])); return; }
	FFileHelper::SaveStringArrayToFile(Tape, *(Album / TEXT("sound.txt")), FFileHelper::EEncodingOptions::ForceUTF8WithoutBOM); FPlatformMisc::RequestExit(false);
}
FVector AFFStage::At(double X, double Y, double Z) const { return FFSpace::P(X, Y + .25, Z + 64); }

bool FFFromWhite(); // FFLives.cpp
static TWeakObjectPtr<AFFStage> PageOf; static float PageBase = 0, PageStops = 0, PageK = 0; // how far the eyes close when he looks down at what he has to read
void AFFStage::BeginPlay()
{
	Super::BeginPlay(); bField = UGameplayStatics::GetCurrentLevelName(this) == TEXT("Set"); GAreScreenMessagesEnabled = false; if (FFOnPath() && bTitled) FFReached(Fallen); if (FParse::Param(FCommandLine::Get(), TEXT("FFHush"))) { FApp::SetVolumeMultiplier(0); FApp::SetUnfocusedVolumeMultiplier(0); } W = MakeShared<FFFWords>(); W->Black = 1; if (FFOnPath() && bTitled && FFFromWhite()) { W->Black = 0; W->White = 1; } R.Initialize(FParse::Param(FCommandLine::Get(), TEXT("FFSame")) ? 541 : int32(FPlatformTime::Cycles())); FParse::Value(FCommandLine::Get(), TEXT("FFFrom="), From); if (Jump_ > -1e8f) { From = Jump_; Jump_ = -1e9f; } if (Alone.IsEmpty() && FCString::Strcmp(Way_()[Fallen], TEXT("Set")) && UGameplayStatics::GetCurrentLevelName(this) == Way_()[Fallen]) FFMoment(Fallen, From); FParse::Value(FCommandLine::Get(), TEXT("FFAlbum="), Album); FParse::Value(FCommandLine::Get(), TEXT("FFEvery="), Shutter); FParse::Value(FCommandLine::Get(), TEXT("FFCost="), Cost);
	if (GEngine && GEngine->GameViewport) { TSharedRef<SFFHud> H = SNew(SFFHud).Words(W); Hud = H; H->SetVisibility(EVisibility::HitTestInvisible); /* it lay over the cards and took every click meant for an answer (12-28, 9:06 PM) */ GEngine->GameViewport->AddViewportWidgetContent(H, 10); if (FParse::Param(FCommandLine::Get(), TEXT("FFBare"))) H->SetVisibility(EVisibility::Collapsed); /* a picture of a place without a word on it, for the ones that hang upstairs */ }
	for (TActorIterator<AFFHero> A(GetWorld()); A; ++A) Me = *A;
	for (TActorIterator<APostProcessVolume> A(GetWorld()); A; ++A) if (A->Settings.bOverride_AutoExposureBias) Me->PupilBase = A->Settings.AutoExposureBias;
	// every room in the same film as the field. One that has been lit again by hand carries it already
	if (!FParse::Param(FCommandLine::Get(), TEXT("FFRaw"))) for (TActorIterator<APostProcessVolume> A(GetWorld()); A; ++A)
	{
		FPostProcessSettings& Q = A->Settings; if (Q.bOverride_ColorGradingLUT && Q.ColorGradingLUT) continue; if (UTexture* Lt = LoadObject<UTexture>(nullptr, TEXT("/Game/Look/Set/T_Film.T_Film"))) { Q.bOverride_ColorGradingLUT = Q.bOverride_ColorGradingIntensity = true; Q.ColorGradingLUT = Lt; Q.ColorGradingIntensity = .85f; }
		Q.bOverride_FilmToe = Q.bOverride_FilmSlope = Q.bOverride_FilmShoulder = Q.bOverride_FilmBlackClip = Q.bOverride_FilmWhiteClip = true; Q.FilmToe = .55f; Q.FilmSlope = .88f; Q.FilmShoulder = .26f; Q.FilmBlackClip = 0; Q.FilmWhiteClip = .04f; Q.bOverride_BloomIntensity = Q.bOverride_VignetteIntensity = Q.bOverride_FilmGrainIntensity = Q.bOverride_SceneFringeIntensity = true; Q.BloomIntensity = FMath::Min(Q.BloomIntensity, .45f); Q.VignetteIntensity = FMath::Min(Q.VignetteIntensity, .38f); Q.FilmGrainIntensity = FMath::Min(Q.FilmGrainIntensity, .12f); Q.SceneFringeIntensity = FMath::Min(Q.SceneFringeIntensity, .12f);
		// the film is slower than what these rooms were lit for: how much longer each is exposed, how much of its colour stays, and how hard its shadows are (1: as they were lit)
		static const struct { const TCHAR* Map; float More, Sat, Hard, High = 0; } Lab[] = {{TEXT("Works"), .9f, .80f, .9f, .66f}, {TEXT("Ward"), .6f, .85f, .9f}, {TEXT("Table"), -.5f, .9f, .8f}, {TEXT("Lift"), 0, .9f, .72f}, {TEXT("Gallows"), 0, .9f, 1}, {TEXT("Mine"), .9f, .9f, .75f}, {TEXT("Bakery"), .15f, .9f, .85f}, {TEXT("Train"), .5f, .58f, 1},
			{TEXT("News"), .6f, .9f, .7f}, {TEXT("Room"), .65f, .9f, .65f}, {TEXT("Hall"), .65f, .9f, .65f}, {TEXT("Road"), .7f, .9f, .7f}, {TEXT("Pitch"), .85f, .9f, .6f}, {TEXT("Office"), .8f, .9f, .6f}, {TEXT("Plan"), .75f, .9f, .65f}, {TEXT("Top"), .95f, .9f, .6f}, {TEXT("Bed"), .7f, .9f, .65f}, {TEXT("Note"), .6f, .9f, .7f}, {TEXT("Silo"), .6f, .9f, .75f},
			{TEXT("Set"), .45f, .9f, 1}, {TEXT("Land"), .45f, .9f, 1}, {TEXT("Statue"), .45f, .9f, 1}, {TEXT("Queue"), .45f, .9f, .85f}, {TEXT("Up"), .45f, .9f, 1}, {TEXT("End"), .45f, .9f, 1}, {TEXT("Count"), .45f, .9f, 1}, {TEXT("Reel"), .45f, .9f, 1}, {TEXT("Night"), .45f, .9f, 1}, {TEXT("Limbo"), .45f, .9f, 1}, {TEXT("Rally"), .45f, .9f, .9f}};
		const FString Here = UGameplayStatics::GetCurrentLevelName(this); float More = .45f, Sat = .9f, Hard = .8f, High = 0; for (const auto& L : Lab) if (Here == L.Map) { More = L.More; Sat = L.Sat; Hard = L.Hard; High = L.High; } FParse::Value(FCommandLine::Get(), TEXT("FFMore="), More); FParse::Value(FCommandLine::Get(), TEXT("FFHard="), Hard);
		// the way an eye does it: the dark corners come up and the lamp stays a lamp. More light on everything would have burnt the papers (12-28, 7:33 AM: in seven rooms half the picture was as good as black)
		FParse::Value(FCommandLine::Get(), TEXT("FFHigh="), High); Me->DarkBase = FMath::Min(Hard, .85f); if (Hard < .99f || High > 0) { Q.bOverride_LocalExposureHighlightContrastScale = true; Q.LocalExposureHighlightContrastScale = High > 0 ? High : .5f + Hard * .5f; } /* High: a face straight under a lamp keeps its features (12-28, 9:55 AM: Odile's was a white sheet) */
		Q.bOverride_AutoExposureBias = Q.bOverride_ColorSaturation = true; Q.AutoExposureBias += More; Me->PupilBase = Q.AutoExposureBias; Q.ColorSaturation = FVector4(Sat, Sat, Sat, 1);
		// and eyes close down over white paper under a lamp, or there is nothing to read on it (12-28: the form in the kitchen was a white sheet)
		static const TPair<const TCHAR*, float> Papers[] = {{TEXT("Kitchen"), 1.25f}, {TEXT("Hall"), .9f}, {TEXT("Room"), .6f}, {TEXT("News"), .8f}}; PageOf = this; PageBase = Me->PupilBase; PageStops = 0; for (const auto& L : Papers) if (Here == L.Key) PageStops = L.Value;
	}
	bTune = (!Me->bRobot || FParse::Param(FCommandLine::Get(), TEXT("FFTune"))) && !FParse::Param(FCommandLine::Get(), TEXT("FFKeep"));
	if (UMaterialInterface* E = Look(TEXT("M_Eyes"))) { Me->Eyes = UMaterialInstanceDynamic::Create(E, this); Me->Cam->PostProcessSettings.AddBlendable(Me->Eyes, 1.f); }
	if (UMaterialInterface* E = Look(TEXT("M_Dive"))) { Me->Dive = UMaterialInstanceDynamic::Create(E, this); Me->Cam->PostProcessSettings.AddBlendable(Me->Dive, 0.f); }
	Beside = NewObject<USoundAttenuation>(this); Beside->Attenuation.bAttenuate = false; Beside->Attenuation.bSpatialize = true;
	TArray<FAssetData> A; FModuleManager::LoadModuleChecked<FAssetRegistryModule>("AssetRegistry").Get().ScanPathsSynchronous({TEXT("/Game/Sound")}); FModuleManager::LoadModuleChecked<FAssetRegistryModule>("AssetRegistry").Get().GetAssetsByPath(TEXT("/Game/Sound"), A, true); for (const FAssetData& D : A) if (USoundWave* S = ::Cast<USoundWave>(D.GetAsset())) Heard.Add(D.AssetName, S);
	// what goes off, ready before it does
	UStaticMesh* Flat = LoadObject<UStaticMesh>(nullptr, TEXT("/Engine/BasicShapes/Plane.Plane")); UStaticMesh* Cube = LoadObject<UStaticMesh>(nullptr, TEXT("/Engine/BasicShapes/Cube.Cube")); const FTransform None(FQuat::Identity, FVector(0, 0, -9000), FVector(.0001f)); auto Fill = [&](UInstancedStaticMeshComponent* I, UStaticMesh* M, UMaterialInterface* K, int32 N) { I->SetStaticMesh(M); if (K) I->SetMaterial(0, K); TArray<FTransform> X; X.Init(None, N); I->AddInstances(X, false, true); };
	UMaterialInterface* Air = Look(TEXT("M_Puff")); if (Air && Air->GetPathName().StartsWith(TEXT("/Game/Look/M_Puff"))) /* smoke takes its light from its material and not from the place, and that light is a low red sun: in the dark works, with the lens wide open, the smoke of a shot stood there like a lit cloud (12-28, 6:50 PM). Where no smoke of its own is laid out (the field has one) it is grey, and as light as the lens there makes a grey thing: measured in the works, 2.27 stops open (12-28, 6:56 PM) */
	{
		const float U = FMath::Clamp(FMath::Pow(2.f, -Me->PupilBase), .2f, 1.f); UMaterialInstanceDynamic* D = UMaterialInstanceDynamic::Create(Air, this); FLinearColor Sun = FLinearColor(2.41f, 2.56f, 2.80f) * U, Sky = FLinearColor(0.41f, 0.43f, 0.48f) * U;
	static const struct { const TCHAR* Map; FLinearColor Sun, Sky; } Own[] = { /* where it is not a gun's smoke: flour in the light of the oven, steam at night, earth by a lantern */
		{TEXT("Bakery"), {3.6f, 2.2f, 1.35f}, {.55f, .50f, .48f}}, {TEXT("Train"), {1.6f, 1.5f, 1.4f}, {.30f, .29f, .28f}}, {TEXT("Mine"), {.45f, .33f, .26f}, {.077f, .056f, .045f}}};
	for (const auto& X : Own) if (GetWorld()->GetMapName().Contains(X.Map)) { Sun = X.Sun; Sky = X.Sky; }
	D->SetVectorParameterValue(TEXT("SunColour"), Sun); D->SetVectorParameterValue(TEXT("Sky"), Sky); Air = D; UE_LOG(LogTemp, Display, TEXT("541| smoke here: grey at %.2f, the lens open by %.2f"), U, Me->PupilBase);
	}
	Fill(PuffM, Flat, Air, PUFFS); if (FParse::Param(FCommandLine::Get(), TEXT("FFSmoke"))) /* -FFSmoke: the smoke of a shot before the lens every second and a half, to see what it looks like in this place */ Every([this, N = 0.f](float Dt) mutable { if ((N -= Dt) > 0) return; N = 1.5f; const FVector D = Me->Fwd(), At = Me->EyeAt() + D * 150 - FVector(0, 0, 14); for (int32 i = 0; i < 4; i++) { FFFPuff Q; Q.P = At + D * i * 9; Q.V = D * Rnd(80, 300) + FVector(Rnd(-30, 30), Rnd(-30, 30), Rnd(-10, 50)); Q.S = 11; Q.Grow = 130; Q.Life = Rnd(.7f, 1.f); Q.A = .17f; Q.C = FLinearColor(.17f, .155f, .135f); Q.Drag = 3; Q.Seed = R.FRand(); Q.Roll = Rnd(0, 6.28f); Puff(Q); } }); Fill(TraceM, Cube, Look(TEXT("M_Glow")), TRACES); static const TCHAR* K[] = {TEXT("meat0"), TEXT("meat1"), TEXT("meat2"), TEXT("meat3"), TEXT("bone"), TEXT("clod0"), TEXT("clod1"), TEXT("clod2"), TEXT("clod3")}; for (int32 i = 0; i < 9; i++) Fill(BitM[i], Thing(K[i]), nullptr, BITS);   // each in its own surface (flesh_things.py). They were red and brown stones with twenty sides until 12-28, 9:30 AM
	// a film of it: every frame, raw, into a pipe somebody else is reading
	// -FFReel=FOLDER: every frame, raw, into an encoder: one silent film for each place (NN-Map.mp4) and beside it what was heard and when (NN-Map.txt), in seconds of that film (12-28, 8:27 PM: "just record the playthrough for me")
	{ FString Dir; Films = FParse::Value(FCommandLine::Get(), TEXT("FFReel="), Dir); if (Films) { FilmTo = Dir / FString::Printf(TEXT("%02d-%s"), Fallen, *UGameplayStatics::GetCurrentLevelName(this)); if (const FString Row = FFShotOf(true); Row.Len()) FilmTo = Dir / Row; /* many shots in a row: each its own film */ UGameViewportClient::OnScreenshotCaptured().AddWeakLambda(this, [this](int32 X, int32 Y, const TArray<FColor>& B) { if (!Films) return; if (!Reel) { FString Rate = TEXT("9M"); FParse::Value(FCommandLine::Get(), TEXT("FFRate="), Rate); const FString Q = FString::Printf(TEXT("exec /opt/homebrew/bin/ffmpeg -v error -y -f rawvideo -pix_fmt bgra -s %dx%d -r 30 -i - -c:v hevc_videotoolbox -b:v %s -tag:v hvc1 -pix_fmt yuv420p -movflags +hybrid_fragmented '%s.mp4'"), X, Y, *Rate, *FilmTo); Reel = popen(TCHAR_TO_UTF8(*Q), "w"); UE_LOG(LogTemp, Display, TEXT("541| filming %d, %d by %d: %s"), Reel != nullptr, X, Y, *FilmTo); } if (Reel) { Frames++; fwrite(B.GetData(), 4, B.Num(), Reel); } }); } }
	{ FString S; if (FParse::Value(FCommandLine::Get(), TEXT("FFTry="), S, false)) S.ParseIntoArray(Try, TEXT(",")); }
	{ FString S; if (FParse::Value(FCommandLine::Get(), TEXT("FFPast="), S, false)) { TArray<FString> L; S.ParseIntoArray(L, TEXT(",")); for (const FString& Q : L) { FString K_, V_; if (Q.Split(TEXT(":"), &K_, &V_)) Past().Add(FName(*K_), V_); } } } // for a test: what you did as somebody else
	// how tired whoever this is
	{ static const TPair<const TCHAR*, float> Tired_[] = {{TEXT("Works"), .55f}, {TEXT("Ward"), 1}, {TEXT("Bakery"), .8f}, {TEXT("News"), .35f}, {TEXT("Room"), .45f}, {TEXT("Kitchen"), .3f}, {TEXT("Hall"), .75f}, {TEXT("Road"), .6f}, {TEXT("Table"), .7f}, {TEXT("Office"), .3f}, {TEXT("Plan"), .9f}, {TEXT("Silo"), .8f}, {TEXT("Senate"), .8f}, {TEXT("Top"), .7f}}; for (const auto& [Mp, K_] : Tired_) if (GetWorld()->GetMapName().Contains(Mp)) Me->Weary = K_; AFFHero::Heavy = 0; }
	{ const FString Here = GetWorld()->GetMapName(); auto In = [&Here](std::initializer_list<const TCHAR*> L) { for (const TCHAR* N : L) if (Here.Contains(N)) return true; return false; }; Me->bJumps = !In({TEXT("Count"), TEXT("Date"), TEXT("Kitchen"), TEXT("Ward"), TEXT("Note"), TEXT("Reel"), TEXT("Up"), TEXT("End"), TEXT("News"), TEXT("Night"), TEXT("Land"), TEXT("Limbo")}); Me->bClicks = !In({TEXT("Night"), TEXT("Room"), TEXT("Table"), TEXT("Land"), TEXT("Date"), TEXT("Pitch"), TEXT("Kitchen"), TEXT("Top"), TEXT("Up"), TEXT("End"), TEXT("Note"), TEXT("Reel")}); FFQuietRadio(); } // where Space or the mouse button already means something, they go on meaning it
	Me->OnLids = [this](int32 Q) { static bool bTold = false; if (Q == 0 && !bTold) Hint(TEXT("Press F to keep your eyes open."), 4); if (Q == 1) { bTold = true; Sfx(TEXT("gasp"), .2f); } if (Q == 2) { Sfx(TEXT("heart"), 1); Sfx(TEXT("gasp"), .5f); Hint(TEXT("You were gone for a second. Press F."), 4); } };
	Me->Way = &Route; Rifle = Thing(TEXT("rifle")); // each map is somebody's life; anywhere else is the first morning
	struct FLife { const TCHAR* Map; void (AFFStage::*Build)(); FFBeat (AFFStage::*Live)(); }; static const FLife Lives[] = {{TEXT("Works"), &AFFStage::BuildWorks, &AFFStage::Worker}, {TEXT("Ward"), &AFFStage::BuildWard, &AFFStage::Medic}, {TEXT("Bakery"), &AFFStage::BuildBakery, &AFFStage::Baker}, {TEXT("News"), &AFFStage::BuildNews, &AFFStage::Writer}, {TEXT("Room"), &AFFStage::BuildCensor, &AFFStage::Censor}, {TEXT("Kitchen"), &AFFStage::BuildKin, &AFFStage::Kin}, {TEXT("Hall"), &AFFStage::BuildClerk, &AFFStage::Clerk}, {TEXT("Road"), &AFFStage::BuildEvader, &AFFStage::Evader}, {TEXT("Land"), &AFFStage::BuildCountry, &AFFStage::Country}, {TEXT("Limbo"), &AFFStage::BuildLimbo, &AFFStage::Limbo}, {TEXT("Night"), &AFFStage::BuildBoard, &AFFStage::Midnight}, {TEXT("Count"), &AFFStage::BuildCount, &AFFStage::Census}, {TEXT("Table"), &AFFStage::BuildTable, &AFFStage::Colonel}, {TEXT("Pitch"), &AFFStage::BuildPitch, &AFFStage::Founder}, {TEXT("Office"), &AFFStage::BuildOwner, &AFFStage::Owner}, {TEXT("Plan"), &AFFStage::BuildPlan, &AFFStage::Planner}, {TEXT("Rally"), &AFFStage::BuildRally, &AFFStage::Politician}, {TEXT("Senate"), &AFFStage::BuildSenate, &AFFStage::Senator}, {TEXT("Silo"), &AFFStage::BuildSilo, &AFFStage::Officer}, {TEXT("Date"), &AFFStage::BuildDate, &AFFStage::Supper}, {TEXT("Bed"), &AFFStage::BuildBed, &AFFStage::Magnate}, {TEXT("Reel"), &AFFStage::BuildReel, &AFFStage::Winder}, {TEXT("Up"), &AFFStage::BuildUp, &AFFStage::BackUp}, {TEXT("End"), &AFFStage::BuildEnd, &AFFStage::Finale}, {TEXT("Lift"), &AFFStage::BuildLift, &AFFStage::LiftMan}, {TEXT("Mine"), &AFFStage::BuildMine, &AFFStage::Miner}, {TEXT("Train"), &AFFStage::BuildTrain, &AFFStage::Inspector}, {TEXT("Exchange"), &AFFStage::BuildExchange, &AFFStage::Telephonist}, {TEXT("Statue"), &AFFStage::BuildStatue, &AFFStage::BronzeMan}, {TEXT("Gallows"), &AFFStage::BuildGallows, &AFFStage::NewKnot}, {TEXT("Queue"), &AFFStage::BuildQueue, &AFFStage::InTheQueue}, {TEXT("Note"), &AFFStage::BuildNote, &AFFStage::Percussionist}, {TEXT("Top"), &AFFStage::BuildTop, &AFFStage::Cleaner}};
	if (!FFOnPath()) { const FString Here = GetWorld()->GetMapName(); if (!Here.Contains(Way_()[Fallen])) { Fallen = 0; while (Fallen < Way_().Num() - 1 && !Here.Contains(Way_()[Fallen])) Fallen++; } static bool bOnce = false; int32 Times = 0; if (!bOnce && FParse::Value(FCommandLine::Get(), TEXT("FFRound="), Times)) while (Times-- > 0) { int32 I = Fallen + 1; while (I < Way_().Num() && !Here.Contains(Way_()[I])) I++; if (I < Way_().Num()) Fallen = I; } bOnce = true; }
	if (const FFOneLife* L = FFOnPath() && bTitled ? FFLifeAt(Fallen) : nullptr; L && L->Build) // one of the seven: its own file knows what is there and what happens
	{
		if (L->Body) { Self = Fig(L->Body, 0, 40, 0, TEXT("idle")); Self->Show(false); Arms = Fig(L->Body, 0, 0, 0, TEXT("idle")); Arms->bHeld = true; for (const TCHAR* Q : {TEXT("Head"), TEXT("LThigh"), TEXT("RThigh")}) Arms->Hide(Q); Arms->AttachToComponent(Me->Rig, FAttachmentTransformRules::KeepRelativeTransform); Arms->Body->SetCastShadow(false); Arms->Show(false); bLying = true; } /* none: that life brings its own hands (Night, Desk) */
		L->Build(this); UE_LOG(LogTemp, Display, TEXT("541| the stage is up for %s: %d sounds, %d people"), L->Name, Heard.Num(), Cast.Num()); C.Run(L->Live(this)); return;
	}
	const FLife* One = nullptr; for (const FLife& L : Lives) if (GetWorld()->GetMapName().Contains(L.Map)) One = &L; if (One) (this->*One->Build)(); else { if (!Round(TEXT("Set"))) Upstairs().Reset(); BuildCamp(); } UE_LOG(LogTemp, Display, TEXT("541| the stage is up: %d sounds, %d people"), Heard.Num(), Cast.Num()); C.Run(One ? (this->*One->Live)() : Opening());
}

void AFFStage::EndPlay(const EEndPlayReason::Type Why) { if (Films && Tape.Num()) FFileHelper::SaveStringArrayToFile(Tape, *(FilmTo + TEXT(".txt")), FFileHelper::EEncodingOptions::ForceUTF8WithoutBOM); if (Reel) { pclose(Reel); Reel = nullptr; UE_LOG(LogTemp, Display, TEXT("541| filmed: %s, %d frames"), *FilmTo, Frames); } if (Tape.Num() && !Album.IsEmpty()) FFileHelper::SaveStringArrayToFile(Tape, *(Album / TEXT("sound.txt")), FFileHelper::EEncodingOptions::ForceUTF8WithoutBOM); C.Stop(); Each.Reset(); New.Reset(); if (Why == EEndPlayReason::Quit) JotLand(); if (GEngine && GEngine->GameViewport) GEngine->GameViewport->RemoveAllViewportWidgets(); /* whatever this place had hung up: its desk, its notes, its cards */ Super::EndPlay(Why); }

void AFFStage::Stop(int32 Id) { Gone.Add(Id); }
void AFFStage::SetRate(float K) { UGameplayStatics::SetGlobalTimeDilation(this, K); }

// Not your turn: you cannot move, or you sit there with nothing to touch while somebody talks. Space (or Enter) runs all of that by in the dark, and stops the moment there is something for you to do
// A thing to do with the keys is not a thing to sit through, and a scene that listens for Space keeps it: in the ward Space is the hands on his chest, and pressing it jumped over the whole of him dying (12-28, 3:24 AM)
static bool FFAsks(const FFFWords& Q) { if (!Q.bGoal) return false; for (const TCHAR* K : {TEXT("Hold "), TEXT("hold "), TEXT("lick"), TEXT("mouse"), TEXT("Space"), TEXT("SPACE"), TEXT("A, D"), TEXT("Type"), TEXT("type"), TEXT("Enter")}) if (Q.Sub.Contains(K, ESearchCase::CaseSensitive) || Q.Goal.Contains(K, ESearchCase::CaseSensitive)) return true; return false; }
int32 AFFStage::Skips(float Now)
{
	const bool bBySpace = !Me->Taken(false), bByEnter = !Me->Taken(true);
	static const bool bShort_ = FCString::Stristr(FCommandLine::Get(), TEXT("FFShort=")) != nullptr; /* the short without words: nothing written on the picture */ APlayerController* P = GetWorld()->GetFirstPlayerController(); const bool bAsked = P && P->bShowMouseCursor, bHeld_ = !bShort_ && !bTitle && !bAsked && !FFAsks(*W) && (bBySpace || bByEnter) && (!Me->bOn || (Me->bSeated && !Me->Things() && W->LineT > 0)); if (!bHeld_ && LockT > 5) UE_LOG(LogTemp, Display, TEXT("541| no control for %.0f s, until %.1f in %s, \"%s\""), LockT, Film, *UGameplayStatics::GetCurrentLevelName(this), *W->Goal); LockT = bHeld_ ? LockT + Now : 0; { static float Blk = 0; static bool bWord = false; const bool b_ = FMath::Max(W->Black, W->Shut) > .97f; if (b_) { Blk += Now; bWord |= !W->Title.IsEmpty() || W->LineT > 0; } else { if (Blk > 1.5f) UE_LOG(LogTemp, Display, TEXT("541| black for %.1f s, until %.1f in %s%s"), Blk, Film, *UGameplayStatics::GetCurrentLevelName(this), bWord ? TEXT(", with words") : TEXT(", nothing at all")); Blk = 0; bWord = false; } } Me->bSkips = LockT > .7f && FParse::Param(FCommandLine::Get(), TEXT("FFSkips")); if (LockT > .1f) W->SkipKey = bBySpace ? TEXT("Space to skip") : TEXT("Enter to skip"); W->SkipA = FMath::FInterpTo(W->SkipA, LockT > .7f && !bSkips && !Films && !FFOnPath() ? 1.f : 0.f, Now, 7); W->Cut = bSkips ? 1 : FMath::Max(0.f, W->Cut - Now * 4);
	if (!bSkips && ((LockT > .2f && !Films && /* nobody skips anything in a film */ ((bBySpace && Me->Raw(TEXT("SpaceBar"))) || (bByEnter && Me->Raw(TEXT("Enter"))))) || bSkipNow)) { bSkips = true; bSkipNow = false; SkipT = 0; bSkipOn = Me->bOn; SkipN = Me->Things(); SkipG = W->Goal; W->Cut = 1; W->LineT = 0; for (auto& V : Voices) if (V.Value.A.IsValid()) V.Value.A->Stop(); Voices.Reset(); UE_LOG(LogTemp, Display, TEXT("541| skips from %.1f"), Film); }
	return bSkips ? 24 : 1;
}
bool AFFStage::Turned_()
{
	APlayerController* P = GetWorld()->GetFirstPlayerController(); if ((SkipT += 1 / 15.f) < 100 && !((Me->bOn && !bSkipOn) || Me->Things() > SkipN || (Me->bOn && W->bGoal && W->Goal != SkipG) || (P && P->bShowMouseCursor))) return false; bSkips = false; W->LineT = 0; UE_LOG(LogTemp, Display, TEXT("541| skipped %.1f s"), SkipT); return true;
}

void FFTimes(AFFStage* S, bool b); void FFTimesTest(float Film); // FFTitle.cpp
void AFFStage::Tick(float Dt)
{
	// stop, if you like. It will all still be there
	if (Me->bHands) Me->Fingers(FMath::Min(float(FApp::GetDeltaTime()), .1f)); const bool bStopped = UGameplayStatics::IsGamePaused(this); FFTimesTest(Film); if (Me->Pressed(TEXT("Escape"))) { Held(!bStopped); return; } if (Me->Pressed(TEXT("Tab")) && !bTitle) { FFTimes(this, !bStopped); return; } { static float PauseAt = -1; static bool bRead = false; if (!bRead) { bRead = true; FParse::Value(FCommandLine::Get(), TEXT("FFPause="), PauseAt); } if (PauseAt > 0 && Film > PauseAt && !bStopped) { PauseAt = -1; if (FParse::Param(FCommandLine::Get(), TEXT("FFWhens"))) FFTimes(this, true); else Held(true); return; } /* the list behind Esc, for a picture of it */ } if (bStopped) { { static int32 Held_ = 0; if (++Held_ == 25) Snap(TEXT("held")); } /* what stands on the screen while it is stopped, for the album */ if (Me->Pressed(TEXT("Q"))) FPlatformMisc::RequestExit(false); return; }
	Super::Tick(Dt); float Now = FMath::Min(float(FApp::GetDeltaTime()), .1f); Dt = FMath::Min(Dt, .1f); FFFCast::Light(this, Now); FFFCast::Cap(this, Twin ? nullptr : Self); if (bLying && Me->bOn && !Me->bSeated) bLying = false; // whoever walks is not lying down: in twelve lives nobody said so, and your own body stayed where it was put, without its head, for you to walk round
	// nothing begins, and nothing is shown, until the picture has stopped stumbling: in the first seconds of a place the graphics chip is still getting its effects ready (12-28, a first start: 16.7 seconds of that inside the first 24 of play)
	{ static TWeakObjectPtr<AFFStage> Of, Ready; static float Dark0 = 0, Worst0 = 0; static TArray<float> Ring; if (Of.Get() != this) { Of = this; Dark0 = Worst0 = 0; Ring.Reset(); if (FApp::UseFixedTimeStep() || !FApp::CanEverRender()) Ready = this; }
	if (Ready.Get() != this) { const float Ms0 = float(FApp::GetDeltaTime()) * 1000; Ring.Add(Ms0); Worst0 = FMath::Max(Worst0, Ms0); Dark0 += Ms0 / 1000; if (Ring.Num() > 16) Ring.RemoveAt(0); TArray<float> S0 = Ring; S0.Sort(); const bool bEven = S0.Num() >= 16 && S0.Last() < S0[8] * 1.4f + 5; if (!bEven && Dark0 < 6.5f) { W->Shut = 1; return; } Ready = this; UE_LOG(LogTemp, Display, TEXT("541| dark for %.1f s until it ran evenly: %s, the longest frame %.0f ms, now %.0f"), Dark0, *UGameplayStatics::GetCurrentLevelName(this), Worst0, S0[S0.Num() / 2]); } }
	const int32 Times = Skips(Now); if (Times > 1) Dt = Now = 1 / 15.f; Beats++; if ((Me->bRobot || Me->bHands) && (Pulse += FApp::GetDeltaTime()) > 3) { UE_LOG(LogTemp, Display, TEXT("541| %.0f s, z %.1f, %.0f frames a second (game %.0f, drawing %.0f, card %.0f ms, %.0f%% fine), %d of ours up, %d of theirs, %d puffs"), Film, Me->Z, Beats / Pulse, FPlatformTime::ToMilliseconds(GGameThreadTime), FPlatformTime::ToMilliseconds(GRenderThreadTime), FPlatformTime::ToMilliseconds(RHIGetGPUFrameCycles()), Fine, Ours ? Ours->Up : 0, Theirs ? Theirs->Up : 0, Puffs.Num()); Pulse = 0; Beats = 0; }
	for (int32 Go_ = 0; Go_ < Times; Go_++)
	{
	T += Dt; C.Real = Now; Film += Now; C.Tick(Dt); if (SoundDesk) SoundDesk->Tick();
	Each.Append(MoveTemp(New)); New.Reset(); for (int32 i = 0; i < Each.Num(); i++) if (!Gone.Contains(Each[i].Id)) Each[i].F(Dt); Each.RemoveAll([this](const FEach& E) { return Gone.Contains(E.Id); }); Gone.Reset();
	for (int32 i = Later.Num() - 1; i >= 0; i--) if ((Later[i].Key -= Dt) <= 0) { auto F = MoveTemp(Later[i].Value); Later.RemoveAt(i); F(); }
	W->LineT = FMath::Max(0.f, W->LineT - Now); W->HintT = FMath::Max(0.f, W->HintT - Now); { static FString Was_; static float Since_ = 0; static const UObject* On_ = nullptr; if (On_ != this || Was_ != W->Goal) { On_ = this; Was_ = W->Goal; Since_ = Film; } const bool bSays = W->bGoal && (!bField || FMath::Fmod(Film - Since_, 45.f) < 8); W->GoalA = FMath::FInterpTo(W->GoalA, bSays ? 1.f : 0.f, Now, 5); } /* in the war what to do is said for eight seconds, and again after a while, and does not stand over the battle */ if (W->CardHold > 0) W->CardHold -= Now; W->CardT = FMath::FInterpTo(W->CardT, W->CardHold > 0 ? 1.f : 0.f, Now, 3.2f);
	if (Times > 1 && Turned_()) break;
	}
	if (PageStops > 0 && PageOf.Get() == this) { PageK = FMath::FInterpTo(PageK, FMath::SmoothStep(.30f, .70f, -Me->Pitch), Now, 5); Me->PupilBase = PageBase - PageStops * PageK; }
	{ const auto& Seen_ = Me->Cam->PostProcessSettings.WeightedBlendables.Array; W->Shut = Seen_.Num() > 1 && Seen_[1].Weight > .5f ? 0 : Me->Dark; } /* his eyes are shut, and you are falling through somebody else's: that has to be seen (it lay under the black from 12-28, 3 AM on) */ W->Prompt = Me->Prompt; W->bAim = bArmed && Me->bOn && Me->Zoom < .4f; /* with the sights before his eye they are what he aims by */ Cool -= Dt; Stag -= Dt; TickBits(Dt); if (Me->bRobot) Robot(Dt);
	if (Films) FScreenshotRequest::RequestScreenshot(FString(TEXT("reel")), true, false);
	if (Films) { static double Next = 0; static float Pace = 0; static double Read_ = 0, Last_ = 0, Soft_ = 0; const double Now_ = FPlatformTime::Seconds(); if (Last_ > 0 && Now_ - Last_ > 5) Soft_ = Now_ + 4; Last_ = Now_; if (Now_ - Read_ > .25) { Read_ = Now_; FString Pace_, To_; FParse::Value(FCommandLine::Get(), TEXT("FFReel="), To_); Pace = FFileHelper::LoadFileToString(Pace_, *(To_ / TEXT("pace"))) ? FCString::Atof(*Pace_) : 0; } /* it stood still, and whoever made it stand still is most likely at the Mac: four seconds at three a second, until the file says how it goes (12-28, 11:21 PM: it came back at fourteen and was stopped again after four seconds) */ if (Now_ < Soft_) Pace = Pace > 0 ? FMath::Min(Pace, 3.f) : 3; if (Pace > 0 && Now_ < Next) FPlatformProcess::Sleep(FMath::Min(.5f, float(Next - Now_))); Next = FMath::Max(Now_, Next) + (Pace > 0 ? 1. / Pace : 0); } // FOLDER/pace: at most so many frames in a real second (movie.sh writes it: gently while somebody is at this Mac)
	// on somebody's own screen (or -FFTune, to see how that goes): draw as finely as it can and still keep up. Unreal fills in the rest from the frames before
	if (bTune) // drawn at one steady size inside, whatever screen it is on, and filled out to that screen (12-28: it used to hunt between 38 and 80 in a hundred); and how evenly it goes, written down every ten seconds of anybody's play
	{
		FIntPoint Px(0, 0); if (GEngine && GEngine->GameViewport && GEngine->GameViewport->Viewport) Px = GEngine->GameViewport->Viewport->GetSizeXY();
		static int32 Wide = 0; static float Whole_ = 100, Size_ = 1; if (Px.X > 0 && Px.X != Wide) { Wide = Px.X; float Inner = 1326, Outer = 2412; FParse::Value(FCommandLine::Get(), TEXT("FFInner="), Inner); FParse::Value(FCommandLine::Get(), TEXT("FFOuter="), Outer);
			// two steps: Unreal fills Inner out to Outer from the frames before, and a plain stretch does the rest. On his 3600x2338 screen it filled out eight million points a frame, on the chip's time, and the charge ran at 34 to 45 frames a second (12-28, 6:15 AM)
			const float Half = FMath::Clamp(Outer / Wide, .5f, 1.f); Fine = FMath::Clamp(Inner * 100 / (Wide * Half), 45.f, 100.f); auto Say_ = [](const TCHAR* N, float X) { if (IConsoleVariable* V = IConsoleManager::Get().FindConsoleVariable(N)) V->Set(X, ECVF_SetByConsole); }; Say_(TEXT("r.SecondaryScreenPercentage.GameViewport"), Half * 100); Say_(TEXT("r.ScreenPercentage"), Fine); Whole_ = Fine; Size_ = 1; UE_LOG(LogTemp, Display, TEXT("541| the screen is %dx%d: drawn %.0f wide, filled out to %.0f"), Px.X, Px.Y, Wide * Half * Fine / 100, Wide * Half); }
		// sixty a second, evenly: on a screen of 120 a loose 55 to 70 looks worse than that. (Unreal's own user settings take the cap of DefaultEngine.ini off again at every start: 12-28, 7:13 AM)
		{ static IConsoleVariable* const Cap = IConsoleManager::Get().FindConsoleVariable(TEXT("t.MaxFPS")); static const bool bLoose = FCString::Stristr(FCommandLine::Get(), TEXT("t.MaxFPS")) != nullptr; if (Cap && !bLoose && Cap->GetFloat() != 60) Cap->Set(60.f, ECVF_SetByConsole); }
		// Sixty comes before size. When frames are late and it is the chip that is late, the picture is drawn a step smaller; never below three quarters, and up again only when there has been room for a while. (By the late frames, not by the chip's time alone: with time to spare it slows itself down and seems busy. The first of these, 12-28, went by that time and hunted between 38 and 80 in a hundred for all to see)
		{
			// the three places with a crowd begin at the size they come down to anyway, or their first three seconds run at 40 to 50 (12-29)
			static TWeakObjectPtr<UWorld> Room_; static int32 Rest_ = 0; static bool Hold_ = false; if (Room_ != GetWorld()) { Room_ = GetWorld(); Rest_ = 180; /* the fall into it */ const FString L_ = UGameplayStatics::GetCurrentLevelName(this); const float Most_ = L_ == TEXT("Senate") ? .8f : L_ == TEXT("Rally") || L_ == TEXT("Note") ? .85f : 1.f; Hold_ = Most_ < 1; if (Size_ > Most_ && !FCString::Stristr(FCommandLine::Get(), TEXT("FFSteady")) && !FCString::Stristr(FCommandLine::Get(), TEXT("FFSets="))) { Size_ = Most_; Fine = Whole_ * Size_; if (IConsoleVariable* V = IConsoleManager::Get().FindConsoleVariable(TEXT("r.ScreenPercentage"))) V->Set(Fine, ECVF_SetByConsole); UE_LOG(LogTemp, Display, TEXT("541| drawn at %.0f in a hundred from the door on: a crowd"), Size_ * 100); } }
			static const bool bSteady = [] { for (const TCHAR* F : {TEXT("FFSets="), TEXT("FFCost="), TEXT("FFInner="), TEXT("FFSteady")}) if (FCString::Stristr(FCommandLine::Get(), F)) return true; return false; }(); static TArray<float> Chip, Took; static int32 Behind_ = 0, Calm = 0, Shy = 5; const float Q_ = FPlatformTime::ToMilliseconds(RHIGetGPUFrameCycles()), F_ = float(FApp::GetDeltaTime()) * 1000; if (Rest_ > 0) Rest_--;
			// what stands still has its shadow drawn once and kept. At the door that is before its fine shape has come from the disk, so the shadow of a rough one stayed for good: slanted black bars on the back wall of the Senate (12-29, 12:53 PM). So all of them are drawn anew for half a second while you still fall into the place
			if (Rest_ == 105 || Rest_ == 75) if (IConsoleVariable* V = IConsoleManager::Get().FindConsoleVariable(TEXT("r.Shadow.Virtual.Cache"))) V->Set(Rest_ == 75 ? 1 : 0, ECVF_SetByConsole);
			if (!bSteady && F_ < 100 && !(Hold_ && Rest_ > 0)) { Chip.Add(Q_); Took.Add(F_); Behind_ += F_ > 18.5f ? 1 : 0; }
			if (Chip.Num() >= 45) { Chip.Sort(); Took.Sort(); const float Mid = Chip[22]; if (Took[22] > 17.f) Behind_ = 45; /* every frame a little late is late too: a place that needed 17 to 18 ms ran on at 56 a second, and none of its frames counted (Senate, Rally, One note, 12-29) */ const int32 Behind0 = Behind_; float To_ = Size_; if (Behind_ > 7 && Mid > 14.5f) { if (Calm < 0) Shy = FMath::Min(40, Shy * 2); /* it had only just gone up */ To_ -= .05f; Calm = 0; } else if (Behind_ < 2 && Mid < 12.5f) { if (++Calm > Shy) { To_ += .05f; Calm = -4; } } else if (Calm > 0) Calm = 0; Chip.Reset(); Took.Reset(); Behind_ = 0; To_ = FMath::Clamp(To_, .75f, 1.f); /* and when that is not enough: no reflections and no lit haze before it is late (12-28, 4:02 PM: two voice programs beside him took half the chip, and he played at 37 to 52) */ { static int32 Shed_ = 0; const int32 Want_ = Size_ <= .76f /* the smallest size has been tried, not only asked for */ && Behind0 > 7 && Mid > 16.f && Rest_ <= 0 /* not while you still fall into the place: the eye you fall through costs 3 ms, and what went then stayed away (12-29, 12:22 PM) */ ? 1 : Shed_ && To_ > .92f ? 0 : Shed_; if (Want_ != Shed_) { Shed_ = Want_; for (const TCHAR* N_ : {TEXT("r.Lumen.Reflections.Allow"), TEXT("r.VolumetricFog")}) if (IConsoleVariable* V_ = IConsoleManager::Get().FindConsoleVariable(N_)) V_->Set(Shed_ ? 0 : 1, ECVF_SetByConsole); UE_LOG(LogTemp, Display, TEXT("541| %s reflections and lit haze: the chip needs %.1f ms"), Shed_ ? TEXT("without") : TEXT("with"), Mid); } }
				if (FMath::Abs(To_ - Size_) > .01f) { Size_ = To_; Fine = Whole_ * Size_; if (IConsoleVariable* V = IConsoleManager::Get().FindConsoleVariable(TEXT("r.ScreenPercentage"))) V->Set(Fine, ECVF_SetByConsole); UE_LOG(LogTemp, Display, TEXT("541| drawn at %.0f in a hundred of its size: the chip needs %.1f ms (%.0f s, z %.0f)"), Size_ * 100, Mid, Film, Me->Z); } }
		}
		static TArray<float> Ms; static double Card = 0, Think = 0, Draw = 0; static int32 Settle = 0; const float M = float(FApp::GetDeltaTime()) * 1000; if (Settle > 0) Settle--; else { Ms.Add(M); Card += FPlatformTime::ToMilliseconds(RHIGetGPUFrameCycles()); Think += FPlatformTime::ToMilliseconds(GGameThreadTime); Draw += FPlatformTime::ToMilliseconds(GRenderThreadTime); }
		// why a frame was long. Little worked through in it: the Mac was busy with somebody else, or the game was stopped from outside. Much: it was us
		{ static double CpuWas = 0; static int64 FromDisk = 0, Pushed = 0; static int32 Said = 0; rusage Us; getrusage(RUSAGE_SELF, &Us); const double Cpu = (Us.ru_utime.tv_sec + Us.ru_stime.tv_sec) * 1000. + (Us.ru_utime.tv_usec + Us.ru_stime.tv_usec) / 1000.; if (M > 60 && CpuWas > 0 && Said < 150) { Said++; UE_LOG(LogTemp, Display, TEXT("541| a long frame: %.0f ms at %.1f s, z %.1f; %.0f ms of processor worked in it (game %.0f, drawing %.0f, card %.0f), %d pipelines in the making, %lld pages from disk, pushed aside %lld times"), M, Film, Me->Z, Cpu - CpuWas, FPlatformTime::ToMilliseconds(GGameThreadTime), FPlatformTime::ToMilliseconds(GRenderThreadTime), FPlatformTime::ToMilliseconds(RHIGetGPUFrameCycles()), PipelineStateCache::GetNumActivePipelinePrecompileTasks(), int64(Us.ru_majflt) - FromDisk, int64(Us.ru_nivcsw) - Pushed); } CpuWas = Cpu; FromDisk = Us.ru_majflt; Pushed = Us.ru_nivcsw; }
		static TArray<FString> Sets; static int32 Turn_ = -1; static float Span_ = 0; if (!Span_) { Span_ = 10; FParse::Value(FCommandLine::Get(), TEXT("FFPace="), Span_); FString S; if (FParse::Value(FCommandLine::Get(), TEXT("FFSets="), S, false)) S.ParseIntoArray(Sets, TEXT("|")); } // -FFSets="a 1,b 2|a 2,b 3" -FFPace=5: one set of settings after another, round and round, and what each costs
		if ((FineT += M / 1000) > Span_ && Ms.Num()) { Ms.Sort(); const int32 N = Ms.Num(); int32 Late = 0; for (const float V : Ms) Late += V > 20 ? 1 : 0; UE_LOG(LogTemp, Display, TEXT("541| pace: %s at %.0f s, z %.0f: %d frames in %.1f s, half under %.1f ms, 95 of 100 under %.1f, worst %.0f, %d late; card %.1f, game %.1f, drawing %.1f ms; %dx%d"), *UGameplayStatics::GetCurrentLevelName(this), Film, Me->Z, N, FineT, Ms[N / 2], Ms[N * 95 / 100], Ms.Last(), Late, Card / N, Think / N, Draw / N, Px.X, Px.Y); if (Sets.Num()) { UE_LOG(LogTemp, Display, TEXT("541| these %d: card %.2f ms, game %.2f, drawing %.2f, z %.0f"), Turn_, Card / N, Think / N, Draw / N, Me->Z); Turn_ = (Turn_ + 1) % Sets.Num(); TArray<FString> Q; Sets[Turn_].ParseIntoArray(Q, TEXT(",")); for (const FString& C1 : Q) GEngine->Exec(GetWorld(), *C1); Settle = 8; } Ms.Reset(); Card = Think = Draw = 0; FineT = 0; }
	}
	if (Cost > 0 && Film > Cost) { Cost = 0; GEngine->Exec(GetWorld(), TEXT("r.ProfileGPU.ShowUI 0")); GEngine->Exec(GetWorld(), TEXT("ProfileGPU")); } // what one frame costs, written in the log
	{ static float Who = -1; if (Who < 0) { Who = 0; FParse::Value(FCommandLine::Get(), TEXT("FFWho="), Who); } if (Who > 0 && Film > Who) { Who = 0; struct FKind { int32 N = 0; int64 Tri = 0; }; TMap<FString, FKind> Slow, Quick; for (TObjectIterator<UPrimitiveComponent> It; It; ++It) // -FFWho=12: who is drawn, and who throws a shadow, without the engine's quick way (Nanite)
	{
		if (It->GetWorld() != GetWorld() || !It->SceneProxy || !It->IsVisible()) continue; FString N = It->GetClass()->GetName(); int32 Many = 1; int64 Tri = 0;
		if (const USkinnedMeshComponent* K = ::Cast<USkinnedMeshComponent>(*It)) { if (const USkinnedAsset* A = K->GetSkinnedAsset()) { N += TEXT(" ") + A->GetName(); if (const FSkeletalMeshRenderData* D = A->GetResourceForRendering()) if (D->LODRenderData.Num()) Tri = D->LODRenderData[0].GetTotalFaces(); } if (const UInstancedSkinnedMeshComponent* I = ::Cast<UInstancedSkinnedMeshComponent>(*It)) Many = I->GetInstanceCount(); }
		else if (const UStaticMeshComponent* S = ::Cast<UStaticMeshComponent>(*It)) { if (S->GetStaticMesh()) { N += TEXT(" ") + S->GetStaticMesh()->GetName(); Tri = S->GetStaticMesh()->GetNumTriangles(0); } if (const UInstancedStaticMeshComponent* I = ::Cast<UInstancedStaticMeshComponent>(*It)) Many = I->GetInstanceCount(); }
		FKind& F = (It->SceneProxy->IsNaniteMesh() ? Quick : Slow).FindOrAdd(N + (It->CastShadow ? TEXT(" +shadow") : TEXT(""))); F.N += Many; F.Tri += Tri * Many;
	}
	for (TMap<FString, FKind>* M : {&Slow, &Quick}) { M->ValueSort([](const FKind& A, const FKind& B) { return A.Tri > B.Tri; }); int32 Row = 0; for (const auto& P : *M) if (Row++ < 26) UE_LOG(LogTemp, Display, TEXT("541| %s: %d of %s, %lld triangles"), M == &Slow ? TEXT("slow way") : TEXT("quick way"), P.Value.N, *P.Key, P.Value.Tri); } } }
	if (Try.Num() > 1 && ShutterT < Shutter * .7f && Tried != Frames) { Tried = Frames; const FString V = Try[1 + Frames % (Try.Num() - 1)]; GEngine->Exec(GetWorld(), *(Try[0] + TEXT(" ") + V)); UE_LOG(LogTemp, Display, TEXT("541| picture %04d has %s at %s"), Frames, *Try[0], *V); } // -FFTry="setting,1,2,3": the next picture gets the next of them
	{ static float Stay = -1; static TWeakObjectPtr<AFFStage> Went; static TSet<FString> Been; if (Stay < 0) { Stay = 0; FParse::Value(FCommandLine::Get(), TEXT("FFTour="), Stay); } if (Stay > 0 && Went.Get() != this) { const FString Here = UGameplayStatics::GetCurrentLevelName(this); const bool bOld = Been.Contains(Here); if (Film > (bOld ? .2f : Stay)) { Went = this; Been.Add(Here); if (!bOld) UE_LOG(LogTemp, Display, TEXT("541| tour: %s holds"), *Here); if (Fallen + 1 >= Way_().Num()) { UE_LOG(LogTemp, Display, TEXT("541| been everywhere, %d places"), Been.Num()); FPlatformMisc::RequestExit(false); return; } Leave(); return; } } } // -FFTour=12 -FFOn: a look into every life there is, one after another, once each, and then it closes
	{ static int32 Peek = -1; if (Peek < 0) { Peek = 0; FParse::Value(FCommandLine::Get(), TEXT("FFPeek="), Peek); } if (Peek > 0 && Shutter > 0 && GEngine && GEngine->GameViewport) GEngine->GameViewport->bDisableWorldRendering = ShutterT > Peek * Now && ShutterT < Shutter - 2 * Now; } // -FFPeek=20: only the twenty frames before each picture are drawn, which is a tenth of the work
	if (Shutter > 0 && (ShutterT -= Now) <= 0) { ShutterT = Shutter; static int32 Page = 0; Frames++; Snap(*FString::Printf(TEXT("%04d"), Page++)); } // (one album, however many lives there are in it)
}

// ---------------------------------------------------------------- words
bool FFCut(const FString& Line); // FFMix.cpp: 415 lines that carry nothing
// -FFSay=FILE: its lines, one to a row, are said again although they are cut (for a film, without packing anew)
static bool Unsaid(const FString& Line)
{
	static TSet<FString> Again; static bool bRead = false;
	if (!bRead) { bRead = true; FString P; TArray<FString> L; if (FParse::Value(FCommandLine::Get(), TEXT("FFSay="), P) && FFileHelper::LoadFileToStringArray(L, *P)) for (const FString& Q : L) if (Q.Len()) Again.Add(Q); if (Again.Num()) UE_LOG(LogTemp, Display, TEXT("541| %d lines are said again"), Again.Num()); }
	return !Again.Contains(Line) && FFCut(Line);
}
FFBeat AFFStage::Say(FString Who, FString Line, float S, AFFFigure* By)
{
	if (Unsaid(Line)) { bShout = false; co_return; }
	const bool bCalled = bShout; bShout = false; const int32 Id = ++LineId; float L = S > 0 ? S : FMath::Max(1.3f, Line.Len() * .055f + 1.f); bool bAloud = false; if (bSkips) { co_await C.Wait(L); co_return; }
	USoundBase* V = nullptr; if (Who == TEXT("You")) V = Sound(FString::Printf(TEXT("V_%08x"), Stamp(TEXT("You@") + UGameplayStatics::GetCurrentLevelName(this) + TEXT("|") + Line))); if (!V && !Who.IsEmpty()) V = Sound(FString::Printf(TEXT("V_%08x"), Stamp(Who + TEXT("|") + Line))); // whoever you are here has a voice of his own; two of you may say the same word
	// One voice at a time, whoever it is ("so many voices going on bro", 12-28, 4:05 PM): the next one waits until the last has finished and a breath more; a shout in passing is not said at all while somebody talks, or within five seconds of it
	if (V)
	{
		static TWeakObjectPtr<AFFStage> On_; static float Last_ = -99; if (On_.Get() != this) { On_ = this; Last_ = -99; } auto Talks = [this, Who] { for (const auto& Q : Voices) if (Q.Key != Who && Q.Value.End > Film) return true; return false; }; auto Ended = [this, Who] { float E = -99; for (const auto& Q : Voices) if (Q.Key != Who) E = FMath::Max(E, Q.Value.End); return E; }; Last_ = FMath::Max(Last_, FMath::Min(Ended(), Film));
		if (bCalled && (Talks() || Film - Last_ < 5)) { UE_LOG(LogTemp, Display, TEXT("541| not said, somebody else is talking: %s: %s"), *Who, *Line); co_return; }
		if (Talks()) { co_await C.WaitOr([Talks] { return !Talks(); }, 14); co_await C.Wait(.3f); } if (!IsValid(this)) co_return; Last_ = Film + V->GetDuration();
	}
	if (V) { Shut(Who); Note(TEXT("sfx"), V->GetName(), 1.35f); Voices.Add(Who, {UGameplayStatics::SpawnSound2D(this, V, 1.35f), V->GetName(), Film + V->GetDuration()}); L = FMath::Max(S > 0 ? S : 0.f, V->GetDuration() + .18f); bAloud = true; UE_LOG(LogTemp, Display, TEXT("541| says %.1f to %.1f, z %.1f, %s: %s"), Film, Film + V->GetDuration(), Me->Z, *Who, *Line); }
	if (!By && V && Who != TEXT("You")) for (AFFFigure* F : Cast) if (IsValid(F) && F->Name == Who && F->bAlive && F->Shown()) { By = F; break; }
	if (By) { By->Talk(L * .9f); if (V) By->Speak(V->GetName()); } W->Who = Who; W->Line = Line; W->LineT = L + .25f; const float End = Film + L; co_await C.WaitOr([this, Id] { return LineId != Id; }, L);
	if (bAloud && Film < End) co_await C.WaitOr([this, Who] { return !Voices.Contains(Who); }, End - Film); // somebody else may take the words off the screen, not out of a mouth
}
// a line of the Clock's. What nobody could have recorded for him, he says in ticks
FFBeat AFFStage::Tock(FString Line)
{
	if (Unsaid(Line)) co_return;
	USoundBase* V = Sound(FString::Printf(TEXT("V_%08x"), Stamp(TEXT("Clock|") + Line))); const float L = V ? V->GetDuration() : FMath::Max(1.6f, Line.Len() * .062f); if (Ticker) Ticker->Say(L * .96f); if (!V) for (float A = 0; A < L * .92f; A += Rnd(.09f, .17f)) Sfx(TEXT("tick"), Rnd(.22f, .5f), 0, A + .01f, Rnd(1.15f, 1.9f)); co_await Say(TEXT("Clock"), Line, V ? 0 : L + .5f);
}
void AFFStage::Shut(const FString& Who) { if (const FVoice* V = Voices.Find(Who)) { if (V->End > Film) { Note(TEXT("cut"), V->N); if (V->A.IsValid()) V->A->FadeOut(.05f, 0); if (W->Who == Who) W->LineT = FMath::Min(W->LineT, .45f); /* and his words go with his voice: a dead man's sentence stood there for six seconds (12-28, 7:40 PM) */ for (AFFFigure* F : Cast) if (IsValid(F) && F->Says == V->N) F->Hush(); } Voices.Remove(Who); } }
FFBeat AFFStage::Said(FString Who, float Early, float Most) { co_await C.WaitOr([this, Who, Early] { const FVoice* V = Voices.Find(Who); return !V || Film > V->End - Early; }, Most); }
void FFTold(bool bGoal, const FString& S); // FFHero.cpp
void AFFStage::Hint(const FString& S, float Sec) { if (FFOnPath()) { FFTold(false, S); return; } /* no word, no instruction on the picture */ W->Hint = S; W->HintT = Sec; FFTold(false, S); }
void AFFStage::Goal(const FString& A, const FString& B) { W->bGoal = !A.IsEmpty() && !FFOnPath(); FFTold(true, A.IsEmpty() ? A : A + TEXT(" ") + B); if (W->bGoal) { W->Goal = A; W->Sub = B; } }
void AFFStage::Roll(const FString& S) { if (Me && Me->bOn && UGameplayStatics::GetCurrentLevelName(this) == TEXT("Set")) return; /* no list growing down the side of the battle */ W->Roll.Add(S); if (W->Roll.Num() > 9) W->Roll.RemoveAt(0); }
FFBeat AFFStage::Card(FString K, FString Title, FString Line, float Secs) { W->Kicker = K; W->Title = Title; W->Lines = {Line}; W->CardHold = Secs; co_await C.Wait(Secs); }

// ---------------------------------------------------------------- sound
USoundBase* AFFStage::Sound(const FString& N)
{
	if (TObjectPtr<USoundBase>* S = Heard.Find(FName(*N))) return *S;
	int32 K = 0; while (Heard.Contains(FName(*FString::Printf(TEXT("%s%d"), *N, K + 1)))) K++; if (!K) return nullptr; static TMap<FName, int32> Last_; int32 I = FMath::RandRange(1, K), &Was = Last_.FindOrAdd(FName(*N)); if (K > 1 && I == Was) I = I % K + 1; Was = I; return Heard[FName(*FString::Printf(TEXT("%s%d"), *N, I))].Get(); // never the same one twice running
}
// (Sfx, Loop, Hush and Music are in FFMix.cpp: the desk everything passes through)

// ---------------------------------------------------------------- people
AFFFigure* AFFStage::Fig(const TCHAR* B, double X, double Z, float Ry, const TCHAR* Pose, bool bGun, const TCHAR* N)
{
	const FString Own = FFFCast::Body(this, B, N); const TCHAR* Bd = *Own; USkeletalMesh* M = LoadObject<USkeletalMesh>(nullptr, *FString::Printf(TEXT("/Game/People/%s/%s.%s"), Bd, Bd, Bd)); AFFFigure* F = GetWorld()->SpawnActor<AFFFigure>(); if (!M) UE_LOG(LogTemp, Warning, TEXT("541| no body %s"), Bd); F->Name = N; F->Wear(M, FString::Printf(TEXT("/Game/People/%s/Moves"), Bd)); FFFCast::Dress(F, B); if (bGun && Rifle) F->Give(Rifle, FVector(28, 0, -5), FRotator::ZeroRotator); F->At(X, Ground(X, Z), Z, Ry); F->Set(Pose, 99); Cast.Add(F); return F;
}

void FFShot(AFFStage* S, AFFFigure* F, FVector Way); void FFPool(AFFStage* S, AFFFigure* F);
// how each of them goes
void AFFStage::Kill(AFFFigure* F, const TCHAR* How)
{
	if (!F || !F->bAlive) return; const FString H(How); const double X = F->X, Y = F->Y, Z = F->Z;
	if (H == TEXT("shell")) { F->bAlive = false; F->Show(false); Boom(X, Z, .85f, false); Bits(FFSpace::P(X, Y + .5, Z), F->Name.IsEmpty() ? 9 : 22, 6.5f, 3.6f); for (int32 i = 0; i < 4; i++) Stain(X + Rnd(-1, 1), Z + Rnd(-1, 1), Rnd(.7f, 1.7f)); }
	else if (H == TEXT("wire")) { F->Set(TEXT("hang"), 5); F->bAlive = false; F->Y = Ground(X, Z) + .28; F->Ry += 1; F->Rx = .5f; Blood(FFSpace::P(X, Y + 1.2, Z), FVector::ZeroVector); }
	else if (H == TEXT("sit")) { F->Set(TEXT("sitsleep"), 4); F->bAlive = false; F->LidSet = 0; F->Y = Ground(X, Z) - .02; F->Drop(); }
	else { FFShot(this, F, FVector(0, 1, 0)); F->Die(); F->Y = Ground(X, Z); Blood(FFSpace::P(X, Y + 1.3, Z), FVector(0, 1, .3f), 26); for (int32 i = 0; i < 2; i++) Stain(X + Rnd(-.4f, .4f), Z + Rnd(-.4f, .4f), Rnd(.12f, .26f)); FFPool(this, F); /* where he lies, not where he stood */ const float D = FVector2D(X - Me->X, Z - Me->Z).Size(); if (D < 18) Sfx(TEXT("squelch"), FMath::Clamp(1 - D / 18, .1f, .8f), FMath::Clamp(float(X - Me->X) / 6, -1.f, 1.f)); }
	if (H != TEXT("sit") && H != TEXT("wire")) { FString First, Rest; if (F->Name.Split(TEXT(" "), &First, &Rest)) Shut(First); } // in the middle of a word
	if (!F->Name.IsEmpty()) Roll(F->Name);
}

void AFFStage::Hurt(bool bFromGun, bool bHard)
{
	if (Stag > 0 && !bHard) return; if (bFromGun && Ours) { AFFHerd::FMan* M = Ours->Near(Me->X, Me->Z); if (M && FVector2D(M->X - Me->X, M->Z - Me->Z).Size() < 3.4) { Ours->Fell(*M); Spill(M->X, M->Y, M->Z); return; } } // somebody else gets it
	Stag = 1.5f; Hurts++; Me->Blood = FMath::Min(1.f, Me->Blood + .5f); Me->Shake = 1; Sfx(TEXT("squelch")); Sfx(TEXT("gasp")); C.Run([](AFFStage* S) -> FFBeat { const float E = S->Me->Eye; co_await S->C.Tween(.18f, [S, E](float K) { S->Me->Eye = FMath::Lerp(E, .85f, K); }); co_await S->C.Sleep(.4f); co_await S->C.Tween(.5f, [S](float K) { S->Me->Eye = FMath::Lerp(.85f, 1.62f, K); }); }(this));
}

FFBeat AFFStage::Over(float S, TFunction<void(float)> F, float First) { if (First > 0) co_await C.Sleep(First); co_await C.Tween(S, MoveTemp(F)); }
FVector AFFStage::Lens(double X, double Y, double Z) const { return Me->Cam->GetComponentTransform().TransformPosition(FVector(-Z, X, Y) * 100); }
FFBeat AFFStage::LookOver(FVector At, float S)
{
	const float Y0 = Me->WantYaw, P0 = Me->WantPitch; Me->Look(At); const float Y1 = Y0 + FMath::FindDeltaAngleRadians(Y0, Me->WantYaw), P1 = Me->WantPitch; Me->WantYaw = Y0; Me->WantPitch = P0; const FVector2D From_(Me->X, Me->Z); co_await C.Tween(S, [this, Y0, P0, Y1, P1, From_](float K) { if (FVector2D::Distance(FVector2D(Me->X, Me->Z), From_) > 3) return; /* the scene has gone on without it: he looked away from the noose for ten seconds (12-28, 9:20 PM) */ Me->WantYaw = FMath::Lerp(Y0, Y1, K); Me->WantPitch = FMath::Lerp(P0, P1, K); });
}
// what was heard and when, so that a silent film can be given its sound afterwards
void AFFStage::Note(const TCHAR* Kind, const FString& N, float V, float Pan, float Pitch) { if (!Album.IsEmpty() || Films) Tape.Add(FString::Printf(TEXT("%.3f\t%s\t%s\t%.3f\t%.3f\t%.3f"), Films ? Frames / 30.f : Film, Kind, *N, V, Pan, Pitch)); }
void AFFStage::Snap(const TCHAR* N) { if (!Album.IsEmpty()) FScreenshotRequest::RequestScreenshot(Album / (FString(N) + TEXT(".png")), true, false); }
FFBeat AFFStage::Lids(float To, float S) { if (To > .02f && To < .98f) co_return; /* shut or open, nothing in between */ Me->LidRate = FMath::Abs(Me->Lid - To) / FMath::Max(.02f, S); Me->LidWant = To; co_await C.Sleep(S + .06f); }

// ---------------------------------------------------------------- what goes off
void AFFStage::Smoke(FVector P, float S, float A, FLinearColor Col, float Life) { FFFPuff Q; Q.P = P; Q.V = FVector(Rnd(-20, 20), Rnd(-10, 30), Rnd(20, 70)); Q.C = Col; Q.S = S; Q.Grow = S * 1.5f; Q.Life = Life * Rnd(.7f, 1.3f); Q.A = A; Q.Seed = R.FRand(); Q.Roll = Rnd(0, 6.28f); Q.Spin = Rnd(-.5f, .5f); Q.Drag = .8f; Puff(Q); }

void AFFStage::Boom(double X, double Z, float K, bool bBlast)
{
	const double Y = Ground(X, Z); const FVector P = FFSpace::P(X, Y, Z); const float D = FVector2D(X - Me->X, Z - Me->Z).Size(), Pan = FMath::Clamp(float(X - Me->X) / 30, -1.f, 1.f);
	auto Up = [&](float Out, float Rise) { const float A = Rnd(0, 6.283f), V = R.FRand() * Out; return FVector(FMath::Cos(A) * V, FMath::Sin(A) * V, Rnd(.35f, 1) * Rise); };
	for (int32 i = 0; i < 12; i++) { FFFPuff Q; Q.P = P + FVector(0, 0, 40); Q.V = Up(700, 900) * K; Q.S = Rnd(50, 130) * K; Q.Grow = 260 * K; Q.Life = Rnd(.18f, .42f); Q.A = .95f; Q.C = FLinearColor(.12f, .06f, .03f); Q.Glow = Rnd(9, 20); Q.Drag = 4; Q.Seed = R.FRand(); Q.Roll = Rnd(0, 6.28f); Puff(Q); }
	// the ground, going up: a tall dark fan first, then the smoke that hangs about
	for (int32 i = 0; i < 26; i++) { FFFPuff Q; Q.P = P + FVector(Rnd(-60, 60), Rnd(-60, 60), 20); Q.V = Up(420, 1750) * K; Q.S = Rnd(25, 95) * K; Q.Grow = Rnd(80, 200) * K; Q.Life = Rnd(1.f, 2.8f); Q.A = Rnd(.60f, .95f); Q.C = FLinearColor(.036f, .031f, .026f) * Rnd(.7f, 1.3f); Q.G = 620; Q.Drag = 1.1f; Q.Seed = R.FRand(); Q.Roll = Rnd(0, 6.28f); Q.Spin = Rnd(-1.2f, 1.2f); Puff(Q); }
	for (int32 i = 0; i < 18; i++) { const float High = R.FRand(), Near = 1 - .5f * High; FFFPuff Q; Q.P = P + FVector(Rnd(-170, 170) * Near, Rnd(-170, 170) * Near, 20 + 380 * High) * K; Q.V = Up(340, 320) * K; Q.S = Rnd(60, 170) * (1.15f - .5f * High) * K; Q.Grow = Rnd(60, 170) * K; Q.Life = Rnd(2.5f, 7); Q.A = Rnd(.30f, .52f); Q.C = FLinearColor(.056f, .050f, .044f) * Rnd(.65f, 1.3f); Q.Drag = 1.6f; Q.G = Rnd(-45, -4); Q.Seed = R.FRand(); Q.Roll = Rnd(0, 6.28f); Q.Spin = Rnd(-.3f, .3f); Puff(Q); }
	Bits(P + FVector(0, 0, 25), 34, 13 * K, 6 * K, false); const bool bDay = Ours != nullptr; Flash(P + FVector(0, 0, 140), bDay ? FLinearColor(1, .68f, .42f) : FLinearColor(1, .55f, .22f), (bDay ? 850 : 7000) * K, (bDay ? 1400 : 2600) * K, .13f); /* by day: at 7000 a burst behind you turned everybody in front to gold (12-28) */ Stain(X, Z, 3 * K, true);
	Sfx(D > 22 ? TEXT("boom_far") : TEXT("boom"), FMath::Clamp(1.25f - D / 60, .15f, 1.2f), Pan, D / 340); Me->Shake = FMath::Min(1.3f, Me->Shake + FMath::Clamp(1.4f - D / 16, 0.f, 1.f));
	if (bBlast) for (AFFHerd* H : {Ours.Get(), Theirs.Get()}) if (H) { const int32 N = H->Blast(X, Z, 3.1f * K); if (N) Bits(P + FVector(0, 0, 70), FMath::Min(30, N * 5), 8 * K, 4 * K); }
}

void AFFStage::Blood(FVector P, FVector D, int32 N)
{
	// one cloud at the wound, gone in a blink, and a lot of small drops that fall
	for (int32 i = 0; i < FMath::Max(3, N / 5); i++) { FFFPuff Q; Q.P = P + FVector(Rnd(-5, 5), Rnd(-5, 5), Rnd(-6, 6)); Q.V = D * Rnd(60, 190) + FVector(Rnd(-26, 26), Rnd(-26, 26), Rnd(-10, 40)); Q.S = Rnd(5, 11); Q.Grow = 85; Q.Life = Rnd(.22f, .5f); Q.A = .42f; Q.G = 120; Q.C = FLinearColor(.12f, .004f, .004f); Q.Seed = R.FRand(); Q.Roll = Rnd(0, 6.28f); Q.Drag = 4.5f; Puff(Q); }
	for (int32 i = 0; i < N * 2; i++) { FFFPuff Q; Q.P = P + FVector(Rnd(-6, 6), Rnd(-6, 6), Rnd(-8, 8)); Q.V = D * Rnd(80, 420) + FVector(Rnd(-120, 120), Rnd(-120, 120), Rnd(-20, 250)); Q.S = Rnd(.35f, 1.5f); Q.Grow = 0; Q.Life = Rnd(.5f, 1.f); Q.A = 1; Q.G = 980; Q.C = FLinearColor(.10f, .003f, .003f); Q.Seed = R.FRand(); Q.Roll = Rnd(0, 6.28f); Q.Drag = .2f; Puff(Q); }
}

static const FLinearColor Dried(.040f, .0062f, .0048f); // blood, not paint: a seventh as much green as red
// how the ground lies under a stain: along its slope, turned any way round; Deep: how far it is uneven there, in cm
FQuat FFSlope(AFFStage* S, double X, double Z, float Rad, double& Deep)
{
	const double H = Rad * .6, G = S->Ground(X, Z), A = S->Ground(X + H, Z), B = S->Ground(X - H, Z), C = S->Ground(X, Z + H), E = S->Ground(X, Z - H), Gx = FMath::Clamp((A - B) / (2 * H), -1.2, 1.2), Gz = FMath::Clamp((C - E) / (2 * H), -1.2, 1.2);
	Deep = 100 * FMath::Max(FMath::Max(FMath::Abs(A - G - Gx * H), FMath::Abs(B - G + Gx * H)), FMath::Max(FMath::Abs(C - G - Gz * H), FMath::Abs(E - G + Gz * H))); const FVector N = FVector(-Gx, -Gz, 1).GetSafeNormal(); return FQuat(N, S->Rnd(0, 2 * PI)) * FRotationMatrix::MakeFromX(-N).ToQuat();
}
bool FFDrain(AFFStage* S, double X, double Z);
void AFFStage::Stain(double X, double Z, float Rad, bool bScorch)
{
	static TArray<TWeakObjectPtr<UDecalComponent>> Pools; if (Pools.Num() > 260) { if (Pools[0].IsValid()) Pools[0]->DestroyComponent(); Pools.RemoveAt(0); } static TArray<TWeakObjectPtr<UMaterialInstanceDynamic>> Kinds; if (!Kinds.Num() || !Kinds[0].IsValid()) { Kinds.Reset(); for (int32 i = 0; i < 4; i++) { UMaterialInstanceDynamic* M = UMaterialInstanceDynamic::Create(Look(TEXT("M_Stain")), this); M->SetScalarParameterValue(TEXT("Seed"), (i + .5f) / 4); M->SetVectorParameterValue(TEXT("Colour"), Dried); M->SetScalarParameterValue(TEXT("Gloss"), .012f); /* fix25: seen flat it was a pink mirror of the sky; on a slope it still was at .035 */ M->SetScalarParameterValue(TEXT("Mud"), GetWorld()->GetMapName().Contains(TEXT("Set")) ? 1.f : 0.f); /* out there it runs into the boot prints (Tools/blood_in.py) */ Keep.Add(M); Kinds.Add(M); } }
	UMaterialInterface* M = bScorch ? Look(TEXT("M_Scorch")) : ::Cast<UMaterialInterface>(Kinds[R.RandRange(0, 3)].Get()); double Deep = 0; const FQuat Lie = FFSlope(this, X, Z, Rad, Deep); // as deep as the ground is uneven and no deeper, or it paints whoever is lying in it
	if (UDecalComponent* D = UGameplayStatics::SpawnDecalAtLocation(this, M, FVector(FMath::Min(90., Deep + (bScorch ? 40 : 7)), Rad * 62, Rad * 62), FFSpace::P(X, Ground(X, Z), Z), Lie.Rotator())) { D->SetFadeScreenSize(.002f); Pools.Add(D); }
}

// and where it comes out of somebody
UDecalComponent* AFFStage::Wound(AFFFigure* F, const TCHAR* On, FVector At, FVector Into, float Rad)
{
	UMaterialInstanceDynamic* M = UMaterialInstanceDynamic::Create(Look(TEXT("M_Stain")), this); M->SetScalarParameterValue(TEXT("Seed"), (R.RandRange(0, 3) + .5f) / 4); M->SetScalarParameterValue(TEXT("Rough"), .30f); M->SetScalarParameterValue(TEXT("Shine"), .5f); M->SetVectorParameterValue(TEXT("Colour"), Dried); UDecalComponent* D = UGameplayStatics::SpawnDecalAttached(M, FVector(16, Rad * 100, Rad * 100), F->Body, F->Bone(On), At, Into.Rotation(), EAttachLocation::KeepWorldPosition); if (D) D->SetFadeScreenSize(0); return D;
}

// the hole he was given, small in front and big behind, and the cloth going dark round both for as long as he bleeds
void FFShot(AFFStage* S, AFFFigure* F, FVector Way)
{
	if (!F || !F->Shown() || !S->Me || FVector2D(F->X - S->Me->X, F->Z - S->Me->Z).Size() > 34) return; Way.Z = 0; Way = Way.GetSafeNormal(); const FVector Side(-Way.Y, Way.X, 0), At = F->Body->GetSocketLocation(F->Bone(TEXT("Spine2"))) + Side * S->Rnd(-9, 9) + FVector(0, 0, S->Rnd(-9, 9));
	for (int32 i = 0; i < 2; i++)
	{
		const float Rad = i ? S->Rnd(17, 23) : S->Rnd(10, 14), Long = i ? 5.5f : 8.f; UDecalComponent* D = S->Wound(F, TEXT("Spine2"), At + Way * (i ? 14 : -14), i ? -Way : Way, .03f); if (!D) continue;
		S->Go(Long, [Q = TWeakObjectPtr<UDecalComponent>(D), Rad, Was = -1.f](float K) mutable { if (!Q.IsValid() || (K < 1 && K - Was < .03f)) return; Was = K; const float G = 3 + (Rad - 3) * FMath::Sqrt(K); Q->DecalSize = FVector(14, G, G); Q->MarkRenderStateDirty(); });   // cloth drinks fast, then slowly
	}
}

void AFFStage::Bits(FVector P, int32 N, float Up, float Out, bool bMeat)
{
	for (int32 i = 0; i < N; i++) { if (Bitten.Num() > 700) Bitten.RemoveAt(0, 1, EAllowShrinking::No); FFFBit B; B.Kind = bMeat ? (i % 5 == 4 ? 4 : R.RandRange(0, 3)) : R.RandRange(5, 8); B.S = bMeat ? Rnd(.6f, 1.4f) : Rnd(.02f, .13f); B.P = P + FVector(Rnd(-20, 20), Rnd(-20, 20), Rnd(0, 30)); const float A = Rnd(0, 6.283f), V = Rnd(.3f, 1) * Out * 100; B.V = FVector(FMath::Cos(A) * V, FMath::Sin(A) * V, Rnd(.4f, 1) * Up * 100); B.W = FVector(Rnd(-9, 9), Rnd(-9, 9), Rnd(-9, 9)); Bitten.Add(B); }
}

void AFFStage::Spill(double X, double Y, double Z, bool bBig) { const float Q = FVector2D(X - Me->X, Z - Me->Z).Size(); Blood(FFSpace::P(X, Y + 1.25, Z), FVector(0, .8f, .3f), bBig ? 30 : 13); for (int32 i = 0; i < 3; i++) Stain(X + Rnd(-.35f, .35f), Z + Rnd(-.35f, .35f), Rnd(.10f, .24f)); if (!FFDrain(this, X, Z)) Stain(X, Z, Rnd(.9f, 1.7f)); /* the pool where he comes to lie */ if (Q < 16) Sfx(TEXT("squelch"), FMath::Clamp(1 - Q / 16, .1f, .7f), FMath::Clamp(float(X - Me->X) / 6, -1.f, 1.f)); }
void AFFStage::Trace(FVector P, FVector D) { if (Traces.Num() < TRACES) Traces.Add({P, D, 11000}); }
void AFFStage::Flash(FVector P, FLinearColor Col, float I, float Rad, float S) { const int32 K = NextLamp++ % Lamps.Num(); Lamps[K]->SetWorldLocation(P); Lamps[K]->SetLightColor(Col); Lamps[K]->SetAttenuationRadius(Rad); LampI[K] = I; LampT[K] = LampS[K] = S; }

void AFFStage::TickBits(float Dt)
{
	for (int32 i = 0; i < Lamps.Num(); i++) { if (LampT[i] <= 0) { if (Lamps[i]->Intensity > 0) Lamps[i]->SetIntensity(0); continue; } LampT[i] -= Dt; Lamps[i]->SetIntensity(LampI[i] * FMath::Square(C01(LampT[i] / LampS[i]))); }
	static const FTransform None(FQuat::Identity, FVector(0, 0, -9000), FVector(.0001f)); const FVector E = Me->EyeAt(), F = Me->Cam->GetForwardVector(), Rt = Me->Cam->GetRightVector(), U = Me->Cam->GetUpVector();
	for (FFFPuff& Q : Puffs) { Q.T += Dt; Q.V *= FMath::Exp(-Q.Drag * Dt); Q.V.Z -= Q.G * Dt; Q.P += Q.V * Dt; Q.S += Q.Grow * Dt * FMath::Exp(-1.2f * Q.T); Q.Roll += Q.Spin * Dt; } Puffs.RemoveAll([](const FFFPuff& Q) { return Q.T >= Q.Life; });
	// far ones first, so the near ones cover them
	TArray<TPair<float, int32>> Far; Far.Reserve(Puffs.Num()); for (int32 i = 0; i < Puffs.Num(); i++) Far.Emplace(FVector::DotProduct(Puffs[i].P - E, F), i); Far.Sort([](const TPair<float, int32>& A, const TPair<float, int32>& B) { return A.Key > B.Key; });
	// moved, never made anew: with the last word but one set to true the whole object is thrown away and built again on every frame, and light and shadow with it. A shell burst made frames of 90 ms of it (12-28, 7:55 AM)
	static int32 WasP = 0; const int32 N = FMath::Max(Far.Num(), WasP); WasP = Far.Num(); if (N) { TArray<FTransform> X; X.Init(None, N); for (int32 k = 0; k < Far.Num(); k++) { const FFFPuff& Q = Puffs[Far[k].Value]; const float Cr = FMath::Cos(Q.Roll), Sr = FMath::Sin(Q.Roll), A = Q.T / Q.Life; X[k] = FTransform(FMatrix(Rt * Cr + U * Sr, Rt * Sr - U * Cr, -F, FVector::ZeroVector).ToQuat(), Q.P, FVector(Q.S * 2 / 100)); const float D[7] = {Q.C.R, Q.C.G, Q.C.B, Q.A * FMath::Min(1.f, Q.T * 14) * (1 - A) * (1 + A), Q.Seed, Q.Roll, Q.Glow * FMath::Square(1 - A)}; PuffM->SetCustomData(k, MakeArrayView(D, 7), false); } PuffM->BatchUpdateInstancesTransforms(0, X, true, false, true); }
	static int32 WasT = 0; for (FFFTrace& Q : Traces) { Q.P += Q.D * 15000 * Dt; Q.L -= 15000 * Dt; } Traces.RemoveAll([](const FFFTrace& Q) { return Q.L <= 0; }); const int32 M = FMath::Max(Traces.Num(), WasT); WasT = Traces.Num(); if (M) { TArray<FTransform> X; X.Init(None, M); for (int32 k = 0; k < Traces.Num(); k++) X[k] = FTransform(Traces[k].D.ToOrientationQuat(), Traces[k].P, FVector(2.8f, .008f, .008f)); TraceM->BatchUpdateInstancesTransforms(0, X, true, false, true); }
	bool bMoved = false; for (FFFBit& B : Bitten) { if (B.bRest) continue; bMoved = true; B.V.Z -= 980 * Dt; B.P += B.V * Dt; B.Q = FQuat::MakeFromRotationVector(B.W * Dt) * B.Q; const double G = Ground(B.P.X / 100, B.P.Y / 100) * 100 + 2; if (B.P.Z < G) { B.P.Z = G; if (B.V.Z < -160) { B.V *= .28f; B.V.Z *= -1; if (B.Kind < 5 && Chance(.35f)) Stain(B.P.X / 100, B.P.Y / 100, Rnd(.25f, .7f)); } else B.bRest = true; } }
	if (bMoved) { TArray<TArray<FTransform>> X; X.SetNum(9); for (int32 i = Bitten.Num() - 1; i >= 0; i--) { const FFFBit& B = Bitten[i]; if (X[B.Kind].Num() < BITS) X[B.Kind].Add(FTransform(B.Q, B.P, FVector(B.S))); } for (int32 i = 0; i < 9; i++) if (X[i].Num()) { while (X[i].Num() < BITS) X[i].Add(None); BitM[i]->BatchUpdateInstancesTransforms(0, X[i], true, false, true); } }
}

// ---------------------------------------------------------------- the door, and the zip in it
static double RoofY(double X) { return 2.24 - FMath::Min(1.0, FMath::Abs(X) / 1.45) * (2.24 - .74); }
static FVector2D Part(double U, double Y, double H) { const double K = Y < H ? FMath::Pow(FFLand::Clamp((H - Y) / .6), 1.1) * FFLand::Clamp(H / 1.1) : 0; return FVector2D(K * FMath::Pow(1 - U, 1.35) * .68, K * FMath::Pow(1 - U, .8) * .34); }
static const int32 NU = 16, NV = 44, NT = 158;

void AFFStage::BuildDoor()
{
	// the same cloth as the rest of the tent
	UMaterialInterface* Cloth = nullptr; float Best = 0; for (AActor* A : Tagged(TEXT("canvas"))) { FVector O, X; A->GetActorBounds(false, O, X); if (FMath::Abs(O.X) > 30 || FMath::Abs(O.Y - 6400) > 60 || X.X < 100) continue; if (UStaticMeshComponent* M = A->FindComponentByClass<UStaticMeshComponent>()) if (X.Y > Best) { Best = X.Y; Cloth = M->GetMaterial(0); } }
	for (int32 H = 0; H < 2; H++)
	{
		const double S = H ? -1 : 1; TArray<FVector> P, N; TArray<FVector2D> UV; TArray<int32> I; for (int32 j = 0; j <= NV; j++) for (int32 i = 0; i <= NU; i++) { const double U = double(i) / NU, V = double(j) / NV, X = S * U * 1.45; P.Add(At(X, .02 + V * (RoofY(X) + .045), -1.8)); N.Add(FVector(0, 1, 0)); UV.Add(FVector2D(U * .7 * S, 1 - V)); if (i < NU && j < NV) { const int32 A = j * (NU + 1) + i; I.Append({A, A + 1, A + NU + 2, A, A + NU + 2, A + NU + 1}); } }
		Door->CreateMeshSection_LinearColor(H, P, I, N, UV, {}, {}, false); if (Cloth) Door->SetMaterial(H, Cloth);
		P.Reset(); N.Reset(); UV.Reset(); I.Reset(); for (int32 j = 0; j <= NV; j++) for (int32 i = 0; i < 2; i++) { P.Add(At(S * i * .026, j * 2.2 / NV, -1.794)); N.Add(FVector(0, 1, 0)); UV.Add(FVector2D(i, j)); if (!i && j < NV) { const int32 A = j * 2; I.Append({A, A + 1, A + 3, A, A + 3, A + 2}); } } Door->CreateMeshSection_LinearColor(2 + H, P, I, N, UV, {}, {}, false); Door->SetMaterial(2 + H, Look(TEXT("M_Tape")));
	}
	Door->SetCastShadow(true); Door->bCastShadowAsTwoSided = true; UStaticMesh* Cube = LoadObject<UStaticMesh>(nullptr, TEXT("/Engine/BasicShapes/Cube.Cube")); TArray<FTransform> X; X.Init(FTransform::Identity, NT * 2); Teeth->SetStaticMesh(Cube); Teeth->SetMaterial(0, Look(TEXT("M_Brass"))); Teeth->AddInstances(X, false, true); Slide->SetStaticMesh(Cube); Slide->SetMaterial(0, Look(TEXT("M_Brass"))); X.Init(FTransform::Identity, 3); Slide->AddInstances(X, false, true); Zip(0);
}

void AFFStage::Zip(float H)
{
	ZipH = H; for (int32 K = 0; K < 2; K++)
	{
		const double S = K ? -1 : 1; TArray<FVector> P, N; TArray<FProcMeshTangent> G; P.SetNumUninitialized((NU + 1) * (NV + 1)); N.SetNumUninitialized(P.Num()); for (int32 j = 0; j <= NV; j++) for (int32 i = 0; i <= NU; i++) { const double U = double(i) / NU, X = S * U * 1.45, Y = .02 + double(j) / NV * (RoofY(X) + .045); const FVector2D Q = Part(U, Y, H); P[j * (NU + 1) + i] = At(S * FMath::Min(1.45, U * 1.45 + Q.X), Y, -1.8 - Q.Y); }
		for (int32 j = 0; j <= NV; j++) for (int32 i = 0; i <= NU; i++) { const FVector A = P[j * (NU + 1) + FMath::Min(NU, i + 1)] - P[j * (NU + 1) + FMath::Max(0, i - 1)], B = P[FMath::Min(NV, j + 1) * (NU + 1) + i] - P[FMath::Max(0, j - 1) * (NU + 1) + i]; FVector Nn = FVector::CrossProduct(A, B).GetSafeNormal(); if (Nn.Y < 0) Nn = -Nn; N[j * (NU + 1) + i] = Nn; } Door->UpdateMeshSection_LinearColor(K, P, N, {}, {}, G);
		P.Reset(); N.Reset(); for (int32 j = 0; j <= NV; j++) { const double Y = j * 2.2 / NV; const FVector2D Q = Part(0, Y, H); P.Add(At(S * Q.X, Y, -1.8 - Q.Y + .006)); P.Add(At(S * (Q.X + .026), Y, -1.8 - Q.Y + .006)); N.Add(FVector(0, 1, 0)); N.Add(FVector(0, 1, 0)); } Door->UpdateMeshSection_LinearColor(2 + K, P, N, {}, {}, G);
	}
	TArray<FTransform> X; X.Reserve(NT * 2); for (int32 i = 0; i < NT; i++) for (const double S : {1.0, -1.0}) { const double Y = .03 + i * .0138; const FVector2D Q = Part(0, Y, H); X.Add(FTransform(FQuat::Identity, At(S * (Q.X + .0045), Y + (S > 0 ? .0066 : 0), -1.8 - Q.Y + .012), FVector(.017, .011, .0065))); } Teeth->BatchUpdateInstancesTransforms(0, X, true, false, true);
	const FVector2D Q = Part(0, FMath::Max(0.f, H - .02f), H); const FVector O = At(0, FMath::Max(.05f, H), -1.8 - Q.Y + .014); X.Reset(); X.Add(FTransform(FQuat::Identity, O + FVector(0, .4, 0), FVector(.030, .014, .040))); X.Add(FTransform(FQuat::Identity, O + FVector(0, 1.4, 1.2), FVector(.010, .012, .014))); X.Add(FTransform(FQuat::Identity, O + FVector(0, 2.0, -3.2), FVector(.015, .005, .075))); Slide->BatchUpdateInstancesTransforms(0, X, true, false, true);
}
