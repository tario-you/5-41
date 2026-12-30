// The hand of somebody who is good at it: a pointer that is drawn, because a film has no mouse in it, and the way it goes to a word on the desk. The country (FFGood.cpp) and the board (FFBoard.cpp) use the same one
#ifndef FF_GOOD_HAND
#define FF_GOOD_HAND
#include "FFCountry.h"
#include "FFStage.h"
#include "FFDesk.h"
#include "FFHero.h"
#include "Engine/Engine.h"
#include "Engine/GameViewportClient.h"
#include "Framework/Application/SlateApplication.h"
#include "GameFramework/PlayerController.h"
#include "Rendering/DrawElements.h"
#include "Styling/CoreStyle.h"
#include "Widgets/Input/SMultiLineEditableTextBox.h"
#include "Widgets/Input/SSlider.h"
#include "Widgets/SLeafWidget.h"
#include "Widgets/Text/STextBlock.h"
using namespace Realm; using FKingdom = Realm::FCountry;
extern FVector2D FFHandAt; // FFGood.cpp: the same place for the desk, which lights up what lies under it (FFDesk.cpp)
namespace FFGood
{
static constexpr double TILE = FFFCountry::TL; static constexpr int32 HALF = Realm::N / 2;

// ---------------------------------------------------------------- the pointer
class SFFPointer : public SLeafWidget
{
public:
	SLATE_BEGIN_ARGS(SFFPointer) {} SLATE_END_ARGS()
	void Construct(const FArguments&) { SetVisibility(EVisibility::HitTestInvisible); SetCanTick(false); }
	FVector2D Spot{.5, .62}; float Down = 0; bool bSeen = false; // in parts of the screen
	virtual FVector2D ComputeDesiredSize(float) const override { return FVector2D(1, 1); }
	virtual int32 OnPaint(const FPaintArgs&, const FGeometry& G, const FSlateRect&, FSlateWindowElementList& Out, int32 Layer, const FWidgetStyle&, bool) const override
	{
		const FVector2f Sz(G.GetLocalSize()); if (!bSeen || Sz.Y < 8) return Layer; const float U = Sz.Y / 900 * 2.1f * (1 - .18f * Down); const FVector2f O(float(Spot.X) * Sz.X, float(Spot.Y) * Sz.Y);
		static const float Sh[7][2] = {{0, 0}, {0, 17}, {4, 13.2f}, {7, 19.5f}, {9.6f, 18.3f}, {6.7f, 12.2f}, {12.2f, 12.2f}}; static const int32 Tri[5][3] = {{0, 1, 2}, {0, 2, 5}, {0, 5, 6}, {2, 3, 4}, {2, 4, 5}}; const FSlateRenderTransform& X = G.GetAccumulatedRenderTransform(); const auto Hd = FSlateApplication::Get().GetRenderer()->GetResourceHandle(*FCoreStyle::Get().GetBrush("WhiteBrush"));
		if (Down > .02f) { TArray<FVector2f> R; for (int32 I = 0; I <= 28; I++) { const float A = I / 28.f * 2 * PI, Q = (8 + 15 * Down) * Sz.Y / 900; R.Add(O + FVector2f(FMath::Cos(A), FMath::Sin(A)) * Q); } FSlateDrawElement::MakeLines(Out, Layer, G.ToPaintGeometry(), R, ESlateDrawEffect::None, FLinearColor(1, 1, 1, .85f * Down), true, 2.4f * Sz.Y / 900); }
		for (int32 Pass = 0; Pass < 2; Pass++) { TArray<FSlateVertex> V; TArray<SlateIndex> I; const FVector2f Off = Pass ? FVector2f::ZeroVector : FVector2f(1.6f, 2.2f) * U; for (const auto& Q : Sh) V.Add(FSlateVertex::Make<ESlateVertexRounding::Disabled>(X, O + Off + FVector2f(Q[0], Q[1]) * U, FVector2f(0, 0), Pass ? FColor(250, 248, 240, 255) : FColor(0, 0, 0, 90))); for (const auto& Q : Tri) for (int32 J : Q) I.Add(SlateIndex(J)); FSlateDrawElement::MakeCustomVerts(Out, Layer + 1 + Pass, Hd, V, I, nullptr, 0, 0); }
		TArray<FVector2f> L; for (int32 J = 0; J <= 7; J++) L.Add(O + FVector2f(Sh[J % 7][0], Sh[J % 7][1]) * U); FSlateDrawElement::MakeLines(Out, Layer + 3, G.ToPaintGeometry(), L, ESlateDrawEffect::None, FLinearColor(.02f, .02f, .025f, 1), true, 1.5f * U); return Layer + 3;
	}
};

// ---------------------------------------------------------------- his hand
struct FHand
{
	AFFStage* S; TSharedPtr<FFFCountry> Cn; FFFCountry& K; FKingdom& R; TSharedPtr<SFFPointer> Dot; int32 Built = 0, Missed = 0, Told = 0; float T0 = 0; bool bFive = false; double Seen[3] = {}, Off = 0; inline static bool bTook = false; // whether somebody's five minutes have been taken yet
	explicit FHand(AFFStage* In) : S(In), Cn(In->Cn), K(*In->Cn), R(In->Cn->S) { SAssignNew(Dot, SFFPointer); if (GEngine && GEngine->GameViewport) GEngine->GameViewport->AddViewportWidgetContent(Dot.ToSharedRef(), 60); T0 = S->GetWorld()->GetTimeSeconds(); FFHandAt = Dot->Spot; }
	~FHand() { FFHandAt = FVector2D(-1, -1); if (GEngine && GEngine->GameViewport && Dot) GEngine->GameViewport->RemoveViewportWidgetContent(Dot.ToSharedRef()); }
	bool Gone() const { return !K.bOn && !K.bBurning; }
	// a test draws nothing, and nothing on the desk has a place in it: so it is laid out here by hand, as on a screen of 1600 by 900, and he has to find his way about the same as in the film
	mutable TMap<const SWidget*, FGeometry> Laid; void Lay() const { if (!K.Desk || !Blind()) return; Laid.Reset(); const FGeometry G = FGeometry::MakeRoot(FVector2f(1600, 900), FSlateLayoutTransform()); K.Desk->Tick(G, FSlateApplication::Get().GetCurrentTime(), .03f); K.Desk->SlatePrepass(1.f); Laid.Add(K.Desk.Get(), G); TFunction<void(const TSharedRef<SWidget>&, const FGeometry&)> In = [&](const TSharedRef<SWidget>& Wd, const FGeometry& Q) { FArrangedChildren A(EVisibility::Visible); Wd->ArrangeChildren(Q, A); for (int32 I = 0; I < A.Num(); I++) { Laid.Add(&A[I].Widget.Get(), A[I].Geometry); In(A[I].Widget, A[I].Geometry); } }; In(StaticCastSharedPtr<SWidget>(K.Desk).ToSharedRef(), G); }
	FGeometry Place(const TSharedRef<SWidget>& W) const { if (!Blind()) return W->GetTickSpaceGeometry(); const FGeometry* Q = Laid.Find(&W.Get()); return Q ? *Q : FGeometry(); }
	// where on the screen a place on the ground is
	bool Shown(double X, double Y, FVector2D& Out) const { APlayerController* P = S->GetWorld()->GetFirstPlayerController(); int32 Vx = 0, Vy = 0; if (!P) return false; P->GetViewportSize(Vx, Vy); FVector2D Q; if (Vx < 8 || Vy < 8 || !P->ProjectWorldLocationToScreen(FVector((X - HALF) * TILE, (Y - HALF) * TILE, 0), Q, true)) return false; Out = FVector2D(Q.X / Vx, Q.Y / Vy); return true; }
	bool Under(FIntPoint& Out) const { APlayerController* P = S->GetWorld()->GetFirstPlayerController(); int32 Vx = 0, Vy = 0; if (!P) return false; P->GetViewportSize(Vx, Vy); FVector O, D; if (Vx < 8 || !P->DeprojectScreenPositionToWorld(float(Dot->Spot.X * Vx), float(Dot->Spot.Y * Vy), O, D) || D.Z > -.01) return false; const FVector H = O - D * (O.Z / D.Z); Out = FIntPoint(FMath::FloorToInt32(H.X / TILE + HALF), FMath::FloorToInt32(H.Y / TILE + HALF)); return FKingdom::Ok(Out.X, Out.Y); }
	// a thing on the desk, by what is written on it. Lowest: the one nearest to the foot of the screen, where the tray is
	static void Look(const TSharedRef<SWidget>& W, const FString& T, bool bPart, TArray<TSharedRef<SWidget>>& Out) { if (!W->GetVisibility().IsVisible()) return; static const FName Block(TEXT("STextBlock")); if (W->GetType() == Block) { const FString Q = StaticCastSharedRef<STextBlock>(W)->GetText().ToString(); if (bPart ? Q.Contains(T) : Q == T) Out.Add(W); return; } if (FChildren* C = W->GetChildren()) for (int32 I = 0; I < C->Num(); I++) Look(C->GetChildAt(I), T, bPart, Out); }
	bool Spot(const TSharedRef<SWidget>& W, FVector2D Part, FVector2D& Out) const { if (!K.Desk) return false; const FGeometry Whole = Place(StaticCastSharedPtr<SWidget>(K.Desk).ToSharedRef()), G = Place(W); const FVector2D Sz(Whole.GetLocalSize()); if (Sz.Y < 8 || G.GetLocalSize().Y < 1) return false; Out = FVector2D(Whole.AbsoluteToLocal(G.LocalToAbsolute(FVector2f(FVector2D(G.GetLocalSize()) * Part)))) / Sz; return Out.X >= 0 && Out.X <= 1 && Out.Y >= 0 && Out.Y <= 1; }
	bool Nth(const FString& T, int32 I, FVector2D& Out) const { if (!K.Desk) return false; Lay(); TArray<TSharedRef<SWidget>> L; Look(K.Desk.ToSharedRef(), T, false, L); return L.IsValidIndex(I) && Spot(L[I], FVector2D(.5, .5), Out); }
	bool Beside(const FString& Row, const FString& Mark, FVector2D& Out) const { TArray<TSharedRef<SWidget>> A, B; if (!K.Desk) return false; Lay(); Look(K.Desk.ToSharedRef(), Row, false, A); Look(K.Desk.ToSharedRef(), Mark, false, B); double Best = .03; bool bAny = false; for (const auto& X : A) for (const auto& Y : B) { FVector2D Q, V; if (Spot(X, FVector2D(.5, .5), Q) && Spot(Y, FVector2D(.5, .5), V) && FMath::Abs(Q.Y - V.Y) < Best) { Best = FMath::Abs(Q.Y - V.Y); Out = V; bAny = true; } } return bAny; }
	TArray<TSharedRef<SWidget>> Dials() const { TArray<TSharedRef<SWidget>> Out; Lay(); TFunction<void(const TSharedRef<SWidget>&)> In = [&](const TSharedRef<SWidget>& W) { static const FName Nm(TEXT("SSlider")); if (W->GetType() == Nm) { Out.Add(W); return; } if (FChildren* C = W->GetChildren()) for (int32 I = 0; I < C->Num(); I++) In(C->GetChildAt(I)); }; if (K.Desk) In(K.Desk.ToSharedRef()); return Out; }
	bool Written(const FString& T, bool bPart, bool bLowest, FVector2D& Out) const { if (!K.Desk) return false; Lay(); TArray<TSharedRef<SWidget>> L; Look(K.Desk.ToSharedRef(), T, bPart, L); bool bAny = false; for (const auto& W : L) { FVector2D Q; if (!Spot(W, FVector2D(.5, .5), Q)) continue; if (!bAny || (bLowest ? Q.Y > Out.Y : false)) Out = Q; bAny = true; } return bAny; }
	bool Blind() const { APlayerController* P = S->GetWorld()->GetFirstPlayerController(); int32 Vx = 0, Vy = 0; if (P) P->GetViewportSize(Vx, Vy); return Vx < 8; } // a test that draws nothing: the desk is never laid out in it
	TSharedPtr<SMultiLineEditableTextBox> Sheet() const { Lay(); TSharedPtr<SMultiLineEditableTextBox> F; TFunction<void(const TSharedRef<SWidget>&)> In = [&](const TSharedRef<SWidget>& W) { if (F || !W->GetVisibility().IsVisible()) return; static const FName Box(TEXT("SMultiLineEditableTextBox")); if (W->GetType() == Box) { F = StaticCastSharedRef<SMultiLineEditableTextBox>(W); return; } if (FChildren* C = W->GetChildren()) for (int32 I = 0; I < C->Num(); I++) In(C->GetChildAt(I)); }; if (K.Desk) In(K.Desk.ToSharedRef()); return F; }
};

// the pointer goes somewhere, the way a hand does it: off quickly, and slower as it gets there
static FFBeat Goes(FHand& H, FVector2D To, float Fast = 1)
{
	const FVector2D A = H.Dot->Spot; const double L = FVector2D((To.X - A.X) * 1.78, To.Y - A.Y).Size(); const float Sec = float(.28 + .62 * FMath::Sqrt(L)) / Fast; const FVector2D Side(-(To.Y - A.Y) * .10, (To.X - A.X) * .10); SFFPointer* D = H.Dot.Get(); FHand* Hp = &H;
	co_await H.S->C.Tween(Sec, [D, A, To, Side, Hp](float Q) { D->Spot = FFHandAt = FMath::Lerp(A, To, double(Q)) + Side * FMath::Sin(Q * PI); FFFCountry& K = Hp->K; if (K.Tool >= 0 && !K.Busy()) { FIntPoint P; if (D->Spot.Y < .84 && Hp->Under(P)) K.Finger = P; } });
}
static FFBeat Clicks(FHand& H) { SFFPointer* D = H.Dot.Get(); co_await H.S->C.Tween(.10f, [D](float Q) { D->Down = Q; }); H.S->C.Run([](FHand& H1) -> FFBeat { SFFPointer* D1 = H1.Dot.Get(); co_await H1.S->C.Tween(.22f, [D1](float Q) { D1->Down = 1 - Q; }); }(H)); }
// an answer: he goes to it, and rests on it long enough for somebody else to read it, before he presses
static FFBeat Rests(FHand& H, FString T, float Sec = 1.1f) { FVector2D To; if (H.Written(T, false, false, To)) { co_await Goes(H, To, .9f); co_await H.S->C.Wait(Sec); } }
// something on the desk
static FFBeat Hits(FHand& H, FString T, bool bPart = false, bool bLowest = false) { FVector2D To; for (int32 I = 0; I < 6 && !H.Written(T, bPart, bLowest, To); I++) co_await H.S->C.Wait(.08f); if (H.Written(T, bPart, bLowest, To)) { co_await Goes(H, To); if (H.Blind()) UE_LOG(LogTemp, Display, TEXT("541| his hand on %s: %.2f %.2f"), *T, To.X, To.Y); } else UE_LOG(LogTemp, Display, TEXT("541| the good hand: nothing on the desk says %s"), *T); co_await H.S->C.Wait(.12f); co_await Clicks(H); }
}
#endif
