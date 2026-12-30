// Table for two, very late. Nobody dies of it
#include "FFStage.h"
#include "FFFigure.h"
#include "FFHero.h"
#include "FFHud.h"
#include "FFMix.h"
#include "FFTock.h"
#include "Brushes/SlateRoundedBoxBrush.h"
#include "Components/PointLightComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/GameViewportClient.h"
#include "Engine/StaticMesh.h"
#include "GameFramework/PlayerController.h"
#include "Kismet/GameplayStatics.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Rendering/DrawElements.h"
#include "Styling/CoreStyle.h"
#include "Styling/SlateTypes.h"
#include "Widgets/Input/SButton.h"
#include "Widgets/Layout/SBorder.h"
#include "Widgets/Layout/SBox.h"
#include "Widgets/Layout/SDPIScaler.h"
#include "Widgets/SBoxPanel.h"
#include "Widgets/SOverlay.h"
#include "Widgets/Text/STextBlock.h"

struct FFFDine
{
	FString Nm, Text; int32 Shown = 0; float Up = 0, UpWant = 0, Dial = 0, DialWant = 0, ToastT = 0, BillA = 0, BillWant = 0; bool bNext = false, bGaze = false, bBad = false, bTurned = false; int32 Pts = 2, ToastN = 0, Looked = 0, Pick = -1, Asked = 0; FVector2D Gz = FVector2D(0, -.1); TArray<FString> Ways; TArray<TPair<FString, FString>> Bill; TFunction<void()> Fresh;
	AFFFigure* Waiter = nullptr; struct FEater { AFFFigure* F; FVector Soup; }; TArray<FEater> Eaters; TArray<AActor*> Flames; TArray<FVector> Was; AActor* Mine = nullptr; UPointLightComponent* Candle = nullptr; float Candle0 = 0, Lit = 1; TSharedPtr<SWidget> Own;
};
struct FFFAnswer { FString T; int32 Pts; TArray<TPair<FString, FString>> Then; };
static const TCHAR *const CK = TEXT("Clock"), *const WT = TEXT("Waiter");

// ---------------------------------------------------------------- another sort of game altogether
static FLinearColor Hx(const TCHAR* H, float A = 1) { FLinearColor C(FColor::FromHex(H)); C.A = A; return C; }
class SFFSupper : public SCompoundWidget
{
public:
	SLATE_BEGIN_ARGS(SFFSupper) {} SLATE_ARGUMENT(TSharedPtr<FFFDine>, Dine) SLATE_END_ARGS()
	void Construct(const FArguments& A)
	{
		K = A._Dine; static const FSlateRoundedBoxBrush Outer(Hx(TEXT("1a060c"), .95f), 4.f, Hx(TEXT("c79a3c"), .55f), 1.f), Inner(Hx(TEXT("2e0912"), .96f), 3.f, Hx(TEXT("c79a3c")), 1.f), Gold(Hx(TEXT("c79a3c")), 2.f), Bone(Hx(TEXT("e9dcc4")), 2.f), Paper(Hx(TEXT("f1e8d3")), 2.f); const FSlateBrush *G0 = &Gold, *B0 = &Bone; SetVisibility(EVisibility::SelfHitTestInvisible); TSharedPtr<FFFDine> D = K; const FLinearColor Cream = Hx(TEXT("f7e9da"));
		ChildSlot
		[
			SNew(SDPIScaler).Visibility(EVisibility::SelfHitTestInvisible).DPIScale_Lambda([this] { const float Tall = GetTickSpaceGeometry().GetLocalSize().Y; return Tall > 100 ? Tall / 720.f : 1.f; })
			[
				SNew(SOverlay).Visibility(EVisibility::SelfHitTestInvisible)
				+ SOverlay::Slot().HAlign(HAlign_Center).VAlign(VAlign_Bottom).Padding(0, 0, 0, 30)
				[
					SAssignNew(Box, SVerticalBox).Visibility(EVisibility::SelfHitTestInvisible)
					+ SVerticalBox::Slot().AutoHeight().HAlign(HAlign_Right).Padding(0, 0, 4, 26) [ SAssignNew(Ways, SVerticalBox) ]
					+ SVerticalBox::Slot().AutoHeight()
					[
						SNew(SOverlay).Visibility(EVisibility::HitTestInvisible)
						+ SOverlay::Slot() [ SNew(SBorder).BorderImage(&Outer).Padding(5) [ SNew(SBorder).BorderImage(&Inner).Padding(FMargin(34, 25, 34, 20)) [ SNew(SBox).WidthOverride(790).MinDesiredHeight(62) [ SNew(STextBlock).Font(FFFace(TEXT("Besley-Medium.ttf"), 18)).WrapTextAt(790).LineHeightPercentage(1.12f).ColorAndOpacity(Cream).Text_Lambda([D] { return FText::FromString(D->Text.Left(D->Shown)); }) ] ] ] ]
						+ SOverlay::Slot().HAlign(HAlign_Left).VAlign(VAlign_Top).Padding(30, -15, 0, 0) [ SNew(SBorder).Visibility_Lambda([D] { return D->Nm.IsEmpty() ? EVisibility::Collapsed : EVisibility::HitTestInvisible; }).BorderImage_Lambda([D, G0, B0] { return D->Nm == WT ? B0 : G0; }).Padding(FMargin(16, 5, 16, 6)) [ SNew(STextBlock).Font(FFFace(TEXT("Besley-Bold.ttf"), 14)).ColorAndOpacity(Hx(TEXT("22060b"))).Text_Lambda([D] { return FText::FromString(D->Nm); }) ] ]
						+ SOverlay::Slot().HAlign(HAlign_Right).VAlign(VAlign_Bottom).Padding(0, 0, 22, 13) [ SNew(STextBlock).Font(FFFace(TEXT("Besley-Bold.ttf"), 13)).Text(FText::FromString(TEXT("—"))).ColorAndOpacity_Lambda([D] { FLinearColor C = Hx(TEXT("c79a3c")); C.A = D->bNext ? .55f + .45f * FMath::Sin(float(FPlatformTime::Seconds() * 4)) : 0; return FSlateColor(C); }) ]
					]
				]
				+ SOverlay::Slot().HAlign(HAlign_Center).VAlign(VAlign_Center).Padding(0, 0, 0, 150) [ SAssignNew(Bill, SBorder).Visibility(EVisibility::HitTestInvisible).BorderImage(&Paper).Padding(FMargin(26, 20, 26, 22)).RenderTransformPivot(FVector2D(.5, .5)).RenderTransform(FSlateRenderTransform(FQuat2D(-.03f))) [ SAssignNew(Rows, SVerticalBox) ] ]
				+ SOverlay::Slot().HAlign(HAlign_Right).VAlign(VAlign_Top).Padding(0, 78, 36, 0) [ SNew(SBox).WidthOverride(120).HAlign(HAlign_Center).Visibility(EVisibility::HitTestInvisible) [ SNew(STextBlock).Font(FFFace(TEXT("Besley-Bold.ttf"), 10)).Text(FText::FromString(TEXT("Fondness"))).ColorAndOpacity_Lambda([D, Cream] { FLinearColor C = Cream; C.A = D->Dial; return FSlateColor(C); }).ShadowOffset(FVector2D(0, 1)).ShadowColorAndOpacity_Lambda([D] { return FLinearColor(0, 0, 0, .8f * D->Dial); }) ] ]
				+ SOverlay::Slot().HAlign(HAlign_Right).VAlign(VAlign_Top).Padding(0, 148, 36, 0) [ SNew(SBox).WidthOverride(180).HAlign(HAlign_Right).Visibility(EVisibility::HitTestInvisible) [ SNew(STextBlock).Font(FFFace(TEXT("Besley-Medium.ttf"), 13)).Text_Lambda([D] { return FText::FromString(D->ToastN ? FString::Printf(TEXT("%+d minute%s"), D->ToastN, FMath::Abs(D->ToastN) == 1 ? TEXT("") : TEXT("s")) : FString(TEXT("He’ll remember that."))); }).ColorAndOpacity_Lambda([D] { FLinearColor C = D->ToastN < 0 ? FLinearColor(.95f, .22f, .16f) : Hx(TEXT("f0c464")); C.A = FMath::Clamp(D->ToastT * 2, 0.f, 1.f); return FSlateColor(C); }).ShadowOffset(FVector2D(0, 1)).ShadowColorAndOpacity_Lambda([D] { return FLinearColor(0, 0, 0, .8f * FMath::Clamp(D->ToastT * 2, 0.f, 1.f)); }) ] ]
			]
		]; K->Fresh = [this] { Ask(); };
	}
	virtual void Tick(const FGeometry& G, const double Now, const float Dt) override { SCompoundWidget::Tick(G, Now, Dt); FFFDine& D = *K; auto To = [Dt](float& V, float Want, float R) { V = FMath::FInterpConstantTo(V, Want, Dt, R); }; To(D.Up, D.UpWant, 3.4f); To(D.Dial, D.DialWant, 1.8f); To(D.BillA, D.BillWant, 2.6f); D.ToastT = FMath::Max(0.f, D.ToastT - Dt); if (Box) { Box->SetRenderOpacity(D.Up); Box->SetRenderTransform(FSlateRenderTransform(FVector2f(0, 22 * (1 - D.Up)))); } if (Bill) Bill->SetRenderOpacity(D.BillA); }
	virtual int32 OnPaint(const FPaintArgs& Args, const FGeometry& G, const FSlateRect& Cull, FSlateWindowElementList& Out, int32 Layer, const FWidgetStyle& Style, bool bOn) const override
	{
		const int32 L = SCompoundWidget::OnPaint(Args, G, Cull, Out, Layer, Style, bOn); const FFFDine& D = *K; const FVector2f Sz(G.GetLocalSize()); const float U = Sz.Y / 720;
		static const FSlateRoundedBoxBrush Full(FLinearColor::White, FLinearColor(0, 0, 0, 0), 0.f); static const FSlateRoundedBoxBrush Ring(FLinearColor(1, 1, 1, .05f), FLinearColor(1, .93f, .80f, .75f), 1.6f), RingBad(FLinearColor(1, .1f, .05f, .16f), FLinearColor(1, .16f, .10f, .95f), 2.4f); auto Dot = [&](FVector2f P, float R, const FSlateBrush& B, FLinearColor Col, int32 Up = 1) { FSlateDrawElement::MakeBox(Out, L + Up, G.ToPaintGeometry(FVector2f(R * 2, R * 2), FSlateLayoutTransform(P - FVector2f(R, R))), &B, ESlateDrawEffect::None, Col); };
		if (D.Dial > .01f) for (int32 I = 0; I < 12; I++) { const float A = I * PI / 6; const FVector2f P(Sz.X - 96 * U + FMath::Sin(A) * 42 * U, 86 * U - FMath::Cos(A) * 42 * U); const bool b = I < D.Pts; Dot(P, 5.2f * U, Full, FLinearColor(0, 0, 0, .45f * D.Dial)); Dot(P, (b ? 4.6f : 3.6f) * U, Full, b ? FLinearColor(.93f, .52f, .10f, D.Dial) : FLinearColor(.9f, .8f, .68f, .22f * D.Dial), 2); }
		if (D.bGaze) { const FVector2f P((D.Gz.X * .5f + .5f) * Sz.X, (.5f - D.Gz.Y * .5f) * Sz.Y); Dot(P, 27 * U, D.bBad ? RingBad : Ring, D.bBad ? FLinearColor(1, .1f, .05f, .16f) : FLinearColor(1, 1, 1, .05f)); Dot(P, 3 * U, Full, D.bBad ? FLinearColor(1, .2f, .1f) : FLinearColor(1, .93f, .80f), 2); } return L + 3;
	}
private:
	void Ask()
	{
		static const FButtonStyle Way = FButtonStyle().SetNormal(FSlateRoundedBoxBrush(Hx(TEXT("f3e6d6")), 2.f)).SetHovered(FSlateRoundedBoxBrush(Hx(TEXT("f0c464")), 2.f)).SetPressed(FSlateRoundedBoxBrush(Hx(TEXT("c79a3c")), 2.f)).SetNormalPadding(0).SetPressedPadding(FMargin(0, 1, 0, -1)); static const FSlateRoundedBoxBrush Num(Hx(TEXT("5c1420")), 2.f); Ways->ClearChildren(); const FLinearColor Wine = Hx(TEXT("2a0a10"));
		for (int32 I = 0; I < K->Ways.Num(); I++) Ways->AddSlot().AutoHeight().Padding(0, 4) [ SNew(SBox).WidthOverride(330) [ SNew(SButton).ButtonStyle(&Way).IsFocusable(false).ContentPadding(FMargin(9, 8, 18, 9)).Cursor(EMouseCursor::Hand).OnClicked_Lambda([D = K, I] { D->Pick = I; return FReply::Handled(); }) [ SNew(SHorizontalBox) + SHorizontalBox::Slot().AutoWidth().VAlign(VAlign_Center).Padding(0, 0, 13, 0) [ SNew(SBorder).BorderImage(&Num).Padding(FMargin(8, 2, 8, 3)) [ SNew(STextBlock).Font(FFFace(TEXT("Besley-Bold.ttf"), 11)).ColorAndOpacity(Hx(TEXT("f3e6d6"))).Text(FText::AsNumber(I + 1)) ] ] + SHorizontalBox::Slot().FillWidth(1).VAlign(VAlign_Center) [ SNew(STextBlock).Font(FFFace(TEXT("Besley-Bold.ttf"), 14)).ColorAndOpacity(Wine).AutoWrapText(true).Text(FText::FromString(K->Ways[I])) ] ] ] ];
		Rows->ClearChildren(); Rows->AddSlot().AutoHeight().HAlign(HAlign_Center).Padding(0, 0, 0, 12) [ SNew(STextBlock).Font(FFFace(TEXT("Besley-Bold.ttf"), 20)).ColorAndOpacity(Wine).Text(FText::FromString(TEXT("The Small Hours"))) ]; for (const TPair<FString, FString>& R : K->Bill) Rows->AddSlot().AutoHeight().Padding(0, 3) [ SNew(SBox).WidthOverride(330) [ SNew(SHorizontalBox) + SHorizontalBox::Slot().FillWidth(1) [ SNew(STextBlock).Font(FFFace(TEXT("CourierPrime-Regular.ttf"), 12)).ColorAndOpacity(Wine).AutoWrapText(true).Text(FText::FromString(R.Key)) ] + SHorizontalBox::Slot().AutoWidth().Padding(14, 0, 0, 0) [ SNew(SBox).MaxDesiredWidth(170) [ SNew(STextBlock).Font(FFFace(TEXT("CourierPrime-Bold.ttf"), 12)).ColorAndOpacity(Wine).AutoWrapText(true).Justification(ETextJustify::Right).Text(FText::FromString(R.Value)) ] ] ] ];
	}
	TSharedPtr<FFFDine> K; TSharedPtr<SVerticalBox> Ways, Rows, Box; TSharedPtr<SBorder> Bill;
};

// ---------------------------------------------------------------- the restaurant
void AFFStage::BuildDate()
{
	Dn = MakeShared<FFFDine>(); FFFDine& K = *Dn; AFFHero& M = *Me; Land = [](double, double) { return 0.0; }; AFFFigure::Floor = nullptr; M.Ground = [](float, float) { return 0.f; }; M.Fov = 44; M.bSeated = true; M.X = 0; M.Y = 0; M.Z = .86; M.Eye = 1.18f; M.WantPitch = M.Pitch = -.075f; Gloom = [](const FVector&) { return .35f; }; W->bOwn = true;
	Ticker = GetWorld()->SpawnActor<AFFTock>(); Ticker->Stand(0, .93, -.74, 0, .175f); Ticker->Wake(); Ticker->LookAt = [this] { return Me->EyeAt(); }; { UMaterialInstanceDynamic* D = UMaterialInstanceDynamic::Create(Look(TEXT("M_Tape")), this); D->SetVectorParameterValue(TEXT("Colour"), FLinearColor(.80f, .74f, .62f)); D->SetScalarParameterValue(TEXT("Rough"), .5f); Keep.Add(D); auto Bow = [this, D](const TCHAR* N, FVector P, FQuat Q, FVector S) { UStaticMeshComponent* O = NewObject<UStaticMeshComponent>(this); O->SetStaticMesh(LoadObject<UStaticMesh>(nullptr, *FString::Printf(TEXT("/Engine/BasicShapes/%s.%s"), N, N))); O->SetMobility(EComponentMobility::Movable); O->SetCollisionEnabled(ECollisionEnabled::NoCollision); O->SetupAttachment(Ticker->Case); O->RegisterComponent(); O->SetMaterial(0, D); O->SetRelativeTransform(FTransform(Q, P, S)); Keep.Add(O); }; for (int32 S : {-1, 1}) Bow(TEXT("Cone"), FVector(S * 28.7, 62, -106), FRotationMatrix::MakeFromZY(FVector(-S, 0, 0), FVector(0, 1, 0)).ToQuat(), FVector(.55, .25, .53)); Bow(TEXT("Sphere"), FVector(0, 63, -106), FQuat::Identity, FVector(.24)); } // his good one
	{ static const FLinearColor Cv[] = {{.028f, .042f, .058f}, {.072f, .023f, .014f}, {.042f, .034f, .014f}, {.050f, .012f, .016f}}; static const double Bk[][3] = {{.012, -.88, .09}, {-.014, -.84, -.07}, {.010, -.80, .05}, {-.004, -.76, -.03}}; for (int32 I = 0; I < 4; I++) { UMaterialInstanceDynamic* D = UMaterialInstanceDynamic::Create(Look(TEXT("M_Tape")), this); D->SetVectorParameterValue(TEXT("Colour"), Cv[I]); D->SetScalarParameterValue(TEXT("Rough"), .8f); Keep.Add(D); UStaticMeshComponent* O = NewObject<UStaticMeshComponent>(this); O->SetStaticMesh(LoadObject<UStaticMesh>(nullptr, TEXT("/Engine/BasicShapes/Cube.Cube"))); O->SetMobility(EComponentMobility::Movable); O->SetCollisionEnabled(ECollisionEnabled::NoCollision); O->SetupAttachment(RootComponent); O->RegisterComponent(); O->SetMaterial(0, D); O->SetWorldLocationAndRotation(FFSpace::P(Bk[I][0], .6885 + I * .069, Bk[I][1]), FRotator(0, FMath::RadiansToDegrees(Bk[I][2]), 0)); O->SetWorldScale3D(FVector(.34, .28, .066)); Keep.Add(O); } } /* he sits on his books, as at every table that is too high: the room has three of them, and he hung 28 cm over the last (film, 12-29) */ K.Waiter = Fig(TEXT("suit_Business_Male_05"), 1.05, -1.6, -.5f, TEXT("idle"), false, WT); K.Waiter->Tired = .95f;
	// the other tables. You thought you'd never see them again
	const TArray<FFFAbove>& Up = Upstairs(); TArray<FString> Who; for (int32 I = 0; I < Up.Num(); I++) if (I < 4 || I >= Up.Num() - 3) Who.Add(Up[I].Map); if (Who.Num() < 4) Who = {TEXT("Set"), TEXT("Works"), TEXT("Ward"), TEXT("Bakery"), TEXT("News"), TEXT("Hall"), TEXT("Table")}; static const FVector2D Tb[] = {{-2.5, -2.4}, {-.4, -5.0}, {-3.7, -5.4}, {3.5, -5.8}, {1.5, -8.0}, {-2.4, -8.4}, {4.8, -8.6}};
	for (int32 I = 0; I < 7; I++) { AFFFigure* F = Fig(FFBodyOf(Who[I % Who.Num()]), Tb[I].X, Tb[I].Y + .78, PI, TEXT("sitsleep")); F->Y = .02; F->Tired = 1; F->bAlive = true; F->Sync(); K.Eaters.Add({F, FFSpace::P(Tb[I].X, .80, Tb[I].Y + .24)}); }
	K.Flames = Tagged(TEXT("flame")); { UMaterialInstanceDynamic* D = UMaterialInstanceDynamic::Create(Look(TEXT("M_Glow")), this); D->SetVectorParameterValue(TEXT("Colour"), FLinearColor(1, .46f, .115f)); D->SetScalarParameterValue(TEXT("Bright"), 46); Keep.Add(D); double Best = 1e9; for (AActor* A : K.Flames) { TInlineComponentArray<UStaticMeshComponent*> Cs(A); for (UStaticMeshComponent* Q : Cs) { Q->SetMobility(EComponentMobility::Movable); Q->SetMaterial(0, D); Q->SetCastShadow(false); } K.Was.Add(A->GetActorScale3D()); const double Ds = FVector::Dist(Cs.Num() ? Cs[0]->Bounds.Origin : A->GetActorLocation(), FFSpace::P(-.02, .94, -.02)); if (Ds < Best) { Best = Ds; K.Mine = A; } } UE_LOG(LogTemp, Display, TEXT("541| %d candles, ours %.0f cm from where it should be"), K.Flames.Num(), Best); } for (AActor* A : Tagged(TEXT("lamp3"))) if ((K.Candle = A->FindComponentByClass<UPointLightComponent>())) K.Candle0 = K.Candle->Intensity;
	SAssignNew(K.Own, SFFSupper).Dine(Dn); if (GEngine && GEngine->GameViewport) GEngine->GameViewport->AddViewportWidgetContent(K.Own.ToSharedRef(), 8);
	Every([this](float Dt)
	{
		FFFDine& Q = *Dn; AFFHero& H = *Me; const float F = 1 + .10f * FMath::Sin(T * 9.1f) + .08f * FMath::Sin(T * 23); if (Q.Candle) Q.Candle->SetIntensity(Q.Candle0 * F * Q.Lit); for (int32 I = 0; I < Q.Flames.Num(); I++) Q.Flames[I]->SetActorScale3D(Q.Was[I] * FVector(1, 1, Q.Flames[I] == Q.Mine ? F : 1 + .14f * FMath::Sin(T * 8 + I * 2)));
		if (Q.bTurned) return; double NX = 0, NY = 0; int32 VX_ = 1, VY_ = 1; if (APlayerController* P = GetWorld()->GetFirstPlayerController(); P && !H.bRobot && !Q.bGaze) { float A = 0, B = 0; P->GetViewportSize(VX_, VY_); if (P->GetMousePosition(A, B) && VX_ > 0 && VY_ > 0) { NX = A / VX_ * 2 - 1; NY = 1 - B / VY_ * 2; } } else { NX = FMath::Sin(T * .31f) * .3; NY = FMath::Sin(T * .23f) * .3; } const double A = 1 - FMath::Exp(-3 * Dt); H.WantYaw += float((-NX * .07 - H.WantYaw) * A); H.WantPitch += float((-.075 + NY * .03 - H.WantPitch) * A);
	});
}
FFBeat AFFStage::Dine(FString Who, FString Line, float Mood, float Hold)
{
	FFFDine& K = *Dn; AFFHero& M = *Me; const bool bClock = Who == CK; K.Nm = bClock ? TEXT("The Clock") : Who; K.Text = Line; K.Shown = 0; K.bNext = false; K.UpWant = 1; if (bClock) { if (Mood > -5) Ticker->Mood = Mood; C.Run(Tock(Line)); } else if (!Who.IsEmpty()) Call(*Who, *Line, 0, K.Waiter); const float T0 = Film; float End = T0 + FMath::Max(1.4f, Line.Len() * .062f) + .3f; if (const FVoice* V = Voices.Find(Who)) End = V->End + .1f; bool bAll = false;
	while (Film < End + Hold) { co_await C.Wait(0); if (!bAll) K.Shown = FMath::Clamp(FMath::RoundToInt32(Line.Len() * (Film - T0) / FMath::Max(.3f, (End - T0) * .9f)), 0, Line.Len()); K.bNext = bAll || Film > End; if (Film - T0 > .15f && (M.Pressed(TEXT("SpaceBar")) || M.Pressed(TEXT("Enter")) || M.Pressed(TEXT("LeftMouseButton")))) { if (K.Shown >= Line.Len()) break; bAll = true; K.Shown = Line.Len(); } } K.Shown = Line.Len(); K.bNext = false; Shut(Who);
}
void AFFStage::Fonder(int32 N) { FFFDine& K = *Dn; K.Pts = FMath::Clamp(K.Pts + N, 0, 12); K.ToastN = N; K.ToastT = 1.9f; Sfx(N > 0 ? TEXT("ding") : N < 0 ? TEXT("wrong") : TEXT("tock"), .4f); }
void FFTold(bool bGoal, const FString& S); // FFHero.cpp: what the robot with the keyboard has read
FFBeat AFFStage::Answer(TArray<FFFAnswer> L, TSharedRef<int32> Which)
{
	FFFDine& K = *Dn; AFFHero& M = *Me; K.Ways.Reset(); for (const FFFAnswer& A : L) K.Ways.Add(A.T); K.Pick = -1; K.Fresh(); static const bool bReel_ = FCString::Stristr(FCommandLine::Get(), TEXT("FFReel=")) != nullptr; if (M.bHands && !bReel_) FFTold(true, L.Num() > 2 ? TEXT("1 2 3") : TEXT("1 2")); static const TCHAR* const Nm[] = {TEXT("One"), TEXT("Two"), TEXT("Three"), TEXT("Four")}; const float T0 = Film; while (K.Pick < 0) { co_await C.Wait(0); for (int32 I = 0; I < L.Num(); I++) if (M.Pressed(Nm[I])) K.Pick = I; if (M.bRobot && Film - T0 > 1.6f) K.Pick = (K.Asked * 2 + 1) % L.Num(); if (bReel_ && Film - T0 > 3.8f) { int32 B_ = 0; for (int32 I = 1; I < L.Num(); I++) if (L[I].Pts > L[B_].Pts) B_ = I; K.Pick = B_; } }
	if (M.bHands) FFTold(true, FString()); const int32 P = K.Pick; *Which = P; K.Asked++; K.Ways.Reset(); K.Fresh(); Sfx(TEXT("click"), .5f); Fonder(L[P].Pts); for (const TPair<FString, FString>& S : L[P].Then) co_await Dine(S.Key, S.Value, L[P].Pts > 1 ? .9f : L[P].Pts > 0 ? .4f : -.1f);
}

// ---------------------------------------------------------------- the evening
FFBeat AFFStage::Supper() { if (From > 900 || From < 1) co_await YouCame(); if (From > 900 || From < 2) co_await EyeContact(); co_await SmallHours(); }
FFBeat AFFStage::YouCame()
{
	FFFDine& K = *Dn; AFFHero& M = *Me; if (Upstairs().IsEmpty()) Order(Upstairs()); TSharedRef<int32> P = MakeShared<int32>(0); AFFFigure* F = K.Waiter; W->Black = 1; M.Lid = M.LidWant = 1; co_await C.Wait(.2f); co_await Dive(); M.WantYaw = M.Yaw = 0; M.WantPitch = M.Pitch = -.075f; W->Roll.Reset(); Music(TEXT("warm")); if (SoundDesk) SoundDesk->Keep(); Go(1.4f, [this](float Q) { W->Black = 1 - Q; }); co_await Lids(0, 1.2f); M.LidWant = -1; M.bBlinks = true; Pointer(true); co_await C.Sleep(1.2f); K.DialWant = 1;
	co_await Dine(CK, TEXT("You came."), .6f); co_await Dine(CK, TEXT("I mean, you died. But you came.")); co_await Answer({{TEXT("Is this a date?"), 2, {{CK, TEXT("It’s always a date. It’s the twenty-seventh.")}}}, {TEXT("You look nice."), 2, {{CK, TEXT("It’s the same face. It’s only ever the one. Thank you.")}}}, {TEXT("Who are all these people?"), 1, {{CK, TEXT("You. I thought you’d like to sit near somebody you knew.")}}}}, P);
	auto Walks = [this, F](double X1, double Z1, float S) { const double A = F->X, B = F->Z; F->Face(X1, Z1); F->Set(TEXT("walk"), 7); return C.Tween(S, [F, A, B, X1, Z1](float Q) { F->X = FMath::Lerp(A, X1, double(Q)); F->Z = FMath::Lerp(B, Z1, double(Q)); }, false); }; co_await Walks(.92, -.62, 1.1f); F->Set(TEXT("idle"), 6); F->Face(0, .5); F->bLook = true; F->LookAt = [this] { return Me->EyeAt(); }; K.bTurned = true; Turn(FFSpace::P(.30, 1.36, -.9), .7f); /* up at him, with the clock still in the picture: he stood there without his cap, and the dial on his face (film, 29, 12-29) */
	co_await Dine(WT, TEXT("Are we ready?")); co_await Answer({{TEXT("The soup."), 1, {{WT, TEXT("Forty minutes.")}, {CK, TEXT("Worth it. It’s hot all the way down.")}}}, {TEXT("The fish."), 1, {{WT, TEXT("It’s somebody’s Tuesday.")}, {CK, TEXT("It was a nice one, as well.")}}}, {TEXT("Is there any bread?"), 0, {{WT, TEXT("There’s a queue.")}, {CK, TEXT("There’s always a queue. I’ve stood in it. I am it, really.")}}}}, P); K.Bill = {{TEXT("Table for two"), TEXT("11 min")}, *P == 0 ? TPair<FString, FString>(TEXT("Soup"), TEXT("40 min")) : *P == 1 ? TPair<FString, FString>(TEXT("Fish"), TEXT("1 Tuesday")) : TPair<FString, FString>(TEXT("Bread"), TEXT("none"))};
	Turn(FFSpace::P(0, 1.11, -.74), .7f); Go(.75f, [this](float Q) { if (Q >= 1 && Dn) Dn->bTurned = false; }); F->LookAt = nullptr; F->bLook = false; C.Run([](AFFStage* S, AFFFigure* O) -> FFBeat { const double A = O->X, B = O->Z; O->Face(-1.42, -3.5); O->Set(TEXT("walk"), 7); co_await S->C.Tween(2.4f, [O, A, B](float Q) { O->X = FMath::Lerp(A, -1.42, double(Q)); O->Z = FMath::Lerp(B, -3.5, double(Q)); }, false); O->Set(TEXT("idle"), 4); O->Face(0, 1); }(this, F));
	co_await Dine(CK, TEXT("So. What do you do?"), .3f); co_await Answer({{TEXT("I’ve got a factory."), 0, {{CK, TEXT("You had. I’ve seen the rail.")}}}, {TEXT("I die, mostly."), 2, {{CK, TEXT("I know. I’ve been to all of them. You were very good in the crater.")}}}, {TEXT("What do you do?"), 2, {{CK, TEXT("I go round. It sounds more glamorous than it is.")}}}}, P);
	// don't look round
	co_await Dine(CK, TEXT("Don’t look round."), -.4f, .5f); Ticker->bWide = true; K.UpWant = 0; K.bTurned = true; Turn(FFSpace::P(2.64, 1.0, -3.3), .9f); co_await C.Sleep(.95f); Go(1.2f, [this](float Q) { Me->Fov = FMath::Lerp(44.f, 25.f, Q); }); co_await C.Sleep(2.1f); Go(.7f, [this](float Q) { Me->Fov = FMath::Lerp(25.f, 44.f, Q); }); Turn(FFSpace::P(0, 1.11, -.74), .7f); co_await C.Sleep(.75f); K.bTurned = false; Ticker->bWide = false; co_await Dine(CK, TEXT("You looked."));
	co_await Answer({{TEXT("What’s in it?"), 2, {{CK, TEXT("It’s only a photograph. It’s me, with my back off.")}, {CK, TEXT("I needed the money.")}}}, {TEXT("I didn’t see anything."), 1, {{CK, TEXT("Nobody has. They’ve taxed it, and banned it, and fought about it twice, and nobody’s had the lid up.")}, {CK, TEXT("It’s me. With my back off. I needed the money.")}}}, {TEXT("You’ve nothing to be ashamed of."), 3, {{CK, TEXT("It’s only wheels. People are always ever so disappointed.")}, {CK, TEXT("I needed the money.")}}}}, P); Past().Add(TEXT("knows"), TEXT("yes"));
}

// ten whole seconds of it
FFBeat AFFStage::EyeContact()
{
	FFFDine& K = *Dn; AFFHero& M = *Me; if (From < 900 && From >= 1) { W->Black = 0; M.Lid = 0; M.LidWant = -1; M.bBlinks = true; K.DialWant = 1; Music(TEXT("warm")); if (SoundDesk) SoundDesk->Keep(); if (!K.Bill.Num()) K.Bill = {{TEXT("Table for two"), TEXT("11 min")}, {TEXT("Soup"), TEXT("40 min")}}; }
	co_await Dine(FString(), TEXT("There is a silence. Look him in the eye. Whatever you do, don’t look at the time."), -9, 1.4f); K.UpWant = 0; Music(nullptr); Pointer(false); Ticker->bTime = true; Ticker->bShut = false; Ticker->Hour = 9; Ticker->Minute = 4; Ticker->LookAt = [this] { return Me->EyeAt(); }; K.Gz = FVector2D(0, -.10); K.bGaze = true; struct FGz { float T = 0, Cool = 0; int32 Said = 0; }; TSharedRef<FGz> G = MakeShared<FGz>();
	const int32 Id = Every([this, G](float Dt)
	{
		FFFDine& Q = *Dn; APlayerController* P = GetWorld()->GetFirstPlayerController(); if (!P) return; int32 VX_ = 1280, VY_ = 720; P->GetViewportSize(VX_, VY_); G->T += Dt; const FTransform B = Ticker->Case->GetComponentTransform(); auto Pj = [P, VX_, VY_, &B](FVector L) { FVector2D S(0, 0); UGameplayStatics::ProjectWorldToScreen(P, B.TransformPosition(L), S); return FVector2D(S.X / FMath::Max(1, VX_) * 2 - 1, 1 - S.Y / FMath::Max(1, VY_) * 2); }; const double Ag = Ticker->Minute * PI / 30; const FVector2D E = Pj(FVector(0, 40, 28)), Tp = Pj(FVector(FMath::Sin(Ag) * 36, 42, FMath::Cos(Ag) * 36)), Hb = Pj(FVector(0, 42, -2));
		float DX = 0, DY = 0; if (Me->bRobot) { const FVector2D D = E - Q.Gz; const double Sl = G->T < 3.4f ? 0 : 1.1; DX = float(D.X * Sl * Dt); DY = float(D.Y * Sl * Dt); } else { P->GetInputMouseDelta(DX, DY); const float U = .9f / (.07f * .5f * FMath::Max(1, VY_)); DX *= U; DY *= U; } Q.Gz += FVector2D(DX, DY); const FVector2D To = FMath::Lerp(Tp, Hb, .3 + .3 * FMath::Sin(G->T * 1.3)), D = To - Q.Gz; const double Ln = FMath::Max(1e-3, D.Size()), Pl = .10 + .035 * G->T; Q.Gz += D / Ln * Pl * Dt + FVector2D(FMath::Sin(G->T * 5.3), FMath::Cos(G->T * 4.1)) * .04 * Dt; Q.Gz.X = FMath::Clamp(Q.Gz.X, -.9, .9); Q.Gz.Y = FMath::Clamp(Q.Gz.Y, -.9, .9);
		const double As = double(VX_) / FMath::Max(1, VY_); auto Far = [&Q, As](FVector2D O) { return FMath::Sqrt(FMath::Square((Q.Gz.X - O.X) * As) + FMath::Square(Q.Gz.Y - O.Y)); }; const double Nr = FMath::Min(Far(Tp), Far(Hb)), Of = Far(E); Q.bBad = Nr < .085; G->Cool -= Dt; if (G->Cool < 0 && (Nr < .05 || Of > .75)) { G->Cool = 2.6f; Q.Looked++; Ticker->bWide = true; After(1, [this] { Ticker->bWide = false; }); Sfx(TEXT("ding"), .7f); Q.Gz = E; static const TCHAR* const L[] = {TEXT("It’s four minutes past. You could have asked."), TEXT("That’s my face you’re reading."), TEXT("Have you got somewhere to be?")}; if (Q.Looked < 4) { W->bOwn = false; C.Run(Tock(Nr < .05 ? L[G->Said++ % 3] : TEXT("I’m over here."))); } }
		Ticker->Minute = 4 + G->T * .05;
	}); co_await C.Until([G] { return G->T > 10; }); Stop(Id); K.bGaze = K.bBad = false; W->bOwn = true; Ticker->bTime = false; Ticker->bWide = false; Pointer(true); Music(TEXT("warm")); if (SoundDesk) SoundDesk->Keep(); co_await Said(CK, .1f, 3);
	if (!K.Looked) { Fonder(3); co_await Dine(CK, TEXT("You didn’t look once."), .8f); co_await Dine(CK, TEXT("Do you know how rare that is? People can’t help it. It’s my whole face.")); } else { Fonder(-1); co_await Dine(CK, K.Looked > 2 ? TEXT("You looked at the time quite a lot. It’s all right. Everybody does.") : TEXT("You looked at the time. It’s all right. Everybody does."), -.3f); }
}

FFBeat AFFStage::SmallHours()
{
	FFFDine& K = *Dn; AFFHero& M = *Me; TSharedRef<int32> P = MakeShared<int32>(0); AFFFigure* F = K.Waiter; if (From < 900 && From >= 2) { W->Black = 0; M.Lid = 0; M.LidWant = -1; M.bBlinks = true; K.DialWant = 1; Music(TEXT("warm")); if (SoundDesk) SoundDesk->Keep(); K.Bill = {{TEXT("Table for two"), TEXT("11 min")}, {TEXT("Soup"), TEXT("40 min")}}; F->At(-1.42, 0, -3.5, .3f); }
	co_await Dine(CK, TEXT("Can I ask you something?"), 0); co_await Dine(CK, TEXT("If I gave you five minutes. Would you spend them with me?"), -9, .4f); co_await Answer({{TEXT("Yes."), 3, {{CK, TEXT("Oh.")}}}, {TEXT("Which five?"), 2, {{CK, TEXT("That’s what I’d have said.")}}}, {TEXT("No."), 0, {{CK, TEXT("No. No, that’s fair. People mostly want them for each other.")}}}}, P); Past().Add(TEXT("spend"), *P == 0 ? TEXT("yes") : *P == 1 ? TEXT("which") : TEXT("no"));
	if (*P == 0) { Ticker->bTime = true; Ticker->bShut = false; Ticker->Hour = 10; Ticker->Minute = 10; Sfx(TEXT("ding"), .6f); co_await C.Sleep(1.4f); co_await Dine(CK, TEXT("Sorry. My hands do that."), 1); Ticker->bTime = false; }
	// what it comes to
	K.Bill.Add({TEXT("Silence"), TEXT("10 sec")}); if (K.Looked) K.Bill.Add({FString::Printf(TEXT("Looking at the time, %d ×"), K.Looked), FString::Printf(TEXT("%d min"), K.Looked)}); K.Bill.Add({TEXT("Your twenties"), TEXT("10 years")}); K.Bill.Add({TEXT("Service"), TEXT("included, whether you like it or not")}); K.Fresh(); co_await Dine(WT, TEXT("No rush.")); K.UpWant = 0; K.BillWant = 1; Sfx(TEXT("paper")); co_await C.Sleep(3.2f); K.Text.Reset(); K.Nm.Reset(); K.UpWant = 1; co_await Answer({{TEXT("I’ll get this."), 1, {{CK, TEXT("You already have. You all have.")}}}, {TEXT("Shall we split it?"), 2, {{CK, TEXT("You do the minutes. I’ll do the years.")}}}, {TEXT("Is that the time?"), -1, {{CK, TEXT("It is, yes. That’s me.")}}}}, P); K.BillWant = 0;
	// midnight. He can't help it
	co_await C.Sleep(.4f); co_await Dine(CK, TEXT("Oh, no."), -.9f, .2f); co_await Dine(CK, TEXT("Not now. I always do this."), -9, .2f); K.UpWant = 0; Music(nullptr); Ticker->bTime = true; Ticker->bShut = false; Ticker->Hour = 0; Ticker->Minute = 0; W->bOwn = false; for (int32 I = 1; I <= 12; I++) { Ticker->Ring(); Sfx(TEXT("bell"), .9f); M.Shake = .08f; if (I == 11) { co_await C.Sleep(.21f); C.Run(Tock(TEXT("I’m so sorry."))); } /* no word lies on a stroke: the twelfth falls between "sor" and "ry" */ co_await C.Sleep(I < 11 ? .82f : I == 11 ? 1.04f : 1.25f); } M.Shake = 0; W->bOwn = true; co_await C.Sleep(.5f);
	for (int32 I = 0; I < K.Eaters.Num(); I++) After(I * .13f, [this, I] { const FFFDine::FEater E = Dn->Eaters[I]; const double Y0 = E.F->Y; Go(.34f, [this, E, Y0](float Q) { E.F->Rx = Q * Q * .56f; E.F->Y = Y0 - Q * Q * .10; }); After(.32f, [this, E] { Sfx(TEXT("squelch"), .5f); Sfx(TEXT("thud"), .3f); for (int32 J = 0; J < 8; J++) { FFFPuff O; O.P = E.Soup; O.V = FVector(Rnd(-90, 90), Rnd(-90, 90), Rnd(80, 190)); O.S = Rnd(1.4f, 3.4f); O.Grow = 0; O.Life = .7f; O.A = 1; O.C = FLinearColor(.17f, .040f, .008f); O.G = 620; O.Seed = R.FRand(); Puff(O); } }); }); // into the soup
	co_await C.Sleep(2.4f); Ticker->bTime = false; co_await Dine(CK, TEXT("Nobody died."), .2f); co_await Dine(CK, TEXT("Nobody new, anyway. That was nice."), .7f); co_await Answer({{TEXT("Same time tomorrow?"), 2, {{CK, TEXT("It’s always the same time.")}}}, {TEXT("Goodnight."), 1, {{CK, TEXT("Is it? I’ll take your word.")}}}, {TEXT("I should go."), 0, {{CK, TEXT("Yes. They’ll be wondering where you are. All of them.")}}}}, P); K.UpWant = 0; K.DialWant = 0; Pointer(false);
	for (const FVector& Q : {FVector(1.15, -2.3, 1.6), FVector(.66, -.42, 1.2)}) { const double A = F->X, B = F->Z; F->Face(Q.X, Q.Y); F->Set(TEXT("walk"), 7); co_await C.Tween(float(Q.Z), [F, A, B, Q](float V) { F->X = FMath::Lerp(A, Q.X, double(V)); F->Z = FMath::Lerp(B, Q.Y, double(V)); }, false); } F->Set(TEXT("idle"), 6); F->Face(0, 0); F->Reach(1, FFSpace::P(.02, 1.0, -.04), FVector(-1, 0, -.15), FVector(0, 0, -1), .55f, false, 9); co_await C.Sleep(.7f); Sfx(TEXT("flick"), .5f); K.Lit = 0; if (K.Mine) K.Mine->SetActorHiddenInGame(true); { FFFPuff O; O.P = FFSpace::P(-.02, .96, -.02); O.V = FVector(0, 0, 14); O.S = 1.6f; O.Grow = 5; O.Life = 2; O.A = .4f; O.C = FLinearColor(.4f, .4f, .42f); O.Seed = R.FRand(); Puff(O); } co_await C.Tween(1, [this](float Q) { W->Black = Q; });
	Past().Add(TEXT("date"), FString::FromInt(K.Pts)); W->bOwn = false; if (K.Own && GEngine && GEngine->GameViewport) GEngine->GameViewport->RemoveViewportWidgetContent(K.Own.ToSharedRef()); K.Own.Reset(); Hush(); Music(nullptr); UE_LOG(LogTemp, Display, TEXT("541| the date is over: fond of you by %d, looked %d"), K.Pts, K.Looked); co_await C.Wait(1.2f); Leave();
}
