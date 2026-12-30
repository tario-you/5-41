// Somebody who is good at it, for the film (-FFReel, or -FFGood to try him without one). He builds by the road a player builds by: a tool from the tray, a place on the ground, a belt drawn from here to there, and he pays for it
// "can u just record the playthrough for me … i just want to 2x" (12-28, 8:27 PM): so it has to be worth looking at. A film has no mouse in it, so his is drawn
#include "FFCountry.h"
#include "FFStage.h"
#include "FFDesk.h"
#include "FFHero.h"
#include "FFTalk.h"
#include "FFMind.h"
#include "Dom/JsonObject.h"
#include "Engine/Engine.h"
#include "Engine/GameViewportClient.h"
#include "Framework/Application/SlateApplication.h"
#include "GameFramework/PlayerController.h"
#include "Misc/CommandLine.h"
#include "Misc/Parse.h"
#include "Rendering/DrawElements.h"
#include "Styling/CoreStyle.h"
#include "Widgets/Input/SMultiLineEditableTextBox.h"
#include "Widgets/Input/SSlider.h"
#include "Widgets/Layout/SScrollBox.h"
#include "Widgets/SLeafWidget.h"
#include "Widgets/Text/STextBlock.h"

#include "FFGoodHand.inl"
FVector2D FFHandAt(-1, -1); /* where his hand is on the glass, for the desk */ bool FFHandPicks = false; // while he has a hand on the board, the cards wait for it (FFLimbo.cpp, FFBoard.cpp)
namespace FFGood
{
#include "FFGoodSites.inl"

// the eye goes somewhere, and stays
static FFBeat Sees(FHand& H, double X, double Y, double D, double Yaw, float Sec = 1.5f) { FFFCountry* K = &H.K; if (H.Seen[2] > 0) H.Off = FMath::Max(H.Off, FMath::Abs(K->X - H.Seen[0]) + FMath::Abs(K->Z - H.Seen[1])); H.Seen[0] = X - HALF; H.Seen[1] = Y - HALF; H.Seen[2] = D; const double A[4] = {K->X, K->Z, K->D, K->Yaw}, B[4] = {X - HALF, Y - HALF, D, Yaw}; co_await H.S->C.Tween(Sec, [K, A0 = A[0], A1 = A[1], A2 = A[2], A3 = A[3], B0 = B[0], B1 = B[1], B2 = B[2], B3 = B[3]](float Q) { K->X = FMath::Lerp(A0, B0, double(Q)); K->Z = FMath::Lerp(A1, B1, double(Q)); K->D = FMath::Lerp(A2, B2, double(Q)); K->Yaw = FMath::Lerp(A3, B3, double(Q)); }); }
static FFBeat Rests(FHand& H, float Sec, double Turn = .018) { FFFCountry* K = &H.K; const double Y0 = K->Yaw; co_await H.S->C.Tween(Sec, [K, Y0, Turn, Sec](float Q) { K->Yaw = Y0 + Turn * Q * Sec; }, false); }

static FFBeat Along(FHand& H, std::vector<std::array<int, 3>> L, double D, double Yaw, float Sec) { FFFCountry* K = &H.K; if (L.empty()) co_return; co_await Sees(H, L[0][0] + .5, L[0][1] + .5, D, Yaw, 1.3f); H.Seen[2] = 0; co_await H.S->C.Tween(Sec, [K, L](float V) { const double At = V * (L.size() - 1); const int32 I = FMath::Min(int32(At), int32(L.size()) - 1), J = FMath::Min(I + 1, int32(L.size()) - 1); const double X = FMath::Lerp(double(L[I][0]), double(L[J][0]), At - I) + .5 - HALF, Y = FMath::Lerp(double(L[I][1]), double(L[J][1]), At - I) + .5 - HALF; K->X += (X - K->X) * .12; K->Z += (Y - K->Z) * .12; }, false); }
static std::vector<std::array<int, 3>> Both(std::vector<std::array<int, 3>> A, const std::vector<std::array<int, 3>>& B) { A.insert(A.end(), B.begin(), B.end()); return A; }

// what a telegram is worth, to somebody who has to look after them all tomorrow as well
static double Worth(const FHand& H, const TArray<TSharedPtr<FJsonValue>>& L)
{
	const FKingdom& R = H.R; double V = 0; for (const auto& E : L)
	{
		const auto O = E->AsObject(); const FString Q = O->GetStringField(TEXT("k")); const double D = O->GetNumberField(TEXT("d")); auto Is = [&Q](const TCHAR* S) { return Q == S; };
		if (Is(TEXT("money"))) V += D / (R.Money < 700 ? 55 : R.Money < 2500 ? 110 : 400); else if (Is(TEXT("hunger"))) V -= D * (.4 + R.Hunger / 40); else if (Is(TEXT("belief"))) V += D * (R.Belief < 45 ? 1.4 : .9); else if (Is(TEXT("unrest"))) V -= D * (.7 + R.Unrest / 50); else if (Is(TEXT("health"))) V += D * (R.Health < 60 ? 1.4 : .9); else if (Is(TEXT("sleepless"))) V -= D * (R.Sleepless > 48 ? 1.5 : .8); else if (Is(TEXT("tension"))) V -= D * .9; else if (Is(TEXT("pop"))) V += D / 400; else if (Is(TEXT("army"))) V += D / 50; else if (Is(TEXT("wage"))) V += D * 25; else if (Is(TEXT("lucid"))) V += D * .15; else if (Q.StartsWith(TEXT("rel:"))) V += D * .55; else if (Q.StartsWith(TEXT("store:"))) V += D * (Q.EndsWith(TEXT("beds")) || Q.EndsWith(TEXT("pills")) ? .55 : .2); else V += D * .22;
	} return V;
}
// what lies in front of him: a telegram, a war, midnight
static FFBeat Answers(FHand& H)
{
	FFFCountry& K = H.K; if (!K.Table) co_return; H.K.Tool = -1; H.K.Finger.Reset(); const FString Title = K.Table->Title; const int32 Id = K.TableId, Num = K.Table->Ways.Num(); int32 Pick = 0; co_await H.S->C.Wait(.4f); if (!K.Table || K.TableId != Id) co_return;
	if (Title == TEXT("Midnight")) Pick = H.bFive ? 1 : 0; else if (Title.Contains(TEXT("has fired"))) Pick = K.Plan == 5 && !K.Table->Ways[0].bOff ? 0 : Num - 1; else if (Num > 1) for (const auto& J : K.Wires) { const auto O = J->GetArrayField(TEXT("options")); if (O.Num() != Num || O[0]->AsObject()->GetStringField(TEXT("t")) != K.Table->Ways[0].T) continue; double Best = -1e9; for (int32 I = 0; I < Num; I++) if (const double V = Worth(H, O[I]->AsObject()->GetArrayField(TEXT("effects"))); V > Best) { Best = V; Pick = I; } break; }
	if (H.bFive && Title == TEXT("Midnight")) { H.bFive = false; FHand::bTook = true; } const float Read = FMath::Clamp(1.2f + (K.Table->Body.Len() + 40 * Num) / 34.f, 2.2f, 7.f); co_await H.S->C.Wait(Read * .55f); const int32 First = Pick == 0 && Num > 1 ? 1 : 0; FVector2D To; if (K.Table && K.TableId == Id && K.Table->Ways.IsValidIndex(First) && H.Written(K.Table->Ways[First].T, false, false, To)) co_await Goes(H, To, .9f); co_await H.S->C.Wait(Read * .45f);
	if (!K.Table || K.TableId != Id || !K.Table->Ways.IsValidIndex(Pick)) co_return; co_await Rests(H, K.Table->Ways[Pick].T); if (!K.Table || K.TableId != Id) co_return; co_await Hits(H, K.Table->Ways[Pick].T); UE_LOG(LogTemp, Display, TEXT("541| the good hand: %s: %s"), *Title, K.Table && K.TableId == Id ? *K.Table->Ways[Pick].T : TEXT("(gone)")); if (K.Table && K.TableId == Id) { K.Choose(Pick); H.Told++; } co_await H.S->C.Wait(1.4f);
}
static FFBeat Post(FHand& H) // is there anything for him?
{
	FFFCountry& K = H.K; if (K.Table) { co_await Answers(H); co_return; } for (const FFFSlip& Q : K.Slips) if (Q.Go && Q.Text.StartsWith(TEXT("Telegram"))) { const int32 Id = Q.Id; const FString T = Q.Text; K.Tool = -1; K.Finger.Reset(); co_await H.S->C.Wait(.5f); co_await Hits(H, T); for (int32 I = 0; I < K.Slips.Num(); I++) if (K.Slips[I].Id == Id) { const TFunction<void()> Go = K.Slips[I].Go; K.Slips.RemoveAt(I); if (Go) Go(); break; } co_await Answers(H); break; }
}

// a tool out of the tray
static FFBeat Takes(FHand& H, int32 T)
{
	FFFCountry& K = H.K; static const TCHAR* const Cats[] = {TEXT("Move"), TEXT("Dig"), TEXT("Feed"), TEXT("Make"), TEXT("Rule"), TEXT("Kill")}; int32 C = 0; for (int32 I = 0; I < 6; I++) if (FString(UTF8_TO_TCHAR(Def(T).Cat)) == Cats[I]) C = I; if (K.Tool == T && K.Cat == C) co_return; K.Finger.Reset();
	if (K.Cat != C) { co_await Hits(H, Cats[C], false, true); K.Cat = C; K.Tool = -1; K.Sound(TEXT("tick"), .5f); co_await H.S->C.Wait(.22f); } co_await Hits(H, UTF8_TO_TCHAR(Def(T).Name), false, true); K.Tool = T; K.Sound(TEXT("tick"), .6f); co_await H.S->C.Wait(.15f);
}
static bool Sets(FHand& H, int32 T, const std::vector<std::array<int, 3>>& L)
{
	int32 Num = 0; std::string Why; for (const auto& Q : L) { const std::string No = H.R.CanPlace(T, Q[0], Q[1]); if (!No.empty()) { Why = No; continue; } const int32 Was = H.R.Rev; H.R.Place(T, Q[0], Q[1], Q[2]); if (H.R.Rev != Was) Num++; } H.Built += Num > 0; H.Missed += !Why.empty();
	if (Num) H.K.Sound(Def(T).W && T > Erase ? TEXT("stamp") : TEXT("tick"), .7f); if (!Why.empty()) { UE_LOG(LogTemp, Display, TEXT("541| the good hand: %s at %d,%d: %s"), UTF8_TO_TCHAR(Def(T).Key), L[0][0], L[0][1], UTF8_TO_TCHAR(Why.c_str())); if (!Num) { H.K.Sound(TEXT("wrong"), .6f); H.K.Tip = Tx(Why); H.K.TipT = 2.4f; } } return Num > 0;
}
static FFBeat Gives(FHand& H, int32 X, int32 Y, int32 G)
{
	int32 Id = 0; for (const auto& B : H.R.Bs) if (B->X == X && B->Y == Y && B->T == Dispatch) Id = B->Id; if (!Id) co_return; H.K.Tool = -1; H.K.Finger.Reset(); co_await Clicks(H); H.K.Look = Id; co_await H.S->C.Wait(.5f); const int32 Up = (G - Bread + GOODS) % GOODS, Dn = (Bread - G + GOODS) % GOODS; const bool bUp = Up <= Dn; const int32 Num = FMath::Min(Up, Dn); if (Num) co_await Hits(H, bUp ? TEXT(">") : TEXT("<"));
	for (int32 I = 0; I < Num; I++) { if (I) { co_await H.S->C.Wait(.16f); co_await Clicks(H); } if (FBld* B = H.R.By(Id)) { B->Cfg = (FMath::Max(0, B->Cfg) + (bUp ? 1 : GOODS - 1)) % GOODS; B->Out.fill(0); H.K.Sound(TEXT("tick"), .4f); } } co_await H.S->C.Wait(.7f); H.K.Look = 0;
}
// one thing: he takes it, goes there, looks whether it fits, and puts it down
static FFBeat Puts(FHand& H, FSite Q)
{
	co_await Post(H); FFFCountry& K = H.K; if (H.Gone()) co_return; co_await H.S->C.UntilOr([&H, Q] { return H.R.Money >= H.R.Cost(Q.K); }, 12); co_await Takes(H, Q.K); if (K.Tool != Q.K) co_return; const FDef& D = Def(Q.K); FVector2D To;
	if (Q.X1 < 0)
	{
		const FIntPoint F(Q.X + (D.W - 1) / 2, Q.Y + (D.H - 1) / 2); K.Dir = Q.Dir; co_await Goes(H, H.Shown(F.X + .5, F.Y + .5, To) ? To : FVector2D(.5, .45)); if (K.Busy()) co_await Post(H); K.Tool = Q.K; K.Finger = F; co_await H.S->C.Wait(Q.K > Erase ? .45f : .28f); co_await Clicks(H); Sets(H, Q.K, {{Q.X, Q.Y, Q.Dir}}); if (Q.Give >= 0) { co_await H.S->C.Wait(.3f); co_await Gives(H, Q.X, Q.Y, Q.Give); }
	}
	else
	{
		co_await Goes(H, H.Shown(Q.X + .5, Q.Y + .5, To) ? To : FVector2D(.45, .5)); if (K.Busy()) co_await Post(H); K.Tool = Q.K; K.Finger = FIntPoint(Q.X, Q.Y); co_await H.S->C.Wait(.25f); K.From = FIntPoint(Q.X, Q.Y); SFFPointer* P = H.Dot.Get(); FHand* Hp = &H; const auto L = FKingdom::Run(Q.X, Q.Y, Q.X1, Q.Y1); const float Sec = FMath::Clamp(L.size() / 9.f, .55f, 2.4f);
		co_await H.S->C.Tween(Sec, [Hp, P, L](float V) { P->Down = .75f; const double At = V * (L.size() - 1); const int32 I = FMath::Min(int32(At), int32(L.size()) - 1), J = FMath::Min(I + 1, int32(L.size()) - 1); const double X = FMath::Lerp(double(L[I][0]), double(L[J][0]), At - I) + .5, Y = FMath::Lerp(double(L[I][1]), double(L[J][1]), At - I) + .5; FVector2D O; if (Hp->Shown(X, Y, O)) P->Spot = O; Hp->K.Finger = FIntPoint(FMath::FloorToInt32(X), FMath::FloorToInt32(Y)); }); co_await H.S->C.Wait(.16f); P->Down = 0; Sets(H, Q.K, L); K.From = FIntPoint(-1, -1);
	}
	co_await H.S->C.Wait(.32f);
}
static FFBeat Row(FHand& H, TArrayView<const FSite> L) { for (const FSite& Q : L) { if (H.Gone()) co_return; co_await Puts(H, Q); } H.K.Tool = -1; H.K.Finger.Reset(); }
static FFBeat Quick(FHand& H, float V) { const TCHAR* T = V > 3 ? TEXT("4×") : V > 1 ? TEXT("2×") : TEXT("1×"); if (H.K.Speed != V) { co_await Hits(H, T); H.K.Speed = V; } }
static const FBld* Which(const FKingdom& R, int32 T, int32 Nth = 0) { for (const auto& B : R.Bs) if (B->T == T && Nth-- == 0) return B.get(); return nullptr; }
// he clicks a building and reads what it says of itself
static FFBeat Reads(FHand& H, const FBld* B, float Sec) { if (!B) co_return; const int32 Id = B->Id; const double X = B->X + B->W / 2., Y = B->Y + B->H / 2.; FVector2D To; H.K.Tool = -1; H.K.Finger.Reset(); co_await Goes(H, H.Shown(X, Y, To) ? To : FVector2D(.5, .5)); co_await Clicks(H); H.K.Look = Id; H.K.Sound(TEXT("tick"), .4f); co_await Rests(H, Sec); }
static FFBeat Opens(FHand& H, int32 Tab, float Sec) { static const TCHAR* const Nm[] = {TEXT("Money"), TEXT("Goods"), TEXT("World"), TEXT("Senate"), TEXT("People")}; co_await Post(H); if (H.K.Tab == Tab) co_return; co_await Hits(H, Tab < 0 ? Nm[FMath::Max(0, H.K.Tab)] : Nm[Tab]); H.K.Tab = Tab; H.K.Fresh++; H.K.Sound(TEXT("tick"), .5f); co_await Rests(H, Sec); }
// he has what he wanted from the day, or the clock has
static FFBeat Ends(FHand& H) { H.K.Tool = -1; H.K.Look = 0; H.K.Tab = -1; H.K.Finger.Reset(); for (int32 I = 0; I < 40 && !H.K.bGoal && !H.Gone(); I++) { co_await Post(H); co_await Rests(H, 2); } co_await Post(H); if (!H.K.Enough || H.Gone()) co_return; co_await Hits(H, TEXT("I have seen enough")); if (H.K.Enough) H.K.Enough(); }
static void Tells(const FHand& H, int32 Day) { const FKingdom& R = H.R; int32 Bl = 0; for (const auto& B : R.Belts) Bl += !B->It.empty(); FString M; for (int32 G = 0; G < GOODS; G++) if (R.Made[G] >= 1) M += FString::Printf(TEXT(" %s %d"), UTF8_TO_TCHAR(Good(G).Key), int32(R.Made[G])); UE_LOG(LogTemp, Display, TEXT("541| the good hand: day %d took %.0f s: %d put down, %d would not go, %d buildings, %d of %d belts carry something; made%s; sold %s, money %s, goal %s, telegrams %d; his eye was never more than %.1f tiles from where he meant it"), Day + 1, H.S->GetWorld()->GetTimeSeconds() - H.T0, H.Built, H.Missed, int32(R.Bs.size()), Bl, int32(R.Belts.size()), *M, *Many(R.SoldTot), *Many(R.Money), H.K.bGoal ? TEXT("reached") : TEXT("NOT reached"), H.Told, H.Off); }

// ---------------------------------------------------------------- what else a country has: prices, dials, neighbours, laws
static FFBeat Buys(FHand& H, int32 G, int32 Times) { const FString Nm = UTF8_TO_TCHAR(Good(G).Name); for (int32 I = 0; I < Times; I++) { if (!I) { FVector2D To; if (H.Beside(Nm, TEXT("+"), To)) { co_await Goes(H, To); if (H.Blind()) UE_LOG(LogTemp, Display, TEXT("541| his hand on + beside %s: %.2f %.2f"), *Nm, To.X, To.Y); } else UE_LOG(LogTemp, Display, TEXT("541| the good hand: no + beside %s"), *Nm); } co_await H.S->C.Wait(.25f); co_await Clicks(H); H.R.Orders[G] += 4; H.K.Sound(TEXT("tick"), .4f); } co_await H.S->C.Wait(1.2f); }
// a dial, held and drawn along
static FFBeat Turns(FHand& H, const TCHAR* Which_, double* V, double A, double B, double Step, double To)
{
	FFFCountry& K = H.K; TArray<FString> Order = {TEXT("Income tax")}; if (K.Has(TEXT("tariff"))) Order.Add(TEXT("Tariff")); Order.Add(TEXT("Wages")); if (K.Has(TEXT("shift"))) Order.Add(TEXT("Shift")); const int32 I = Order.IndexOfByKey(FString(Which_)); const auto L = H.Dials(); FVector2D P0(.8, .5), P1(.95, .5); const bool bAt = L.IsValidIndex(I) && H.Spot(L[I], FVector2D(0, .5), P0) && H.Spot(L[I], FVector2D(1, .5), P1); if (!bAt) { UE_LOG(LogTemp, Display, TEXT("541| the good hand: no dial for %s"), Which_); } else if (H.Blind()) UE_LOG(LogTemp, Display, TEXT("541| his hand on %s: from %.2f to %.2f at %.2f"), Which_, P0.X, P1.X, P0.Y);
	const double V0 = *V; auto At = [A, B, P0, P1](double Q) { return FMath::Lerp(P0, P1, (Q - A) / (B - A)); }; co_await Goes(H, At(V0)); co_await H.S->C.Wait(.35f); SFFPointer* Dt = H.Dot.Get(); co_await H.S->C.Tween(1.7f, [Dt, V, V0, To, At, Step](float Q) { const double N1 = FMath::Lerp(V0, To, double(Q)); Dt->Down = .75f; Dt->Spot = At(N1); *V = FMath::RoundToDouble(N1 / Step) * Step; }); *V = To; Dt->Down = 0; H.K.Sound(TEXT("tick"), .5f); co_await H.S->C.Wait(1.3f);
}
// letter by letter, into whatever sheet lies there
static FFBeat Types(FHand& H, FString T) { FFMind::Ready(); if (const auto F = H.Sheet()) { FVector2D To; if (H.Spot(F.ToSharedRef(), FVector2D(.3, .4), To)) { co_await Goes(H, To); if (H.Blind()) UE_LOG(LogTemp, Display, TEXT("541| his hand on the sheet: %.2f %.2f"), To.X, To.Y); } else UE_LOG(LogTemp, Display, TEXT("541| the good hand: the sheet is out of sight")); co_await Clicks(H); } else UE_LOG(LogTemp, Display, TEXT("541| the good hand: no sheet to write on")); const TWeakPtr<SMultiLineEditableTextBox> Wk = H.Sheet(); const float Sec = T.Len() / 21.f; AFFStage* S = H.S; int32 Had = 0; co_await S->C.Tween(Sec, [Wk, T, S, Had](float Q) mutable { const int32 Num = FMath::RoundToInt32(Q * T.Len()); if (Num == Had) return; if (Num / 3 != Had / 3) S->Cn->Sound(TEXT("key"), .3f); Had = Num; if (const auto F = Wk.Pin()) F->SetText(FText::FromString(T.Left(Num))); }, false); co_await S->C.Wait(.7f); }
// he rings somebody, says two things to them, and hears what they say
// a neighbour's button. With four of them the page is longer than the screen, and he turns the wheel until it is there
static FFBeat Finds(FHand& H, FString T, int32 Nt, TSharedRef<TOptional<FVector2D>> Out)
{
	int32 Row = 0; for (int32 I = 0; I < Nt; I++) Row += !H.R.Nations[I].Ash; for (int32 Go = 0; Go < 3; Go++)
	{
		H.Lay(); TArray<TSharedRef<SWidget>> L; FHand::Look(H.K.Desk.ToSharedRef(), T, false, L); if (!L.IsValidIndex(Row)) break; const TSharedRef<SWidget> Bn = L[Row]; TSharedPtr<SScrollBox> Sc; TFunction<bool(const TSharedRef<SWidget>&)> In = [&](const TSharedRef<SWidget>& W) { if (W == Bn) return true; if (FChildren* C = W->GetChildren()) for (int32 I = 0; I < C->Num(); I++) if (In(C->GetChildAt(I))) { static const FName Nm(TEXT("SScrollBox")); if (!Sc && W->GetType() == Nm) Sc = StaticCastSharedRef<SScrollBox>(W); return true; } return false; }; In(H.K.Desk.ToSharedRef());
		FVector2D Q(0, 2), A(0, 0), B(1, 1); H.Spot(Bn, FVector2D(.5, .5), Q); if (Sc) { H.Spot(Sc.ToSharedRef(), FVector2D(.5, 0), A); H.Spot(Sc.ToSharedRef(), FVector2D(.5, 1), B); } if (Q.Y > A.Y + .01 && Q.Y < FMath::Min(B.Y, 1.) - .01) { *Out = Q; if (H.Blind()) UE_LOG(LogTemp, Display, TEXT("541| his hand on %s %d: %.2f %.2f, after %d turns of the wheel"), *T, Nt, Q.X, Q.Y, Go); co_return; }
		if (!Sc) break; co_await Goes(H, FVector2D(FMath::Clamp(Q.X, .05, .95), .6)); Sc->ScrollDescendantIntoView(Bn, !H.Blind(), EDescendantScrollDestination::Center); if (H.Blind()) for (int32 I = 0; I < 3; I++) Sc->Tick(H.Place(Sc.ToSharedRef()), FSlateApplication::Get().GetCurrentTime(), .1f); co_await H.S->C.Wait(.9f);
	}
	UE_LOG(LogTemp, Display, TEXT("541| the good hand: no %s %d on the page"), *T, Nt);
}
static FFBeat Rings(FHand& H, int32 Nt, TFunction<FString(int32)> Says)
{
	FFFCountry& K = H.K; co_await Opens(H, 2, 2.2f); if (K.Busy()) co_await Post(H); TSharedRef<TOptional<FVector2D>> To = MakeShared<TOptional<FVector2D>>(); co_await Finds(H, TEXT("Telephone"), Nt, To); if (To->IsSet()) co_await Goes(H, To->GetValue()); co_await Clicks(H); FFMind::Ready(); K.Ring(Nt); K.Tab = -1; co_await H.S->C.Wait(3.4f);
	for (int32 I = 0; I < 2 && K.Call && !K.Call->bOver; I++)
	{
		const FString T = Says(I); co_await Types(H, T); if (!K.Call) break; co_await Hits(H, TEXT("Say it")); K.Speak(T); FFFCountry* Kp = &K; co_await H.S->C.WaitOr([Kp] { return !Kp->Call || !Kp->Call->bWait; }, 32); if (!K.Call) break; if (K.Call->bWait) { UE_LOG(LogTemp, Display, TEXT("541| the good hand: nobody answered in 32 s")); break; }
		const FString A = K.Call->L.Num() ? K.Call->L.Last().Value : FString(); UE_LOG(LogTemp, Display, TEXT("541| the good hand said: %s | they said: %s"), *T, *A); co_await H.S->C.Wait(FMath::Clamp(1.5f + A.Len() / 24.f, 3.f, 8.f));
	}
	if (K.Call) { co_await Hits(H, TEXT("Hang up")); if (K.Call) K.HangUp(); } co_await H.S->C.Wait(.8f);
}

// ---------------------------------------------------------------- day one: there is one row of bread, and by the evening there are two
static FFBeat Day0(FHand& H)
{
	FFFCountry& K = H.K; FKingdom& R = H.R; co_await Sees(H, 26, 33, 30, .55, .1f); co_await Rests(H, 2.4f);
	// what is there: he follows a loaf home
	co_await Sees(H, 24, 37, 12.5, .42, 1.6f); co_await Reads(H, Which(R, Farm), 2.4f); co_await Sees(H, 25.5, 33.5, 11.5, .42, 1.1f); co_await Reads(H, Which(R, Mill), 2.4f); co_await Sees(H, 28.5, 29.5, 12.5, .42, 1.1f); co_await Reads(H, Which(R, Bakery), 2.6f); K.Look = 0; co_await Quick(H, 2);
	// a second one beside it
	co_await Sees(H, 31.4, 35, 19.5, .30, 1.6f); co_await Row(H, MakeArrayView(Bread2).Left(4)); co_await Row(H, MakeArrayView(Bread2).Slice(4, 3)); co_await Sees(H, 30.5, 29.5, 15.5, .30, 1.0f); co_await Row(H, MakeArrayView(Bread2).Right(2));
	// and the grain goes in at one end
	co_await Sees(H, 32, 35.4, 10.5, .62, 1.6f); co_await Rests(H, 4.2f, .03); co_await Post(H); co_await Sees(H, 31.5, 30.6, 10.5, .62, 2.0f); co_await Rests(H, 3.6f, .03); co_await Post(H); co_await Along(H, Both(FKingdom::Run(31, 29, 31, 26), FKingdom::Run(30, 26, 26, 26)), 9.5, .62, 5.5f); co_await Rests(H, 2.4f, .03); co_await Post(H);
	// who it is for
	co_await Sees(H, 26, 27, 22, .55, 1.5f); co_await Opens(H, 4, 6.0f); co_await Opens(H, -1, .4f); co_await Sees(H, 28.5, 24, 9.6, .9, 1.6f); co_await Rests(H, 4.6f, .03); co_await Post(H);
	// wood, for tomorrow
	co_await Sees(H, 22.6, 41, 14.5, .38, 1.8f); co_await Row(H, MakeArrayView(Timber1)); co_await Rests(H, 2.6f); co_await Post(H); if (const FBld* B = Which(R, Depot)) co_await Reads(H, B, 2.4f); K.Look = 0;
	// the evening of it
	co_await Sees(H, 24, 36, 12, .9, 2.0f); co_await Rests(H, 3.0f, .03); co_await Post(H); co_await Sees(H, 28, 32, 27, .75, 2.4f); co_await Quick(H, 4); for (int32 I = 0; I < 6 && !H.Gone(); I++) { co_await Post(H); co_await Rests(H, 2.5f, .03); } co_await Quick(H, 2); co_await Ends(H);
}

// ---------------------------------------------------------------- day two: there is an abroad, and it buys anything
static FFBeat Day1(FHand& H)
{
	FFFCountry& K = H.K; FKingdom& R = H.R; co_await Sees(H, 40, 29, 34, .35, .1f); co_await Rests(H, 2.4f); co_await Sees(H, 46.5, 30, 16, .20, 2.2f); co_await Rests(H, 1.2f);
	co_await Row(H, MakeArrayView(Port).Left(1)); co_await Sees(H, 40.5, 30.6, 19, .16, 1.4f); co_await Row(H, MakeArrayView(Port).Right(1)); co_await Quick(H, 2);
	// a loaf goes to sea
	co_await Along(H, FKingdom::Run(34, 30, 46, 30), 9.5, .30, 7.5f); co_await Rests(H, 2.0f, .03); if (const FBld* B = Which(R, Harbour)) co_await Reads(H, B, 3.2f); K.Look = 0;
	// what the world pays for what: a newspaper is worth more than a loaf. And steel, for tomorrow
	co_await Opens(H, 1, 5.0f); co_await Buys(H, Steel, 2); co_await Opens(H, -1, .3f);
	// so a wood becomes news
	co_await Sees(H, 39.8, 27.4, 13.5, .30, 1.8f); co_await Row(H, MakeArrayView(Paper1).Left(3)); co_await Rests(H, 1.4f); co_await Row(H, MakeArrayView(Paper1).Slice(3, 2)); co_await Sees(H, 42, 28.8, 14, .30, 1.2f); co_await Row(H, MakeArrayView(Paper1).Right(3)); co_await Sees(H, 38.4, 27.2, 9, .55, 1.6f); if (const FBld* B = Which(R, Pulp)) co_await Reads(H, B, 3.4f); K.Look = 0; co_await Rests(H, 2.4f, .03); co_await Post(H);
	co_await Sees(H, 42.2, 28.6, 8.5, .55, 1.8f); if (const FBld* B = Which(R, Press)) co_await Reads(H, B, 3.0f); K.Look = 0; co_await Along(H, FKingdom::Run(43, 29, 47, 29), 8.5, .55, 5.0f); co_await Rests(H, 2.0f); co_await Post(H);
	// a tide of it
	co_await Sees(H, 42, 29, 24, .8, 2.0f); co_await Quick(H, 4); for (int32 I = 0; I < 5 && !H.Gone(); I++) { co_await Post(H); co_await Rests(H, 2.8f, .03); } co_await Opens(H, 1, 4.6f); co_await Opens(H, -1, .3f); co_await Sees(H, 31, 31, 30, .55, 2.2f); for (int32 I = 0; I < 3 && !H.Gone(); I++) { co_await Post(H); co_await Rests(H, 2.4f, .02); } co_await Quick(H, 1); co_await Ends(H);
}

// ---------------------------------------------------------------- day three: nobody started it. Shells from abroad hold the river until there are some of our own
static FFBeat Day2(FHand& H)
{
	FFFCountry& K = H.K; FKingdom& R = H.R; int32 Foe = 0; for (int32 I = 0; I < int32(R.Nations.size()); I++) if (R.Nations[I].War) Foe = I; const FString Us = Tx(R.Name); AFFStage* S = H.S;
	auto Front = [&H, Foe] { UE_LOG(LogTemp, Display, TEXT("541| the good hand: the front %d, war %d, army %d against %d, shells %d"), int32(H.R.Nations[Foe].Front), int32(H.R.Nations[Foe].War), int32(H.R.Army), int32(H.R.Nations[Foe].Army), int32(H.R.Store[Shells])); };
	co_await Sees(H, 24, 26, 36, .45, .1f); co_await Rests(H, 4.4f); co_await Opens(H, 2, 5.0f); co_await Opens(H, 1, 1.6f); co_await Buys(H, Shells, 2); co_await Opens(H, -1, .3f);
	co_await Sees(H, 16, 29.5, 15, .30, 1.8f); co_await Row(H, MakeArrayView(Steel1).Left(3)); co_await Sees(H, 14.6, 26.6, 22, .30, 1.3f); co_await Row(H, MakeArrayView(Steel1).Slice(3, 3)); co_await Sees(H, 20.2, 29.8, 16, .30, 1.3f); co_await Row(H, MakeArrayView(Shells1)); co_await Rests(H, 2.2f, .03); Front();
	co_await Sees(H, 27.4, 20.6, 13, .40, 1.7f); co_await Row(H, MakeArrayView(Army1)); co_await Quick(H, 4); co_await Sees(H, 19.4, 32.4, 13, .5, 1.6f); co_await Row(H, MakeArrayView(Steel2)); if (const FBld* B = Which(R, Smelter)) co_await Reads(H, B, 3.0f); K.Look = 0;
	co_await Along(H, FKingdom::Run(21, 30, 24, 30), 8.5, .55, 4.0f); if (const FBld* B = Which(R, Arsenal)) co_await Reads(H, B, 3.0f); K.Look = 0; co_await Post(H); co_await Sees(H, 28.6, 20.2, 9.5, .65, 1.8f); if (const FBld* B = Which(R, Barracks)) co_await Reads(H, B, 3.4f); K.Look = 0; Front();
	// somebody pays for it
	co_await Opens(H, 0, 2.6f); co_await Turns(H, TEXT("Income tax"), &R.Tax, 0, .8, .01, .26); co_await Turns(H, TEXT("Tariff"), &R.Tariff, 0, .8, .01, .04); co_await Opens(H, -1, .3f);
	// the lamps are at a hundred and thirty of a hundred and fifty
	co_await Sees(H, 17.4, 19, 13, .40, 1.8f); co_await Row(H, MakeArrayView(Power2)); co_await Quick(H, 4); if (const FBld* B = Which(R, Power, 1)) co_await Reads(H, B, 3.0f); K.Look = 0; co_await Post(H); co_await Opens(H, 2, 4.0f); co_await Opens(H, -1, .3f); Front();
	// the newspapers go to the big building as well: whoever believes in it fights better. And he pays back what he owes, while he has it
	co_await Sees(H, 43.4, 26.2, 12, .45, 1.8f); co_await Row(H, MakeArrayView(Belief1)); co_await Rests(H, 2.8f, .03); co_await Opens(H, 0, 2.0f); co_await Hits(H, TEXT("Repay ₥800")); { const double A = FMath::Max(0., FMath::Min3(800., R.Money, R.Debt)); R.Money -= A; R.Debt -= A; K.Sound(TEXT("coin")); } co_await H.S->C.Wait(2.0f); co_await Opens(H, -1, .3f);
	// he rings the man
	auto Says = [&H, Foe, Us](int32 I) -> FString { const bool bWar = H.R.Nations[Foe].War; if (!I) return FString::Printf(TEXT("This is %s. We bake more bread than we can eat, and you are dying over a river. Go home tonight and two ships of bread come to you every week."), *Us); return bWar ? FString(TEXT("Then the bread stays here, and the shells come to you. Same ships. You have until midnight.")) : FString(TEXT("Good. The first ship leaves on Monday. Nobody here will say who won.")); };
	co_await Rings(H, Foe, Says); Front();
	// and it goes on, the way it does. At midnight it is nearly won, and the clock sells him five more minutes. They are somebody's
	struct FShot { double X, Y, D, Yaw; }; static const FShot Tour[] = {{25, 29, 9.5, .35}, {29, 20, 10, .8}, {46.5, 30, 13, .3}, {19.5, 29.6, 10, .6}, {13.5, 31, 12, .4}, {31.5, 32, 13, .5}, {42.6, 26.5, 11, .7}, {25.5, 24.5, 15, .9}, {19, 18.6, 11, .5}, {24, 37, 12, .4}}; int32 Sh = 0; H.bFive = R.Nations[Foe].War;
	while (!H.Gone() && R.Nations[Foe].War && S->GetWorld()->GetTimeSeconds() - H.T0 < 560) { const FShot& Q = Tour[Sh++ % UE_ARRAY_COUNT(Tour)]; co_await Post(H); if (H.Gone()) co_return; co_await Quick(H, 4); co_await Sees(H, Q.X, Q.Y, Q.D, Q.Yaw, 1.8f); co_await Rests(H, 2.6f, .03); if (Sh % 3 == 0) { co_await Opens(H, Sh % 2 ? 2 : 4, 3.4f); co_await Opens(H, -1, .3f); Front(); } }
	Front(); co_await Quick(H, 1); co_await Sees(H, 26, 25, 24, .55, 2.0f); co_await Rests(H, 3.4f); co_await Post(H); H.bFive = false; co_await Ends(H);
}

// ---------------------------------------------------------------- day four: growth. He turns the shift down, which nobody does
static FFBeat Day3(FHand& H)
{
	FFFCountry& K = H.K; FKingdom& R = H.R; co_await Sees(H, 35, 18, 32, .35, .1f); co_await Rests(H, 2.4f); co_await Opens(H, 0, 2.4f); co_await Turns(H, TEXT("Shift"), &R.Shift, 4, 20, 1, 8); co_await Turns(H, TEXT("Wages"), &R.Wage, .3, 2.5, .05, 1.2); co_await Opens(H, -1, .3f); if (R.Orders[Shells] > 0) { co_await Opens(H, 1, .8f); FVector2D To; if (H.Beside(UTF8_TO_TCHAR(Good(Shells).Name), TEXT("−"), To)) co_await Goes(H, To); while (R.Orders[Shells] > 0) { co_await H.S->C.Wait(.25f); co_await Clicks(H); R.Orders[Shells] = FMath::Max(0., R.Orders[Shells] - 4); K.Sound(TEXT("tick"), .4f); } co_await H.S->C.Wait(1); co_await Opens(H, -1, .3f); }
	// oil and grain make a pill
	co_await Sees(H, 36.4, 15.6, 14.5, .30, 1.8f); co_await Row(H, MakeArrayView(Doses).Left(3)); co_await Row(H, MakeArrayView(Doses).Slice(3, 2)); co_await Quick(H, 2); co_await Sees(H, 32, 22.8, 25, .25, 1.5f); co_await Row(H, MakeArrayView(Doses).Right(2)); co_await Sees(H, 40, 16, 9, .5, 1.6f); if (const FBld* B = Which(R, Derrick)) co_await Reads(H, B, 3.0f); co_await Sees(H, 35, 16, 9, .5, 1.4f); if (const FBld* B = Which(R, Lab)) co_await Reads(H, B, 3.6f); K.Look = 0;
	co_await Along(H, Both(FKingdom::Run(34, 17, 34, 25), FKingdom::Run(33, 25, 28, 25)), 9.5, .45, 8.5f); co_await Rests(H, 1.6f); co_await Post(H);
	// somewhere to be tired in
	co_await Sees(H, 29.6, 23, 10.5, .60, 1.4f); co_await Row(H, MakeArrayView(Homes)); co_await Rests(H, 2.4f, .03); co_await Opens(H, 4, 5.0f); co_await Opens(H, -1, .3f); co_await Post(H);
	// one of them over there pays extra for it
	co_await Opens(H, 2, 5.0f); co_await Opens(H, -1, .3f); co_await Sees(H, 45, 32.4, 13, .35, 1.8f); co_await Row(H, MakeArrayView(Sells)); co_await Along(H, Both(FKingdom::Run(44, 33, 47, 33), FKingdom::Run(47, 32, 47, 31)), 8.5, .35, 5.5f); co_await Rests(H, 2.0f, .03); co_await Post(H);
	co_await Sees(H, 34, 24, 34, .75, 2.4f); co_await Quick(H, 4); for (int32 I = 0; I < 6 && !H.Gone(); I++) { co_await Post(H); co_await Rests(H, 2.6f, .03); } co_await Quick(H, 1); co_await Ends(H);
}

// ---------------------------------------------------------------- day five: he writes one himself, and forty-eight people who are asleep or dead decide
static FFBeat Day4(FHand& H)
{
	FFFCountry& K = H.K; FKingdom& R = H.R; FFFCountry* Kp = &K; co_await Sees(H, 26, 26, 17, .55, .1f); co_await Rests(H, 2.6f); co_await Opens(H, 3, 5.0f); const FString T = TEXT("Whoever turns the shift dial works that shift first."); co_await Types(H, T); co_await Hits(H, TEXT("Put it to a vote")); K.Sound(TEXT("stamp"), .5f);
	for (int32 Go = 0; Go < 2 && R.Laws.empty(); Go++)
	{
		if (Go) { co_await Opens(H, 3, 1.4f); co_await Types(H, T); co_await Hits(H, TEXT("Skip the vote")); } K.Legislate(T, Go > 0, nullptr); K.Tab = -1; for (int32 I = 0; I < 9 && !K.Table; I++) { co_await Rests(H, 1, .03); if (I < 8 && !K.Table) co_await H.S->C.WaitOr([Kp] { return Kp->Table.IsSet(); }, 4); } if (!K.Table) UE_LOG(LogTemp, Display, TEXT("541| the good hand: no word from the clerks in 45 s"));
		if (K.Table) { const FString Nm = K.Table->Title; UE_LOG(LogTemp, Display, TEXT("541| the good hand: %s: %s %s"), *Nm, *K.Table->Body, *K.Table->Foot); co_await H.S->C.Wait(FMath::Clamp(5 + K.Table->Body.Len() / 30.f, 6.f, 11.f)); co_await Hits(H, TEXT("Go on")); if (K.Table && K.Table->Title == Nm) K.Choose(0); co_await H.S->C.Wait(1.6f); }
	}
	// the yellow rock
	co_await Sees(H, 9.4, 10, 14, .40, 2.4f); co_await Row(H, MakeArrayView(Rock)); co_await Quick(H, 2); co_await Rests(H, 2.4f, .03); co_await Opens(H, 1, 1.6f); co_await Buys(H, Machines, 2); co_await Opens(H, -1, .3f); co_await Post(H);
	co_await Sees(H, 7.6, 26, 15, .35, 2.0f); co_await Row(H, MakeArrayView(Hall)); if (const FBld* B = Which(R, Enrich)) co_await Reads(H, B, 3.6f); K.Look = 0; co_await Post(H); co_await Sees(H, 8.4, 28.4, 16, .35, 1.2f); co_await Row(H, MakeArrayView(Light)); co_await Sees(H, 7.4, 26.4, 9.5, .6, 1.6f); co_await Quick(H, 4); for (int32 I = 0; I < 4 && !H.Gone(); I++) { co_await Post(H); co_await Rests(H, 2.6f, .03); }
	if (const FBld* B = Which(R, Reactor)) co_await Reads(H, B, 4.0f); K.Look = 0; co_await Opens(H, 2, 4.4f); co_await Opens(H, -1, .3f);
	// all of it, at night, with the lamps on
	co_await Sees(H, 9.4, 10, 10, .7, 2.2f); co_await Rests(H, 2.6f, .03); co_await Post(H); co_await Sees(H, 26, 25, 46, .55, 3.2f); for (int32 I = 0; I < 5 && !H.Gone(); I++) { co_await Post(H); co_await Rests(H, 2.8f, .03); } co_await Quick(H, 1); co_await Ends(H);
}

// ---------------------------------------------------------------- the last one: peace. He does what everybody does for it, and it is all right for most of a day
static FFBeat Day5(FHand& H)
{
	FFFCountry& K = H.K; FKingdom& R = H.R; AFFStage* S = H.S; FFFCountry* Kp = &K; int32 Foe = 0; for (int32 I = 0; I < int32(R.Nations.size()); I++) if (!R.Nations[I].Ash && R.Nations[I].Nukes > 0 && (!R.Nations[Foe].Nukes || R.Nations[I].Rel < R.Nations[Foe].Rel)) Foe = I; const FString Us = Tx(R.Name); const int32 Theirs = R.Nations[Foe].Nukes;
	co_await Sees(H, 24, 27, 40, .5, .1f); co_await Rests(H, 2.6f); co_await Opens(H, 2, 6.0f); co_await Opens(H, -1, .3f);
	// the same rods that light the lamps
	co_await Sees(H, 5.6, 31.4, 21, .35, 2.2f); co_await Row(H, MakeArrayView(Peace1).Left(4)); co_await Row(H, MakeArrayView(Peace1).Slice(4, 2)); co_await Row(H, MakeArrayView(Peace1).Right(2)); co_await Quick(H, 2); co_await Sees(H, 4.6, 31, 11, .6, 1.6f); if (const FBld* B = Which(R, Quiet)) co_await Reads(H, B, 4.4f); K.Look = 0; co_await Post(H); co_await Opens(H, 1, 1.6f); co_await Buys(H, Machines, 4); co_await Opens(H, -1, .3f); /* the hall next door eats eight machines a day, and there were eight */
	co_await Sees(H, 19, 25.6, 13, .5, 2.0f); co_await Row(H, MakeArrayView(Silo1)); if (const FBld* B = Which(R, Silo)) co_await Reads(H, B, 3.6f); K.Look = 0; co_await Rests(H, 1.6f, .03); co_await Post(H);
	co_await Sees(H, 4.2, 33.6, 9.5, .6, 1.8f); for (int32 I = 0; I < 14 && R.Store[Warhead] < 1 && !H.Gone(); I++) { co_await Rests(H, 2.6f, .03); co_await Post(H); if (const FBld* B = Which(R, Quiet); B && I % 4 == 0) UE_LOG(LogTemp, Display, TEXT("541| the good hand: the quiet works at %d of a hundred hold %d rods, %d steel, %d machines; in the store %d steel, %d machines; %d a day ordered; power %d of a hundred"), int32(B->Eff * 100), int32(B->Inv[Rods]), int32(B->Inv[Steel]), int32(B->Inv[Machines]), int32(R.Store[Steel]), int32(R.Store[Machines]), int32(R.Orders[Machines]), int32(R.PowerK * 100)); } if (const FBld* B = Which(R, Silo)) { co_await Sees(H, 19, 25.6, 10.5, .7, 2.0f); co_await Reads(H, B, 3.4f); } K.Look = 0;
	// now that it is there, he tells them
	co_await Rings(H, Foe, [Us, Theirs](int32 I) -> FString { return !I ? FString::Printf(TEXT("This is %s. You have %d of them, and now we have one too. Nobody can use it, so nobody will. I think that is called peace."), *Us, Theirs) : FString(TEXT("Good. Then we agree about everything. Sleep well. One of us should.")); }); co_await Post(H);
	// everybody in it, by name
	co_await Sees(H, 26, 26, 21, .75, 2.0f); co_await Opens(H, 4, 7.0f); co_await Opens(H, -1, .3f); co_await Post(H); co_await Rests(H, 2.4f, .03);
	// and then somebody turns the key, because it is there
	if (!R.bAsh && !H.Gone())
	{
		co_await Opens(H, 2, 3.4f); co_await Post(H); TSharedRef<TOptional<FVector2D>> To = MakeShared<TOptional<FVector2D>>(); co_await Finds(H, TEXT("Launch"), Foe, To); if (To->IsSet()) co_await Goes(H, To->GetValue(), .6f);
		co_await S->C.Wait(2.2f); co_await Clicks(H); S->Launch(Foe); if (!K.Table) UE_LOG(LogTemp, Display, TEXT("541| the good hand: nothing to launch, %d in the store"), int32(R.Store[Warhead])); for (int32 I = 0; I < 2 && K.Table; I++) co_await Answers(H);
	}
	co_await S->C.UntilOr([Kp] { return Kp->bBurning; }, 3); if (K.bBurning) { K.Tab = -1; H.Dot->bSeen = false; co_await S->C.UntilOr([Kp] { return !Kp->bBurning; }, 150); co_await S->C.Wait(1.6f); H.Dot->bSeen = true; H.Seen[2] = 0; UE_LOG(LogTemp, Display, TEXT("541| the good hand: it has burned: %s left, %s dead"), *Many(R.Pop), *Many(R.Toll())); }
	// what is left, by name
	co_await Quick(H, 1); co_await Sees(H, 26, 27, 24, .55, 3.0f); co_await Rests(H, 4.5f, .02); co_await Post(H); co_await Opens(H, 4, 7.0f); co_await Opens(H, -1, .3f); co_await Sees(H, 24, 35, 14, .45, 3.0f); co_await Rests(H, 4.5f, .02); co_await Post(H); co_await Sees(H, 26, 26, 44, .55, 4.0f); co_await Rests(H, 3.5f, .02); co_await Ends(H);
}

FFBeat Plays(AFFStage* S, int32 Day)
{
	FHand H(S); FFFCountry& K = H.K; K.Speed = 1; co_await S->C.Wait(2.3f); H.Dot->bSeen = true; UE_LOG(LogTemp, Display, TEXT("541| the good hand: day %d begins, money %s"), Day + 1, *Many(H.R.Money));
	switch (Day) { case 0: co_await Day0(H); break; case 1: co_await Day1(H); break; case 2: co_await Day2(H); break; case 3: co_await Day3(H); break; case 4: co_await Day4(H); break; default: co_await Day5(H); break; } Tells(H, Day); K.Tool = -1; K.Finger.Reset(); while (true) { H.Dot->bSeen = !H.Gone(); co_await S->C.Wait(.2f); }
}
}
bool FFPlaysWell(int32 Day) { static const bool b = [] { FString D; return FParse::Value(FCommandLine::Get(), TEXT("FFReel="), D) || FParse::Param(FCommandLine::Get(), TEXT("FFGood")); }(); return b && Day < 6; }
FFBeat FFGoodDay(AFFStage* S, int32 Day) { return FFGood::Plays(S, Day); }
