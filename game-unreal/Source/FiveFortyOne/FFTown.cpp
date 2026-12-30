// FFTown.cpp : builds the town of the new story and takes its pictures. -FFShort=t_river, t_his, t_hers, t_seen, t_cellar (on the map Night). -FFEv=1: the lens a stop further open; -FFMoon=2: twice the moon; -FFLamp=2: twice the lamps
#include "FFTown.h"
#include "FFStage.h"
#include "FFFigure.h"
#include "FFHero.h"
#include "Camera/CameraComponent.h"
#include "Components/DirectionalLightComponent.h"
#include "Components/ExponentialHeightFogComponent.h"
#include "Components/LightComponentBase.h"
#include "Components/PointLightComponent.h"
#include "Components/SkyLightComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Engine/TextureCube.h"
#include "EngineUtils.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Misc/CommandLine.h"
#include "Misc/Parse.h"

#include "FFTownAt.inl"
static constexpr double TX0 = 1200, TUp = 3.35, TDown = -40; // far from everything the map brings along; the floors of the two rooms; how deep the cellar lies under it
static const FLinearColor TWarm(1, .55f, .22f);
static float TAsk(const TCHAR* N, float Else) { FParse::Value(FCommandLine::Get(), N, Else); return Else; }
FVector FFTown::P(double X, double Y, double Z) { return FVector((TX0 + X) * 100, -Y * 100, Z * 100); }
FVector FFTown::Cellar(double X, double Y, double Z) { return P(X, Y, TDown + Z); }
FVector FFTown::On(int32 Board, int32 Sq) { const double F = Sq % 8 - 3.5, R = Sq / 8 - 3.5; if (Board == 2) return Cellar(F * .115, R * .115 + (R > 0 ? .03 : -.03), .835); return P(.08 + F * .058, (Board ? 17.735 : -17.735) + R * .058, TUp + .76); }
static UStaticMeshComponent* TPut(AFFStage* S, const FString& Path, FVector At, FQuat Q, double Size = 1, bool bShade = true)
{
	UStaticMesh* M = LoadObject<UStaticMesh>(nullptr, *Path, nullptr, LOAD_Quiet | LOAD_NoWarn); if (!M) { UE_LOG(LogTemp, Display, TEXT("541| the town lacks %s"), *Path); return nullptr; }
	UStaticMeshComponent* C = NewObject<UStaticMeshComponent>(S); C->SetStaticMesh(M); C->SetMobility(EComponentMobility::Movable); C->SetCollisionEnabled(ECollisionEnabled::NoCollision); C->SetupAttachment(S->GetRootComponent()); C->SetCastShadow(bShade); C->RegisterComponent(); C->SetWorldTransform(FTransform(Q, At, FVector(Size))); S->Keep.Add(C); return C;
}
static UPointLightComponent* TLamp(AFFStage* S, FVector At, float Cd, float Far) { UPointLightComponent* L = NewObject<UPointLightComponent>(S); L->SetMobility(EComponentMobility::Movable); L->SetupAttachment(S->GetRootComponent()); L->SetIntensityUnits(ELightUnits::Candelas); L->SetIntensity(Cd); L->SetLightColor(TWarm); L->SetAttenuationRadius(Far); L->SetSourceRadius(1.2f); L->SetCastShadows(true); L->SetVolumetricScatteringIntensity(1.2f); L->RegisterComponent(); L->SetWorldLocation(At); S->Keep.Add(L); return L; }

void FFTown::Clock(float Minutes) { const double A[2] = {Minutes / 60 * PI / 6, FMath::Fmod(Minutes, 60.f) * PI / 30}; for (int32 k = 0; k < 2; k++) for (int32 i = 0; i < Hands[k].Num(); i++) if (Hands[k][i]) Hands[k][i]->SetWorldRotation(FQuat(FVector::UpVector, -i * PI / 2) * FQuat(FVector::RightVector, A[k])); }
void FFTown::Swing(const TCHAR* Door, float Deg) { if (UStaticMeshComponent* D = Piece.FindRef(Door)) for (const FTownPiece& T : TownPieces) if (FCString::Strcmp(T.N, Door) == 0) D->SetWorldRotation(FRotator(0, -T.Turn + Deg, 0)); }
AFFFigure* FFTown::Stands(const TCHAR* Body, double X, double Y, double Floor, float ToY, const TCHAR* Pose, const TCHAR* Name) { AFFFigure* F = S->Fig(Body, TX0 + X, -Y, ToY > 0 ? PI : 0, Pose, false, Name); F->bHold = true; F->Y = Floor; F->Glow = 0; F->Tired = .15f; F->Show(true); F->Sync(); return F; }
void FFTown::Eye(FVector At, FVector To, float Fov) const { AFFHero& M = *S->Me; const FVector D = To - At; M.X = At.X / 100; M.Z = At.Y / 100; M.Y = 0; M.Eye = At.Z / 100; M.VX = M.VZ = 0; M.Tilt = 0; M.Fov = Fov; M.Yaw = M.WantYaw = FMath::Atan2(-D.X, -D.Y); M.Pitch = M.WantPitch = FMath::Atan2(D.Z, FVector2D(D.X, D.Y).Size()); M.Sync(); }

TSharedRef<FFTown> FFTownBuilds(AFFStage* S)
{
	const TSharedRef<FFTown> T = MakeShared<FFTown>(); T->S = S; UWorld* Wd = S->GetWorld(); AFFHero& M = *S->Me;
	for (TActorIterator<AActor> I(Wd); I; ++I) { if (*I == S || *I == &M) continue; TArray<ULightComponentBase*> Ls; I->GetComponents(Ls); for (ULightComponentBase* L : Ls) L->SetVisibility(false); TArray<UExponentialHeightFogComponent*> Fs; I->GetComponents(Fs); for (UExponentialHeightFogComponent* F : Fs) F->SetVisibility(false); if (I->FindComponentByClass<UPrimitiveComponent>()) I->SetActorHiddenInGame(true); }
	{ TArray<ULightComponentBase*> Ls; S->GetComponents(Ls); for (ULightComponentBase* L : Ls) L->SetVisibility(false); M.GetComponents(Ls); for (ULightComponentBase* L : Ls) L->SetVisibility(false); }
	const FString D(TEXT("/Game/Town/")); static const TCHAR* const Below[] = {TEXT("cellar"), TEXT("casks"), TEXT("telephone"), TEXT("lantern"), TEXT("money")};
	for (const FTownPiece& Q : TownPieces) { const FString N(Q.N); bool bLow = false; for (const TCHAR* B : Below) bLow |= N.StartsWith(B); const bool bThin = N.EndsWith(TEXT("_glass")) || N.EndsWith(TEXT("_flame")) || N == TEXT("lantern") || N == TEXT("water"); if (UStaticMeshComponent* C = TPut(S, D + N + TEXT(".") + N, bLow ? FFTown::Cellar(Q.X, Q.Y, Q.Z) : FFTown::P(Q.X, Q.Y, Q.Z), FQuat(FRotator(0, -Q.Turn, 0)), 1, !bThin)) { T->Piece.Add(N, C); if (N == TEXT("lantern")) C->SetLightingChannels(false, true, false); /* its metal stands a hand from the flame and burnt out white */ } }
	for (const FTownMan& Q : TownMen) { const FString N = FString::Printf(TEXT("man_%c%c"), FChar::IsUpper(Q.C) ? TEXT('w') : TEXT('b'), FChar::ToLower(Q.C)); UStaticMeshComponent* C = TPut(S, D + N + TEXT(".") + N, Q.Board == 2 ? FFTown::Cellar(Q.X, Q.Y, Q.Z) : FFTown::P(Q.X, Q.Y, Q.Z), FQuat(FRotator(0, -Q.Turn, 0)), Q.Size); int32 Best = 0; double Bd = 1e9; const FVector At = Q.Board == 2 ? FFTown::Cellar(Q.X, Q.Y, Q.Z) : FFTown::P(Q.X, Q.Y, Q.Z); for (int32 i = 0; i < 64; i++) if (const double E = FVector::DistSquared2D(At, FFTown::On(Q.Board, i)); E < Bd) { Bd = E; Best = i; } T->Men.Add({C, Q.Board, Q.C, Best}); }
	for (int32 i = 0; i < 4; i++) { static const double Dx[] = {0, 1.72, 0, -1.72}, Dy[] = {-1.72, 0, 1.72, 0}; const FVector C = FFTown::P(11.60 + Dx[i], Dy[i], 7.60); T->Hands[0].Add(TPut(S, D + TEXT("hand_hour.hand_hour"), C, FQuat::Identity, 1, false)); T->Hands[1].Add(TPut(S, D + TEXT("hand_minute.hand_minute"), C, FQuat::Identity, 1, false)); } T->Clock(341);
	for (double X : {-20.8, -12.6, 4.2, 19.9, 27.4}) for (int32 s : {-1, 1}) TPut(S, D + TEXT("street_lamp.street_lamp"), FFTown::P(X, s * 12.2, 0), FQuat(FRotator(0, s < 0 ? 0 : 180, 0))); // out: nobody lights the gas so near the guns
	// the night
	UStaticMeshComponent* Ball = TPut(S, TEXT("/Engine/BasicShapes/Sphere.Sphere"), FFTown::P(0, 0, 0), FQuat::Identity, 3000, false); T->Sky = UMaterialInstanceDynamic::Create(LoadObject<UMaterialInterface>(nullptr, TEXT("/Game/Town/M_Heaven.M_Heaven")), S); S->Keep.Add(T->Sky); T->Sky->SetScalarParameterValue(TEXT("Bright"), 4.5f * TAsk(TEXT("FFHeaven="), 1)); Ball->SetMaterial(0, T->Sky); Ball->SetAffectDistanceFieldLighting(false); Ball->SetVisibleInRayTracing(false); Ball->SetBoundsScale(4);
	{ UDirectionalLightComponent* L = NewObject<UDirectionalLightComponent>(S); L->SetMobility(EComponentMobility::Movable); L->SetupAttachment(S->GetRootComponent()); L->SetIntensity(1.0f * TAsk(TEXT("FFMoon="), 1)); L->SetLightColor(FLinearColor(.58f, .74f, 1)); L->SetCastShadows(true); L->LightSourceAngle = 1.2f; L->DynamicShadowDistanceMovableLight = 30000; L->SetVolumetricScatteringIntensity(.6f); L->RegisterComponent(); L->SetWorldRotation(FVector(.62, -.52, -.58).Rotation()); S->Keep.Add(L); }
	{ USkyLightComponent* L = NewObject<USkyLightComponent>(S); L->SetMobility(EComponentMobility::Movable); L->SetupAttachment(S->GetRootComponent()); L->SourceType = SLS_CapturedScene; L->SkyDistanceThreshold = 90000; L->SetIntensity(1.0f * TAsk(TEXT("FFSkyLight="), 1)); L->bLowerHemisphereIsBlack = true; L->RegisterComponent(); L->RecaptureSky(); S->Keep.Add(L); S->After(.4f, [L] { L->RecaptureSky(); }); /* the light of the very sky one sees */ }
	{ UExponentialHeightFogComponent* F = NewObject<UExponentialHeightFogComponent>(S); F->SetupAttachment(S->GetRootComponent()); F->SetFogDensity(.010f * TAsk(TEXT("FFMist="), 1)); F->SetFogHeightFalloff(.22f); F->SetFogInscatteringColor(FLinearColor(.036f, .056f, .088f) * TAsk(TEXT("FFHeaven="), 1)); F->SetFogMaxOpacity(.92f); F->SetVolumetricFog(true); F->SetVolumetricFogScatteringDistribution(.35f); F->SetVolumetricFogDistance(9000); F->SetVolumetricFogExtinctionScale(.7f); F->RegisterComponent(); F->SetWorldLocation(FFTown::P(0, 0, -2)); S->Keep.Add(F); }
	const float Lp = TAsk(TEXT("FFLamp="), 1); T->His = TLamp(S, FFTown::P(.82, -17.802, TUp + 1.010), 4.8f * Lp, 5000); T->Hers = TLamp(S, FFTown::P(-.40, 18.042, TUp + 1.086), 4.8f * Lp, 5000); T->Lantern = TLamp(S, FFTown::Cellar(-.42, .55, 1.725), 4.8f * Lp, 900);
	S->Every([T = T.ToSharedPtr(), Lp](float) { AFFStage* S_ = T->S; UPointLightComponent* L[3] = {T->His, T->Hers, T->Lantern}; static const TCHAR* const Fl[3] = {TEXT("his_lamp_flame"), TEXT("her_lamp_flame"), TEXT("lantern_flame")}; for (int32 i = 0; i < 3; i++) { L[i]->SetIntensity(4.8f * Lp * T->Flame[i] * (1 + .035f * FMath::PerlinNoise1D(S_->T * 1.9f + i * 7) + .015f * FMath::PerlinNoise1D(S_->T * 6.1f + i * 3))); if (UStaticMeshComponent* C = T->Piece.FindRef(Fl[i])) C->SetVisibility(T->Flame[i] > .02f); } });
	UE_LOG(LogTemp, Display, TEXT("541| the town stands: %d pieces of %d, %d men"), T->Piece.Num(), int32(UE_ARRAY_COUNT(TownPieces)), T->Men.Num()); return T;
}

struct FTownView { const TCHAR* N; FVector At, To; float Fov, Ev; };
FFBeat FFTownShows(AFFStage* S, FString N) // t_all: the five one after the other out of one engine. -FFEv=1: the lens a stop further open in all of them, -FFEv_t_his=1 in that one
{
	AFFHero& M = *S->Me; S->W->Black = 1; M.bBlinks = false; M.bOn = false; M.bSeated = true; M.bBounds = false; M.Bob = M.Sway = 0; S->Hush(); const TSharedRef<FFTown> T = FFTownBuilds(S);
	{ FPostProcessSettings& Q = M.Cam->PostProcessSettings; Q.bOverride_AutoExposureMethod = Q.bOverride_AutoExposureApplyPhysicalCameraExposure = Q.bOverride_DepthOfFieldFocalDistance = Q.bOverride_VignetteIntensity = true; Q.AutoExposureMethod = AEM_Manual; Q.AutoExposureApplyPhysicalCameraExposure = false; Q.DepthOfFieldFocalDistance = 0; Q.VignetteIntensity = .25f; } // sharp from the table to the last house
	TArray<FTownView> L; for (const FTownView& V : {FTownView{TEXT("t_river"), FFTown::P(-28, -1.2, 3.6), FFTown::P(10, .6, 2.2), 45.9f, .9f}, {TEXT("t_his"), FFTown::P(.47, -20.66, TUp + 1.60), FFTown::P(.52, -17.40, TUp + 1.08), 50.5f, 0}, {TEXT("t_hers"), FFTown::P(.42, 20.10, TUp + 1.56), FFTown::P(.20, 17.40, TUp + 1.08), 50.5f, 0}, {TEXT("t_seen"), FFTown::P(.10, -17.12, TUp + 1.42), FFTown::P(.02, 17.5, TUp + 1.16), 2.81f, .4f}, {TEXT("t_cellar"), FFTown::Cellar(-.55, -1.95, 2.08), FFTown::Cellar(.02, .35, .98), 45.7f, 0}}) if (N == TEXT("t_all") || N == V.N) L.Add(V);
	AFFFigure* He = T->Stands(TEXT("undressed_Male_Adult_06"), -.20, -18.90, TUp, 1, TEXT("idle"), TEXT("ShortAnsel")); He->bLook = true; He->LookAt = [] { return FFTown::P(0, 17.6, TUp + 1.4); }; AFFFigure* She = T->Stands(TEXT("workwoman_Female_Adult_07"), .46, 18.75, TUp, -1, TEXT("idle"), TEXT("ShortOdile")); She->bLook = true; She->LookAt = [] { return FFTown::P(0, -17.6, TUp + 1.4); };
	const TSharedRef<FTownView> Now = MakeShared<FTownView>(L.Num() ? L[0] : FTownView{TEXT(""), FVector::ZeroVector, FVector(100, 0, 0), 60, 0}); const int32 E = S->Every([T, Now, &M](float) { M.PupilWant = Now->Ev; T->Eye(Now->At, Now->To, Now->Fov); });
	for (int32 i = 0; i < L.Num(); i++)
	{
		*Now = L[i]; const FString K(L[i].N); Now->Ev += TAsk(TEXT("FFEv="), 0) + TAsk(*(TEXT("FFEv_") + K + TEXT("=")), 0); Now->Fov = TAsk(*(TEXT("FFFov_") + K + TEXT("=")), Now->Fov); M.PupilWant = M.Pupil = Now->Ev; He->Show(K != TEXT("t_his")); She->Show(K != TEXT("t_hers"));
		co_await S->C.Wait(i ? 1.5f : 3.0f); S->W->Black = 0; if (!i) UE_LOG(LogTemp, Display, TEXT("541| short begins")); UE_LOG(LogTemp, Display, TEXT("541| the view %s at %.2f, frame %llu"), *K, S->T, uint64(GFrameCounter)); co_await S->C.Wait(TAsk(TEXT("FFSecs="), 3)); S->W->Black = 1; co_await S->C.Wait(.3f);
	}
	S->Stop(E); UE_LOG(LogTemp, Display, TEXT("541| short over")); co_await S->C.Wait(60);
}
