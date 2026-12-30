#include "FFHud.h"
#include "FFLives.h"
#include "Misc/App.h"
#include "Misc/Paths.h"
#include "Engine/Font.h"
#include "Fonts/CompositeFont.h"
#include "Styling/CoreStyle.h"
#include "Widgets/Images/SImage.h"
#include "Widgets/Layout/SBox.h"
#include "Widgets/Layout/SDPIScaler.h"
#include "Widgets/SBoxPanel.h"
#include "Widgets/SOverlay.h"
#include "Rendering/DrawElements.h"
#include "Framework/Application/SlateApplication.h"
#include "Widgets/SLeafWidget.h"
#include "Widgets/Text/STextBlock.h"

// a shade with no edges behind words, for when the sky is bright: a hard black line round every letter looked like a subtitle on the television
class SFFSoft : public SLeafWidget
{
public:
	SLATE_BEGIN_ARGS(SFFSoft) {} SLATE_ATTRIBUTE(float, Dark) SLATE_ARGUMENT(FVector2f, Fall) SLATE_END_ARGS()
	void Construct(const FArguments& A) { Dark = A._Dark; Fall = A._Fall; SetVisibility(EVisibility::HitTestInvisible); SetCanTick(false); }
	virtual FVector2D ComputeDesiredSize(float) const override { return FVector2D(1, 1); }
	virtual int32 OnPaint(const FPaintArgs&, const FGeometry& G, const FSlateRect&, FSlateWindowElementList& Out, int32 Layer, const FWidgetStyle&, bool) const override
	{
		const float A0 = FMath::Clamp(Dark.Get(0.f), 0.f, 1.f); const FVector2f Sz(G.GetLocalSize()); if (A0 < .004f || Sz.X < 8 || Sz.Y < 8) return Layer;
		constexpr int32 N = 7; const FVector2f Fl(FMath::Min(Fall.X, Sz.X * .5f), FMath::Min(Fall.Y, Sz.Y * .5f)); auto Side = [](int32 I, float Full, float Edge) { return I < N ? Edge * I / (N - 1) : Full - Edge * (2 * N - 1 - I) / (N - 1); }; auto Deep = [](int32 I) { const float Q = float(I < N ? I : 2 * N - 1 - I) / (N - 1); return Q * Q * (3 - 2 * Q); };
		TArray<FSlateVertex> V; TArray<SlateIndex> I; const FSlateRenderTransform& X = G.GetAccumulatedRenderTransform(); for (int32 r = 0; r < 2 * N; r++) for (int32 c = 0; c < 2 * N; c++) V.Add(FSlateVertex::Make<ESlateVertexRounding::Disabled>(X, FVector2f(Side(c, Sz.X, Fl.X), Side(r, Sz.Y, Fl.Y)), FVector2f(0, 0), FColor(4, 4, 5, uint8(255 * A0 * Deep(c) * Deep(r)))));
		for (int32 r = 0; r < 2 * N - 1; r++) for (int32 c = 0; c < 2 * N - 1; c++) { const SlateIndex K = r * 2 * N + c; for (const SlateIndex O : {0, 1, 2 * N, 2 * N, 1, 2 * N + 1}) I.Add(K + O); }
		FSlateDrawElement::MakeCustomVerts(Out, Layer, FSlateApplication::Get().GetRenderer()->GetResourceHandle(*FCoreStyle::Get().GetBrush("WhiteBrush")), V, I, nullptr, 0, 0); return Layer;
	}
private:
	TAttribute<float> Dark; FVector2f Fall;
};
// Words have to be read off a bright sky too. A box behind them looked like a box (12-28): the picture darkens towards its own edge where they stand, the way it does in a lens, comes quickly and goes slowly
class SFFShade : public SLeafWidget
{
public:
	SLATE_BEGIN_ARGS(SFFShade) {} SLATE_ATTRIBUTE(float, Goal) SLATE_ATTRIBUTE(float, Long) SLATE_ATTRIBUTE(float, Roll) SLATE_ATTRIBUTE(float, Low) SLATE_END_ARGS()
	void Construct(const FArguments& A) { Want[0] = A._Goal; Long = A._Long; Want[1] = A._Roll; Want[2] = A._Low; SetVisibility(EVisibility::HitTestInvisible); SetCanTick(false); }
	virtual FVector2D ComputeDesiredSize(float) const override { return FVector2D(1, 1); }
	virtual int32 OnPaint(const FPaintArgs&, const FGeometry& G, const FSlateRect&, FSlateWindowElementList& Out, int32 Layer, const FWidgetStyle&, bool) const override
	{
		const FVector2f Sz(G.GetLocalSize()); if (Sz.X < 8 || Sz.Y < 8) return Layer; const float Dt = FMath::Min(float(FApp::GetDeltaTime()), .1f); for (int32 k = 0; k < 3; k++) { const float To = FMath::Clamp(Want[k].Get(0.f), 0.f, 1.f); Is[k] += (To - Is[k]) * FMath::Min(1.f, Dt * (To > Is[k] ? 5.f : 1.3f)); }
		TArray<FSlateVertex> V; TArray<SlateIndex> I; const FSlateRenderTransform& X = G.GetAccumulatedRenderTransform();
		if (const float L_ = Long.Get(0.f); L_ > 0) Reach += (L_ - Reach) * (Is[0] < .05f ? 1.f : FMath::Min(1.f, Dt * 5)); /* how far to the right the order runs */ auto Pool = [&](FVector2f C, FVector2f R, float A0, bool bAlong = false) { if (A0 < .004f) return; constexpr int32 N = 20; const int32 B = V.Num(); const FVector2f Lo(bAlong ? 0.f : FMath::Max(0.f, C.X - R.X), FMath::Max(0.f, C.Y - R.Y)), Hi(FMath::Min(Sz.X, C.X + R.X), FMath::Min(Sz.Y, C.Y + R.Y));
			for (int32 r = 0; r <= N; r++) for (int32 c = 0; c <= N; c++) { const FVector2f P(FMath::Lerp(Lo.X, Hi.X, float(c) / N), FMath::Lerp(Lo.Y, Hi.Y, float(r) / N)); const float Q = FMath::Clamp(1 - FVector2f((bAlong ? FMath::Max(0.f, P.X - C.X) : P.X - C.X) / R.X, (P.Y - C.Y) / R.Y).Size(), 0.f, 1.f); V.Add(FSlateVertex::Make<ESlateVertexRounding::Disabled>(X, P, FVector2f(0, 0), FColor(3, 3, 4, uint8(255 * A0 * Q * Q * (3 - 2 * Q))))); }
			for (int32 r = 0; r < N; r++) for (int32 c = 0; c < N; c++) { const SlateIndex K = B + r * (N + 1) + c; for (const SlateIndex O : {0, 1, N + 1, N + 1, 1, N + 2}) I.Add(K + O); } };
		Pool(FVector2f(FMath::Min(Reach, Sz.X * .75f), 0), FVector2f(Sz.X * .5f, Sz.Y * .46f), Is[0], true); /* as dark at the end of the second line as at its beginning, and only then thinner: it ran out onto the bare white sky */ Pool(FVector2f(Sz.X, 0), FVector2f(Sz.X * .46f, Sz.Y * .46f), Is[1]); Pool(FVector2f(Sz.X * .5f, Sz.Y), FVector2f(Sz.X * .84f, Sz.Y * (.42f + FMath::Max(0.f, Is[2] - .58f))), Is[2]);
		if (V.Num()) FSlateDrawElement::MakeCustomVerts(Out, Layer, FSlateApplication::Get().GetRenderer()->GetResourceHandle(*FCoreStyle::Get().GetBrush("WhiteBrush")), V, I, nullptr, 0, 0); return Layer;
	}
private:
	TAttribute<float> Want[3], Long; mutable float Is[3] = {0, 0, 0}, Reach = 0;
};
static TSharedRef<SWidget> FFBehind(TSharedRef<SWidget> In, TAttribute<float> Dark, float X, float Y) { return SNew(SOverlay) + SOverlay::Slot().Padding(FMargin(-X, -Y)) [ SNew(SFFSoft).Dark(Dark).Fall(FVector2f(9999, 9999)) ] + SOverlay::Slot() [ In ]; }

// ours, and for the odd sign ours has not got (what money is called here), one letter cut from Droid Sans Fallback (Apache 2.0)
// a thin dark edge, so that it can be read off a white page as well as a dark room
static FSlateFontInfo FFEdged(FSlateFontInfo F, float A, int32 Px) { F.OutlineSettings.OutlineSize = Px; F.OutlineSettings.OutlineColor = FLinearColor(0, 0, 0, FMath::Clamp(A, 0.f, 1.f) * .26f); return F; }
FSlateFontInfo FFFace(const TCHAR* File, float Size)
{
	static TMap<FString, TSharedPtr<const FCompositeFont>> All; TSharedPtr<const FCompositeFont>& C = All.FindOrAdd(File); if (!C) { TSharedRef<FStandaloneCompositeFont> F = MakeShared<FStandaloneCompositeFont>(NAME_None, FPaths::ProjectContentDir() / TEXT("Fonts") / File, EFontHinting::Default, EFontLoadingPolicy::LazyLoad); F->FallbackTypeface.Typeface.Fonts.Add(FTypefaceEntry(NAME_None, FPaths::ProjectContentDir() / TEXT("Fonts/Sign.ttf"), EFontHinting::Default, EFontLoadingPolicy::LazyLoad)); C = F; }
	// letters painted on a page, a form, a front page: the engine paints none unless the type is held by a font of its own kind, so ours is
	static TMap<FString, UFont*> Held; UFont*& U = Held.FindOrAdd(File); if (!U) { U = NewObject<UFont>(GetTransientPackage(), NAME_None, RF_Transient); U->AddToRoot(); U->FontCacheType = EFontCacheType::Runtime; U->GetMutableInternalCompositeFont() = *C; } return FSlateFontInfo(U, Size);
}

// who has stopped is there to be read in the dark, and when somebody new does; it does not lie across the next one's morning (it did, eight seconds of every life, and nobody could read it: 12-28). What a life counts (shells, votes, men) is the same corner, without the word over it
static bool FFStopped(const TArray<FString>& L) { int32 At = INDEX_NONE; return L.Num() && L[0].FindChar(TEXT(','), At) && L[0].IsValidIndex(At + 2) && FChar::IsDigit(L[0][At + 2]); }
static float FFRolled(const FFFWords& K) { static FString Was; static double T0 = 0; const FString Now = FString::Join(K.Roll, TEXT("|")); const double T = FPlatformTime::Seconds(); if (Now != Was) { Was = Now; T0 = T; } if (FMath::Max3(K.Black, K.Cut, K.Shut) > .5f) { T0 = FFStopped(K.Roll) ? T - 7.2 : T; return 1; } return FMath::Clamp(float(8.5 - (T - T0)) * .7f, 0.f, 1.f); }
void SFFHud::Construct(const FArguments& A)
{
	W = A._Words; TSharedPtr<FFFWords> K = W; const FLinearColor Red(.78f, .16f, .11f); auto Ink = [K] { return K->bPaper ? FLinearColor(.012f, .010f, .016f) : FLinearColor(.93f, .89f, .80f); }; auto Fade = [](FLinearColor C, float V) { C.A = FMath::Clamp(V, 0.f, 1.f); return FSlateColor(C); }; auto Shade = [K](float V) { return K->bPaper ? FLinearColor(1, .96f, .86f, .55f * FMath::Clamp(V, 0.f, 1.f)) : FLinearColor(0, 0, 0, .75f * FMath::Clamp(V, 0.f, 1.f)); };
	// letters are as big a part of a big screen as of a small one: everything here is measured on a screen 720 high
	ChildSlot
	[
		SNew(SDPIScaler).Visibility(EVisibility::HitTestInvisible).DPIScale_Lambda([this] { const float Tall = GetTickSpaceGeometry().GetLocalSize().Y; return Tall > 100 ? Tall / 720.f : 1.f; })
		[
		SNew(SOverlay).Visibility(EVisibility::HitTestInvisible)
		+ SOverlay::Slot() [ SNew(SFFShade).Goal_Lambda([K] { return K->bPaper || K->Goal.IsEmpty() ? 0.f : FMath::Min(1.f, K->GoalA) * .56f; }).Long_Lambda([K] { return K->bPaper || K->Goal.IsEmpty() ? 0.f : 40 + FMath::Min(840.f, FMath::Max(K->Goal.Len() * 15.f, K->Sub.Len() * 10.f)); }).Roll_Lambda([K] { return K->bPaper || !K->Roll.Num() ? 0.f : .46f * FFRolled(*K); }).Low_Lambda([K] { return K->bOwn || K->bPaper || K->Line.IsEmpty() ? 0.f : FMath::Min(1.f, K->LineT * 4) * (K->Line.Len() > 70 ? .74f : .58f); /* over 70 letters it is two lines */ }) ]
		+ SOverlay::Slot() [ SNew(SImage).Image(FCoreStyle::Get().GetBrush("GenericWhiteBox")).ColorAndOpacity_Lambda([K] { return FSlateColor(FLinearColor(1, .97f, .92f, K->White)); }) ]
		+ SOverlay::Slot() [ SNew(SImage).Image(FCoreStyle::Get().GetBrush("GenericWhiteBox")).ColorAndOpacity_Lambda([K] { return FSlateColor(FLinearColor(0, 0, 0, FMath::Max3(K->Black, K->Cut, K->Shut))); }) ]
		+ SOverlay::Slot().HAlign(HAlign_Center).VAlign(VAlign_Center) [ SNew(STextBlock).Font_Lambda([K] { return FFFace(TEXT("Besley-Bold.ttf"), K->Big.Len() > 5 ? 84 : 150); /* a time is five letters; "Eleven years" ran off the screen */ }).Text_Lambda([K] { return FText::FromString(K->Big); }).ColorAndOpacity_Lambda([=] { return Fade(Ink(), K->BigA); }) ]
		// a dot, only when there is something to aim
		+ SOverlay::Slot().HAlign(HAlign_Center).VAlign(VAlign_Center) [ SNew(SBox).WidthOverride(4).HeightOverride(4) [ SNew(SImage).Image(FCoreStyle::Get().GetBrush("GenericWhiteBox")).ColorAndOpacity_Lambda([K] { return FSlateColor(FLinearColor(1, 1, 1, K->bAim ? .55f : 0)); }) ] ]
		// the beat: it closes in, and it is time when it has shut
		+ SOverlay::Slot().HAlign(HAlign_Center).VAlign(VAlign_Bottom).Padding(0, 0, 0, 190) [ SNew(SBox).HeightOverride(5).WidthOverride_Lambda([K] { return FOptionalSize(K->Beat < 0 ? 0.f : 14.f + 250.f * (1 - K->Beat)); }) [ SNew(SImage).Image(FCoreStyle::Get().GetBrush("GenericWhiteBox")).ColorAndOpacity_Lambda([=] { const float V = K->Beat < 0 ? 0 : K->Beat < .22f || K->Beat > .78f ? .95f : .38f; return Fade(Ink(), V); }) ] ]
		// who said what
		+ SOverlay::Slot().HAlign(HAlign_Center).VAlign(VAlign_Bottom).Padding(0, 0, 0, 74)
		[ SNew(SVerticalBox)
			+ SVerticalBox::Slot().AutoHeight().HAlign(HAlign_Center) [ SNew(STextBlock).Font_Lambda([K] { return FFEdged(FFFace(TEXT("Besley-Medium.ttf"), 13), K->bOwn ? 0 : K->LineT * 4, 1); }).Text_Lambda([K] { return FText::FromString(K->Who == TEXT("You") ? FString() : K->Who); }).ColorAndOpacity_Lambda([=] { return Fade(Ink(), (K->bOwn ? 0 : K->LineT * 4) * .62f); }).ShadowOffset(FVector2D(1, 1)).ShadowColorAndOpacity_Lambda([=] { return Shade((K->bOwn ? 0 : K->LineT * 4)); }) ]
			+ SVerticalBox::Slot().AutoHeight().HAlign(HAlign_Center).Padding(0, 4, 0, 0) [ SNew(STextBlock).Font_Lambda([K] { return FFEdged(FFFace(TEXT("Besley-Regular.ttf"), 19), K->bOwn ? 0 : K->LineT * 4, 1); }).Justification(ETextJustify::Center).WrapTextAt(1050).Text_Lambda([K] { return FText::FromString(K->Line); }).ColorAndOpacity_Lambda([=] { return Fade(Ink(), (K->bOwn ? 0 : K->LineT * 4)); }).ShadowOffset(FVector2D(1.5, 1.5)).ShadowColorAndOpacity_Lambda([=] { return Shade((K->bOwn ? 0 : K->LineT * 4)); }) ] ]
		// what you could do
		+ SOverlay::Slot().HAlign(HAlign_Center).VAlign(VAlign_Center).Padding(0, 132, 0, 0) [ FFBehind(SNew(STextBlock).Font_Lambda([K] { return FFEdged(FFFace(TEXT("Besley-Regular.ttf"), 15), 1, 1); }).Text_Lambda([K] { return FText::FromString(K->Prompt.IsEmpty() ? FString() : FFOnPath() ? FString(TEXT("\u2022")) /* no word there: a dot, where the hand can do something */ : TEXT("E   ") + K->Prompt); }).ColorAndOpacity_Lambda([=] { return FSlateColor(Ink()); }).ShadowOffset(FVector2D(1, 1)).ShadowColorAndOpacity_Lambda([=] { return Shade(1); }), TAttribute<float>::CreateLambda([K] { return K->Prompt.IsEmpty() || K->bPaper ? 0.f : .52f; }), 46, 20) ]
		+ SOverlay::Slot().HAlign(HAlign_Center).VAlign(VAlign_Bottom).Padding(0, 0, 0, 34) [ SNew(STextBlock).Font_Lambda([K] { return FFEdged(FFFace(TEXT("Besley-Regular.ttf"), 14), K->HintT * 2, 1); }).Justification(ETextJustify::Center).WrapTextAt(760).Text_Lambda([K] { return FText::FromString(K->Hint); }).ColorAndOpacity_Lambda([=] { return Fade(Ink(), K->HintT * 2); }).ShadowOffset(FVector2D(1, 1)).ShadowColorAndOpacity_Lambda([=] { return Shade(K->HintT * 2); }) ]
		// what you want
		+ SOverlay::Slot().HAlign(HAlign_Left).VAlign(VAlign_Top).Padding(54, 46, 0, 0)
		[ SNew(SVerticalBox)
			+ SVerticalBox::Slot().AutoHeight() [ SNew(STextBlock).Font_Lambda([K] { return FFEdged(FFFace(TEXT("Besley-Medium.ttf"), 22), K->bPaper ? 0 : K->GoalA * 1.4f, 1); }).WrapTextAt(840).Text_Lambda([K] { return FText::FromString(K->Goal); }).ColorAndOpacity_Lambda([=] { return Fade(Ink(), K->GoalA); }).ShadowOffset(FVector2D(1, 1)).ShadowColorAndOpacity_Lambda([=] { return Shade(K->GoalA); }) ]
			+ SVerticalBox::Slot().AutoHeight().Padding(0, 3, 0, 0) [ SNew(STextBlock).Font_Lambda([K] { return FFEdged(FFFace(TEXT("Besley-Regular.ttf"), 15), K->bPaper ? 0 : K->GoalA * 1.4f, 1); }).WrapTextAt(840).Text_Lambda([K] { return FText::FromString(K->Sub); }).ColorAndOpacity_Lambda([=] { return Fade(Ink(), K->GoalA); }).ShadowOffset(FVector2D(1, 1)).ShadowColorAndOpacity_Lambda([=] { return Shade(K->GoalA); }) ] ]
		+ SOverlay::Slot().HAlign(HAlign_Right).VAlign(VAlign_Bottom).Padding(0, 0, 40, 32) [ SNew(STextBlock).Font_Lambda([K] { return FFEdged(FFFace(TEXT("Besley-Regular.ttf"), 14), K->bPaper ? 0 : K->SkipA, 1); }).Text_Lambda([K] { return FText::FromString(K->SkipKey); }).ColorAndOpacity_Lambda([=] { return Fade(Ink(), K->SkipA * .85f); }).ShadowOffset(FVector2D(1, 1)).ShadowColorAndOpacity_Lambda([=] { return Shade(K->SkipA); }) ]
		// who you are tonight
		+ SOverlay::Slot().HAlign(HAlign_Left).VAlign(VAlign_Bottom).Padding(54, 0, 0, 206)
		[
			SNew(SVerticalBox)
			+ SVerticalBox::Slot().AutoHeight() [ SNew(STextBlock).Font(FFFace(TEXT("CourierPrime-Regular.ttf"), 14)).Text_Lambda([K] { return FText::FromString(K->Kicker); }).ColorAndOpacity_Lambda([=] { return Fade(Ink(), K->CardT * .8f); }).ShadowOffset(FVector2D(1, 1)).ShadowColorAndOpacity_Lambda([=] { return Shade(K->CardT); }) ]
			+ SVerticalBox::Slot().AutoHeight() [ SNew(STextBlock).Font_Lambda([K] { return FFFace(TEXT("Besley-Bold.ttf"), K->Title.Len() > 32 ? 46 * 32 / K->Title.Len() : 46); /* "That took about as long as reading it." ended at the very edge of the picture (film, 12-29) */ }).Text_Lambda([K] { return FText::FromString(K->Title); }).ColorAndOpacity_Lambda([=] { return Fade(Ink(), K->CardT); }).ShadowOffset(FVector2D(2, 2)).ShadowColorAndOpacity_Lambda([=] { return Shade(K->CardT); }) ]
			+ SVerticalBox::Slot().AutoHeight() [ SNew(STextBlock).Font(FFFace(TEXT("CourierPrime-Regular.ttf"), 16)).Text_Lambda([K] { return FText::FromString(FString::Join(K->Lines, TEXT("\n"))); }).ColorAndOpacity_Lambda([=] { return Fade(Ink(), K->CardT); }).ShadowOffset(FVector2D(1, 1)).ShadowColorAndOpacity_Lambda([=] { return Shade(K->CardT); }) ]
		]
		// the ones who have stopped
		+ SOverlay::Slot().HAlign(HAlign_Right).VAlign(VAlign_Top).Padding(0, 46, 54, 0) [ SNew(STextBlock).Font_Lambda([K] { return FFEdged(FFFace(TEXT("Besley-Regular.ttf"), 14), K->bPaper ? 0 : FFRolled(*K), 1); }).Justification(ETextJustify::Right).Text_Lambda([K] { const int32 Nm = K->Roll.Num(); if (!Nm) return FText::GetEmpty(); if (Nm < 11) return FText::FromString((FFStopped(K->Roll) ? TEXT("Dead\n") : TEXT("")) + FString::Join(K->Roll, TEXT("\n"))); const int32 Few = K->Big.IsEmpty() || K->BigA <= 0 ? 6 : 3; /* beside the big time of a death the list stays short: "Theodora Marchbanks, 57" ran into "20:45" (film, 12-29) */ TArray<FString> L = {TEXT("Dead"), K->Roll[0], K->Roll[1], FString::Printf(TEXT("and %d more"), Nm - 2 - Few)}; for (int32 I = Nm - Few; I < Nm; I++) L.Add(K->Roll[I]); return FText::FromString(FString::Join(L, TEXT("\n"))); }).ColorAndOpacity_Lambda([=] { return Fade(Ink(), .82f * FFRolled(*K)); }).ShadowOffset(FVector2D(1, 1)).ShadowColorAndOpacity_Lambda([=] { return Shade(.8f * FFRolled(*K)); }) ]
		// a number somebody is keeping
		+ SOverlay::Slot().HAlign(HAlign_Right).VAlign(VAlign_Bottom).Padding(0, 0, 54, 205)
		[
			SNew(SVerticalBox)
			+ SVerticalBox::Slot().AutoHeight().HAlign(HAlign_Right) [ SNew(STextBlock).Font(FFFace(TEXT("Besley-Bold.ttf"), 54)).Text_Lambda([K] { return FText::FromString(K->Tally); }).ColorAndOpacity_Lambda([=] { return Fade(Ink(), K->TallyA); }).ShadowOffset(FVector2D(2, 2)).ShadowColorAndOpacity_Lambda([=] { return Shade(K->TallyA); }) ]
			+ SVerticalBox::Slot().AutoHeight().HAlign(HAlign_Right) [ SNew(STextBlock).Font(FFFace(TEXT("CourierPrime-Regular.ttf"), 15)).Justification(ETextJustify::Right).Text_Lambda([K] { return FText::FromString(K->Under); }).ColorAndOpacity_Lambda([=] { return Fade(Ink(), K->TallyA * .8f); }).ShadowOffset(FVector2D(1, 1)).ShadowColorAndOpacity_Lambda([=] { return Shade(K->TallyA); }) ]
		]
		]
	];
}
