#pragma once
#include "CoreMinimal.h"
#include "Widgets/SCompoundWidget.h"
struct FFFCountry; class SVerticalBox; class SBox; class SOverlay; class SMultiLineEditableTextBox; class UTexture2D;

// ledger paper: pale green, ruled, two red lines down the margin
class SFFPaper : public SCompoundWidget
{
public:
	SLATE_BEGIN_ARGS(SFFPaper) : _Ruled(true), _Pad(FMargin(50, 18, 22, 18)) {} SLATE_ARGUMENT(bool, Ruled) SLATE_ARGUMENT(FMargin, Pad) SLATE_DEFAULT_SLOT(FArguments, Content) SLATE_END_ARGS()
	void Construct(const FArguments& A); virtual int32 OnPaint(const FPaintArgs& Args, const FGeometry& G, const FSlateRect& Cull, FSlateWindowElementList& Out, int32 Layer, const FWidgetStyle& Style, bool bOn) const override;
	virtual FReply OnMouseButtonDown(const FGeometry&, const FPointerEvent&) override { return FReply::Handled(); } virtual FReply OnMouseButtonUp(const FGeometry&, const FPointerEvent&) override { return FReply::Handled(); } virtual FReply OnMouseWheel(const FGeometry&, const FPointerEvent&) override { return FReply::Handled(); }
private:
	bool bRuled = true;
};

// The desk: everything one person can do to a country in a day
class SFFDesk : public SCompoundWidget
{
public:
	SLATE_BEGIN_ARGS(SFFDesk) : _Bare(false) {} SLATE_ARGUMENT(TSharedPtr<FFFCountry>, Country) SLATE_ARGUMENT(bool, Bare) SLATE_END_ARGS()
	void Construct(const FArguments& A); virtual void Tick(const FGeometry& G, const double Now, const float Dt) override; virtual ~SFFDesk() override;
private:
	TSharedPtr<FFFCountry> K; TSharedPtr<SBox> Tray, Page, Look, Front; TSharedPtr<SVerticalBox> Feed, Flags; TMap<int32, TSharedPtr<FSlateBrush>> Pics; TArray<UTexture2D*> Held; uint32 STray = 0, SPage = 0, SLook = 0, SFront = 0, SFeed = 0, SFlags = 0; FString Law; bool bReading = false, bBare = false; FVector2D Screen{1440, 900};
	TSharedRef<SWidget> Tape(); TSharedRef<SWidget> MakeTray(); TSharedRef<SWidget> MakePage(); TSharedRef<SWidget> MakeLook(); TSharedRef<SWidget> MakeFront(); TSharedRef<SWidget> MakeCall(); void MakeFeed(); void MakeFlags(); const FSlateBrush* Pic(int32 Kind);
	void Money(TSharedRef<SVerticalBox> P); void Goods(TSharedRef<SVerticalBox> P); void World(TSharedRef<SVerticalBox> P); void Senate(TSharedRef<SVerticalBox> P); void People(TSharedRef<SVerticalBox> P);
};

// a piece of the same paper with a few words on it and something to press, in the corner
struct FFFNote { FString Head, Line, Small; TArray<FString> Ways; int32 Ver = 1, Did = -1; bool bOn = false; void Say(const FString& L, const FString& S = FString()) { Line = L; Small = S; Ver++; } };
class SFFNote : public SCompoundWidget
{
public:
	SLATE_BEGIN_ARGS(SFFNote) {} SLATE_ARGUMENT(TSharedPtr<FFFNote>, Note) SLATE_END_ARGS()
	void Construct(const FArguments& A); virtual void Tick(const FGeometry& G, const double Now, const float Dt) override;
private:
	TSharedPtr<FFFNote> Q; TSharedPtr<SBox> Page; int32 Had = 0;
};
