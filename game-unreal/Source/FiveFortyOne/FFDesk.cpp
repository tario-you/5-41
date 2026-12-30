// The desk. Everything on it is paper, and everything on the paper is true a moment later
#include "FFDesk.h"
#include "FFCountry.h"
#include "FFHud.h"
#include "FFStage.h"
#include "FFTalk.h"
#include "Brushes/SlateColorBrush.h"
#include "Brushes/SlateImageBrush.h"
#include "Engine/Texture2D.h"
#include "Framework/Application/SlateApplication.h"
#include "ImageUtils.h"
#include "Misc/Paths.h"
#include "Styling/CoreStyle.h"
#include "Styling/SlateTypes.h"
#include "FFMind.h"
#include "Widgets/Images/SImage.h"
#include "Widgets/Input/SButton.h"
#include "Widgets/Input/SMultiLineEditableTextBox.h"
#include "Widgets/Input/SSlider.h"
#include "Widgets/Layout/SBorder.h"
#include "Widgets/Layout/SBox.h"
#include "Widgets/Layout/SDPIScaler.h"
#include "Widgets/Layout/SScrollBox.h"
#include "Widgets/Layout/SSpacer.h"
#include "Widgets/Layout/SUniformGridPanel.h"
#include "Widgets/Layout/SWrapBox.h"
#include "Widgets/SBoxPanel.h"
#include "Widgets/SOverlay.h"
#include "Widgets/Text/STextBlock.h"

using namespace Realm; using FKingdom = Realm::FCountry;
static FLinearColor Hue(const TCHAR* H, float A = 1) { FLinearColor C(FColor::FromHex(H)); C.A = A; return C; }
static const FLinearColor Leaf = Hue(TEXT("dbe5d2")), Leaf2 = Hue(TEXT("c9d6c0")), Ink = Hue(TEXT("1b2430")), Soft = Hue(TEXT("4c5a5c")), Blood = Hue(TEXT("b02a1c")), Bone = Hue(TEXT("efeade")), Night = Hue(TEXT("0c0f14"), .80f), Gold = Hue(TEXT("f0b64a")), Clear = FLinearColor(0, 0, 0, 0);
static const FSlateBrush* Flat() { return FCoreStyle::Get().GetBrush("WhiteBrush"); }
static FSlateFontInfo Serif(float Px, bool bBold = false) { return FFFace(bBold ? TEXT("Besley-Bold.ttf") : TEXT("Besley-Regular.ttf"), Px * .75f); }
static FSlateFontInfo Type(float Px, bool bBold = false) { return FFFace(bBold ? TEXT("CourierPrime-Bold.ttf") : TEXT("CourierPrime-Regular.ttf"), Px * .75f); }
static FText Tt(const FString& S) { return FText::FromString(S); }
extern FVector2D FFHandAt; // FFGood.cpp: where the film's hand is, in parts of the glass; under nought, there is none
static const FButtonStyle& Skin(int32 I) // 0 ink, 1 red, 2 nothing until you touch it, 3 night, 4 pale
{
	static TArray<FButtonStyle> S; if (!S.Num()) { const FLinearColor C[5] = {Ink, Blood, Clear, Night, Hue(TEXT("dbe5d2"), .9f)}, H[5] = {Hue(TEXT("35455a")), Hue(TEXT("d33a28")), Hue(TEXT("b02a1c"), .82f), Hue(TEXT("2a3340"), .95f), Hue(TEXT("ffffff"), .96f)}; for (int32 K = 0; K < 5; K++) S.Add(FButtonStyle().SetNormal(FSlateColorBrush(C[K])).SetHovered(FSlateColorBrush(H[K])).SetPressed(FSlateColorBrush(H[K] * .8f)).SetDisabled(FSlateColorBrush(FLinearColor(.2f, .2f, .2f, .3f))).SetNormalPadding(0).SetPressedPadding(FMargin(0, 1, 0, -1))); } return S[I];
}
static TSharedRef<STextBlock> Line(const FString& S, const FSlateFontInfo& F, FLinearColor C, float Wide = 0) { TSharedRef<STextBlock> T = SNew(STextBlock).Text(Tt(S)).Font(F).ColorAndOpacity(C).LineHeightPercentage(1.12f); if (Wide > 0) T->SetWrapTextAt(Wide); return T; }
static TSharedRef<SWidget> Push(const FString& S, int32 Look, TFunction<void()> Do, float Px = 14, bool bOff = false, FMargin Pad = FMargin(11, 6)) { return SNew(SButton).ButtonStyle(&Skin(Look)).IsFocusable(false).IsEnabled(!bOff).ContentPadding(Pad).Cursor(EMouseCursor::Hand).OnClicked_Lambda([Do] { Do(); return FReply::Handled(); }) [ SNew(STextBlock).Text(Tt(S)).Font(Serif(Px, true)).ColorAndOpacity(Look == 4 ? Ink : Bone) ]; }
static TSharedRef<SWidget> Meter(TFunction<float()> V, float Wide) { return SNew(SBox).HeightOverride(8).WidthOverride(Wide).Padding(0) [ SNew(SOverlay) + SOverlay::Slot() [ SNew(SBorder).BorderImage(Flat()).BorderBackgroundColor(Hue(TEXT("1b2430"), .16f)) ] + SOverlay::Slot().HAlign(HAlign_Left) [ SNew(SBox).WidthOverride_Lambda([V, Wide] { return FOptionalSize(FMath::Clamp(V(), 0.f, 1.f) * Wide); }) [ SNew(SBorder).BorderImage(Flat()).BorderBackgroundColor_Lambda([V] { return FSlateColor(V() < .36f ? Blood : Hue(TEXT("3f7a4a"))); }) ] ] ]; }

void SFFPaper::Construct(const FArguments& A) { bRuled = A._Ruled; ChildSlot.Padding(A._Pad) [ A._Content.Widget ]; }
int32 SFFPaper::OnPaint(const FPaintArgs& Args, const FGeometry& G, const FSlateRect& Cull, FSlateWindowElementList& Out, int32 Layer, const FWidgetStyle& Style, bool bOn) const
{
	const FVector2f Z = FVector2f(G.GetLocalSize()); const float A = Style.GetColorAndOpacityTint().A; auto Box = [&](float X, float Y, float W, float H, FLinearColor C, int32 L) { C.A *= A; FSlateDrawElement::MakeBox(Out, L, G.ToPaintGeometry(FVector2f(W, H), FSlateLayoutTransform(FVector2f(X, Y))), Flat(), ESlateDrawEffect::None, C); };
	for (int32 I = 5; I > 0; I--) Box(-I * 3.f, 4 - I * 1.5f, Z.X + I * 6, Z.Y + I * 4.5f, FLinearColor(0, 0, 0, .07f), Layer); Box(0, 0, Z.X, Z.Y, Leaf, Layer + 1); if (bRuled) { for (float Y = 27; Y < Z.Y; Y += 28) Box(0, Y, Z.X, 1, Hue(TEXT("5a7d5f"), .24f), Layer + 2); Box(33, 0, 1, Z.Y, Hue(TEXT("b02a1c"), .5f), Layer + 2); Box(36, 0, 1, Z.Y, Hue(TEXT("b02a1c"), .5f), Layer + 2); }
	return SCompoundWidget::OnPaint(Args, G, Cull, Out, Layer + 3, Style, bOn);
}

SFFDesk::~SFFDesk() { for (UTexture2D* T : Held) if (T && UObjectInitialized()) T->RemoveFromRoot(); }
const FSlateBrush* SFFDesk::Pic(int32 I) { if (const TSharedPtr<FSlateBrush>* B = Pics.Find(I)) return B->Get(); UTexture2D* T = FImageUtils::ImportFileAsTexture2D(FPaths::ProjectContentDir() / TEXT("Data/tray") / FString(UTF8_TO_TCHAR(Def(I).Key)) + TEXT(".jpg")); TSharedPtr<FSlateBrush> B = MakeShared<FSlateBrush>(); if (T) { T->AddToRoot(); Held.Add(T); B->SetResourceObject(T); B->ImageSize = FVector2D(78, 60); B->DrawAs = ESlateBrushDrawType::Image; } else *B = FSlateColorBrush(Leaf2); Pics.Add(I, B); return B.Get(); }

void SFFDesk::Construct(const FArguments& A)
{
	K = A._Country; bBare = A._Bare; SetVisibility(EVisibility::SelfHitTestInvisible);
	if (bBare) { ChildSlot [ SNew(SDPIScaler).Visibility(EVisibility::SelfHitTestInvisible).DPIScale_Lambda([this] { const float Tall = GetTickSpaceGeometry().GetLocalSize().Y; return Tall > 100 ? Tall / 900.f : 1.f; }) [ SAssignNew(Front, SBox).Visibility(EVisibility::SelfHitTestInvisible) ] ]; return; } // only what somebody puts in front of you
	// everything is measured on a screen 900 high, and is as big a part of any other
	ChildSlot
	[
		SNew(SDPIScaler).Visibility(EVisibility::SelfHitTestInvisible).DPIScale_Lambda([this] { const float Tall = GetTickSpaceGeometry().GetLocalSize().Y; return Tall > 100 ? Tall / 900.f : 1.f; })
		[
			SNew(SOverlay).Visibility(EVisibility::SelfHitTestInvisible)
			+ SOverlay::Slot().VAlign(VAlign_Top) [ Tape() ]
			+ SOverlay::Slot().HAlign(HAlign_Left).VAlign(VAlign_Top).Padding(14, 78, 0, 0) [ SAssignNew(Feed, SVerticalBox).Visibility(EVisibility::SelfHitTestInvisible) ]
			+ SOverlay::Slot().HAlign(HAlign_Left).VAlign(VAlign_Bottom).Padding(14, 0, 0, 14)
			[
				SNew(SVerticalBox).Visibility_Lambda([this] { return K->bOn || K->Busy() ? EVisibility::SelfHitTestInvisible : EVisibility::Hidden; }) // they stood before the mushroom clouds
				+ SVerticalBox::Slot().AutoHeight().Padding(0, 0, 0, 12) [ SAssignNew(Look, SBox).WidthOverride(312).Visibility(EVisibility::SelfHitTestInvisible) ]
				+ SVerticalBox::Slot().AutoHeight().HAlign(HAlign_Left).Padding(0, 0, 0, 6) [ Push(TEXT("I have seen enough"), 1, [this] { if (K->Enough && !K->Busy()) K->Enough(); }, 16, false, FMargin(15, 8)) ]
				+ SVerticalBox::Slot().AutoHeight().HAlign(HAlign_Left) [ Push(TEXT("Am I dead?"), 3, [this] { static const TCHAR* const Y[] = {TEXT("You’re asking a clock. Inside somebody’s last second. About being alive. I’m going to let you hear that back."), TEXT("A bit. Everybody is a bit."), TEXT("Not all the way. That’s the trouble. Nobody up there’s finished."), TEXT("If you weren’t, would you be doing this?")}; K->S.Belief = FMath::Max(0., K->S.Belief - 1); K->Slip(Y[FMath::RandRange(0, 3)], 2, 11); }, 16, false, FMargin(15, 8)) ]
			]
			+ SOverlay::Slot().HAlign(HAlign_Center).VAlign(VAlign_Bottom).Padding(0, 0, 0, 10)
			[
				SNew(SVerticalBox).Visibility(EVisibility::SelfHitTestInvisible)
				+ SVerticalBox::Slot().AutoHeight().HAlign(HAlign_Center).Padding(0, 0, 0, 7) [ SNew(SBorder).Visibility_Lambda([this] { return (K->TipT > 0 && K->Tip.Len()) || K->Tool >= 0 ? EVisibility::HitTestInvisible : EVisibility::Hidden; }).BorderImage(Flat()).BorderBackgroundColor(Night).Padding(FMargin(14, 7)) [ SNew(STextBlock).Font(Serif(15)).ColorAndOpacity_Lambda([this] { return FSlateColor(K->Why.Len() || (K->TipT > 0 && K->TipT < 2.5f) ? Hue(TEXT("ff9b8a")) : Bone); }).Text_Lambda([this] { if (K->TipT > 0 && K->Tip.Len()) return Tt(K->Tip); if (K->Tool < 0) return FText(); const FDef& D = Def(K->Tool); return Tt(K->Why.Len() ? K->Why : FString::Printf(TEXT("%s. %s%s Right-click puts it down."), UTF8_TO_TCHAR(D.Name), UTF8_TO_TCHAR(D.About), K->Tool == Belt || K->Tool == Split || K->Tool == Dive ? TEXT(" R turns it.") : TEXT(""))); }) ] ]
				+ SVerticalBox::Slot().AutoHeight().HAlign(HAlign_Center) [ SAssignNew(Tray, SBox).Visibility(EVisibility::SelfHitTestInvisible) ]
			]
			+ SOverlay::Slot().HAlign(HAlign_Right).VAlign(VAlign_Fill).Padding(0, 78, 0, 150)
			[
				SNew(SHorizontalBox).Visibility(EVisibility::SelfHitTestInvisible)
				+ SHorizontalBox::Slot().AutoWidth().VAlign(VAlign_Top).Padding(0, 12, 0, 0) [ SAssignNew(Flags, SVerticalBox).Visibility(EVisibility::SelfHitTestInvisible) ]
				+ SHorizontalBox::Slot().AutoWidth() [ SAssignNew(Page, SBox).Visibility(EVisibility::SelfHitTestInvisible) ]
			]
			+ SOverlay::Slot() [ SAssignNew(Front, SBox).Visibility(EVisibility::SelfHitTestInvisible) ]
		]
	];
}

// each part is made again only when something it shows has changed
void SFFDesk::Tick(const FGeometry& G, const double Now, const float Dt)
{
	const FVector2D Z = G.GetLocalSize(); if (Z.Y > 100) Screen = FVector2D(Z.X * 900 / Z.Y, 900); auto Sig = [](std::initializer_list<int32> L) { uint32 H = 7; for (int32 V : L) H = HashCombine(H, GetTypeHash(V)); return H | 1; }; const auto& S = K->S; auto Made = [this] { uint32 H = 7; for (const uint32 V : {STray, SFlags, SPage, SLook, SFront, SFeed}) H = HashCombine(H, V); return H; }; const uint32 Had = Made();
	if (bBare) { if (const uint32 V = Sig({K->TableId, K->Table.IsSet()}); V != SFront) { SFront = V; Front->SetContent(K->Table ? MakeFront() : SNullWidget::NullWidget); SlatePrepass(G.Scale); } return; }
	if (const uint32 V = Sig({K->Cat, K->Tool, K->Open.Num(), int32(S.Bs.size()), K->bOn}); V != STray) { STray = V; Tray->SetContent(MakeTray()); }
	if (const uint32 V = Sig({K->Tab, K->Open.Num(), K->bOn}); V != SFlags) { SFlags = V; MakeFlags(); }
	if (const uint32 V = Sig({K->Tab, K->Fresh, int32(S.Laws.size()), int32(S.Cos.size()), S.Dead, S.bDissolved, bReading, K->bOn}); V != SPage) { SPage = V; Page->SetContent(K->Tab < 0 || !K->bOn ? SNullWidget::NullWidget : MakePage()); }
	if (const uint32 V = Sig({K->Look, K->bOn}); V != SLook || (K->Look && !S.By(K->Look))) { SLook = V; if (!S.By(K->Look)) K->Look = 0; Look->SetContent(K->Look && K->bOn ? MakeLook() : SNullWidget::NullWidget); }
	if (const uint32 V = Sig({K->TableId, K->Table.IsSet(), K->CallId, K->Call.IsSet()}); V != SFront) { SFront = V; Front->SetContent(K->Call ? MakeCall() : K->Table ? MakeFront() : SNullWidget::NullWidget); }
	uint32 H = Sig({K->bGoal, K->Goal.Len(), K->bOn}); for (const FFFSlip& Q : K->Slips) H = HashCombine(H, GetTypeHash(Q.Id)); if (H != SFeed) { SFeed = H; MakeFeed(); } if (Made() != Had) SlatePrepass(G.Scale); /* measured before it is painted, as the small card is */
}

// ---------------------------------------------------------------- the top of it
TSharedRef<SWidget> SFFDesk::Tape()
{
	const auto& S = K->S; TSharedRef<SHorizontalBox> R = SNew(SHorizontalBox); R->AddSlot().AutoWidth().VAlign(VAlign_Center).Padding(20, 0, 26, 0) [ SNew(SVerticalBox) + SVerticalBox::Slot().AutoHeight() [ Line(Tx(S.Name), Serif(21, true), Ink) ] + SVerticalBox::Slot().AutoHeight() [ SNew(STextBlock).Font(Serif(12)).ColorAndOpacity(Soft).Text_Lambda([this] { return Tt(K->Who.IsEmpty() ? FString(TEXT("run today by whoever is awake")) : TEXT("run today by the late ") + K->Who); }) ] ];
	auto Cell = [&R](const TCHAR* Nt, TFunction<FString()> V, TFunction<bool()> Bad, TFunction<bool()> There = nullptr) { R->AddSlot().AutoWidth().VAlign(VAlign_Center).Padding(0, 0, 21, 0) [ SNew(SVerticalBox).Visibility_Lambda([There] { return !There || There() ? EVisibility::HitTestInvisible : EVisibility::Collapsed; }) + SVerticalBox::Slot().AutoHeight() [ Line(Nt, Type(12), Soft) ] + SVerticalBox::Slot().AutoHeight() [ SNew(STextBlock).Font(Type(18, true)).ColorAndOpacity_Lambda([Bad] { return FSlateColor(Bad && Bad() ? Blood : Ink); }).Text_Lambda([V] { return Tt(V()); }) ] ]; };
	Cell(TEXT("Day"), [this] { return FString::Printf(TEXT("%d, %02d:00"), K->S.Day, K->S.H); }, nullptr); Cell(TEXT("Treasury"), [this] { return Tolars(K->S.Money); }, [this] { return K->S.Money < 60; }); Cell(TEXT("Living"), [this] { return Many(K->S.Pop); }, nullptr); Cell(TEXT("Dead"), [this] { return Many(K->S.Toll()); }, [] { return true; }); Cell(TEXT("Bread"), [this] { return Many(FMath::FloorToDouble(K->S.Store[Bread])); }, [this] { return K->S.Store[Bread] < 4; }); Cell(TEXT("Power"), [this] { return Many(K->S.PowerK * 100) + TEXT("%"); }, [this] { return K->S.PowerK < .75; });
	Cell(TEXT("Hunger"), [this] { return FString::FromInt(int32(K->S.Hunger)); }, [this] { return K->S.Hunger > 50; }); Cell(TEXT("Exhaustion"), [this] { return FString::FromInt(int32(K->S.Sleepless)); }, [this] { return K->S.Sleepless > 58; }); Cell(TEXT("Unrest"), [this] { return FString::FromInt(int32(K->S.Unrest)); }, [this] { return K->S.Unrest > 55; }); Cell(TEXT("Belief"), [this] { return FString::FromInt(int32(K->S.Belief)); }, [this] { return K->S.Belief < 30; }); Cell(TEXT("Tension"), [this] { return FString::FromInt(int32(K->S.Tension)); }, [this] { return K->S.Tension > 60; }, [this] { return K->Has(TEXT("war")); });
	R->AddSlot().FillWidth(1) [ SNew(SSpacer) ]; TSharedRef<SHorizontalBox> Sp = SNew(SHorizontalBox); for (const TPair<const TCHAR*, float>& Q : {TPair<const TCHAR*, float>(TEXT("II"), 0.f), {TEXT("1×"), 1.f}, {TEXT("2×"), 2.f}, {TEXT("4×"), 4.f}}) Sp->AddSlot().AutoWidth().Padding(2, 0) [ SNew(SButton).ButtonStyle(&Skin(2)).IsFocusable(false).ContentPadding(FMargin(10, 6)).Cursor(EMouseCursor::Hand).OnClicked_Lambda([this, V = Q.Value] { K->Speed = V; return FReply::Handled(); }) [ SNew(STextBlock).Text(Tt(Q.Key)).Font(Type(17, true)).ColorAndOpacity_Lambda([this, V = Q.Value] { return FSlateColor(K->Speed == V ? Blood : Soft); }) ] ]; R->AddSlot().AutoWidth().VAlign(VAlign_Center).Padding(0, 0, 16, 0) [ Sp ];
	return SNew(SBox).HeightOverride(58).Visibility_Lambda([this] { return K->bOn || K->Busy() ? EVisibility::SelfHitTestInvisible : EVisibility::Hidden; }) [ SNew(SOverlay) + SOverlay::Slot().Padding(0, 0, 0, -5) [ SNew(SBorder).BorderImage(Flat()).BorderBackgroundColor(FLinearColor(0, 0, 0, .28f)) ] + SOverlay::Slot() [ SNew(SBorder).BorderImage(Flat()).BorderBackgroundColor(Bone).Padding(0).OnMouseButtonDown_Lambda([](const FGeometry&, const FPointerEvent&) { return FReply::Handled(); }) [ R ] ] ];
}

// ---------------------------------------------------------------- what can be built
TSharedRef<SWidget> SFFDesk::MakeTray()
{
	if (!K->bOn) return SNullWidget::NullWidget; static const TCHAR* const Cats[] = {TEXT("Move"), TEXT("Dig"), TEXT("Feed"), TEXT("Make"), TEXT("Rule"), TEXT("Kill")}; TArray<int32> In_[6]; for (int32 I = 0; I < KINDS; I++) for (int32 Q = 0; Q < 6; Q++) if (FString(UTF8_TO_TCHAR(Def(I).Cat)) == Cats[Q] && K->Has(UTF8_TO_TCHAR(Def(I).Key))) In_[Q].Add(I); if (!In_[K->Cat].Num()) for (int32 Q = 0; Q < 6; Q++) if (In_[Q].Num()) { K->Cat = Q; break; }
	TSharedRef<SHorizontalBox> Tabs = SNew(SHorizontalBox), Set = SNew(SHorizontalBox); for (int32 Q = 0; Q < 6; Q++) if (In_[Q].Num()) Tabs->AddSlot().AutoWidth().Padding(2, 0) [ Push(Cats[Q], Q == K->Cat ? 0 : 4, [this, Q] { K->Cat = Q; K->Tool = -1; K->Sound(TEXT("tick"), .5f); }, 15, false, FMargin(16, 5)) ];
	for (int32 I : In_[K->Cat])
	{
		const FDef& D = Def(I); const FString Price = D.Cost > 0 ? Tolars(K->S.Cost(I)) + (D.Steel > 0 ? FString::Printf(TEXT(" + %d steel"), int32(D.Steel)) : FString()) : FString(TEXT("half back"));
		Set->AddSlot().AutoWidth().Padding(3, 0) [ SNew(SButton).ButtonStyle(&Skin(K->Tool == I ? 1 : 2)).IsFocusable(false).ContentPadding(FMargin(6, 6, 6, 5)).Cursor(EMouseCursor::Hand).OnClicked_Lambda([this, I] { K->Tool = K->Tool == I ? -1 : I; K->Sound(TEXT("tick"), .6f); return FReply::Handled(); }).OnHovered_Lambda([this, I] { K->Tip = FString(UTF8_TO_TCHAR(Def(I).Name)) + TEXT(". ") + UTF8_TO_TCHAR(Def(I).About); K->TipT = 90; }).OnUnhovered_Lambda([this] { K->TipT = 0; }) [ SNew(SVerticalBox) + SVerticalBox::Slot().AutoHeight().HAlign(HAlign_Center) [ SNew(SImage).Image(Pic(I)).DesiredSizeOverride(FVector2D(78, 60)) ] + SVerticalBox::Slot().AutoHeight().HAlign(HAlign_Center).Padding(0, 4, 0, 0) [ Line(UTF8_TO_TCHAR(D.Name), Serif(14, true), Bone) ] + SVerticalBox::Slot().AutoHeight().HAlign(HAlign_Center) [ Line(Price, Type(12), Gold) ] ] ];
	}
	return SNew(SVerticalBox) + SVerticalBox::Slot().AutoHeight().HAlign(HAlign_Center).Padding(0, 0, 0, 6) [ Tabs ] + SVerticalBox::Slot().AutoHeight().HAlign(HAlign_Center) [ SNew(SBorder).BorderImage(Flat()).BorderBackgroundColor(Night).Padding(FMargin(7, 7)).OnMouseButtonDown_Lambda([](const FGeometry&, const FPointerEvent&) { return FReply::Handled(); }) [ Set ] ];
}

// ---------------------------------------------------------------- what comes in
void SFFDesk::MakeFeed()
{
	Feed->ClearChildren(); if (!K->bOn) return; if (K->Goal.Len()) Feed->AddSlot().AutoHeight().Padding(0, 0, 0, 9) [ SNew(SBox).WidthOverride(330) [ SNew(SBorder).BorderImage(Flat()).BorderBackgroundColor(Night).Padding(FMargin(14, 9)) [ Line(K->bGoal ? TEXT("Done: ") + K->Goal.Left(1).ToLower() + K->Goal.Mid(1) + TEXT(".") : K->Goal + TEXT("."), Serif(17, true), K->bGoal ? Hue(TEXT("9fc7a3")) : Bone, 300) ] ] ];
	for (const FFFSlip& Q : K->Slips)
	{
		const int32 Id = Q.Id; const bool bClock = Q.Kind == 2; const double T0 = FSlateApplication::Get().GetCurrentTime(); const bool bNew = Id == K->SlipId; TSharedRef<SWidget> Card = SNew(SHorizontalBox) + SHorizontalBox::Slot().AutoWidth() [ SNew(SBox).WidthOverride(4) [ SNew(SBorder).BorderImage(Flat()).BorderBackgroundColor(Q.Kind == 1 ? Blood : bClock ? Gold : Ink) ] ] + SHorizontalBox::Slot().FillWidth(1) [ SNew(SBorder).BorderImage(Flat()).BorderBackgroundColor(bClock ? Hue(TEXT("20242c")) : Bone).Padding(FMargin(13, 9)) [ Line(Q.Text, Serif(15, false), bClock ? Bone : Ink, 290) ] ];
		TSharedRef<SWidget> All = Q.Go ? StaticCastSharedRef<SWidget>(SNew(SButton).ButtonStyle(&Skin(2)).IsFocusable(false).ContentPadding(0).Cursor(EMouseCursor::Hand).OnClicked_Lambda([this, Id] { for (int32 I = 0; I < K->Slips.Num(); I++) if (K->Slips[I].Id == Id) { const TFunction<void()> Go = K->Slips[I].Go; K->Slips.RemoveAt(I); if (Go) Go(); break; } return FReply::Handled(); }) [ Card ]) : Card;
		TSharedRef<SBox> B = SNew(SBox).WidthOverride(330) [ All ]; if (bNew) { B->SetRenderTransform(TAttribute<TOptional<FSlateRenderTransform>>::CreateLambda([T0]() -> TOptional<FSlateRenderTransform> { const float V = FMath::Clamp(float(FSlateApplication::Get().GetCurrentTime() - T0) / .35f, 0.f, 1.f); return FSlateRenderTransform(FVector2D(-360 * FMath::Pow(1 - V, 3.f), 0)); })); } Feed->AddSlot().AutoHeight().Padding(0, 0, 0, 7) [ B ];
	}
}

// ---------------------------------------------------------------- one building
TSharedRef<SWidget> SFFDesk::MakeLook()
{
	const int32 Id = K->Look; const FBld* B = K->S.By(Id); const FDef& D = Def(B->T); TSharedRef<SVerticalBox> V = SNew(SVerticalBox); constexpr float W = 240; V->AddSlot().AutoHeight() [ Line(B->Name.empty() ? FString(UTF8_TO_TCHAR(D.Name)) : Tx(B->Name), Serif(21, true), Ink, W) ]; V->AddSlot().AutoHeight().Padding(0, 4, 0, 4) [ Line(UTF8_TO_TCHAR(D.About), Serif(15), Ink, W) ];
	TSharedRef<STextBlock> T = SNew(STextBlock).Font(Type(14)).ColorAndOpacity(Soft).WrapTextAt(W).Text_Lambda([this, Id] { const FBld* Q = K->S.By(Id); if (!Q) return FText(); if (Q->Halt > 0) return Tt(TEXT("Stopped. There has been an accident.")); FString S = FString::Printf(TEXT("Running at %d%%."), int32(Q->Eff * 100 + .5)), H, O; const FDef& Dd = Def(Q->T); for (int32 G = 0; G < GOODS; G++) { bool bIn = Q->bNeed && Q->Need[G] > 0; for (const FPart& P : Dd.In) bIn |= P.G == G; if (bIn) H += FString::Printf(TEXT("%s%s %d"), H.Len() ? TEXT(", ") : TEXT(""), UTF8_TO_TCHAR(Good(G).Name), int32(Q->Inv[G])); if (Q->Out[G] >= 1) O += FString::Printf(TEXT("%s%d %s"), O.Len() ? TEXT(", ") : TEXT(""), int32(Q->Out[G]), *FString(UTF8_TO_TCHAR(Good(G).Name)).ToLower()); } if (H.Len()) S += TEXT(" Holding ") + H + TEXT("."); if (O.Len()) S += TEXT(" ") + O + TEXT(" waiting to leave."); if (Q->T == Pit && Q->Cfg >= 0) S += FString::Printf(TEXT(" Digging %s."), *FString(UTF8_TO_TCHAR(Good(Q->Cfg).Name)).ToLower()); if (Q->T == Silo) S += FString::Printf(TEXT(" %d warheads ready."), int32(K->S.Store[Warhead])); return Tt(S); }); V->AddSlot().AutoHeight() [ T ];
	if (!D.Out.empty() || B->T == Pit) V->AddSlot().AutoHeight().Padding(0, 5, 0, 0) [ SNew(STextBlock).Font(Serif(15)).ColorAndOpacity(Blood).WrapTextAt(W).Text(Tt(TEXT("No belt leads away from it."))).Visibility_Lambda([this, Id] { const FBld* Q = K->S.By(Id); return Q && Q->Ports.empty() ? EVisibility::HitTestInvisible : EVisibility::Collapsed; }) ];
	if (B->T == Dispatch) V->AddSlot().AutoHeight().Padding(0, 6, 0, 0) [ SNew(SHorizontalBox) + SHorizontalBox::Slot().AutoWidth() [ Push(TEXT("<"), 0, [this, Id] { if (FBld* Q = K->S.By(Id)) { Q->Cfg = (FMath::Max(0, Q->Cfg) + GOODS - 1) % GOODS; Q->Out.fill(0); } }) ] + SHorizontalBox::Slot().FillWidth(1).VAlign(VAlign_Center).HAlign(HAlign_Center) [ SNew(STextBlock).Font(Serif(15, true)).ColorAndOpacity(Ink).Text_Lambda([this, Id] { const FBld* Q = K->S.By(Id); return Tt(Q ? TEXT("Send ") + FString(UTF8_TO_TCHAR(Good(FMath::Max(0, Q->Cfg)).Name)).ToLower() : FString()); }) ] + SHorizontalBox::Slot().AutoWidth() [ Push(TEXT(">"), 0, [this, Id] { if (FBld* Q = K->S.By(Id)) { Q->Cfg = (FMath::Max(0, Q->Cfg) + 1) % GOODS; Q->Out.fill(0); } }) ] ];
	TSharedRef<SHorizontalBox> Bt = SNew(SHorizontalBox); if (B->T != Ministry) Bt->AddSlot().AutoWidth().Padding(0, 0, 6, 0) [ Push(TEXT("Demolish"), 1, [this, Id] { if (FBld* Q = K->S.By(Id)) { K->S.Clear(Q->X, Q->Y); K->Look = 0; K->Sound(TEXT("crack")); } }) ]; Bt->AddSlot().AutoWidth() [ Push(TEXT("Put away"), 0, [this] { K->Look = 0; }) ]; V->AddSlot().AutoHeight().Padding(0, 10, 0, 0) [ Bt ]; return SNew(SFFPaper) [ V ];
}

// ---------------------------------------------------------------- the drawer
static const TCHAR* const TabNames[] = {TEXT("Money"), TEXT("Goods"), TEXT("World"), TEXT("Senate"), TEXT("People")}; static const TCHAR* const TabKeys[] = {TEXT("tax"), TEXT("goods"), TEXT("nations"), TEXT("senate"), TEXT("people")};
void SFFDesk::MakeFlags() { Flags->ClearChildren(); if (!K->bOn) return; for (int32 I = 0; I < 5; I++) if (K->Has(TabKeys[I])) Flags->AddSlot().AutoHeight().HAlign(HAlign_Right).Padding(0, 0, 0, 4) [ SNew(SBox).WidthOverride(K->Tab == I ? 104 : 94) [ Push(TabNames[I], K->Tab == I ? 0 : 4, [this, I] { K->Tab = K->Tab == I ? -1 : I; K->Sound(TEXT("paper"), .5f); }, 15, false, FMargin(11, 9)) ] ]; }
static constexpr float PW = 340;
static void Head(TSharedRef<SVerticalBox> P, const FString& S, float Px = 25) { P->AddSlot().AutoHeight().Padding(0, Px > 20 ? 0 : 14, 0, 6) [ Line(S, Serif(Px, true), Ink, PW) ]; }
static void Para(TSharedRef<SVerticalBox> P, const FString& S, FLinearColor C = Ink) { P->AddSlot().AutoHeight().Padding(0, 0, 0, 8) [ Line(S, Serif(15), C, PW) ]; }
static void Live(TSharedRef<SVerticalBox> P, TFunction<FString()> F, bool bHead = false) { P->AddSlot().AutoHeight().Padding(0, 0, 0, 8) [ SNew(STextBlock).Font(Serif(bHead ? 25 : 15, bHead)).ColorAndOpacity(Ink).WrapTextAt(PW).LineHeightPercentage(1.12f).Text_Lambda([F] { return Tt(F()); }) ]; }
static void Row(TSharedRef<SVerticalBox> P, TArray<TSharedRef<SWidget>> L) { TSharedRef<SWrapBox> H = SNew(SWrapBox).PreferredSize(PW).InnerSlotPadding(FVector2D(6, 6)); for (const auto& W : L) H->AddSlot() [ W ]; P->AddSlot().AutoHeight().Padding(0, 2, 0, 10) [ H ]; }

TSharedRef<SWidget> SFFDesk::MakePage() { TSharedRef<SVerticalBox> P = SNew(SVerticalBox); switch (K->Tab) { case 0: Money(P); break; case 1: Goods(P); break; case 2: World(P); break; case 3: Senate(P); break; default: People(P); } return SNew(SBox).WidthOverride(430) [ SNew(SFFPaper).Pad(FMargin(50, 18, 8, 14)) [ SNew(SScrollBox).ScrollBarThickness(FVector2D(5, 5)) + SScrollBox::Slot().Padding(0, 0, 14, 0) [ P ] ] ]; }

void SFFDesk::Money(TSharedRef<SVerticalBox> P)
{
	auto& S = K->S; Live(P, [this] { return Tolars(K->S.Money) + TEXT(" in the drawer"); }, true); Live(P, [this] { const auto& Q = K->S; return (Q.Debt > 1 ? FString::Printf(TEXT("You owe %s, mostly to %s."), *Tolars(Q.Debt), *Tx(Q.Nations[0].Name)) : FString(TEXT("You owe nobody. It feels like a trick."))) + FString::Printf(TEXT(" Prices are at %d%% of normal. "), int32(Q.Infl)) + (Q.Need > Q.Free ? FString::Printf(TEXT("Short of workers: %s jobs empty."), *Many(FMath::RoundToDouble(Q.Need - Q.Free) * 100)) : FString::Printf(TEXT("%s people looking for work."), *Many(FMath::RoundToDouble(Q.Free - Q.Need) * 100))); });
	Row(P, {Push(TEXT("Borrow ₥800"), 0, [this] { auto& Q = K->S; Q.Money += 800; Q.Debt += 880; Q.Nations[0].Rel = FMath::Max(-100., Q.Nations[0].Rel - 1); K->Sound(TEXT("coin")); }), Push(TEXT("Repay ₥800"), 0, [this] { auto& Q = K->S; const double A = FMath::Max(0., FMath::Min3(800., Q.Money, Q.Debt)); Q.Money -= A; Q.Debt -= A; K->Sound(TEXT("coin")); }), Push(TEXT("Print ₥1,000"), 1, [this] { auto& Q = K->S; Q.Money += 1000; Q.Infl += 9; Q.Belief = FMath::Max(0., Q.Belief - 2); K->Sound(TEXT("key")); K->Slip(TEXT("You print ₥1,000. By evening a loaf costs a little more and nobody can say why.")); })}); Head(P, TEXT("Dials"), 17);
	static const FSliderStyle Sl = FSliderStyle().SetNormalBarImage(FSlateColorBrush(Hue(TEXT("1b2430"), .3f))).SetHoveredBarImage(FSlateColorBrush(Hue(TEXT("1b2430"), .4f))).SetNormalThumbImage(FSlateColorBrush(Blood)).SetHoveredThumbImage(FSlateColorBrush(Hue(TEXT("d33a28")))).SetBarThickness(3);
	auto Dial = [this, &P](const TCHAR* Nt, double* V, double A, double B, double Step, TFunction<FString(double)> F, const TCHAR* Why) { P->AddSlot().AutoHeight().Padding(0, 4, 0, 10) [ SNew(SVerticalBox) + SVerticalBox::Slot().AutoHeight() [ SNew(SHorizontalBox) + SHorizontalBox::Slot().FillWidth(1) [ Line(Nt, Serif(16), Ink) ] + SHorizontalBox::Slot().AutoWidth() [ SNew(STextBlock).Font(Type(16, true)).ColorAndOpacity(Ink).Text_Lambda([V, F] { return Tt(F(*V)); }) ] ] + SVerticalBox::Slot().AutoHeight().Padding(0, 3) [ SNew(SBox).HeightOverride(17).WidthOverride(PW) [ SNew(SSlider).Style(&Sl).IsFocusable(false).IndentHandle(false).Value_Lambda([V, A, B] { return float((*V - A) / (B - A)); }).OnValueChanged_Lambda([V, A, B, Step](float Q) { *V = FMath::Clamp(FMath::RoundToDouble((A + Q * (B - A)) / Step) * Step, A, B); }) ] ] + SVerticalBox::Slot().AutoHeight() [ Line(Why, Serif(14), Soft, PW) ] ]; };
	const TFunction<FString(double)> Pc = [](double V) { return FString::Printf(TEXT("%d%%"), FMath::RoundToInt32(V * 100)); }, Whole = [](double V) { return FString::Printf(TEXT("%d%%"), FMath::RoundToInt32(V)); }; Dial(TEXT("Income tax"), &S.Tax, 0, .8, .01, Pc, TEXT("Pays for everything. Turns workers and owners against you.")); if (K->Has(TEXT("tariff"))) Dial(TEXT("Tariff"), &S.Tariff, 0, .8, .01, Pc, TEXT("Cheaper imports for the state, sour neighbours, smaller exports.")); Dial(TEXT("Wages"), &S.Wage, .3, 2.5, .05, [](double V) { return FString::Printf(TEXT("₥%.2f"), V); }, TEXT("Comes out of the treasury and goes into people."));
	if (K->Has(TEXT("shift"))) Dial(TEXT("Shift"), &S.Shift, 4, 20, 1, [](double V) { return FString::Printf(TEXT("%d hours"), FMath::RoundToInt32(V)); }, TEXT("Longer shifts make more of everything. Over 9, fingers start going missing.")); if (K->Has(TEXT("war"))) Dial(TEXT("Draft"), &S.Draft, 0, 45, 1, Whole, TEXT("Taken out of the workforce whether or not you have barracks.")); if (K->Has(TEXT("press"))) Dial(TEXT("Press freedom"), &S.Press, 0, 100, 5, Whole, TEXT("Free papers persuade less and complain more."));
}

void SFFDesk::Goods(TSharedRef<SVerticalBox> P)
{
	Head(P, TEXT("National store")); Para(P, TEXT("Belts into a Depot or the Ministry fill it. A Harbour sells what reaches it and lands what you order here.")); auto Cols = [](TSharedRef<SWidget> A, TSharedRef<SWidget> B, TSharedRef<SWidget> C, TSharedRef<SWidget> D, TSharedRef<SWidget> E) { auto Fix = [](float W, TSharedRef<SWidget> Q) { return SNew(SBox).WidthOverride(W).HAlign(HAlign_Right).VAlign(VAlign_Center) [ Q ]; }; return SNew(SHorizontalBox) + SHorizontalBox::Slot().FillWidth(1).VAlign(VAlign_Center) [ A ] + SHorizontalBox::Slot().AutoWidth() [ Fix(44, B) ] + SHorizontalBox::Slot().AutoWidth() [ Fix(68, C) ] + SHorizontalBox::Slot().AutoWidth() [ Fix(46, D) ] + SHorizontalBox::Slot().AutoWidth() [ Fix(94, E) ]; };
	auto Sm = [](const TCHAR* S) { return Line(S, Type(12), Soft); }; P->AddSlot().AutoHeight().Padding(0, 0, 0, 3) [ Cols(Sm(TEXT("")), Sm(TEXT("Held")), Sm(TEXT("Price")), Sm(TEXT("Sold")), Sm(TEXT("Buy a day"))) ];
	for (int32 G = 0; G < GOODS; G++) { if (G == Warhead) continue; auto Num = [](TFunction<FString()> F) { return SNew(STextBlock).Font(Type(14, true)).ColorAndOpacity(Ink).Text_Lambda([F] { return Tt(F()); }); }; P->AddSlot().AutoHeight().Padding(0, 1) [ Cols(Line(UTF8_TO_TCHAR(Good(G).Name), Serif(15), Ink), Num([this, G] { return Many(FMath::FloorToDouble(K->S.Store[G])); }), Num([this, G] { const double V = K->S.Price[G] * K->S.Infl / 100; return FString(TEXT("₥")) + (V < 100 ? FString::Printf(TEXT("%.1f"), V) : Many(V)); }), Num([this, G] { return Many(K->S.Sold[G]); }), SNew(SHorizontalBox) + SHorizontalBox::Slot().AutoWidth() [ Push(TEXT("−"), 0, [this, G] { K->S.Orders[G] = FMath::Max(0., K->S.Orders[G] - 4); K->Sound(TEXT("tick"), .4f); }, 13, false, FMargin(7, 1)) ] + SHorizontalBox::Slot().AutoWidth().VAlign(VAlign_Center) [ SNew(SBox).WidthOverride(34).HAlign(HAlign_Center) [ Num([this, G] { return Many(K->S.Orders[G]); }) ] ] + SHorizontalBox::Slot().AutoWidth() [ Push(TEXT("+"), 0, [this, G] { K->S.Orders[G] += 4; K->Sound(TEXT("tick"), .4f); }, 13, false, FMargin(7, 1)) ]) ]; }
	if (!K->S.Cos.empty()) { Head(P, TEXT("Companies"), 17); for (const FCo& Q : K->S.Cos) Para(P, FString::Printf(TEXT("%s: %s, ₥%d each. %s"), *Tx(Q.Name), *Tx(Q.Product), int32(Q.Price), Q.Dead ? TEXT("Disgraced.") : *FString::Printf(TEXT("%d sold."), int32(Q.Made)))); }
}

void SFFDesk::World(TSharedRef<SVerticalBox> P)
{
	Head(P, TEXT("Everyone else")); Live(P, [this] { return FString::Printf(TEXT("World tension %d of 100. Warheads in the store: %d."), int32(K->S.Tension), int32(K->S.Store[Warhead])); }); bool bSilo = false; for (const auto& B : K->S.Bs) bSilo |= B->T == Silo;
	for (int32 I = 0; I < int32(K->S.Nations.size()); I++)
	{
		const FNation& Nt = K->S.Nations[I]; FString T = Tx(Nt.Name); T[0] = FChar::ToUpper(T[0]); Head(P, T + (Nt.War ? TEXT(", at war with you") : Nt.Embargo ? TEXT(", embargo") : TEXT("")), 17); if (Nt.Ash) { Para(P, TEXT("Gone. There is a warm wind from that direction.")); continue; }
		Live(P, [this, I] { const FNation& Q = K->S.Nations[I]; return FString::Printf(TEXT("%s %s: %s. Opinion of you %d. Army %s. %s Pays extra for %s."), *Tx(Q.Title), *Tx(Q.Leader), *Tx(Q.Persona), int32(Q.Rel), *Many(Q.Army), Q.Nukes ? *FString::Printf(TEXT("%d warheads."), Q.Nukes) : TEXT("No warheads, they say."), *FString(UTF8_TO_TCHAR(Good(Q.Want).Name)).ToLower()); }); P->AddSlot().AutoHeight().Padding(0, 0, 0, 6) [ Meter([this, I] { return float((K->S.Nations[I].Rel + 100) / 200); }, PW) ]; if (Nt.War) Live(P, [this, I] { return FString::Printf(TEXT("The front is %d%% yours."), int32(K->S.Nations[I].Front)); });
		TArray<TSharedRef<SWidget>> B; B.Add(Push(TEXT("Telephone"), 0, [this, I] { K->Ring(I); })); if (!Nt.War && K->Has(TEXT("war"))) B.Add(Push(TEXT("Declare war"), 0, [this, I] { K->Declare(I); })); if (K->S.Store[Warhead] > 0 && bSilo) B.Add(Push(TEXT("Launch"), 1, [this, I] { if (K->On) K->On->Launch(I); })); Row(P, B);
	}
}

void SFFDesk::Senate(TSharedRef<SVerticalBox> P)
{
	auto& S = K->S; int32 Zz = 0; for (const FSeat& Q : S.Seats) Zz += Q.Zz; Head(P, S.bDissolved ? TEXT("The Senate is dissolved") : TEXT("The Senate")); Para(P, S.bDissolved ? FString(TEXT("Forty-eight people were sent home. Most had nowhere to go. You rule by decree, and belief leaks away.")) : FString::Printf(TEXT("Forty-eight seats, %d of them occupied by somebody who has died. The dead abstain."), Zz)); static const TCHAR* const Names[] = {TEXT("Workers"), TEXT("Owners"), TEXT("Officers"), TEXT("The Faithful"), TEXT("Writers")};
	for (int32 I = 0; I < FACS; I++) { P->AddSlot().AutoHeight() [ SNew(SHorizontalBox) + SHorizontalBox::Slot().FillWidth(1) [ Line(Names[I], Serif(15), Ink) ] + SHorizontalBox::Slot().AutoWidth() [ SNew(STextBlock).Font(Type(14, true)).ColorAndOpacity(Ink).Text_Lambda([this, I] { return Tt(FString::FromInt(int32(K->S.Fac[I]))); }) ] ]; P->AddSlot().AutoHeight().Padding(0, 2, 0, 7) [ Meter([this, I] { return float((K->S.Fac[I] + 100) / 200); }, PW) ]; }
	Head(P, TEXT("Write a law"), 17); Para(P, TEXT("Plain words. It will be taken literally.")); static const FEditableTextBoxStyle Bx = [] { FEditableTextBoxStyle Q = FCoreStyle::Get().GetWidgetStyle<FEditableTextBoxStyle>("NormalEditableTextBox"); const FSlateColorBrush W(FLinearColor(1, 1, 1, .5f)); return Q.SetBackgroundImageNormal(W).SetBackgroundImageHovered(W).SetBackgroundImageFocused(FSlateColorBrush(FLinearColor(1, 1, 1, .8f))).SetBackgroundImageReadOnly(W).SetForegroundColor(Ink).SetFocusedForegroundColor(Ink).SetPadding(8); }();
	P->AddSlot().AutoHeight().Padding(0, 0, 0, 8) [ SNew(SBox).HeightOverride(86).WidthOverride(PW) [ SNew(SMultiLineEditableTextBox).Style(&Bx).Font(Type(16)).AutoWrapText(true).IsReadOnly(bReading).HintText(Tt(TEXT("Nobody may die on a Thursday."))).Text(Tt(Law)).OnTextChanged_Lambda([this](const FText& T) { FFMind::Ready(); Law = T.ToString().Left(400); }) ] ];
	auto Pass = [this](bool bSkip) { const FString T = Law.TrimStartAndEnd(); if (T.IsEmpty()) { K->Tip = TEXT("Write something first."); K->TipT = 2.4f; return; } bReading = true; FSlateApplication::Get().SetAllUserFocusToGameViewport(); K->Legislate(T, bSkip, [W = TWeakPtr<SFFDesk>(SharedThis(this))] { if (const TSharedPtr<SFFDesk> D = W.Pin()) { D->bReading = false; D->Law.Reset(); } }); };
	if (bReading) Para(P, TEXT("The clerks are reading it aloud…"), Blood); else { TArray<TSharedRef<SWidget>> B; B.Add(Push(S.bDissolved ? TEXT("Decree it") : TEXT("Put it to a vote"), 1, [Pass] { Pass(false); })); if (!S.bDissolved) B.Add(Push(TEXT("Skip the vote"), 0, [Pass] { Pass(true); })); Row(P, B); }
	if (!S.Laws.empty()) Head(P, TEXT("In force"), 17); for (int32 I = 0; I < int32(S.Laws.size()); I++) { Para(P, Tx(S.Laws[I].Name) + TEXT(". ") + Tx(S.Laws[I].Text)); Row(P, {Push(TEXT("Repeal"), 0, [this, I] { auto& Q = K->S; if (I < int32(Q.Laws.size())) { Q.Laws.erase(Q.Laws.begin() + I); Q.Belief = FMath::Max(0., Q.Belief - 1); K->Fresh++; } })}); } if (!S.bDissolved) { Head(P, TEXT("Other"), 17); Row(P, {Push(TEXT("Dissolve the Senate"), 0, [this] { K->Dissolve(); })}); }
}

void SFFDesk::People(TSharedRef<SVerticalBox> P)
{
	auto& S = K->S; int32 Up = 0, Been = 0; TArray<int32> L; for (int32 I = 0; I < int32(S.People.size()); I++) { L.Add(I); Up += S.People[I].Alive; Been += S.People[I].Been > 0; } L.StableSort([&S](int32 A, int32 B) { const FPerson &X = S.People[A], &Y = S.People[B]; return X.Alive != Y.Alive ? X.Alive : X.Awake > Y.Awake; }); Head(P, TEXT("The register")); Para(P, FString::Printf(TEXT("%d people with names%s. You have been %d of them."), Up, S.Dead ? *FString::Printf(TEXT(", %d crossed out"), S.Dead) : TEXT(""), Been));
	for (int32 I : L) { const FPerson& Q = S.People[I]; FString Kn; int32 Num = 0; for (const FKin& X : Q.Kin) for (const FPerson& Y : S.People) if (Y.Id == X.Id && Num < 2) { Kn += (Num++ ? TEXT(", ") : TEXT("")) + Tx(X.Rel) + TEXT(" ") + Tx(Y.First) + (Y.Alive ? TEXT("") : TEXT(" (dead)")); } P->AddSlot().AutoHeight().Padding(0, 5, 0, 0) [ SNew(STextBlock).Text(Tt(FString::Printf(TEXT("%s, %d, %s"), *Tx(Q.Name), Q.Age, *Tx(Q.Job)))).Font(Serif(16, true)).ColorAndOpacity(Q.Alive ? Ink : Soft).StrikeBrush(Q.Alive ? nullptr : Flat()) ]; Para(P, Q.Alive ? FString::Printf(TEXT("Wants %s.%s %s"), *Tx(Q.Want), Kn.Len() ? *FString::Printf(TEXT(" Has %s."), *Kn) : TEXT(""), *Tx(Q.Note)) : FString::Printf(TEXT("Day %d. %s."), Q.Day, *Tx(Q.How)), Soft); }
}

// ---------------------------------------------------------------- in front of everything else
// the answers on the card that lies there now, and a real click on one of them by the road a real one takes: whatever lies on top gets it (-FFHands)
static TArray<TWeakPtr<SWidget>> Answers; static TFunction<void()> OwnWay;
// its number is a key, for the last one too, the answer one writes oneself: 5 stood on the clock's card and did nothing (12-29)
void FFKeyWay(FFFCountry& K, int32 I) { if (!K.Table) return; if (I < K.Table->Ways.Num()) K.Choose(I); else if (I == K.Table->Ways.Num() && K.Table->Write && OwnWay) OwnWay(); }
bool FFClickWay(int32 I)
{
	const TSharedPtr<SWidget> S = Answers.IsValidIndex(I) ? Answers[I].Pin() : nullptr; if (!S.IsValid()) return false;
#if !UE_BUILD_SHIPPING
	if (FFHandAt.X >= 0) { StaticCastSharedPtr<SButton>(S)->SimulateClick(); return true; } // while the film has a hand, no mouse reaches the answers; the finished kind makes no films and has no such click
#endif
	// moved there, pressed, let go, by the road the Mac's own events take: whoever holds the mouse gets it first, and Unreal's button wants the pointer over it before it counts. Handed to the button without the way there, a click did nothing, and that proved nothing (12-29, 8:37 AM)
	const FGeometry G = S->GetTickSpaceGeometry(); const FVector2D P = FVector2D(G.LocalToAbsolute(G.GetLocalSize() * .5)); FSlateApplication& Ap = FSlateApplication::Get(); UE_LOG(LogTemp, Display, TEXT("541| clicks answer %d at %.0f %.0f (%.0f wide)%s"), I + 1, P.X, P.Y, G.GetLocalSize().X, Ap.HasAnyMouseCaptor() ? TEXT(", while something else holds the mouse") : TEXT(""));
	Ap.ProcessMouseMoveEvent(FPointerEvent(0, P, P - FVector2D(4, 0), TSet<::FKey>(), EKeys::Invalid, 0, FModifierKeysState())); Ap.ProcessMouseButtonDownEvent(nullptr, FPointerEvent(0, P, P, TSet<::FKey>{EKeys::LeftMouseButton}, EKeys::LeftMouseButton, 0, FModifierKeysState())); Ap.ProcessMouseButtonUpEvent(FPointerEvent(0, P, P, TSet<::FKey>(), EKeys::LeftMouseButton, 0, FModifierKeysState())); return true;
}
// -FFByKey: the last answer by its number, by the road a real key takes: whoever has the keyboard gets it first
void FFTapWay(int32 I) { static const TCHAR* const Nm[] = {TEXT("One"), TEXT("Two"), TEXT("Three"), TEXT("Four"), TEXT("Five")}; if (I < 0 || I > 4) return; const FKeyEvent E(::FKey(Nm[I]), FModifierKeysState(), 0, false, TCHAR('1' + I), 0); FSlateApplication& Ap = FSlateApplication::Get(); Ap.ProcessKeyDownEvent(E); Ap.ProcessKeyUpEvent(E); }
TSharedRef<SWidget> SFFDesk::MakeFront()
{
	Answers.Reset(); OwnWay = nullptr;
	const FFFTable& T = *K->Table; constexpr float W = 640; TSharedRef<SVerticalBox> V = SNew(SVerticalBox); FString Top = T.Title; if (Top.Len()) Top[0] = FChar::ToUpper(Top[0]); V->AddSlot().AutoHeight() [ Line(Top, Serif(29, true), Ink, W) ]; if (T.From.Len()) V->AddSlot().AutoHeight().Padding(0, 3, 0, 4) [ SNew(STextBlock).Text(Tt(T.From)).Font(FFFace(TEXT("Besley-Italic.ttf"), 12)).ColorAndOpacity(Soft) ]; if (T.Body.Len()) V->AddSlot().AutoHeight().Padding(0, 7, 0, 12) [ Line(T.Body, Serif(19), Ink, W) ];
	if (T.Lamps.Num()) { TSharedRef<SUniformGridPanel> Gr = SNew(SUniformGridPanel).SlotPadding(FMargin(3)); for (int32 I = 0; I < T.Lamps.Num(); I++) { const FLinearColor C = T.Lamps[I] > 0 ? Hue(TEXT("3f7a4a")) : T.Lamps[I] == 0 ? Blood : Hue(TEXT("8d9a8c")); Gr->AddSlot(I % 12, I / 12) [ SNew(SBox).HeightOverride(20).WidthOverride(46) [ SNew(SBorder).BorderImage(Flat()).BorderBackgroundColor_Lambda([this, I, C] { return FSlateColor(K->Table && K->Table->LampT > .3f + I * .035f ? C : Hue(TEXT("1b2430"), .14f)); }) ] ]; } V->AddSlot().AutoHeight().Padding(0, 4, 0, 8) [ Gr ]; }
	auto Read = [this] { return K->Table && K->Table->LampT > (K->Table->Lamps.Num() ? .6f + K->Table->Lamps.Num() * .035f : 0); }; if (T.Foot.Len()) V->AddSlot().AutoHeight().Padding(0, 0, 0, 10) [ SNew(STextBlock).Text(Tt(T.Foot)).Font(Serif(19, true)).ColorAndOpacity(Ink).WrapTextAt(W).Visibility_Lambda([Read] { return Read() ? EVisibility::HitTestInvisible : EVisibility::Hidden; }) ];
	TSharedRef<SVerticalBox> Ways = SNew(SVerticalBox).Visibility_Lambda([Read] { return Read() ? EVisibility::SelfHitTestInvisible : EVisibility::Hidden; });
	auto Way = [this, &Ways](int32 Nt, const FString& A, const FString& B, bool bOff, TFunction<void()> Do) { TSharedPtr<SButton> Bt; TSharedRef<TWeakPtr<SButton>> Own = MakeShared<TWeakPtr<SButton>>();
		// lit is what lies under the film's hand, if there is one: the real mouse stands still in the middle of a film, and the first answer was red under it whatever he chose (12-28, 10:28 PM)
		auto Lit = [this, Own, bOff] { const TSharedPtr<SButton> Q = Own->Pin(); if (!Q || bOff) return false; if (FFHandAt.X < 0) return Q->IsHovered(); const FGeometry All = GetTickSpaceGeometry(), G = Q->GetTickSpaceGeometry(); const FVector2f P = G.AbsoluteToLocal(All.LocalToAbsolute(FVector2f(FFHandAt * FVector2D(All.GetLocalSize())))), Z(G.GetLocalSize()); return P.X >= 0 && P.Y >= 0 && P.X <= Z.X && P.Y <= Z.Y; };
		auto Says = [Lit, bOff](const FString& T_, float Px, bool bBold, FLinearColor C) { TSharedRef<STextBlock> L = Line(T_, Serif(Px, bBold), C, W - 60); L->SetColorAndOpacity(TAttribute<FSlateColor>::CreateLambda([Lit, C] { return FSlateColor(Lit() ? Bone : C); })); if (bBold && bOff) L->SetStrikeBrush(Flat()); return L; };
		Ways->AddSlot().AutoHeight() [ SNew(SVerticalBox) + SVerticalBox::Slot().AutoHeight() [ SNew(SBox).HeightOverride(1) [ SNew(SBorder).BorderImage(Flat()).BorderBackgroundColor(Hue(TEXT("1b2430"), .28f)) ] ] + SVerticalBox::Slot().AutoHeight() [ SNew(SBorder).BorderImage(Flat()).Padding(0).BorderBackgroundColor_Lambda([Lit] { return FSlateColor(FFHandAt.X >= 0 && Lit() ? Hue(TEXT("b02a1c"), .82f) : Clear); }) [ SAssignNew(Bt, SButton).Visibility_Lambda([bOff] { return bOff || FFHandAt.X >= 0 ? EVisibility::HitTestInvisible : EVisibility::Visible; /* and what is written on it too: a mouse on the words is a mouse on the button (12-28, 11:05 PM: two answers were red) */ }).ButtonStyle(&Skin(2)).IsFocusable(false) /* one that cannot be taken only lies out of reach: switched off it was grey on grey, and why it cannot be taken is the point of it (12-28, 11:09 PM) */ .ContentPadding(FMargin(10, 9)).Cursor(EMouseCursor::Hand).OnClicked_Lambda([Do] { Do(); return FReply::Handled(); }) [ SNew(SHorizontalBox) + SHorizontalBox::Slot().AutoWidth().Padding(0, 1, 14, 0) [ Line(FString::FromInt(Nt), Type(18, true), bOff ? Soft : Blood) ] + SHorizontalBox::Slot().FillWidth(1) [ SNew(SVerticalBox) + SVerticalBox::Slot().AutoHeight() [ Says(A, 18, true, bOff ? Soft : Ink) ] + SVerticalBox::Slot().AutoHeight() [ B.Len() ? TSharedRef<SWidget>(Says(B, 15, false, Soft)) : SNullWidget::NullWidget ] ] ] ] ] ]; *Own = Bt; if (!bOff) Answers.Add(Bt); };
	for (int32 I = 0; I < T.Ways.Num(); I++) Way(I + 1, T.Ways[I].T, T.Ways[I].S, T.Ways[I].bOff, [this, I] { K->Choose(I); });
	if (T.Write)
	{
		FFMind::Ready();
		static const FEditableTextBoxStyle Bx = [] { FEditableTextBoxStyle Q = FCoreStyle::Get().GetWidgetStyle<FEditableTextBoxStyle>("NormalEditableTextBox"); const FSlateColorBrush W_(FLinearColor(1, 1, 1, .5f)); return Q.SetBackgroundImageNormal(W_).SetBackgroundImageHovered(W_).SetBackgroundImageFocused(FSlateColorBrush(FLinearColor(1, 1, 1, .8f))).SetBackgroundImageReadOnly(W_).SetForegroundColor(Ink).SetFocusedForegroundColor(Ink).SetPadding(8); }(); TSharedPtr<SMultiLineEditableTextBox> In_; TSharedRef<SVerticalBox> Own = SNew(SVerticalBox).Visibility(EVisibility::Collapsed) + SVerticalBox::Slot().AutoHeight().Padding(0, 8) [ SNew(SBox).HeightOverride(84) [ SAssignNew(In_, SMultiLineEditableTextBox).Style(&Bx).Font(Type(17)).AutoWrapText(true).HintText(Tt(T.Blank)).ModiferKeyForNewLine(EModifierKey::Shift).OnTextCommitted_Lambda([this](const FText& X, ETextCommit::Type C) { const FString Q = X.ToString().TrimStartAndEnd(); if (C == ETextCommit::OnEnter && Q.Len()) { FSlateApplication::Get().SetAllUserFocusToGameViewport(); K->Answer(Q); } }) ] ]; const TWeakPtr<SMultiLineEditableTextBox> Wk = In_; Own->AddSlot().AutoHeight().HAlign(HAlign_Left) [ Push(T.Send, 1, [this, Wk] { if (const auto E = Wk.Pin()) { const FString Q = E->GetText().ToString().TrimStartAndEnd(); if (Q.Len()) { FSlateApplication::Get().SetAllUserFocusToGameViewport(); K->Answer(Q); } } }) ];
		OwnWay = [Ow = TWeakPtr<SWidget>(Own), Wk] { if (const auto Q = Ow.Pin()) Q->SetVisibility(EVisibility::SelfHitTestInvisible); if (const auto E = Wk.Pin()) FSlateApplication::Get().SetKeyboardFocus(E, EFocusCause::SetDirectly); };
		Way(T.Ways.Num() + 1, T.Own, T.OwnS, false, [Own, Wk] { Own->SetVisibility(EVisibility::SelfHitTestInvisible); if (const auto E = Wk.Pin()) FSlateApplication::Get().SetKeyboardFocus(E, EFocusCause::SetDirectly); }); Ways->AddSlot().AutoHeight() [ Own ];
	}
	V->AddSlot().AutoHeight() [ Ways ]; if (T.Secs > 0) V->AddSlot().AutoHeight().Padding(0, 12, 0, 0) [ SNew(SBox).HeightOverride(3).HAlign(HAlign_Left) [ SNew(SBox).WidthOverride_Lambda([this, All = T.Secs] { return FOptionalSize(K->Table ? 640 * FMath::Clamp(K->Table->Secs / All, 0.f, 1.f) : 0); }) [ SNew(SBorder).BorderImage(Flat()).BorderBackgroundColor(Blood) ] ] ];
	return SNew(SBorder).BorderImage(Flat()).BorderBackgroundColor(FLinearColor(0, 0, 0, .35f)).HAlign(HAlign_Center).VAlign(VAlign_Center).OnMouseButtonDown_Lambda([](const FGeometry&, const FPointerEvent&) { return FReply::Handled(); }) [ SNew(SBox).WidthOverride(W + 84).MaxDesiredHeight(780).RenderTransformPivot(FVector2D(.5, .5)).RenderTransform(FSlateRenderTransform(FQuat2D(FMath::DegreesToRadians(-.4f)))) [ SNew(SFFPaper).Pad(FMargin(54, 26, 30, 26)) [ SNew(SScrollBox) + SScrollBox::Slot() [ V ] ] ] ];
}

// the good telephone
TSharedRef<SWidget> SFFDesk::MakeCall()
{
	const FFFCountry::FCall& Q = *K->Call; const FNation& Nt = K->S.Nations[Q.Nt]; constexpr float W = 640; TSharedRef<SVerticalBox> V = SNew(SVerticalBox), L = SNew(SVerticalBox); V->AddSlot().AutoHeight() [ Line(FString::Printf(TEXT("%s %s of %s"), *Tx(Nt.Title), *Tx(Nt.Leader), *Tx(Nt.Name)), Serif(26, true), Ink, W) ]; V->AddSlot().AutoHeight().Padding(0, 2, 0, 10) [ SNew(STextBlock).Text(Tt(Tx(Nt.Persona))).Font(FFFace(TEXT("Besley-Italic.ttf"), 12)).ColorAndOpacity(Soft).WrapTextAt(W) ];
	for (const auto& X : Q.L) L->AddSlot().AutoHeight().Padding(X.Key ? 60 : 0, 0, 0, 9) [ Line(X.Value, Serif(18, false), X.Key ? Hue(TEXT("27406b")) : Ink, W - 60) ]; if (Q.bWait) L->AddSlot().AutoHeight() [ Line(TEXT("(breathing)"), FFFace(TEXT("Besley-Italic.ttf"), 13), Soft) ]; TSharedRef<SScrollBox> Sc = SNew(SScrollBox) + SScrollBox::Slot() [ L ]; Sc->ScrollToEnd(); V->AddSlot().AutoHeight() [ SNew(SBox).MaxDesiredHeight(330) [ Sc ] ];
	if (!Q.bOver && !Q.bWait)
	{
		FFMind::Ready();
		TArray<FString> Quick = {FString::Printf(TEXT("We have %s to sell."), *FString(UTF8_TO_TCHAR(Good(Nt.Want).Name)).ToLower()), Nt.War ? FString(TEXT("I want peace.")) : FString(TEXT("Let us be friends.")), FString(TEXT("I know what you did."))}; TSharedRef<SWrapBox> R = SNew(SWrapBox).PreferredSize(W).InnerSlotPadding(FVector2D(6, 6)); for (const FString& S : Quick) R->AddSlot() [ Push(S, 0, [this, S] { K->Speak(S); }) ]; V->AddSlot().AutoHeight().Padding(0, 8) [ R ];
		static const FEditableTextBoxStyle Bx = [] { FEditableTextBoxStyle E = FCoreStyle::Get().GetWidgetStyle<FEditableTextBoxStyle>("NormalEditableTextBox"); const FSlateColorBrush W_(FLinearColor(1, 1, 1, .5f)); return E.SetBackgroundImageNormal(W_).SetBackgroundImageHovered(W_).SetBackgroundImageFocused(FSlateColorBrush(FLinearColor(1, 1, 1, .8f))).SetBackgroundImageReadOnly(W_).SetForegroundColor(Ink).SetFocusedForegroundColor(Ink).SetPadding(8); }(); TSharedPtr<SMultiLineEditableTextBox> In_; V->AddSlot().AutoHeight() [ SNew(SBox).HeightOverride(64) [ SAssignNew(In_, SMultiLineEditableTextBox).Style(&Bx).Font(Type(17)).AutoWrapText(true).HintText(Tt(TEXT("Say anything. They will remember it."))).ModiferKeyForNewLine(EModifierKey::Shift).OnTextCommitted_Lambda([this](const FText& T, ETextCommit::Type C) { if (C == ETextCommit::OnEnter && T.ToString().TrimStartAndEnd().Len()) K->Speak(T.ToString().TrimStartAndEnd()); }) ] ]; const TWeakPtr<SMultiLineEditableTextBox> Wk = In_; RegisterActiveTimer(.05f, FWidgetActiveTimerDelegate::CreateLambda([Wk](double, float) { if (const auto E = Wk.Pin()) FSlateApplication::Get().SetKeyboardFocus(E, EFocusCause::SetDirectly); return EActiveTimerReturnType::Stop; }));
		V->AddSlot().AutoHeight().Padding(0, 9, 0, 0) [ SNew(SHorizontalBox) + SHorizontalBox::Slot().AutoWidth().Padding(0, 0, 6, 0) [ Push(TEXT("Say it"), 1, [this, Wk] { if (const auto E = Wk.Pin()) { const FString T = E->GetText().ToString().TrimStartAndEnd(); if (T.Len()) K->Speak(T); } }) ] + SHorizontalBox::Slot().AutoWidth() [ Push(TEXT("Hang up"), 0, [this] { K->HangUp(); }) ] ];
	}
	else V->AddSlot().AutoHeight().Padding(0, 9, 0, 0).HAlign(HAlign_Left) [ Push(TEXT("Hang up"), 0, [this] { K->HangUp(); }) ];
	return SNew(SBorder).BorderImage(Flat()).BorderBackgroundColor(FLinearColor(0, 0, 0, .35f)).HAlign(HAlign_Center).VAlign(VAlign_Center).OnMouseButtonDown_Lambda([](const FGeometry&, const FPointerEvent&) { return FReply::Handled(); }) [ SNew(SBox).WidthOverride(W + 84) [ SNew(SFFPaper).Pad(FMargin(54, 24, 30, 24)) [ V ] ] ];
}

// ---------------------------------------------------------------- what any of it does
void FFFCountry::Sound(const TCHAR* Nt, float V) { if (On) On->Sfx(Nt, V); }
void FFFCountry::Choose(int32 I) { if (!Table || !Table->Ways.IsValidIndex(I) || Table->Ways[I].bOff) return; const auto Then = Table->Then; Table.Reset(); TableId++; Fresh++; if (Then) Then(I); }
void FFFCountry::Answer(const FString& T) { if (!Table) return; const auto Do = Table->Write; Table.Reset(); TableId++; Fresh++; if (Do) Do(T); }
void FFFCountry::Ring(int32 I) { if (Busy()) return; Sound(TEXT("phone")); FCall Q; Q.Nt = I; Q.L.Emplace(false, FFTalk::Hello(S, I)); Call = Q; CallId++; }
void FFFCountry::HangUp() { Call.Reset(); CallId++; Fresh++; FSlateApplication::Get().SetAllUserFocusToGameViewport(); }
void FFFCountry::Speak(const FString& T)
{
	if (!Call || Call->bWait || Call->bOver) return; const TArray<TPair<bool, FString>> Before = Call->L; Call->L.Emplace(true, T); Call->bWait = true; CallId++; const int32 Nt = Call->Nt; const TWeakPtr<FFFCountry> Me = On ? On->Cn : TSharedPtr<FFFCountry>();
	FFTalk::Envoy(S, Nt, Before, T, [Me, Nt](FFFReply R) { const TSharedPtr<FFFCountry> C = Me.Pin(); if (!C) return; FNation& Q = C->S.Nations[Nt]; C->S.Fx(R.Fx); if (R.Memory.Len()) Q.Mem.push_back(Ut(R.Memory)); if (R.Act == TEXT("war") && !Q.War) C->Fight(Nt); if (R.Act == TEXT("peace") && Q.War) { Q.War = false; Q.Front = 50; Q.Rel = FMath::Max(Q.Rel, -20.); C->Slip(FString::Printf(TEXT("Peace with %s. Both sides say they won."), *Tx(Q.Name))); C->S.Log.push_back("Peace with " + Q.Name + "."); } if (R.Act == TEXT("embargo")) Q.Embargo = true; if (R.Act == TEXT("trade")) { Q.Embargo = false; Q.Rel = FMath::Min(100., Q.Rel + 4); } if (C->Call && C->Call->Nt == Nt) { C->Call->L.Emplace(false, R.Say); C->Call->bWait = false; C->Call->bOver = R.bEnd; C->CallId++; } C->Fresh++; if (R.Act == TEXT("launch") && Q.Nukes > 0 && C->On) { C->HangUp(); C->On->Incoming(Nt); } });
}
void FFFCountry::Declare(int32 I) { if (Busy()) return; const FNation& Nt = S.Nations[I]; FFFTable T; T.Title = FString::Printf(TEXT("War with %s"), *Tx(Nt.Name)); T.Body = FString::Printf(TEXT("%s %s has %s soldiers. You have %s. The people who will do it are having their breakfast."), *Tx(Nt.Title), *Tx(Nt.Leader), *Many(Nt.Army), *Many(S.Army)); T.Ways = {{TEXT("Declare it"), TEXT("They will be told after breakfast.")}, {TEXT("Do not"), TEXT("Nobody will ever know you thought about it.")}}; T.Then = [this, I](int32 Q) { if (!Q) Fight(I); }; Ask(MoveTemp(T)); }
void FFFCountry::Fight(int32 I) { FNation& Nt = S.Nations[I]; Nt.War = true; Nt.Front = 50; Nt.Rel = FMath::Min(Nt.Rel, -60.); S.Tension = FMath::Min(100., S.Tension + 14); S.Log.push_back("War with " + Nt.Name + "."); Slip(FString::Printf(TEXT("You are at war with %s. Somebody has already written a song about it."), *Tx(Nt.Name)), 1); Sound(TEXT("siren"), .5f); Fresh++; }
void FFFCountry::Dissolve() { if (Busy()) return; FFFTable T; T.Title = TEXT("Send the Senate home?"); T.Body = TEXT("Laws will pass the moment you write them. The Writers, the Faithful and several history books will object."); T.Ways = {{TEXT("Send them home"), FString()}, {TEXT("Leave them where they are"), FString()}}; T.Then = [this](int32 Q) { if (Q) return; S.bDissolved = true; S.Fx({{"writers", -26}, {"faithful", -12}, {"belief", -10}, {"officers", 10}, {"unrest", 8}}); S.Log.push_back("The Senate was dissolved."); Fresh++; }; Ask(MoveTemp(T)); }
void FFFCountry::Legislate(const FString& T, bool bSkip, TFunction<void()> Done)
{
	const TWeakPtr<FFFCountry> Me = On ? On->Cn : TSharedPtr<FFFCountry>(); FFTalk::Law(S, T, [Me, T, bSkip, Done](FFFLaw L)
	{
		const TSharedPtr<FFFCountry> C = Me.Pin(); if (Done) Done(); if (!C) return; FKingdom& Q = C->S; const bool bFree = Q.bDissolved || bSkip; FVote V; if (!bFree) V = Q.Vote(L.Lean); const bool bOk = bFree || V.Pass; std::vector<FSaid> Said;
		if (bOk) { if (bFree) Q.Fx({{"belief", -3}, {"unrest", 3}}); Said = Q.Fx(L.Fx); FLaw Nt; Nt.Name = Ut(L.Name); Nt.Text = Ut(L.Reading); Nt.Daily = L.Daily; Nt.Day = Q.Day; Q.Laws.push_back(Nt); if (L.Later) { FLater F = *L.Later; F.Day += Q.Day; Q.Later.push_back(F); } Q.Log.push_back("New law: " + Nt.Name + "."); } else Q.Log.push_back("The Senate voted down “" + Ut(L.Name) + "”.");
		FFFTable B; B.Title = L.Name; B.Body = L.Reading; B.Foot = bFree ? FString(TEXT("Nobody was asked.")) : FString::Printf(TEXT("%d for, %d against, %d dead. %s"), V.A, V.N, V.Z, bOk ? TEXT("It passes.") : TEXT("It fails.")); for (int R : V.R) B.Lamps.Add(R); B.Ways = {{TEXT("Go on"), FString()}}; const TWeakPtr<FFFCountry> Again = C; B.Then = [Again, L, Said, bOk](int32) { const TSharedPtr<FFFCountry> D = Again.Pin(); if (!D || !bOk) return; for (int32 I = 0; I < int32(D->S.Nations.size()); I++) { FNation& Nt = D->S.Nations[I]; const FString Nm = Tx(Nt.Name); if (L.War.Len() && Nm.Equals(L.War, ESearchCase::IgnoreCase) && !Nt.War) D->Fight(I); if (L.Peace.Len() && Nm.Equals(L.Peace, ESearchCase::IgnoreCase)) { Nt.War = false; Nt.Front = 50; } if (L.Embargo.Len() && Nm.Equals(L.Embargo, ESearchCase::IgnoreCase)) Nt.Embargo = true; } if (!Said.empty()) D->Slip(Tx(FKingdom::Say(Said)), 1, 14); if (L.After.Len()) D->Slip(L.After, 0, 18); D->Fresh++; };
		C->Sound(bOk ? TEXT("stamp") : TEXT("wrong")); C->Ask(MoveTemp(B)); C->Fresh++;
	});
}

// ---------------------------------------------------------------- the small one in the corner
void SFFNote::Construct(const FArguments& A)
{
	Q = A._Note; SetVisibility(EVisibility::SelfHitTestInvisible); ChildSlot [ SNew(SDPIScaler).Visibility(EVisibility::SelfHitTestInvisible).DPIScale_Lambda([this] { const float Tall = GetTickSpaceGeometry().GetLocalSize().Y; return Tall > 100 ? Tall / 900.f : 1.f; }) [ SNew(SOverlay).Visibility(EVisibility::SelfHitTestInvisible) + SOverlay::Slot().HAlign(HAlign_Left).VAlign(VAlign_Top).Padding(22, 26, 0, 0) [ SAssignNew(Page, SBox).WidthOverride(556).Visibility(EVisibility::SelfHitTestInvisible) ] ] ];
}
void SFFNote::Tick(const FGeometry& G, const double Now, const float Dt)
{
	const int32 V = Q->bOn ? Q->Ver : -1; if (V == Had) return; Had = V; if (!Q->bOn) { Page->SetContent(SNullWidget::NullWidget); return; } constexpr float W = 474; TSharedRef<SVerticalBox> B = SNew(SVerticalBox); /* a third larger than it was: in a film of 1080 lines nobody could read it (12-28, 9:58 PM) */ if (Q->Head.Len()) B->AddSlot().AutoHeight().Padding(0, 0, 0, 6) [ Line(Q->Head, Serif(31, true), Ink, W) ]; if (Q->Line.Len()) B->AddSlot().AutoHeight() [ Line(Q->Line, Serif(23), Ink, W) ]; if (Q->Small.Len()) B->AddSlot().AutoHeight().Padding(0, 8, 0, 0) [ Line(Q->Small, Serif(18), Soft, W) ];
	if (Q->Ways.Num()) { TSharedRef<SWrapBox> R = SNew(SWrapBox).PreferredSize(W).InnerSlotPadding(FVector2D(7, 7)); for (int32 I = 0; I < Q->Ways.Num(); I++) R->AddSlot() [ Push(Q->Ways[I], I ? 0 : 1, [Nt = Q, I] { Nt->Did = I; }, Q->Ways.Num() > 2 ? 16 : 19 /* all in one row */) ]; B->AddSlot().AutoHeight().Padding(0, 14, 0, 0) [ R ]; } Page->SetContent(SNew(SFFPaper).Pad(FMargin(50, 17, 20, 18)) [ B ]); SlatePrepass(G.Scale); /* this is called while the glass is being painted, after everything on it was measured: unmeasured, the first picture had the headline printed over its own text (12-28, 10:15 PM) */
}
