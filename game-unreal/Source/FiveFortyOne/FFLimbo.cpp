// Under all of it. Look up: they are every one of them still going
#include "FFStage.h"
#include "FFCountry.h"
#include "FFDesk.h"
#include "FFFigure.h"
#include "FFHero.h"
#include "FFHud.h"
#include "FFTalk.h"
#include "FFTock.h"
#include "Camera/CameraComponent.h"
#include "Components/ExponentialHeightFogComponent.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Components/PointLightComponent.h"
#include "Components/SkyLightComponent.h"
#include "Components/SpotLightComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/Canvas.h"
#include "Engine/Engine.h"
#include "Engine/GameViewportClient.h"
#include "Engine/SkeletalMesh.h"
#include "Engine/StaticMesh.h"
#include "Engine/TextureCube.h"
#include "Engine/TextureRenderTarget2D.h"
#include "Framework/Application/SlateApplication.h"
#include "GameFramework/PlayerController.h"
#include "Internationalization/Regex.h"
#include "Kismet/KismetRenderingLibrary.h"
#include "Materials/MaterialInstanceDynamic.h"

// what is left of each life, seen from underneath
struct FFFStill { const TCHAR *Map, *At, *Job, *How, *Body, *Pose, *By, *ByPose; FLinearColor Tint; TArray<const TCHAR*> Things; };
static const TArray<FFFStill>& Stills()
{
	static const TArray<FFFStill> S = {
		{TEXT("Set"), TEXT("5:41"), TEXT("soldier"), TEXT("by a shell somebody had drawn a face on"), TEXT("undressed_Male_Adult_06"), TEXT("lie"), nullptr, nullptr, FLinearColor(1, .45f, .19f), {TEXT("rifle"), TEXT("boot"), TEXT("clod1"), TEXT("clod2"), TEXT("clod0")}},
		{TEXT("Works"), TEXT("5:41"), TEXT("shell filler"), TEXT("shot by a boy with no trousers on, who fired second"), TEXT("worker_Construction_Male_03"), TEXT("lie"), TEXT("undressed_Male_Adult_06"), TEXT("idle"), FLinearColor(1, .54f, .21f), {TEXT("rifle"), TEXT("shellbody"), TEXT("fuse"), TEXT("clod3")}},
		{TEXT("Ward"), TEXT("7:31"), TEXT("medic"), TEXT("of a slice of bread"), TEXT("surgeon_Medical_Female_02"), TEXT("lie"), TEXT("workwoman_Female_Adult_04"), TEXT("kneel"), FLinearColor(.62f, .75f, 1), {TEXT("loaf"), TEXT("wooden_bucket_01"), TEXT("bandage")}},
		{TEXT("Bakery"), TEXT("9:15"), TEXT("baker"), TEXT("under eleven thousand people who had read that there was bread"), TEXT("cook_Chef_Female_01"), TEXT("lie"), nullptr, nullptr, FLinearColor(1, .62f, .25f), {TEXT("loaf"), TEXT("loaf"), TEXT("loaf"), TEXT("filler")}},
		{TEXT("News"), TEXT("12:00"), TEXT("columnist"), TEXT("hanged, for a headline with one word taken out of it"), TEXT("clerk_Business_Male_06"), TEXT("hang"), nullptr, nullptr, FLinearColor(.74f, .80f, .86f), {TEXT("page"), TEXT("page"), TEXT("slip"), TEXT("noose")}},
		{TEXT("Room"), TEXT("16:20"), TEXT("censor"), TEXT("in a room with no window, waiting for a form"), TEXT("man_Male_Adult_05"), TEXT("lie"), nullptr, nullptr, FLinearColor(.60f, .64f, .86f), {TEXT("letter"), TEXT("form11b"), TEXT("trousers"), TEXT("club")}},
		{TEXT("Kitchen"), TEXT("16:59"), TEXT("next of kin"), TEXT("on page one thousand one hundred and eighty"), TEXT("granny_Female_Adult_14"), TEXT("sitsleep"), nullptr, nullptr, FLinearColor(1, .75f, .44f), {TEXT("letterpassed"), TEXT("plant"), TEXT("folded"), TEXT("boot")}},
		{TEXT("Hall"), TEXT("23:40"), TEXT("tax clerk"), TEXT("behind a door somebody was holding shut"), TEXT("clerk_Business_Male_03"), TEXT("lie"), nullptr, nullptr, FLinearColor(1, .26f, .05f), {TEXT("folder"), TEXT("folder"), TEXT("pod"), TEXT("clock2305")}},
		{TEXT("Road"), TEXT("3:10"), TEXT("tax evader"), TEXT("on a road with nobody on it"), TEXT("suit_Business_Male_01"), TEXT("lie"), nullptr, nullptr, FLinearColor(.28f, .46f, 1), {TEXT("wooden_bucket_01"), TEXT("burnt"), TEXT("clod2")}},
		{TEXT("Count"), TEXT("5:55"), TEXT("census taker"), TEXT("falling off a graph"), TEXT("woman_Female_Adult_02"), TEXT("lie"), TEXT("soldier_Military_Male_04"), TEXT("lie"), FLinearColor(1, .62f, .36f), {TEXT("bigpen"), TEXT("ink_less11")}},
		{TEXT("Table"), TEXT("6:20"), TEXT("colonel"), TEXT("leaning over a sample"), TEXT("official_Pilot_Male_02"), TEXT("lie"), nullptr, nullptr, FLinearColor(1, .84f, .60f), {TEXT("samplelid"), TEXT("shelldrawn3"), TEXT("clod1"), TEXT("boot")}},
		{TEXT("Pitch"), TEXT("14:05"), TEXT("inventor"), TEXT("passed, by a press, as new"), TEXT("lady_Business_Female_01"), TEXT("lie"), nullptr, nullptr, FLinearColor(1, .76f, .43f), {TEXT("gyrobase"), TEXT("gyrowheel"), TEXT("pitchlever")}},
		{TEXT("Office"), TEXT("11:20"), TEXT("factory owner"), TEXT("against a wall they had only just had painted"), TEXT("suit_Business_Male_04"), TEXT("lie"), nullptr, nullptr, FLinearColor(1, .93f, .80f), {TEXT("bulletform"), TEXT("earred"), TEXT("speedarm")}},
		{TEXT("Senate"), TEXT("20:45"), TEXT("senator"), TEXT("carried out by the public"), TEXT("granny_Business_Female_02"), TEXT("lie"), nullptr, nullptr, FLinearColor(1, .60f, .29f), {TEXT("boot"), TEXT("tophat"), TEXT("slip")}},
		{TEXT("Rally"), TEXT("21:00"), TEXT("politician"), TEXT("of their own balcony"), TEXT("suit_Business_Male_02"), TEXT("lie"), nullptr, nullptr, FLinearColor(.86f, .90f, 1), {TEXT("lump1"), TEXT("lump2"), TEXT("lump3"), TEXT("tophat")}},
		{TEXT("Plan"), TEXT("5:41"), TEXT("economic planner"), TEXT("of a rounding error"), TEXT("man_Male_Adult_14"), TEXT("lie"), nullptr, nullptr, FLinearColor(1, .42f, .16f), {TEXT("token"), TEXT("token"), TEXT("tokensand"), TEXT("clock41")}},
		{TEXT("Top"), TEXT("7:41"), TEXT("cleaner"), TEXT("of snow, in December"), TEXT("granny_Female_Adult_11"), TEXT("sit"), nullptr, nullptr, FLinearColor(1, .72f, .48f), {TEXT("mop"), TEXT("wooden_bucket_01"), TEXT("clock741")}},
		{TEXT("Lift"), TEXT("8:15"), TEXT("lift attendant"), TEXT("between floors"), TEXT("clerk_Male_Adult_08"), TEXT("lie"), TEXT("lady_Business_Female_03"), TEXT("lie"), FLinearColor(1, .76f, .46f), {TEXT("tophat")}},
		{TEXT("Mine"), TEXT("8:15"), TEXT("miner"), TEXT("under a train, by some distance"), TEXT("worker_Construction_Male_03"), TEXT("lie"), TEXT("worker_Construction_Male_06"), TEXT("lie"), FLinearColor(1, .70f, .38f), {TEXT("clod0"), TEXT("clod1"), TEXT("clod2"), TEXT("clod3")}},
		{TEXT("Train"), TEXT("8:15"), TEXT("ticket inspector"), TEXT("of a tunnel, punctually"), TEXT("official_Security_Male_01"), TEXT("lie"), nullptr, nullptr, FLinearColor(.62f, .74f, 1), {TEXT("slip")}},
		{TEXT("Exchange"), TEXT("8:40"), TEXT("telephonist"), TEXT("of a statue"), TEXT("clerk_Business_Female_04"), TEXT("sit"), TEXT("man_Male_Adult_05"), TEXT("lie"), FLinearColor(1, .74f, .44f), {TEXT("slip")}},
		{TEXT("Statue"), TEXT("8:40"), TEXT("statue"), TEXT("for standing still"), TEXT("man_Male_Adult_05"), TEXT("lie"), nullptr, nullptr, FLinearColor(.80f, .88f, 1), {TEXT("lump1"), TEXT("lump2")}},
		{TEXT("Gallows"), TEXT("9:00"), TEXT("hangman"), TEXT("of good workmanship"), TEXT("cook_Gardener_Male_01"), TEXT("lie"), TEXT("granny_Female_Adult_13"), TEXT("idle"), FLinearColor(1, .82f, .60f), {TEXT("boot")}},
		{TEXT("Queue"), TEXT("9:00"), TEXT("somebody in a queue"), TEXT("of the queue"), TEXT("granny_Female_Adult_13"), TEXT("lie"), nullptr, nullptr, FLinearColor(.86f, .90f, 1), {TEXT("loaf")}},
		{TEXT("Silo"), TEXT("7:05"), TEXT("missile officer"), TEXT("of somebody else’s breathing"), TEXT("official_Pilot_Male_02"), TEXT("lie"), nullptr, nullptr, FLinearColor(1, .30f, .16f), {TEXT("launchkey"), TEXT("slip")}},
		{TEXT("Note"), TEXT("21:00"), TEXT("percussionist"), TEXT("under a balcony, on the beat"), TEXT("suit_Business_Male_05"), TEXT("lie"), nullptr, nullptr, FLinearColor(1, .84f, .58f), {TEXT("cymbal"), TEXT("lump1"), TEXT("lump2"), TEXT("lump3")}},
		{TEXT("Bed"), TEXT("5:41"), TEXT("richest man there is"), TEXT("earlier"), TEXT("suit_Medical_Male_03"), TEXT("lie"), nullptr, nullptr, FLinearColor(1, .80f, .52f), {TEXT("launchkey"), TEXT("token")}}};
	return S;
}
static const FFFStill& StillOf(const FString& Map) { for (const FFFStill& Q : Stills()) if (Map.Contains(Q.Map)) return Q; return Stills()[0]; }
const TCHAR* FFBodyOf(const FString& Map) { return StillOf(Map).Body; } const TCHAR* FFAtOf(const FString& Map) { return StillOf(Map).At; } const TCHAR* FFJobOf(const FString& Map) { return StillOf(Map).Job; } const TCHAR* FFHowOf(const FString& Map) { return StillOf(Map).How; }

struct FFFUnder { USceneComponent* Nest = nullptr; TArray<USceneComponent*> Floors; TArray<UStaticMeshComponent*> Ground; float Spin = 0, Drip = 3, Tall = 20; int32 Num = 0; UInstancedStaticMeshComponent* Drops = nullptr; struct FDrop { FVector P, S; float V; FQuat Q; }; TArray<FDrop> Rain; struct FShard { UStaticMeshComponent* M; FVector P, V, W; FQuat Q; }; TArray<FShard> Bits; UMaterialInstanceDynamic* Crack = nullptr; FString Text, Said; bool bHeard = false; double Top = 80; };

// ---------------------------------------------------------------- a sheet of paper, put in front of you
void AFFStage::Pointer(bool bMouse) { APlayerController* P = GetWorld()->GetFirstPlayerController(); static const bool bFilm = FCString::Stristr(FCommandLine::Get(), TEXT("FFReel=")) != nullptr; if (!P || Me->bRobot || (Me->bHands && bFilm)) return; if (bMouse) { FInputModeGameAndUI In_; In_.SetHideCursorDuringCapture(false); In_.SetLockMouseToViewportBehavior(EMouseLockMode::DoNotLock); P->SetInputMode(In_); } else P->SetInputMode(FInputModeGameOnly()); P->bShowMouseCursor = bMouse; }
void AFFStage::Sheet(bool bMouse)
{
	if (!Cn) { Cn = MakeShared<FFFCountry>(FFFCountry::Kept()); Cn->On = this; Cn->Desk = SNew(SFFDesk).Country(Cn).Bare(true); if (GEngine && GEngine->GameViewport) GEngine->GameViewport->AddViewportWidgetContent(Cn->Desk.ToSharedRef(), 9); }
	Pointer(bMouse);
}
bool FFClickWay(int32 I); void FFKeyWay(FFFCountry& K, int32 I); void FFTapWay(int32 I); extern bool FFHandPicks; // FFDesk.cpp, FFGood.cpp
FFBeat AFFStage::Pick(FFFTable Q, TSharedRef<int32> Which) // minus two is an answer of your own
{
	const bool bWas = Me->bOn, bPointer = Lg.IsValid(); const auto Own = Q.Write; Sheet(true); FFFCountry& K = *Cn; Me->bOn = false; Q.Then = [Which](int32 I) { *Which = I; }; if (Own) Q.Write = [Which, Own](const FString& S) { *Which = -2; Own(S); }; *Which = -1; K.Ask(MoveTemp(Q)); float Sat = 0; static const TCHAR* const Nm[] = {TEXT("One"), TEXT("Two"), TEXT("Three"), TEXT("Four"), TEXT("Five")};
	while (K.Table)
	{
		co_await C.Wait(0); if (!K.Table) break; const float Now = C.Real; K.Table->LampT += Now; Sat += Now; if (K.Table->Secs > 0 && (K.Table->Secs -= Now) <= 0) { K.Choose(K.Table->Late); break; }
		if (FFHandPicks && Sat < 40) continue; /* somebody has a hand on the board, and answers it himself */ if (Me->bRobot && Sat > 2.6f) { K.Choose(0); break; }
		static const bool bReel = FCString::Stristr(FCommandLine::Get(), TEXT("FFReel=")) != nullptr; if (Me->bHands && bReel) // a film: as long as one needs to read it, then the first answer that is allowed. The one click went into nothing there, and the clock's card stood for two minutes and twenty seconds (12-28, 8:57 PM)
		{
			int32 One = INDEX_NONE, Letters = K.Table->Title.Len() + K.Table->Body.Len(); for (int32 I = K.Table->Ways.Num() - 1; I >= 0; I--) { Letters += K.Table->Ways[I].T.Len(); if (!K.Table->Ways[I].bOff) One = I; }
			if (One != INDEX_NONE && Sat > FMath::Clamp(1.8f + Letters * .032f, 3.2f, 11.f)) { UE_LOG(LogTemp, Display, TEXT("541| the film says %d to: %s"), One + 1, *K.Table->Title); K.Choose(One); break; }
		}
		else if (static const bool bKeys = FParse::Param(FCommandLine::Get(), TEXT("FFByKey")); Me->bHands && bKeys)
		{
			const int32 Lt = K.Table->Ways.Num() - (K.Table->Write ? 0 : 1); if (Sat > 2.6f && Sat - Now <= 2.6f) { UE_LOG(LogTemp, Display, TEXT("541| presses %d on: %s"), Lt + 1, *K.Table->Title); FFTapWay(Lt); }
			if (Sat > 4 && Sat - Now <= 4) { const TSharedPtr<SWidget> Fc = FSlateApplication::Get().GetKeyboardFocusedWidget(); UE_LOG(LogTemp, Display, TEXT("541| after the key: %s"), Fc.IsValid() && Fc->GetTypeAsString().Contains(TEXT("Editable")) ? TEXT("one can write") : TEXT("HELD, nothing opened")); }
		}
		else if (Me->bHands && Sat > 2.6f && Sat - Now <= 2.6f ) { const int32 One = FMath::RandRange(0, FMath::Max(0, K.Table->Ways.Num() - 1)); static const bool bBlind = FParse::Param(FCommandLine::Get(), TEXT("nullrhi")); if (bBlind) { UE_LOG(LogTemp, Display, TEXT("541| says %d to: %s"), One + 1, *K.Table->Title); K.Choose(One); break; } if (!FFClickWay(One) || K.Table) UE_LOG(LogTemp, Display, TEXT("541| HELD at a card nobody can click: %s"), *K.Table->Title); } if (!K.Table) break; if (!FSlateApplication::Get().GetKeyboardFocusedWidget() || !FSlateApplication::Get().GetKeyboardFocusedWidget()->GetTypeAsString().Contains(TEXT("Editable"))) for (int32 I = 0; I < 5; I++) if (K.Table && K.Table->LampT > .25f && Me->Pressed(Nm[I])) { FFKeyWay(K, I); break; }
	}
	Sheet(bPointer); FSlateApplication::Get().SetAllUserFocusToGameViewport(); Me->bOn = bWas;
}

// the book: everybody so far, at the time they went, crossed out by hand
static void Names(AFFStage* S, UTextureRenderTarget2D* Tx, const TArray<FFFAbove>& Dead)
{
	UCanvas* V; FVector2D Sz; FDrawToRenderTargetContext Cx; UKismetRenderingLibrary::BeginDrawCanvasToRenderTarget(S, Tx, V, Sz, Cx); if (!V) return; auto Block = [V](float X, float Y, float A, float B, FLinearColor Col) { FCanvasTileItem I(FVector2D(X, Y), FVector2D(A, B), Col); I.BlendMode = SE_BLEND_Translucent; V->DrawItem(I); }; auto Words = [V](const FString& Q, const FSlateFontInfo& F, float X, float Y, FLinearColor Col) { FCanvasTextItem I(FVector2D(X, Y), FText::FromString(Q), F, Col); I.BlendMode = SE_BLEND_Translucent; V->DrawItem(I); };
	Block(0, 0, Sz.X, Sz.Y, FLinearColor(.74f, .67f, .50f)); for (int32 I = 0; I < 60; I++) for (int32 K : {-1, 1}) Block(Sz.X / 2 + (K > 0 ? 0 : -1) * I * 2.f - (K > 0 ? 0 : 2), 0, 2, Sz.Y, FLinearColor(.08f, .055f, .03f, .38f * FMath::Square(1 - I / 60.f)));
	for (float Y = 120; Y < Sz.Y - 20; Y += 52) for (float X : {36.f, 730.f}) Block(X, Y, 636, 1.5f, FLinearColor(.07f, .10f, .18f, .35f)); const FSlateFontInfo F = FFFace(TEXT("CourierPrime-Regular.ttf"), 25), B = FFFace(TEXT("Besley-Bold.ttf"), 26); const FLinearColor Ink(.016f, .012f, .009f), Red(.30f, .018f, .010f); Words(TEXT("Times"), B, 60, 44, Ink); Words(TEXT("Remarks"), B, 760, 44, Ink); FRandomStream Q(41);
	for (int32 I = 0; I < Dead.Num(); I++)
	{
		const FFFStill& L = StillOf(Dead[I].Map); const float Y = 82 + (I + 1) * 52; FString Who = Dead[I].Who, Age; Dead[I].Who.Split(TEXT(","), &Who, &Age); Words(FString::Printf(TEXT("%-6s%s"), L.At, *Who), F, 60, Y, Ink); Words(L.Job, F, 760, Y, Ink);
		const FVector2D A(50, Y + 20 + Q.FRandRange(-5, 5)), Z(90 + 21.f * (6 + Who.Len()), Y + 17 + Q.FRandRange(-6, 6)); FVector2D Was = A; for (int32 K = 1; K <= 24; K++) { const FVector2D P = FMath::Lerp(A, Z, K / 24.) + FVector2D(0, FMath::Sin(K * .6f + I) * 1.6f); FCanvasLineItem Ln(Was, P); Ln.SetColor(Red); Ln.LineThickness = 4; V->DrawItem(Ln); Was = P; }
	}
	UKismetRenderingLibrary::EndDrawCanvasToRenderTarget(S, Cx);
}

#if 0 // the Commission has the place now: FFLedger.cpp (12-29, the book)
void AFFStage::BuildLimbo()
{
	TArray<FFFAbove>& Dead = Upstairs(); if (Dead.IsEmpty()) Order(Dead); Ud = MakeShared<FFFUnder>(); FFFUnder& K = *Ud; K.Num = Dead.Num(); AFFHero& M = *Me; Land = [](double, double) { return 0.; }; M.Ground = [](float, float) { return 0.f; };
	auto Of = [](const TCHAR* S) { return LoadObject<UMaterialInterface>(nullptr, *FString::Printf(TEXT("/Game/Night/%s.%s"), S, S), nullptr, LOAD_Quiet | LOAD_NoWarn); }; auto Piece = [](const TCHAR* S) { return LoadObject<UStaticMesh>(nullptr, *FString::Printf(TEXT("/Game/Night/%s.%s"), S, S), nullptr, LOAD_Quiet | LOAD_NoWarn); }; UStaticMesh* Cube = LoadObject<UStaticMesh>(nullptr, TEXT("/Engine/BasicShapes/Cube.Cube")); UStaticMesh* Flat = LoadObject<UStaticMesh>(nullptr, TEXT("/Engine/BasicShapes/Plane.Plane"));
	auto Mesh = [this](UStaticMesh* S, USceneComponent* On, FVector P, FVector Sc, UMaterialInterface* Mt, bool bShadow = true, FQuat Q = FQuat::Identity) { UStaticMeshComponent* O = NewObject<UStaticMeshComponent>(this); O->SetupAttachment(On ? On : RootComponent.Get()); O->SetStaticMesh(S); O->SetMobility(EComponentMobility::Movable); O->SetCollisionEnabled(ECollisionEnabled::NoCollision); O->SetCastShadow(bShadow); O->RegisterComponent(); O->SetRelativeTransform(FTransform(Q, P, Sc)); if (Mt) O->SetMaterial(0, Mt); Keep.Add(O); return O; };
	auto Lit = [this](USceneComponent* On, FVector P, FLinearColor Col, float I, float Reach, float Size = 6) { UPointLightComponent* L = NewObject<UPointLightComponent>(this); L->SetupAttachment(On ? On : RootComponent.Get()); L->SetMobility(EComponentMobility::Movable); L->SetIntensityUnits(ELightUnits::Candelas); L->SetIntensity(I); L->SetLightColor(Col); L->SetAttenuationRadius(Reach * 100); L->SetSourceRadius(Size); L->SetCastShadows(false); L->RegisterComponent(); L->SetRelativeLocation(P); Keep.Add(L); return L; };
	// the table, the lamp, the book
	UStaticMeshComponent* Tb = Put(TEXT("wooden_table_02")); if (Tb->GetStaticMesh()) K.Top = Tb->Bounds.Origin.Z + Tb->Bounds.BoxExtent.Z; const double Tp = K.Top / 100; Put(TEXT("desk_lamp_arm_01"), FFSpace::P(-.52, Tp, -.16), FRotator(0, -51.6f, 0), .9f); Put(TEXT("GreenChair_01"), FFSpace::P(0, 0, -1.25)); Put(TEXT("GreenChair_01"), FFSpace::P(0, 0, 1.2), FRotator(0, 180, 0));
	{ UTextureRenderTarget2D* Tx = NewObject<UTextureRenderTarget2D>(this); Tx->RenderTargetFormat = RTF_RGBA8; Tx->bForceLinearGamma = true; Tx->TargetGamma = 1; Tx->InitAutoFormat(1400, 966); Tx->UpdateResourceImmediate(true); Keep.Add(Tx); Names(this, Tx, Dead); const FQuat Q(FVector::UpVector, .12f); const FVector P = FFSpace::P(.27, Tp + .002, .16); Mesh(Piece(TEXT("book")), nullptr, P, FVector(1), nullptr, true, Q); UStaticMeshComponent* Lf = Mesh(Piece(TEXT("leaf")), nullptr, P, FVector(1), nullptr, true, Q); if (UMaterialInterface* B = Look(TEXT("M_Page"))) { UMaterialInstanceDynamic* D = UMaterialInstanceDynamic::Create(B, this); D->SetTextureParameterValue(TEXT("Page"), Tx); Lf->SetMaterial(0, D); Keep.Add(D); } }
	{ USpotLightComponent* L = NewObject<USpotLightComponent>(this); L->SetupAttachment(RootComponent); L->SetMobility(EComponentMobility::Movable); L->SetIntensityUnits(ELightUnits::Candelas); L->SetIntensity(4.2f); L->SetLightColor(FLinearColor(1, .58f, .25f)); L->SetInnerConeAngle(22); L->SetOuterConeAngle(54); L->SetAttenuationRadius(700); L->SetSourceRadius(4); L->SetCastShadows(true); L->RegisterComponent(); const FVector A = FFSpace::P(-.35, Tp + .97, .1); L->SetWorldLocationAndRotation(A, (FFSpace::P(.05, Tp, .12) - A).Rotation()); Keep.Add(L); } Lit(nullptr, FFSpace::P(.3, 1.5, 1.1), FLinearColor(1, .48f, .19f), .6f, 5);
	// a glass floor with something ringing under it
	UMaterialInterface *Pane_ = Of(TEXT("M_Pane")), *Iron = Of(TEXT("M_Iron")); K.Ground.Add(Mesh(Cube, nullptr, FVector(0, 0, -3), FVector(8, 8, .06), Pane_, false)); if (UMaterialInterface* B = Of(TEXT("M_Crack"))) { K.Crack = UMaterialInstanceDynamic::Create(B, this); Keep.Add(K.Crack); K.Ground.Add(Mesh(Flat, nullptr, FVector(0, 0, .7), FVector(7.8, 7.8, 1), K.Crack, false)); } for (int32 S : {-1, 1}) { Mesh(Cube, nullptr, FVector(0, S * 405, -6), FVector(8.2, .16, .16), Iron); Mesh(Cube, nullptr, FVector(S * 405, 0, -6), FVector(.16, 8.2, .16), Iron); } Lit(nullptr, FVector(0, 0, -700), FLinearColor(.75f, .115f, .03f), 34, 14, 60);
	// everybody who is still up there, on their own sheet of glass, going round
	K.Nest = NewObject<USceneComponent>(this); K.Nest->SetupAttachment(RootComponent); K.Nest->SetMobility(EComponentMobility::Movable); K.Nest->RegisterComponent(); Keep.Add(K.Nest); K.Tall = 6 + K.Num * 2.5f; UMaterialInterface* Pool_ = Of(TEXT("M_Pool"));
	for (int32 I = 0; I < K.Num; I++)
	{
		const int32 J = K.Num - 1 - I; const FFFStill& L = StillOf(Dead[I].Map); const double A = 2.5 + J * 2.1, Rad = .95 + FMath::Min(J, 6) * .12, Y = 3.35 + J * 2.5; USceneComponent* G_ = NewObject<USceneComponent>(this); G_->SetupAttachment(K.Nest); G_->SetMobility(EComponentMobility::Movable); G_->RegisterComponent(); G_->SetRelativeLocationAndRotation(FVector(0, 0, Y * 100), FQuat(FVector::UpVector, -J * .085f)); K.Floors.Add(G_); Keep.Add(G_);
		Mesh(Cube, G_, FVector::ZeroVector, FVector(5, 5, .035), Pane_, false); for (int32 S : {-1, 1}) { Mesh(Cube, G_, FVector(0, S * 254, 0), FVector(5.16, .10, .12), Iron); Mesh(Cube, G_, FVector(S * 254, 0, 0), FVector(.10, 5.16, .12), Iron); }
		const double Cx = FMath::Cos(A) * Rad, Cz = FMath::Sin(A) * Rad; const float Ry = float(-A + .5); auto Local = [&](double X, double Z) { return FVector2D(Cx + X * FMath::Cos(Ry) + Z * FMath::Sin(Ry), Cz - X * FMath::Sin(Ry) + Z * FMath::Cos(Ry)); };
		auto Lay = [&](const TCHAR* Body, const TCHAR* Pose_, double X, double Z, float Turn_, bool bDying) { const FString Path = FString::Printf(TEXT("/Game/People/%s/%s"), Body, Body); const TCHAR* Who = FPackageName::DoesPackageExist(Path) ? Body : TEXT("undressed_Male_Adult_06"); AFFFigure* F = Fig(Who, 0, 0, 0, Pose_); const FVector2D P = Local(X, Z); F->bHeld = true; F->AttachToComponent(G_, FAttachmentTransformRules::KeepRelativeTransform); F->SetActorRelativeTransform(FTransform(FQuat(FVector::UpVector, -(Ry + Turn_)), FFSpace::P(P.X, FCString::Strcmp(Pose_, TEXT("hang")) == 0 ? .35 : .02, P.Y))); F->Tired = .9f; if (bDying) { F->LidSet = .28f + (I % 5) * .13f; F->Speed = .16f; } return F; };
		const bool bHung = FCString::Strcmp(L.Pose, TEXT("hang")) == 0; Lay(L.Body, L.Pose, 0, bHung ? 0 : -.8, 0, true); if (L.By) Lay(L.By, L.ByPose, L.Map == FString(TEXT("Ward")) ? .62 : -.62, .3, L.Map == FString(TEXT("Ward")) ? -PI / 2 : PI / 2, false);
		if (Pool_) { UMaterialInstanceDynamic* D = UMaterialInstanceDynamic::Create(Pool_, this); D->SetScalarParameterValue(TEXT("Seed"), FMath::Frac(I * .37f + .1f)); Keep.Add(D); const FVector2D P = Local(.1, .1); Mesh(Flat, G_, FFSpace::P(P.X, .022, P.Y), FVector(1.7f + (I % 3) * .3f), D, false, FQuat(FVector::UpVector, I * 1.7f)); }
		for (int32 N = 0; N < L.Things.Num(); N++) { const double Q = N * 2.4 + I, Far = .75 + (N % 3) * .28; const FVector2D P = Local(FMath::Cos(Q) * Far, FMath::Sin(Q) * Far - .1); if (FPackageName::DoesPackageExist(FString::Printf(TEXT("/Game/Props/%s/%s"), L.Things[N], L.Things[N]))) Put(L.Things[N], FFSpace::P(P.X, .03, P.Y), FRotator(0, N * 71.f + I * 40, 0), FCString::Strncmp(L.Things[N], TEXT("clod"), 4) ? 1.f : .22f + .09f * (N % 3), G_); }
		if (J < 6) { Lit(G_, FFSpace::P(FMath::Cos(A) * (Rad + .9), -1.25, FMath::Sin(A) * (Rad + .9)), L.Tint, 9, 5.5f); if (J < 3) Lit(G_, FFSpace::P(FMath::Cos(A) * (Rad - 1.2), 1.1, FMath::Sin(A) * (Rad - 1.2)), L.Tint, 3, 4); }
	}
	// mud from the first one, still on its way down
	{ K.Drops = NewObject<UInstancedStaticMeshComponent>(this); K.Drops->SetupAttachment(RootComponent); K.Drops->SetMobility(EComponentMobility::Movable); K.Drops->SetCollisionEnabled(ECollisionEnabled::NoCollision); K.Drops->SetStaticMesh(Piece(TEXT("drop"))); K.Drops->SetCastShadow(false); K.Drops->RegisterComponent(); Keep.Add(K.Drops); TArray<FTransform> X; for (int32 I = 0; I < 260; I++) { const float S = Rnd(.4f, 2); K.Rain.Add({FVector(Rnd(-300, 300), Rnd(-300, 300), Rnd(0, K.Tall * 100)), FVector(S), Rnd(5, 16), FQuat(FRotator(Rnd(0, 360), Rnd(0, 360), 0))}); X.Add(FTransform(K.Rain.Last().Q, K.Rain.Last().P, FVector(S))); } K.Drops->AddInstances(X, false, true); }
	{ USkyLightComponent* L = NewObject<USkyLightComponent>(this); L->SetupAttachment(RootComponent); L->SetMobility(EComponentMobility::Movable); L->SourceType = SLS_SpecifiedCubemap; L->Cubemap = LoadObject<UTextureCube>(nullptr, TEXT("/Game/Night/Deep.Deep"), nullptr, LOAD_Quiet | LOAD_NoWarn); L->bLowerHemisphereIsBlack = false; L->SetIntensity(.10f); L->SetLightColor(FLinearColor(.72f, .80f, 1)); L->RegisterComponent(); L->RecaptureSky(); UExponentialHeightFogComponent* F = NewObject<UExponentialHeightFogComponent>(this); F->SetupAttachment(RootComponent); F->RegisterComponent(); F->SetFogDensity(.012f); F->SetFogHeightFalloff(.001f); F->SetFogInscatteringColor(FLinearColor(.0013f, .0016f, .0034f)); Keep.Append({L, F}); }
	Ticker = GetWorld()->SpawnActor<AFFTock>(); Ticker->Stand(-.10, Tp + .005, -.24, 0, .17f); Ticker->Mood = .1f; Ticker->LookAt = [this] { return Me->EyeAt(); };
	M.X = 0; M.Y = 0; M.Z = 1.02; M.Eye = 1.22f; M.bSeated = true; M.bOn = false; M.Hands = 0; M.Yaw = M.WantYaw = 0; M.Pitch = M.WantPitch = -.12f; M.bLimYaw = true; M.YawLo = -1.3f; M.YawHi = 1.3f; M.Fov = 58; M.bBlinks = true; M.PupilBase = 0; M.PupilWant = M.Pupil = FMath::Log2(1.75f);
	FPostProcessSettings& Pp = M.Cam->PostProcessSettings; Pp.bOverride_AutoExposureMethod = true; Pp.AutoExposureMethod = AEM_Manual; Pp.bOverride_AutoExposureApplyPhysicalCameraExposure = true; Pp.AutoExposureApplyPhysicalCameraExposure = false; Pp.bOverride_BloomIntensity = true; Pp.BloomIntensity = .7f; Pp.bOverride_VignetteIntensity = true; Pp.VignetteIntensity = .6f; Pp.bOverride_FilmGrainIntensity = true; Pp.FilmGrainIntensity = .2f; Pp.bOverride_ColorSaturation = true; Pp.ColorSaturation = FVector4(.92, .92, .92, 1); Pp.bOverride_ColorContrast = true; Pp.ColorContrast = FVector4(1.1, 1.1, 1.1, 1); Pp.bOverride_DynamicGlobalIlluminationMethod = true; Pp.DynamicGlobalIlluminationMethod = EDynamicGlobalIlluminationMethod::Lumen; Pp.bOverride_ReflectionMethod = true; Pp.ReflectionMethod = EReflectionMethod::Lumen;
	Every([this](float Dt)
	{
		FFFUnder& Q = *Ud; Q.Spin += Dt * .012f; Q.Nest->SetRelativeRotation(FQuat(FVector::UpVector, -Q.Spin)); TArray<FTransform> X; X.Reserve(Q.Rain.Num()); for (FFFUnder::FDrop& D : Q.Rain) { D.P.Z -= D.V * Dt; if (D.P.Z < 2) D.P.Z = Q.Tall * 100; X.Add(FTransform(D.Q, D.P, D.S)); } Q.Drops->BatchUpdateInstancesTransforms(0, X, true, false, true);
		if ((Q.Drip -= Dt) < 0 && Q.Floors.Num()) { Q.Drip = Rnd(2.5f, 7); const FVector P(Rnd(-55, 55), Rnd(-30, 40), Q.Top + .5); Drops(P + FVector(0, 0, 230), 1, FLinearColor(.12f, .006f, .004f)); Sfx(TEXT("tick"), .22f, 0, .7f, .6f); } // it comes through, a bit
		for (FFFUnder::FShard& B : Q.Bits) { B.V.Z -= 750 * Dt; B.P += B.V * Dt; B.Q = FQuat(B.W.GetSafeNormal(), B.W.Size() * Dt) * B.Q; B.M->SetWorldLocationAndRotation(B.P, B.Q); }
	});
}
#endif

// ---------------------------------------------------------------- what is said down there
#if 0 // the Commission has the place now: FFLedger.cpp (12-29, the book)
FFBeat AFFStage::Limbo()
{
	FFFUnder& K = *Ud; AFFHero& M = *Me; const TArray<FFFAbove>& Dead = Upstairs(); const int32 Nth = Round(TEXT("Limbo")) + 1; const bool bNobody = M.bRobot || M.bHands;
	static const TArray<const TCHAR*> First = {TEXT("Hello. No, don’t get up. You can’t."), TEXT("Look up.")}, Then_ = {TEXT("That’s you. That’s you. And that one at the top, with the mud, that’s you as well."), TEXT("None of them has finished. People think dying is a moment. It’s not, it’s a place, and you’ve gone and fallen in it."), TEXT("Inside every death there’s whoever did it. So that’s who you are next. And then somebody does that one. It goes down a very long way."), TEXT("It’s still 5:41 up there. You’ve got about a second left. Down here that’s two hours, if you don’t dawdle."), TEXT("You get a question. Everyone gets one per death. Most people ask me what time it is.")};
	static const TArray<const TCHAR*> Second = {TEXT("One minute to five. You got to the end of the form. Nobody’s ever got to the end of the form. I’d have given you the extra minute if I’d known it was you."), TEXT("The baker did the doctor. The writer did the baker. The brush did the writer, and some trousers did the brush. Nobody meant it, by the way. I always check. They were all at work."), TEXT("Have you noticed you keep getting richer? It goes up as it goes down. I don’t know why. Follow the money. It’s the only thing in here that knows the way.")};
	// from the third time on he has one thing to say, and never the same one twice (three visits in one film had the same two lines, 12-29)
	static const TArray<const TCHAR*> Third = {TEXT("The one on the end’s got a medal for bravery. He wasn’t there. He was very brave about not being there.")}, Fourth = {TEXT("That’s a lot of you having your last second at the same time. It’s getting quite loud up there.")}, Fifth = {TEXT("I’m supposed to offer you a meaning at this point. There’s a man comes round with them. I can do you the time.")};
	static const TArray<const TCHAR*> Out1 = {TEXT("Right. The dead run the country. It’s in the constitution, page one. Nobody alive has ever read it. It’s yours till midnight.")}, Out2 = {TEXT("Off you go. There’s an abroad now. It’ll buy anything. That’s how you can tell they’re sad too.")}, Out3 = {TEXT("You’ve got a war on now. It needs shells. You know where they’re made. You know who makes them.")}, Out4 = {TEXT("Be careful what you build. You’ll be meeting it.")}, Out5;
	Music(TEXT("sly")); Loop(TEXT("room"), .7f); Loop(TEXT("wind"), .12f); co_await C.Wait(.5f); W->Black = 0; co_await Lids(0, 1.8f); M.bOn = !bNobody; Ticker->Wake(); co_await C.Sleep(1.4f);
	if (Nth == 1)
	{
		for (const TCHAR* L : First) co_await Tock(L); Goal(TEXT("Look up.")); if (bNobody) Turn(FFSpace::P(.6, 4.4, -.5), 2.2f); co_await C.UntilOr([this] { return Me->Pitch > .62f; }, 14); Goal(FString()); Sfx(TEXT("horn"), .6f); W->Roll = StillUp(); co_await C.Sleep(3.4f); if (bNobody) After(9, [this] { Turn(Ticker->GetActorLocation() + FVector(0, 0, 22), 1.6f); }); for (const TCHAR* L : Then_) co_await Tock(L);
	}
	else { if (bNobody) After(6, [this] { C.Run([](AFFStage* S) -> FFBeat { co_await S->LookOver(FFSpace::P(.6, 4.6, -.5), 2); co_await S->C.Sleep(5); co_await S->LookOver(S->Ticker->GetActorLocation() + FVector(0, 0, 22), 1.6f); }(this)); }); W->Roll = StillUp(); for (const TCHAR* L : Nth == 2 ? Second : Nth == 3 ? Third : Nth == 4 ? Fourth : Fifth) co_await Tock(L); }
	// one question
	{
		struct FAsk { const TCHAR *Q, *A; }; static const FAsk All[] = {{TEXT("Why?"), TEXT("There’s no why. There’s a who, and it’s always somebody having a normal day. Sorry. I know you wanted a why. Everyone does. I’ve got a drawer of them.")}, {TEXT("Who are you?"), TEXT("I’m a clock. You’re whoever’s next. Of the two of us I’ve got the better pension.")}, {TEXT("Is this what comes after?"), TEXT("This is after. Look around. It’s mostly filing.")}, {TEXT("How do I make it stop?"), TEXT("There’s one way to stop it and you walked straight past it in the first five minutes. Don’t worry. Everyone does.")}, {TEXT("What was I about to finish?"), TEXT("I could tell you, but you’d only be somebody else by the time you understood it.")}, {TEXT("Did it hurt?"), TEXT("Good question. The last one asked me if it hurt. I said which time.")}, {TEXT("What time is it?"), TEXT("It’s twenty to six and a bit. It’s the bit you’re in.")}};
		static const int32 Three[5][3] = {{0, 6, 1}, {5, 1, 0}, {2, 6, 4}, {4, 2, 0}, {3, 1, 0}}; const int32* Pk = Three[FMath::Clamp(Nth - 1, 0, 4)]; TSharedRef<int32> Which = MakeShared<int32>(-1); FFFTable Q; Q.Title = TEXT("One question."); for (int32 I = 0; I < 3; I++) Q.Ways.Add({All[Pk[I]].Q, FString()}); Q.Ways.Add({TEXT("Never mind"), FString()}); Q.Own = TEXT("Ask it something else"); Q.OwnS = TEXT("It will answer. It always answers."); Q.Blank = TEXT("Anything. You only get the one."); Q.Send = TEXT("Ask"); const TWeakPtr<FFFUnder> Wk_ = Ud;
		const FFFStill& L = Dead.Num() ? StillOf(Dead.Last().Map) : Stills()[0]; FString Who = Dead.Num() ? Dead.Last().Who : FString(TEXT("somebody")); Who += FString(TEXT(", ")) + L.Job; const int32 Nd = Dead.Num(); const FString How = L.How;
		Q.Write = [this, Wk_, Who, How, Nd](const FString& S) { if (const auto U = Wk_.Pin()) { U->Text = S; U->bHeard = false; FFTalk::Asked(FFFCountry::Kept(), Who, How, Nd, S, [Wk_](const FString& A) { if (const auto V = Wk_.Pin()) { V->Said = A; V->bHeard = true; } }); } }; { const FVector E = M.EyeAt(), D = Ticker->GetActorLocation() + FVector(0, 0, 14) - E; Turn(E + D.RotateAngleAxis(31, FVector::UpVector), .9f); } /* the card lay over the face of the one who asks: he stands to the left of it now */ co_await Pick(MoveTemp(Q), Which); Turn(Ticker->GetActorLocation() + FVector(0, 0, 22), .8f);
		if (*Which >= 0 && *Which < 3) co_await Tock(All[Pk[*Which]].A);
		else if (*Which == -2)
		{
			co_await C.Sleep(.6f); Ticker->Say(.7f); co_await C.UntilOr([Wk_] { const auto U = Wk_.Pin(); return !U || U->bHeard; }, 14); auto Is = [&K](const TCHAR* R_) { return FRegexMatcher(FRegexPattern(FString(TEXT("(?i)")) + R_), K.Text).FindNext(); };
			if (K.Said.Len()) co_await Tock(K.Said); else co_await Tock(Is(TEXT("why|purpose|meaning|point")) ? All[0].A : Is(TEXT("who am i|who are you|name")) ? All[1].A : Is(TEXT("god|heaven|hell|after")) ? All[2].A : Is(TEXT("stop|end|out|quit|save")) ? All[3].A : Is(TEXT("hurt|pain")) ? All[5].A : Is(TEXT("time|clock|late")) ? All[6].A : Is(TEXT("finish|about to")) ? All[4].A : TEXT("Honestly? I don’t know. I’m round. I only ever come back to the same place."));
		}
		else co_await Tock(TEXT("Suit yourself. They all wish they had, about now."));
	}
	for (const TCHAR* L : Nth == 1 ? Out1 : Nth == 2 ? Out2 : Nth == 3 ? Out3 : Nth == 4 ? Out4 : Out5) co_await Tock(L);
	// through the floor
	W->LineT = 0; Goal(FString()); Sfx(TEXT("crack"), 1.3f); auto Split = [&K](float V, float G) { if (K.Crack) { K.Crack->SetScalarParameterValue(TEXT("Much"), V); K.Crack->SetScalarParameterValue(TEXT("Grow"), G); } }; Split(.5f, .35f); M.bOn = false; M.bLimYaw = false; Turn(FFSpace::P(0, 0, .45), .8f); co_await C.Sleep(.9f); Sfx(TEXT("crack"), 1.6f); Split(1.1f, .75f); M.Shake = .3f; co_await C.Sleep(.7f); Split(2.2f, 1.3f); Sfx(TEXT("glass")); Sfx(TEXT("horn")); Sfx(TEXT("dive")); M.Shake = .9f; for (UStaticMeshComponent* G_ : K.Ground) G_->SetVisibility(false);
	for (int32 I = 0; I < 54; I++) if (UStaticMesh* S = LoadObject<UStaticMesh>(nullptr, *FString::Printf(TEXT("/Game/Night/shard%d.shard%d"), I % 4, I % 4), nullptr, LOAD_Quiet | LOAD_NoWarn)) { UStaticMeshComponent* O = NewObject<UStaticMeshComponent>(this); O->SetupAttachment(RootComponent); O->SetStaticMesh(S); O->SetMobility(EComponentMobility::Movable); O->SetCollisionEnabled(ECollisionEnabled::NoCollision); O->SetCastShadow(false); O->RegisterComponent(); O->SetRelativeScale3D(FVector(Rnd(.7f, 2.2f))); Keep.Add(O); const FVector P(Rnd(-260, 260), Rnd(-150, 380), Rnd(-14, 4)); K.Bits.Add({O, P, FVector(Rnd(-60, 60), Rnd(-60, 60), Rnd(-120, 130)), FVector(Rnd(-4, 4), Rnd(-4, 4), Rnd(-4, 4)), FQuat::Identity}); }
	Loop(TEXT("wind"), .9f); { TSharedRef<float> Vy = MakeShared<float>(0); const double Y0 = M.Y; Every([this, Vy](float Dt) { *Vy += 7.5f * Dt; Me->Y -= *Vy * Dt; Me->Double = FMath::Clamp(float(-Me->Y) / 14, 0.f, 1.f); Me->Shake = FMath::Max(Me->Shake, .16f); }); Go(1.4f, [this, P0 = M.WantPitch](float Q) { Me->WantPitch = FMath::Lerp(P0, 1.34f, Q); }); (void)Y0; } co_await C.Sleep(1.9f); W->Black = 1; Hush(); Music(nullptr); co_await C.Wait(.25f);
	if (Cn && Cn->Desk && GEngine && GEngine->GameViewport) GEngine->GameViewport->RemoveViewportWidgetContent(Cn->Desk.ToSharedRef()); Leave();
}
#endif
