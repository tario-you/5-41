// One reel. There is no sound on it, because nobody was up there to hear
#include "FFStage.h"
#include "FFFigure.h"
#include "FFHero.h"
#include "FFHud.h"
#include "Brushes/SlateRoundedBoxBrush.h"
#include "Camera/CameraComponent.h"
#include "Components/SkeletalMeshComponent.h"
#include "Components/SpotLightComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/GameViewportClient.h"
#include "Engine/StaticMesh.h"
#include "Engine/StaticMeshActor.h"
#include "EngineUtils.h"
#include "Framework/Application/SlateApplication.h"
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

// ---------------------------------------------------------------- the gate of the projector: dirt, scratches, rounded corners, the iris, and the cards
struct FFFGate
{
	float Iris = 0, X = .5f, Y = .5f, Dirt = 1, Open = 0, Next = 0, Dim = 0; bool bCard = false; int32 Kind = 0, Pick = -1; FString Title, Over, Sub, Prompt; TArray<TPair<FString, FString>> Ways; TFunction<void()> Fresh; FRandomStream R{1919};
	struct FLn { float X, W, D; int32 N; bool b; }; struct FSpeck { float X, Y, A, B; bool b; }; TArray<FLn> Lines; TArray<FSpeck> Specks; TArray<FVector2f> Hair;
	void Step() { if (R.FRand() < .12f) Lines.Add({R.FRand(), R.FRandRange(.5f, 1.6f), 0, R.RandRange(3, 16), R.FRand() < .5f}); for (FLn& L : Lines) { L.N--; L.D = R.FRandRange(-.002f, .002f); } Lines.RemoveAll([](const FLn& L) { return L.N <= 0; }); Specks.Reset(); for (int32 I = 0; I < 5; I++) Specks.Add({R.FRand(), R.FRand(), R.FRandRange(.6f, 3), R.FRandRange(.3f, .8f), R.FRand() < .6f}); Hair.Reset(); if (R.FRand() < .05f) { FVector2f P(R.FRand(), R.FRand()), V(R.FRandRange(-.01f, .01f), R.FRandRange(-.01f, .01f)); for (int32 I = 0; I < 9; I++) { Hair.Add(P); V += FVector2f(R.FRandRange(-.006f, .006f), R.FRandRange(-.006f, .006f)); P += V; } } Dim = R.FRandRange(0, .055f); }
};
static FLinearColor Hx(const TCHAR* H, float A = 1) { FLinearColor C(FColor::FromHex(H)); C.A = A; return C; }
class SFFGate : public SCompoundWidget
{
public:
	SLATE_BEGIN_ARGS(SFFGate) {} SLATE_ARGUMENT(TSharedPtr<FFFGate>, Gate) SLATE_END_ARGS()
	void Construct(const FArguments& A)
	{
		K = A._Gate; TSharedPtr<FFFGate> D = K; SetVisibility(EVisibility::SelfHitTestInvisible); const FLinearColor Milk = Hx(TEXT("f2ecdc")); auto Big = [D] { return FFFace(TEXT("Besley-Bold.ttf"), D->Kind == 1 ? 46 : D->Kind == 2 ? 120 : 34); };
		ChildSlot
		[
			SNew(SDPIScaler).Visibility(EVisibility::SelfHitTestInvisible).DPIScale_Lambda([this] { const float Tall = GetTickSpaceGeometry().GetLocalSize().Y; return Tall > 100 ? Tall / 720.f : 1.f; })
			[
				SNew(SOverlay).Visibility(EVisibility::SelfHitTestInvisible)
				+ SOverlay::Slot().HAlign(HAlign_Center).VAlign(VAlign_Bottom).Padding(0, 0, 0, 58) [ SNew(STextBlock).Visibility(EVisibility::HitTestInvisible).Font(FFFace(TEXT("Besley-Bold.ttf"), 19)).ColorAndOpacity(Milk).ShadowOffset(FVector2D(1.5, 1.5)).ShadowColorAndOpacity(FLinearColor(0, 0, 0, .9f)).Text_Lambda([D] { return FText::FromString(D->bCard ? FString() : D->Prompt); }) ]
				+ SOverlay::Slot().HAlign(HAlign_Center).VAlign(VAlign_Center)
				[
					SNew(SVerticalBox).Visibility_Lambda([D] { return D->bCard ? EVisibility::SelfHitTestInvisible : EVisibility::Collapsed; })
					+ SVerticalBox::Slot().AutoHeight().HAlign(HAlign_Center).Padding(0, 0, 0, 14) [ SNew(STextBlock).Visibility_Lambda([D] { return D->Over.IsEmpty() ? EVisibility::Collapsed : EVisibility::HitTestInvisible; }).Font(FFFace(TEXT("Besley-Medium.ttf"), 17)).ColorAndOpacity(Milk).Text_Lambda([D] { return FText::FromString(D->Over); }) ]
					+ SVerticalBox::Slot().AutoHeight().HAlign(HAlign_Center) [ SNew(STextBlock).Visibility(EVisibility::HitTestInvisible).Font_Lambda(Big).Justification(ETextJustify::Center).WrapTextAt(730).LineHeightPercentage(1.1f).ColorAndOpacity(Milk).Text_Lambda([D] { return FText::FromString(D->Title); }) ]
					+ SVerticalBox::Slot().AutoHeight().HAlign(HAlign_Center).Padding(0, 20, 0, 0) [ SNew(STextBlock).Visibility_Lambda([D] { return D->Sub.IsEmpty() ? EVisibility::Collapsed : EVisibility::HitTestInvisible; }).Font(FFFace(TEXT("Besley-Medium.ttf"), 18)).Justification(ETextJustify::Center).WrapTextAt(700).ColorAndOpacity(FLinearColor(.80f, .75f, .62f)).Text_Lambda([D] { return FText::FromString(D->Sub); }) ]
					+ SVerticalBox::Slot().AutoHeight().HAlign(HAlign_Center).Padding(0, 34, 0, 0) [ SAssignNew(Ways, SHorizontalBox) ]
				]
			]
		]; K->Fresh = [this] { Ask(); };
	}
	virtual int32 OnPaint(const FPaintArgs& Args, const FGeometry& G, const FSlateRect& Cull, FSlateWindowElementList& Out, int32 Layer, const FWidgetStyle& Style, bool bOn) const override
	{
		const FFFGate& D = *K; const FVector2f Sz(G.GetLocalSize()); const float U = Sz.Y / 720, H = FMath::Lerp(Sz.Y * .95f, Sz.Y + 4, D.Open), Wd = FMath::Lerp(FMath::Min(Sz.X * .98f, H * 1.333f), Sz.X + 4, D.Open), X0 = (Sz.X - Wd) / 2, Y0 = (Sz.Y - H) / 2; static const FSlateRoundedBoxBrush Full(FLinearColor::White, FLinearColor(0, 0, 0, 0), 0.f); const FSlateBrush* White = FCoreStyle::Get().GetBrush("GenericWhiteBox");
		auto Box = [&](int32 L, float X, float Y, float A, float B, FLinearColor C, const FSlateBrush* Br) { if (A > 0 && B > 0) FSlateDrawElement::MakeBox(Out, L, G.ToPaintGeometry(FVector2f(A, B), FSlateLayoutTransform(FVector2f(X, Y))), Br, ESlateDrawEffect::None, C); };
		if (D.bCard) { Box(Layer, 0, 0, Sz.X, Sz.Y, FLinearColor(.006f, .0055f, .005f, 1), White); for (float I : {30.f, 38.f}) { const float M = I * U; FSlateDrawElement::MakeLines(Out, Layer + 1, G.ToPaintGeometry(), TArray<FVector2f>{{X0 + M, Y0 + M}, {X0 + Wd - M, Y0 + M}, {X0 + Wd - M, Y0 + H - M}, {X0 + M, Y0 + H - M}, {X0 + M, Y0 + M}}, ESlateDrawEffect::None, FLinearColor(.80f, .75f, .62f, I < 35 ? .55f : .28f), true, (I < 35 ? 2.2f : 1.f) * U); } }
		int32 L = SCompoundWidget::OnPaint(Args, G, Cull, Out, Layer + 2, Style, bOn) + 1;
		if (D.Dirt > .02f)
		{
			Box(L, 0, 0, Sz.X, Sz.Y, FLinearColor(0, 0, 0, D.Dim * D.Dirt), White); for (const FFFGate::FLn& Q : D.Lines) { const float X = X0 + (Q.X + Q.D) * Wd; FSlateDrawElement::MakeLines(Out, L, G.ToPaintGeometry(), TArray<FVector2f>{{X, Y0}, {X + Q.D * 900, Y0 + H}}, ESlateDrawEffect::None, Q.b ? FLinearColor(1, 1, 1, .30f * D.Dirt) : FLinearColor(0, 0, 0, .45f * D.Dirt), true, Q.W * U * 1.5f); }
			for (const FFFGate::FSpeck& Q : D.Specks) { const float R0 = Q.A * U * 1.7f; Box(L, X0 + Q.X * Wd - R0, Y0 + Q.Y * H - R0 * .7f, R0 * 2, R0 * 1.4f, Q.b ? FLinearColor(.004f, .004f, .004f, Q.B * D.Dirt) : FLinearColor(.9f, .9f, .9f, Q.B * D.Dirt), &Full); } if (D.Hair.Num() > 2) { TArray<FVector2f> P; for (const FVector2f& Q : D.Hair) P.Add(FVector2f(X0 + Q.X * Wd, Y0 + Q.Y * H)); FSlateDrawElement::MakeLines(Out, L, G.ToPaintGeometry(), P, ESlateDrawEffect::None, FLinearColor(0, 0, 0, .8f * D.Dirt), true, 1.8f * U); }
		}
		// outside the picture there isn't anything
		const FSlateResourceHandle Tx = FSlateApplication::Get().GetRenderer()->GetResourceHandle(*White); const FSlateRenderTransform& Tr = G.ToPaintGeometry().GetAccumulatedRenderTransform(); auto Fill = [&](const TArray<FVector2f>& P, const TArray<SlateIndex>& Ix) { TArray<FSlateVertex> V; V.Reserve(P.Num()); for (const FVector2f& Q : P) V.Add(FSlateVertex::Make<ESlateVertexRounding::Disabled>(Tr, Q, FVector2f(.5f, .5f), FColor(0, 0, 0, 255))); FSlateDrawElement::MakeCustomVerts(Out, L + 1, Tx, V, Ix, nullptr, 0, 0); };
		for (const FVector4f& B : {FVector4f(0, 0, X0, Sz.Y), FVector4f(X0 + Wd, 0, X0 + 2, Sz.Y), FVector4f(0, 0, Sz.X, Y0), FVector4f(0, Y0 + H, Sz.X, Y0 + 2)}) Box(L + 1, B.X, B.Y, B.Z, B.W, FLinearColor::Black, White);
		if (const float Rd = 24 * (1 - D.Open) * U; Rd > .5f) for (int32 Q = 0; Q < 4; Q++) { const bool bR = Q & 1, bB = Q & 2; const FVector2f Cr(bR ? X0 + Wd : X0, bB ? Y0 + H : Y0), Mid(Cr.X + (bR ? -Rd : Rd), Cr.Y + (bB ? -Rd : Rd)); TArray<FVector2f> P{Cr}; TArray<SlateIndex> Ix; for (int32 I = 0; I <= 10; I++) { const float A = HALF_PI * I / 10; P.Add(Mid + FVector2f((bR ? 1 : -1) * FMath::Cos(A), (bB ? 1 : -1) * FMath::Sin(A)) * Rd); if (I) { Ix.Add(0); Ix.Add(I); Ix.Add(I + 1); } } Fill(P, Ix); }
		if (D.Iris < 1) { const float Far = FVector2f(Sz.X, Sz.Y).Size() * 2, Rd = FMath::Max(0.f, D.Iris) * 1.4f * FVector2f(Wd, H).Size() * .66f + .01f; const FVector2f Mid(X0 + D.X * Wd, Y0 + D.Y * H); TArray<FVector2f> P; TArray<SlateIndex> Ix; for (int32 I = 0; I <= 72; I++) { const float A = 2 * PI * I / 72; const FVector2f V(FMath::Cos(A), FMath::Sin(A)); P.Add(Mid + V * Rd); P.Add(Mid + V * Far); if (I < 72) { const int32 B = I * 2; Ix.Append({SlateIndex(B), SlateIndex(B + 1), SlateIndex(B + 2), SlateIndex(B + 2), SlateIndex(B + 1), SlateIndex(B + 3)}); } } Fill(P, Ix); }
		return L + 2;
	}
private:
	void Ask()
	{
		static const FButtonStyle Way = FButtonStyle().SetNormal(FSlateRoundedBoxBrush(FLinearColor(0, 0, 0, 0), 2.f, Hx(TEXT("d8cfb4"), .7f), 1.2f)).SetHovered(FSlateRoundedBoxBrush(FLinearColor(.80f, .75f, .62f, .16f), 2.f, Hx(TEXT("f2ecdc")), 1.6f)).SetPressed(FSlateRoundedBoxBrush(FLinearColor(.80f, .75f, .62f, .30f), 2.f, Hx(TEXT("f2ecdc")), 1.6f)).SetNormalPadding(0).SetPressedPadding(0); Ways->ClearChildren(); const FLinearColor Milk = Hx(TEXT("f2ecdc"));
		for (int32 I = 0; I < K->Ways.Num(); I++) Ways->AddSlot().AutoWidth().Padding(11, 0) [ SNew(SBox).WidthOverride(286) [ SNew(SButton).ButtonStyle(&Way).IsFocusable(false).ContentPadding(FMargin(16, 14, 16, 15)).HAlign(HAlign_Center).Cursor(EMouseCursor::Hand).OnClicked_Lambda([D = K, I] { D->Pick = I; return FReply::Handled(); }) [ SNew(SVerticalBox) + SVerticalBox::Slot().AutoHeight().HAlign(HAlign_Center) [ SNew(STextBlock).Font(FFFace(TEXT("Besley-Bold.ttf"), 18)).ColorAndOpacity(Milk).Text(FText::FromString(K->Ways[I].Key)) ] + SVerticalBox::Slot().AutoHeight().HAlign(HAlign_Center).Padding(0, 5, 0, 0) [ SNew(STextBlock).Font(FFFace(TEXT("Besley-Regular.ttf"), 14)).ColorAndOpacity(FLinearColor(.72f, .67f, .55f)).Text(FText::FromString(K->Ways[I].Value)) ] ] ] ];
	}
	TSharedPtr<FFFGate> K; TSharedPtr<SHorizontalBox> Ways;
};

// ---------------------------------------------------------------- what is up there
struct FFFWound
{
	TSharedPtr<FFFGate> G; TSharedPtr<SWidget> Own; struct FWheel { double X, Y, R; int32 N; double A; int32 On; USceneComponent* C = nullptr; double T0 = 0; } Wh[4]; USceneComponent *Min = nullptr, *Hr = nullptr, *Min2 = nullptr, *Hr2 = nullptr, *Crank = nullptr, *Weight = nullptr, *Rope = nullptr, *Broom = nullptr, *Boss = nullptr, *Sleeve = nullptr, *Ladder = nullptr, *Rung[9] = {}; UMaterialInstanceDynamic* Dial = nullptr; USpotLightComponent* Back = nullptr; float Back0 = 0;
	AFFFigure *Coated = nullptr, *Bare = nullptr, *F = nullptr; UStaticMeshComponent *Hat = nullptr, *Coat = nullptr, *Sand = nullptr; bool bHat = false, bPlay = true, bOn = false, bBusy = false, bStop = false, bSmooth = false, bRode = false; double X = -4.2, Z = .25, Dy = 0, A = 0, Mn = 36.4, Wy = .42, Cr = 0; int32 Dir = 1, Pb = -1, Lad = 0; float Sp = .16f, Bpm = 150, Bad = 0, Acc = 0, Pt = 0, Fov = 27, Pull = 0; TOptional<double> To; TOptional<float> Ry; FName Pose; FVector Cam = FVector(0, 1.98, 10.4); FVector2D At = FVector2D(0, 1.98); TFunction<void(float)> Ride; TFunction<void()> Arm;
	void Shot(double PX, double PY, double PZ, float V = 27) { Cam = FVector(PX, PY, PZ); At = FVector2D(PX, PY); Fov = V; } void Wide() { Shot(0, 1.98, 10.4); }
	double Turned(int32 I, double A0) const { const FWheel& Q = Wh[I]; if (Q.On < 0) return A0; const FWheel& P = Wh[Q.On]; const double Wa = 2 * PI / P.N, Wb = 2 * PI / Q.N; return Q.A + PI + ((Q.A - Turned(Q.On, A0)) / Wa - .5) * Wb; }
};
static constexpr double AX = .88, AY = .98, AR = 1.05, BA = 2.80, DLX = -.25, DLY = 2.62; static const double MX = AX + FMath::Cos(BA) * AR, MY = AY + FMath::Sin(BA) * AR; static const FLinearColor Loaf(.13f, .060f, .024f), Wood_(.17f, .10f, .045f), Straw(.34f, .19f, .055f), Cloth(.045f, .075f, .04f), Steel(.2f, .2f, .17f);
static FQuat Spin(double A) { return FQuat(FVector::YAxisVector, -A); } // round the way you are looking
static USceneComponent* Hung(AFFStage* S, const TCHAR* Tag, FVector At)
{
	USceneComponent* H = NewObject<USceneComponent>(S); H->SetupAttachment(S->GetRootComponent()); H->SetMobility(EComponentMobility::Movable); H->RegisterComponent(); H->SetWorldLocation(At); int32 N = 0;
	for (AActor* A : S->Tagged(Tag)) if (USceneComponent* C0 = A->GetRootComponent()) { TInlineComponentArray<USceneComponent*> Cs(A); for (USceneComponent* Q : Cs) Q->SetMobility(EComponentMobility::Movable); C0->AttachToComponent(H, FAttachmentTransformRules::KeepWorldTransform); N++; }
	UE_LOG(LogTemp, Display, TEXT("541| %s: %d pieces"), Tag, N); S->Keep.Add(H); return H;
}
static void Seen(USceneComponent* H, bool b) { TArray<USceneComponent*> L; H->GetChildrenComponents(true, L); for (USceneComponent* Q : L) Q->SetVisibility(b); }
static bool IsSeen(USceneComponent* H) { TArray<USceneComponent*> L; H->GetChildrenComponents(true, L); return L.Num() && L.Last()->IsVisible(); }
static void Crumbs(AFFStage* S, double X, double Y, int32 N, FLinearColor C, float Big = 2) { for (int32 I = 0; I < N; I++) { FFFPuff P; P.P = FFSpace::P(X + S->Rnd(-.05f, .05f), Y + S->Rnd(-.05f, .05f), -.78); P.V = FVector(S->Rnd(-110, 110), S->Rnd(10, 80), S->Rnd(20, 200)); P.S = S->Rnd(Big * .5f, Big); P.Grow = 0; P.Life = 1.4f; P.A = 1; P.C = C; P.G = 550; P.Seed = S->R.FRand(); S->Puff(P); } }
// the piano downstairs, one beat at a time, from somebody who can see the picture and is worried about it
static void Piano(AFFStage* S, int32 B, float Q, float Bad)
{
	static const int32 Ch[8][4] = {{45, 57, 60, 64}, {45, 57, 60, 64}, {40, 56, 59, 64}, {40, 56, 59, 64}, {50, 57, 62, 65}, {47, 56, 62, 65}, {40, 56, 59, 62}, {45, 57, 60, 64}}, Tn[16][3] = {{0, 76, 2}, {2, 81, 1}, {3, 84, 1}, {4, 83, 1}, {5, 81, 1}, {6, 80, 2}, {8, 83, 1}, {9, 76, 3}, {12, 77, 2}, {14, 81, 1}, {15, 86, 1}, {16, 84, 1}, {17, 83, 1}, {18, 81, 2}, {20, 80, 1}, {21, 81, 3}};
	auto Hit = [S, Bad](float At, int32 N, float V) { if (S->R.FRand() < Bad) N += S->R.FRand() < .5f ? 1 : -1; int32 Of = 36; for (int32 K : {54, 72, 90}) if (FMath::Abs(K - N) < FMath::Abs(Of - N)) Of = K; S->Sfx(*FString::Printf(TEXT("piano%d"), Of), V * 2.4f, 0, At, FMath::Pow(2.f, (N - Of + S->Rnd(-.05f, .05f)) / 12)); };
	const int32* H = Ch[(B / 3) % 8]; if (B % 3 == 0) { Hit(0, H[0] - 5, .20f); Hit(0, H[0] - 17, .15f); } else for (int32 I = 1; I < 4; I++) Hit(0, H[I] - 5, .065f); for (const auto& N : Tn) if (N[0] == B % 24) { Hit(0, N[1] + 7, .15f); Hit(0, N[1] + 19, .085f); if (N[2] > 1) for (int32 I = 1; I < N[2] * 2; I++) { static const int32 Up[] = {0, 4, 7, 12}; Hit(I * Q / 2, N[1] + 7 + Up[I % 4], .05f); } }
}

UTexture2D* FFPicture(const FString& File, bool bSkin); FString FFStillAt(const FString& N); // FFKeep.cpp
void AFFStage::BuildReel()
{
	Wnd = MakeShared<FFFWound>(); FFFWound& K = *Wnd; K.G = MakeShared<FFFGate>(); AFFHero& M = *Me; Land = [](double, double) { return 0.0; }; AFFFigure::Floor = nullptr; M.Ground = [](float, float) { return 0.f; }; M.bSeated = true; M.bOn = false; M.Bob = M.Sway = 0; M.Fov = 27; M.X = 0; M.Y = 0; M.Z = 10.4; M.Eye = 1.98f; M.bBlinks = false; Gloom = [](const FVector&) { return .5f; }; W->bOwn = true;
	auto Off = [&K](int32 I, int32 On, double Rd, int32 N, double A) { const FFFWound::FWheel& Q = K.Wh[On]; K.Wh[I] = {Q.X + FMath::Cos(A) * (Q.R + Rd), Q.Y + FMath::Sin(A) * (Q.R + Rd), Rd, N, A, On}; }; K.Wh[0] = {AX, AY, AR, 56, 0, -1}; Off(1, 0, .54, 29, BA); Off(2, 0, .42, 22, .60); Off(3, 1, .78, 42, 1.36); for (int32 I = 0; I < 4; I++) { K.Wh[I].C = Hung(this, *FString::Printf(TEXT("wheel%d"), I), FFSpace::P(K.Wh[I].X, K.Wh[I].Y, -.92)); K.Wh[I].T0 = K.Turned(I, 0); }
	K.Min = Hung(this, TEXT("minute"), FFSpace::P(DLX, DLY, -1.6)); K.Hr = Hung(this, TEXT("hour"), FFSpace::P(DLX, DLY, -1.6)); K.Min2 = Hung(this, TEXT("minute2"), FFSpace::P(40, 2.6, .07)); K.Hr2 = Hung(this, TEXT("hour2"), FFSpace::P(40, 2.6, .03)); K.Boss = Hung(this, TEXT("boss"), FFSpace::P(40, 2.6, .11)); K.Sleeve = Hung(this, TEXT("sleeve"), FFSpace::P(40, 2.6, -.75)); K.Crank = Hung(this, TEXT("crank"), FFSpace::P(2.52, 1.18, -.35)); K.Weight = Hung(this, TEXT("weight"), FFSpace::P(2.98, .42, -.62)); K.Rope = Hung(this, TEXT("rope"), FFSpace::P(2.98, 4, -.62)); K.Broom = Hung(this, TEXT("broom"), FFSpace::P(-3.05, .16, -1.2));
	K.Ladder = Hung(this, TEXT("ladder"), FFSpace::P(-2.55, 0, -1.15)); K.Ladder->SetWorldRotation(FQuat(FVector::XAxisVector, .16)); for (int32 I = 0; I < 9; I++) { K.Rung[I] = Hung(this, *FString::Printf(TEXT("rung%d"), I), K.Ladder->GetComponentTransform().TransformPosition(FVector(0, 0, 14 + I * 26.5))); K.Rung[I]->AttachToComponent(K.Ladder, FAttachmentTransformRules::KeepWorldTransform); }
	for (AActor* A : Tagged(TEXT("back"))) if ((K.Back = A->FindComponentByClass<USpotLightComponent>())) K.Back0 = K.Back->Intensity; for (AActor* A : Tagged(TEXT("dial"))) if (UStaticMeshComponent* Q = A->FindComponentByClass<UStaticMeshComponent>()) { K.Dial = Q->CreateDynamicMaterialInstance(0); TArray<FMaterialParameterInfo> Ps; TArray<FGuid> Id; if (K.Dial) K.Dial->GetAllVectorParameterInfo(Ps, Id); for (const FMaterialParameterInfo& P : Ps) UE_LOG(LogTemp, Display, TEXT("541| the dial has a %s"), *P.Name.ToString()); }
	K.Coated = Fig(TEXT("man_Male_Adult_05"), -4.2, .25, HALF_PI, TEXT("walk")); K.Coated->Tired = .35f; K.Bare = Fig(TEXT("undressed_Male_Adult_06"), 0, .25, 0, TEXT("idle")); K.Bare->Tired = .3f; K.Bare->Show(false); K.F = K.Coated;
	if (UTexture2D* Tx = FFPicture(FFStillAt(TEXT("winder.jpg")), true)) for (int32 I = 0; I < K.Bare->Body->GetNumMaterials(); I++) { UMaterialInterface* Mt = K.Bare->Body->GetMaterial(I); if (!Mt) continue; UMaterialInstanceDynamic* D = ::Cast<UMaterialInstanceDynamic>(Mt); const FString Nm = D && D->Parent ? D->Parent->GetName() : Mt->GetName(); const bool bHair = Nm.Contains(TEXT("_hair")); if (!bHair && !Nm.Contains(TEXT("_body"))) continue; if (!D) D = K.Bare->Body->CreateDynamicMaterialInstance(I, Mt); if (!D) continue; if (bHair) D->SetVectorParameterValue(TEXT("Tint"), FLinearColor(.42f, .46f, .54f)); else D->SetTextureParameterValue(TEXT("Colour"), Tx); }
	 for (AFFFigure* F : {K.Coated, K.Bare}) { F->SetActorTickInterval(1 / 15.f); F->Body->SetComponentTickInterval(1 / 15.f); } K.Hat = Put(TEXT("bobble")); { int32 Away = 0; /* the cap he wore in the first version came over with the room, and hung there where he had stood */ for (TActorIterator<AStaticMeshActor> It(GetWorld()); It; ++It) if (const UStaticMeshComponent* Sm = It->GetStaticMeshComponent(); Sm && Sm->GetStaticMesh()) { const FString Nm = Sm->GetStaticMesh()->GetName(); const int32 No = Nm.StartsWith(TEXT("reel_mesh")) ? FCString::Atoi(*Nm.Mid(9)) : 0; if (No < 55 || No > 57) continue; It->SetActorHiddenInGame(true); Away++; } UE_LOG(LogTemp, Display, TEXT("541| reel: %d pieces of the second cap put away"), Away); } K.Coat = Put(TEXT("coat")); K.Coat->SetVisibility(false); K.Sand = Put(TEXT("dial")); K.Sand->SetStaticMesh(nullptr); { UStaticMesh* Cube = LoadObject<UStaticMesh>(nullptr, TEXT("/Engine/BasicShapes/Cube.Cube")); for (int32 I = 0; I < 3; I++) { UMaterialInstanceDynamic* D = UMaterialInstanceDynamic::Create(Look(TEXT("M_Tape")), this); D->SetVectorParameterValue(TEXT("Colour"), I == 1 ? FLinearColor(.86f, .70f, .34f) : Loaf); D->SetScalarParameterValue(TEXT("Rough"), .9f); Keep.Add(D); UStaticMeshComponent* L = Put(TEXT("dial"), FVector(0, 0, (I - 1) * 2.7), FRotator(0, I * 4.f, 0), 1, K.Sand); L->SetStaticMesh(Cube); L->SetMaterial(0, D); L->SetRelativeScale3D(I == 1 ? FVector(.245, .185, .016) : FVector(.232, .175, .038)); } } Seen(K.Sand, false);
	{ FPostProcessSettings& Q = M.Cam->PostProcessSettings; Q.bOverride_ColorSaturation = Q.bOverride_ColorContrast = Q.bOverride_FilmGrainIntensity = Q.bOverride_VignetteIntensity = Q.bOverride_SceneFringeIntensity = true; Q.ColorSaturation = FVector4(1, 1, 1, 0); Q.ColorContrast = FVector4(1, 1, 1, 1.22); Q.FilmGrainIntensity = .5f; Q.VignetteIntensity = .75f; Q.SceneFringeIntensity = 0; }
	SAssignNew(K.Own, SFFGate).Gate(K.G); if (GEngine && GEngine->GameViewport) GEngine->GameViewport->AddViewportWidgetContent(K.Own.ToSharedRef(), 8);
	Every([this](float Dt)
	{
		FFFWound& Q = *Wnd; AFFHero& H = *Me; Q.Pt += Dt * Q.Bpm / 60; if (Q.bPlay && int32(Q.Pt) != Q.Pb) { Q.Pb = int32(Q.Pt); Piano(this, Q.Pb, 60 / Q.Bpm, Q.Bad); }
		if ((Q.Acc += Dt) < (Q.bSmooth ? 0 : 1 / 15.f)) return; const float S = FMath::Min(.12f, Q.Acc); Q.Acc = 0; if ((Q.G->Next += S) > .06f) { Q.G->Next = 0; Q.G->Step(); }
		const double J = Q.G->Dirt; H.X = Q.Cam.X + Rnd(-.006f, .006f) * J; H.Eye = float(Q.Cam.Y + Rnd(-.008f, .008f) * J); H.Z = Q.Cam.Z; { const double Dx = Q.At.X + Rnd(-.003f, .003f) * J - H.X, Dy_ = Q.At.Y - H.Eye, Dz = -H.Z; H.WantYaw = H.Yaw = float(FMath::Atan2(-Dx, -Dz)); H.WantPitch = H.Pitch = float(FMath::Atan2(Dy_, FMath::Sqrt(Dx * Dx + Dz * Dz))); } H.Fov = Q.Fov; H.Lid = H.LidWant = 0; if (Q.bStop) return;
		Q.A += Q.Sp * S; for (int32 I = 0; I < 4; I++) Q.Wh[I].C->SetWorldRotation(Spin(Q.Turned(I, Q.A) - Q.Wh[I].T0)); Q.Min->SetWorldRotation(Spin(Q.Mn / 60 * 2 * PI)); Q.Hr->SetWorldRotation(Spin(Q.Mn / 720 * 2 * PI)); Q.Weight->SetWorldLocation(FFSpace::P(2.98, Q.Wy, -.62)); Q.Rope->SetWorldScale3D(FVector(1, 1, (3.74 - Q.Wy) / 3.32)); Q.Crank->SetWorldRotation(Spin(-Q.Cr)); if (Q.Ride) Q.Ride(S);
		AFFFigure& F = *Q.F; int32 V = 0; if (Q.bOn && !Q.bBusy && !H.bRobot) V = (H.Key(TEXT("D")) || H.Key(TEXT("Right")) ? 1 : 0) - (H.Key(TEXT("A")) || H.Key(TEXT("Left")) ? 1 : 0); if (Q.To.IsSet()) { const double D = Q.To.GetValue() - Q.X; V = FMath::Abs(D) < .08 ? 0 : D > 0 ? 1 : -1; if (!V) Q.To.Reset(); }
		if (V) Q.Dir = V; Q.X = FMath::Clamp(Q.X + V * 2.1 * S, Q.To.IsSet() ? -5. : -2.95, 2.9); const float Rw = V ? V * HALF_PI : Q.Ry.Get(Q.Dir * .55f); F.Set(Q.Pose.IsNone() ? FName(V ? TEXT("walk") : TEXT("idle")) : Q.Pose, 9, V ? 1.3f : 1); F.At(Q.X, Q.Dy, Q.Z, F.Ry + FMath::FindDeltaAngleRadians(F.Ry, Rw) * (1 - FMath::Exp(-12 * S))); if (Q.Arm) Q.Arm();
		if (!Q.bHat && T > .4f) { Q.bHat = true; const FVector Ey = (F.Body->GetSocketLocation(F.Bone(TEXT("LEye"))) + F.Body->GetSocketLocation(F.Bone(TEXT("REye")))) * .5, Fw(FMath::Sin(F.Ry), FMath::Cos(F.Ry), 0); Q.Hat->SetWorldLocationAndRotation(Ey - Fw * 8.2 + FVector(0, 0, 4.2), FQuat(FVector::UpVector, -F.Ry) * FQuat(FVector::XAxisVector, .14)); Q.Hat->AttachToComponent(F.Body, FAttachmentTransformRules::KeepWorldTransform, F.Bone(TEXT("Head"))); }
	});
}

// everything on it moves fifteen times a second, and not at all in between
static FFBeat Jerk(AFFStage* S, float Sec, TFunction<void(float)> F, bool bSoft = true) { TSharedRef<float> Last = MakeShared<float>(-1.f); co_await S->C.Tween(Sec, [S, F = MoveTemp(F), Last](float Q) { if (Q < 1 && S->T - *Last < 1 / 15.f) return; *Last = S->T; F(Q); }, bSoft); }
static FFBeat Titled(AFFStage* S, FString Tl, FString Sub = FString(), float Hold = 0, int32 Kind = 0, FString Over = FString())
{
	FFFWound& K = *S->Wnd; FFFGate& G = *K.G; G.Title = Tl; G.Sub = Sub; G.Over = Over; G.Kind = Kind; G.bCard = true; K.bStop = true; G.Prompt.Reset(); co_await S->C.Wait(Hold > 0 ? Hold : FMath::Max(1.5f, Tl.Len() * .062f + (Sub.IsEmpty() ? .5f : 1.1f))); K.bStop = false; G.bCard = false;
}
static FFBeat Irised(AFFStage* S, float To, float Sec, float X = .5f, float Y = .5f) { FFFGate& G = *S->Wnd->G; G.X = X; G.Y = Y; const float A = G.Iris; TSharedPtr<FFFGate> P = S->Wnd->G; co_await S->C.Tween(Sec, [P, A, To](float Q) { P->Iris = FMath::Lerp(A, To, Q); }); }
static FFBeat Looks(AFFStage* S, float Sec) { FFFWound& K = *S->Wnd; K.Ry = 0.f; K.bBusy = true; co_await S->C.Sleep(Sec); K.Ry.Reset(); K.bBusy = false; }
// get to the place, and press the key
void FFTold(bool bGoal, const FString& S); // FFHero.cpp: what the robot with the keyboard has read
static FFBeat Asks(AFFStage* S, double X, FString What)
{
	FFFWound& K = *S->Wnd; AFFHero& M = *S->Me; K.bOn = true; if (M.bRobot) K.To = X; for (float Sat = 0;;) { co_await S->C.Wait(0); const bool bAt = FMath::Abs(K.X - X) < .42; K.G->Prompt = bAt ? TEXT("E:  ") + What : (K.X < X ? TEXT("D:  ") : TEXT("A:  ")) + What; if (M.bHands) FFTold(true, bAt ? TEXT("E") : K.X < X ? TEXT("Hold D") : TEXT("Hold A")); if (bAt) { Sat += S->C.Real; if (M.Pressed(TEXT("E")) || M.Pressed(TEXT("SpaceBar")) || M.Pressed(TEXT("Enter")) || (M.bRobot && Sat > .5f)) break; } } K.G->Prompt.Reset(); if (M.bHands) FFTold(true, FString()); K.bOn = false; K.To.Reset();
}
static void Holds(AFFStage* S, bool bBoth) { FFFWound& K = *S->Wnd; K.Arm = [S, bBoth] { FFFWound& Q = *S->Wnd; AFFFigure& F = *Q.F; const FVector Fw(FMath::Sin(F.Ry), FMath::Cos(F.Ry), 0), Rt(-Fw.Y, Fw.X, 0), At = FFSpace::P(F.X, 1.12, F.Z) + Fw * 32; F.Reach(1, At + Rt * 9, Fw, FVector(0, 0, 1), .45f, false, 30); if (bBoth) F.Reach(0, At - Rt * 9, Fw, FVector(0, 0, 1), .45f, false, 30); }; }
static void Drops_(AFFStage* S) { S->Wnd->Arm = nullptr; for (AFFFigure* F : {S->Wnd->Coated, S->Wnd->Bare}) F->Let(-1); }

// ---------------------------------------------------------------- reel one, which is all of them
FFBeat AFFStage::Winder()
{
	FFFWound& K = *Wnd; FFFGate& G = *K.G; W->Black = 0; Loop(TEXT("hum"), .10f); co_await C.Wait(.3f); const bool bWhole = From > 900 || From < 1;
	if (bWhole)
	{
		G.Iris = 1; co_await Titled(this, TEXT("THE MAN WHO WAS UP THERE"), TEXT("in one reel"), 3.6f, 1, TEXT("a true story")); co_await Titled(this, TEXT("Half past five in the morning, eleven floors up."), TEXT("Nobody has ever asked who does it.")); G.Iris = 0; K.To = -1.9; C.Run(Irised(this, 1, 1.6f, .30f, .55f)); co_await C.UntilOr([this] { return !Wnd->To.IsSet(); }, 6); co_await Looks(this, .8f);
		co_await Titled(this, TEXT("It has to be wound."), TEXT("A and D walk. E does the rest."));
		for (int32 I = 1; I <= 6; I++) { co_await Asks(this, 2.0, TEXT("wind it")); K.Pose = TEXT("work"); K.Ry = 1.15f; K.bBusy = true; const double A = K.Cr, Y = K.Wy; const float Sp = K.Sp; co_await Jerk(this, .34f, [this, A, Y, Sp, I](float Q) { Wnd->Cr = A + Q * PI * 2 / 3; Wnd->Wy = Y + .40 * Q; Wnd->Sp = FMath::Lerp(Sp, .16f + I * .035f, Q); }); K.Pose = NAME_None; K.Ry.Reset(); K.bBusy = false; K.Mn += .12; }
		co_await Looks(this, .7f); co_await Titled(this, TEXT("That is the whole job."), TEXT("He is very good at it."));
		// lunch
		Seen(K.Sand, true); Holds(this, false); { TFunction<void()> Up = K.Arm; K.Arm = [this, Up] { Up(); AFFFigure& F = *Wnd->F; const FVector Fw(FMath::Sin(F.Ry), FMath::Cos(F.Ry), 0); Wnd->Sand->SetWorldLocationAndRotation(F.Body->GetSocketLocation(F.Bone(TEXT("RHand"))) + Fw * 11 + FVector(0, 0, 5), FQuat(FVector::UpVector, -F.Ry)); }; } co_await C.Sleep(.5f); co_await Titled(this, TEXT("Lunch.")); co_await Asks(this, AX + .1, TEXT("put it down for a second"));
		Drops_(this); K.Pose = TEXT("work"); K.Ry = PI; K.bBusy = true; co_await C.Sleep(.45f); K.Pose = NAME_None; { const double A0 = 1.75, R0 = K.A; K.bRode = false; K.Ride = [this, A0, R0](float) { const double A = A0 + (Wnd->A - R0); Wnd->Sand->SetWorldLocationAndRotation(FFSpace::P(AX + FMath::Cos(A) * (AR + .13), AY + FMath::Sin(A) * (AR + .13), -.92), Spin(A - HALF_PI)); if (A >= BA - .10) Wnd->bRode = true; }; } co_await C.Sleep(.4f); K.Ry = .2f; co_await C.Sleep(.8f); K.Sp = .62f; co_await C.UntilOr([this] { return Wnd->bRode; }, 9); K.Ride = nullptr;
		K.Shot(MX, MY + .12, 4.4, 21); co_await Jerk(this, .7f, [this](float Q) { Wnd->Sand->SetWorldLocationAndRotation(FFSpace::P(MX, MY + .10 - Q * .14, -.78), Spin(BA - HALF_PI)); Wnd->Sand->SetWorldScale3D(FVector(1 + Q * .5, 1 + Q * .3, FMath::Max(.06, 1 - Q))); if (Chance(.6f)) Crumbs(this, MX, MY, 5, Loaf); }, false); Seen(K.Sand, false); Crumbs(this, MX, MY, 30, Loaf); K.Mn = 37.9; K.Sp = .5f; co_await C.Sleep(.9f); K.Shot(K.X, 1.62, 3.2, 17); K.Ry = .15f; co_await C.Sleep(1.5f); co_await Titled(this, TEXT("It was cheese.")); K.Wide(); K.Ry.Reset(); K.bBusy = false;
		// the broom, to get the sandwich
		co_await Titled(this, TEXT("He gets the broom, to get the sandwich.")); co_await Asks(this, -2.75, TEXT("take the broom")); Holds(this, false); { TFunction<void()> Up = K.Arm; K.Arm = [this, Up] { Up(); AFFFigure& F = *Wnd->F; const FVector Fw(FMath::Sin(F.Ry), FMath::Cos(F.Ry), 0); Wnd->Broom->SetWorldLocationAndRotation(F.Body->GetSocketLocation(F.Bone(TEXT("RHand"))) + Fw * 8 - FVector(0, 0, 80), Spin(.16)); }; } co_await Asks(this, AX - .55, TEXT("poke it"));
		K.bBusy = true; K.Pose = TEXT("work"); K.Ry = PI - .3f; co_await C.Sleep(.6f); Drops_(this); K.Pose = NAME_None; K.Sp = .75f; K.Shot(MX, MY + .10, 5.4, 24); K.Bpm = 172; co_await Jerk(this, 1.7f, [this](float Q) { Wnd->Broom->SetWorldLocationAndRotation(FFSpace::P(MX + .02, MY - 1.30 + Q * 1.42, -.80), Spin(.10 + FMath::Sin(Q * 40) * .05)); if (Chance(.55f)) Crumbs(this, MX, MY + .05, 6, Wood_, 3); }, false); Seen(K.Broom, false); Crumbs(this, MX, MY, 60, Straw, 3); K.Mn = 39; K.Sp = .6f; co_await C.Sleep(.9f); K.Shot(K.X, 1.62, 3.2, 17); K.Ry = -.1f; co_await C.Sleep(1.4f); co_await Titled(this, TEXT("It was the good broom.")); K.Wide(); K.Ry.Reset(); K.bBusy = false;
		// the ladder, to get the broom
		co_await Titled(this, TEXT("He gets the ladder, to get the broom.")); co_await Asks(this, -2.35, TEXT("take the ladder")); K.Lad = 1; K.Ride = [this](float) { if (Wnd->Lad == 1) Wnd->Ladder->SetWorldLocationAndRotation(FFSpace::P(Wnd->X + 1.2, 1.22, .55), Spin(HALF_PI)); }; Holds(this, true); co_await Asks(this, AX - .7, TEXT("put it up")); K.Lad = 2; K.Ride = nullptr; Drops_(this); K.bBusy = true; K.Ry = PI; K.Pose = TEXT("work"); { const double X0 = K.X + 1.2; co_await Jerk(this, .5f, [this, X0](float Q) { Wnd->Ladder->SetWorldLocationAndRotation(FFSpace::P(FMath::Lerp(X0, MX - .02, double(Q)), FMath::Lerp(1.22, 0., double(Q)), FMath::Lerp(.55, -.70, double(Q))), Spin(FMath::Lerp(HALF_PI, 0., double(Q)))); }); }
		K.Pose = NAME_None; co_await C.Sleep(.5f); K.Ry = .2f; co_await C.Sleep(.5f); K.Sp = 1; K.Bpm = 190; double Up = 0; for (int32 Left = 9; Left > 0;) { co_await Jerk(this, .20f, [this, Up](float Q) { Wnd->Ladder->SetWorldLocation(FFSpace::P(MX - .02, Up + Q * .265, -.70)); }, false); Up += .265; if (.14 + (Left - 1) * .265 + Up > 2.05 || Up > 2.6) { Left--; Seen(K.Rung[Left], false); Crumbs(this, MX - .02, 1.95, 16, Wood_, 4); if (Left == 5) K.Ry = 2.6f; } } K.Mn = 40.2; K.Sp = .7f; co_await C.Sleep(.6f); K.Shot(K.X, 1.62, 3.2, 17); K.Ry = 0.f; co_await C.Sleep(1.5f); co_await Titled(this, TEXT("It was borrowed.")); K.Wide(); K.Ry.Reset(); K.bBusy = false;
	}
	else { G.Iris = 1; K.X = -.4; K.Sp = .7f; K.Mn = 40.2; K.Bpm = 190; Seen(K.Broom, false); Seen(K.Ladder, false); co_await C.Sleep(1); }
	// him, to get the ladder
	co_await Titled(this, TEXT("It has never kept better time.")); co_await Titled(this, TEXT("He goes himself, to get the ladder.")); co_await Asks(this, AX - .5, TEXT("reach in")); K.bBusy = true; K.Ry = PI - .55f; K.Z = -.05; K.Arm = [this] { AFFFigure& F = *Wnd->F; const FVector To_ = FFSpace::P(MX, MY + .02, -.62); F.Reach(0, To_, (To_ - FFSpace::P(F.X, 1.4, F.Z)).GetSafeNormal(), FVector(0, 0, -1), .3f, false, 30); }; co_await C.Sleep(.8f); K.Mn = 41; K.Bpm = 205; K.Bad = .12f; G.Prompt = TEXT("A:  pull"); K.Pose = TEXT("stagger");
	const int32 Tug = Every([this](float Dt) { FFFWound& Q = *Wnd; if (Me->Pressed(TEXT("A")) || Me->Pressed(TEXT("Left")) || (Me->bRobot && FMath::Fmod(T, .8f) < Dt)) { Q.Pull = 1; Crumbs(this, MX, MY + .1, 3, Steel); } Q.Pull = FMath::Max(0.f, Q.Pull - Dt * 4); if (Q.bStop) return; Q.X = FMath::Lerp(Q.X, MX + .34 - Q.Pull * .22, 1 - FMath::Exp(-9. * Dt)); Q.Dy = FMath::Lerp(Q.Dy, .04, 1 - FMath::Exp(-2. * Dt)); Q.Ry = PI - .55f + Q.Pull * .35f; }); K.Shot(MX, 1.55, 5.6, 25); co_await C.Sleep(3.4f); G.Prompt.Reset();
	K.bStop = true; G.Title = TEXT("It has his sleeve."); G.Sub.Reset(); G.Over.Reset(); G.Kind = 0; G.bCard = true; G.Ways = {{TEXT("Take the coat off"), TEXT("It’s only a coat.")}, {TEXT("Keep it on"), TEXT("It’s his good coat.")}}; G.Pick = -1; G.Fresh(); Pointer(true); static const bool bReel_ = FCString::Stristr(FCommandLine::Get(), TEXT("FFReel=")) != nullptr; if (Me->bHands && !bReel_) FFTold(true, TEXT("1 2")); for (float Sat = 0; G.Pick < 0;) { co_await C.Wait(0); Sat += C.Real; if (Me->Pressed(TEXT("One")) || (Me->bHands && bReel_ && Sat > 4.6f)) G.Pick = 0; else if (Me->Pressed(TEXT("Two")) || Sat > 24) G.Pick = 1; if (Me->bRobot && Sat > 2.6f) G.Pick = From >= 2 && From < 900 ? 1 : 0; } Pointer(false); G.Ways.Reset(); G.Fresh(); G.bCard = false; K.bStop = false;
	if (G.Pick == 0) co_await ItWasCold(Tug); else co_await HisGoodCoat(Tug); UE_LOG(LogTemp, Display, TEXT("541| the reel is over: coat %s"), *Past().FindRef(TEXT("coat"))); if (GEngine && GEngine->GameViewport) GEngine->GameViewport->RemoveViewportWidgetContent(K.Own.ToSharedRef()); Leave();
}

// out of the coat
FFBeat AFFStage::ItWasCold(int32 Tug)
{
	FFFWound& K = *Wnd; FFFGate& G = *K.G; AFFHero& M = *Me; Past().Add(TEXT("coat"), TEXT("off")); Stop(Tug); Drops_(this); K.Coated->Show(false); K.Bare->Show(true); K.F = K.Bare; K.Bare->Ry = K.Coated->Ry; { const FTransform Rel = K.Hat->GetRelativeTransform(); K.Hat->AttachToComponent(K.Bare->Body, FAttachmentTransformRules::KeepRelativeTransform, K.Bare->Bone(TEXT("Head"))); K.Hat->SetRelativeTransform(Rel); } K.Pose = TEXT("stagger"); K.Dy = 0; K.Z = .3; K.Dir = -1; K.Ry = .1f; K.Coat->SetVisibility(true);
	{ const double X0 = K.X; C.Run(Jerk(this, .6f, [this, X0](float Q) { Wnd->X = X0 - .75 * Q; })); } co_await Jerk(this, 1.5f, [this](float Q) { Wnd->Coat->SetWorldLocationAndRotation(FFSpace::P(MX, MY - .35 + Q * .92, -.70), Spin(FMath::Sin(Q * 22) * .06)); Wnd->Coat->SetWorldScale3D(FVector(1 - .72 * Q, 1, Q < .55 ? 1 : FMath::Max(.08, 1 - (Q - .55) * 2))); if (Chance(.5f)) Crumbs(this, MX, MY + .1, 5, Cloth, 3); }, false); K.Coat->SetVisibility(false); Crumbs(this, MX, MY + .1, 40, Cloth, 3);
	K.Pose = NAME_None; co_await C.Sleep(.5f); K.Wide(); K.Ry = 0.f; co_await C.Sleep(1.1f); K.Bad = 0; co_await Titled(this, TEXT("It was all he had on.")); K.bPlay = false; K.Sp = .3f; co_await C.Sleep(1.4f); K.Shot(DLX, DLY, 5.2, 33); co_await C.Sleep(1.2f);
	// and then it does something it has not done in all this time
	Sfx(TEXT("tock"), 1.6f); co_await C.Tween(.12f, [this](float Q) { Wnd->Mn = 41 + Q; }, false); K.Mn = 42; K.bSmooth = true; for (AFFFigure* F : {K.Coated, K.Bare}) { F->SetActorTickInterval(0); F->Body->SetComponentTickInterval(0); } Hush(TEXT("hum")); Loop(TEXT("wind"), .35f); K.Wide(); Music(TEXT("warm")); const FVector C0 = K.Cam; const FVector2D A0 = K.At;
	Go(3.4f, [this, C0, A0](float Q) { FFFWound& O = *Wnd; FPostProcessSettings& P = Me->Cam->PostProcessSettings; P.ColorSaturation = FVector4(1, 1, 1, Q * 1.05); P.ColorContrast = FVector4(1, 1, 1, FMath::Lerp(1.22, 1.06, double(Q))); P.FilmGrainIntensity = FMath::Lerp(.5f, .15f, Q); P.VignetteIntensity = FMath::Lerp(.75f, .4f, Q); O.G->Dirt = 1 - Q; O.G->Open = Q; if (O.Dial) for (const TCHAR* N : {TEXT("BaseColorFactor"), TEXT("BaseColor"), TEXT("EmissiveFactor")}) O.Dial->SetVectorParameterValue(N, FMath::Lerp(FLinearColor(1, 1, 1), FLinearColor(1.9f, 1.32f, .74f), Q)); if (O.Back) { O.Back->SetIntensity(O.Back0 * (1 + 1.6f * Q)); O.Back->SetLightColor(FMath::Lerp(FLinearColor(1, 1, 1), FLinearColor(1, .70f, .38f), Q)); } O.Cam = FMath::Lerp(C0, FVector(O.X, 1.55, 6.2), double(Q)); O.At = FMath::Lerp(A0, FVector2D(O.X, 1.50), double(Q)); });
	{ TSharedRef<float> Tk = MakeShared<float>(0); Every([this, Tk](float Dt) { if ((*Tk += Dt) > 1) { *Tk = 0; Sfx(TEXT("tick"), .5f); } }); } co_await C.Sleep(4.2f); W->bOwn = false; K.Bare->bLook = true; K.Bare->LookAt = [this] { return Me->EyeAt(); }; co_await Say(TEXT("Tobias"), TEXT("Ooh. That’s cold."), 2, K.Bare); co_await C.Sleep(.8f); Sfx(TEXT("bell"), .5f); co_await Say(FString(), TEXT("It is the first thing anybody has said up there in thirty-one years."), 3.6f); co_await C.Sleep(2); M.LidWant = -1; Go(1.4f, [this](float Q) { W->Black = Q; }); co_await C.Wait(1.7f); Hush(); Music(nullptr); (void)G;
}

// it is a good coat
FFBeat AFFStage::HisGoodCoat(int32 Tug)
{
	FFFWound& K = *Wnd; Past().Add(TEXT("coat"), TEXT("on")); co_await Titled(this, TEXT("It’s his good coat."), FString(), 1.7f); Stop(Tug); K.Bad = .25f; K.Sp = .9f; auto Street = [this](double Mn) { Wnd->Min2->SetWorldRotation(Spin(-Mn / 60 * 2 * PI)); Wnd->Hr2->SetWorldRotation(Spin(-Mn / 720 * 2 * PI)); }; Street(40.5); K.Shot(40, 2.6, 7.2, 33); co_await C.Sleep(1.1f); Street(41); co_await C.Sleep(.9f);
	for (int32 I = 0; I < 3; I++) { co_await Jerk(this, .22f, [Street](float Q) { Street(41 + FMath::Sin(Q * PI) * .55); }, false); K.Bad += .15f; co_await C.Sleep(.5f - I * .1f); } K.Cam = FVector(41.5, 3.0, 2.5); K.At = FVector2D(40.06, 2.5); K.Fov = 34; co_await C.Sleep(.5f); { TSharedRef<FVector> V = MakeShared<FVector>(0, 2.6, .11); const int32 Fall = Every([this, V](float Dt) { V->X -= 9 * Dt; V->Y += V->X * Dt; V->Z += .7 * Dt; Wnd->Boss->SetWorldLocationAndRotation(FFSpace::P(40, V->Y, V->Z), FQuat(FVector::XAxisVector, -T * 7)); if (V->Y < -3) Seen(Wnd->Boss, false); }); co_await C.Sleep(.8f); After(2, [this, Fall] { Stop(Fall); }); }
	auto Hand = [this](double Z, double Rx, double Ry, double Rz) { Wnd->Sleeve->SetWorldLocationAndRotation(FFSpace::P(40, 2.6, Z), FQuat(FVector::XAxisVector, -Rx) * FQuat(FVector::UpVector, -Ry) * FQuat(FVector::YAxisVector, -Rz)); }; co_await Jerk(this, 1.5f, [Hand](float Q) { Hand(FMath::Lerp(-.75, .34, double(Q)), FMath::Sin(Q * 9) * .06, FMath::Sin(Q * 7) * .10, 0); }); K.Bpm = 96; co_await C.Sleep(.5f); co_await Jerk(this, 1.1f, [Hand](float Q) { Hand(.34, .05, FMath::Sin(Q * 19) * .22, FMath::Sin(Q * 19) * .12); }, false); co_await C.Sleep(.4f);
	co_await Titled(this, TEXT("He got the sandwich.")); K.Bpm = 60; co_await Jerk(this, 2, [Hand](float Q) { Hand(.34, .05 + Q * .55, 0, 0); }); K.bPlay = false; co_await C.Sleep(.5f); Piano(this, 0, 1, 1); K.Shot(40, 2.6, 7.2, 33); co_await C.Sleep(2.4f); co_await Titled(this, TEXT("Nobody came up.")); co_await C.Sleep(.9f); co_await Titled(this, TEXT("5:41"), FString(), 2.8f, 2); W->Black = 1; Hush(); co_await C.Wait(.4f);
}
