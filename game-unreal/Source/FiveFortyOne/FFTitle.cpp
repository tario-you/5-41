// The first thing there is: the time, and any key. And how to stop, and come back tomorrow
#include "GenericPlatform/GenericPlatformInputDeviceMapper.h"
#include "FFStage.h"
#include "FFLives.h"
#include "FFCountry.h"
#include "FFFigure.h"
#include "FFHero.h"
#include "FFHud.h"
#include "Framework/Application/SlateApplication.h"
#include "Engine/Engine.h"
#include "Engine/GameViewportClient.h"
#include "HAL/PlatformMisc.h"
#include "Kismet/GameplayStatics.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Misc/App.h"
#include "Misc/CommandLine.h"
#include "Misc/ConfigCacheIni.h"
#include "Misc/DelayedAutoRegister.h"
#include "HAL/IConsoleManager.h"
#include "Misc/PackageName.h"
#include "Misc/Parse.h"
#include "Styling/CoreStyle.h"
#include "Widgets/Images/SImage.h"
#include "Widgets/Input/SMultiLineEditableTextBox.h"
#include "Widgets/Layout/SBorder.h"
#include "Widgets/Layout/SBox.h"
#include "Widgets/Layout/SDPIScaler.h"
#include "Widgets/Layout/SWidgetSwitcher.h"
#include "Widgets/SBoxPanel.h"
#include "Widgets/SOverlay.h"
#include "Widgets/Text/STextBlock.h"

static const FLinearColor Milk(.92f, .90f, .86f), Quiet(.62f, .60f, .56f); static bool bAtFirst = false, bMute = false; // the first screen is up; he turned the sound off

// a word that can be pressed
class SFFWord : public SCompoundWidget
{
public:
	SLATE_BEGIN_ARGS(SFFWord) : _Px(20), _Bold(false) {} SLATE_ARGUMENT(FString, Text) SLATE_ARGUMENT(float, Px) SLATE_ARGUMENT(bool, Bold) SLATE_ARGUMENT(TFunction<void()>, Do) SLATE_ARGUMENT(TFunction<void()>, Over) SLATE_ATTRIBUTE(FText, Says) SLATE_END_ARGS()
	static TArray<TPair<FString, TWeakPtr<SWidget>>>& All() { static TArray<TPair<FString, TWeakPtr<SWidget>>> L; return L; }
	// a real click, by the road a real one takes: whatever lies on top of the word gets it (-FFHands)
	static void Click(const FString& T) { for (const auto& Q : All()) if (const TSharedPtr<SWidget> S = Q.Value.Pin(); S.IsValid() && Q.Key.StartsWith(T)) { const FGeometry G = S->GetTickSpaceGeometry(); const FVector2D P = FVector2D(G.LocalToAbsolute(G.GetLocalSize() * .5)); FSlateApplication& Ap = FSlateApplication::Get(); FPointerEvent E(0, P, P, TSet<FKey>{EKeys::LeftMouseButton}, EKeys::LeftMouseButton, 0, FModifierKeysState()); const FWidgetPath Path = Ap.LocateWindowUnderMouse(P, Ap.GetInteractiveTopLevelWindows(), false); UE_LOG(LogTemp, Display, TEXT("541| clicks \"%s\" at %.0f %.0f (%.0f wide), on a %s"), *Q.Key, P.X, P.Y, G.GetLocalSize().X, Path.IsValid() ? *Path.GetLastWidget()->GetTypeAsString() : TEXT("nothing")); if (Path.IsValid()) { Ap.RoutePointerDownEvent(Path, E); Ap.RoutePointerUpEvent(Path, E); } return; } UE_LOG(LogTemp, Display, TEXT("541| no such word: %s"), *T); }
	void Construct(const FArguments& A) { Do = A._Do; Over = A._Over; All().RemoveAll([](const auto& Q) { return !Q.Value.IsValid(); }); All().Add({A._Text, AsShared()}); SetCursor(EMouseCursor::Hand); const TAttribute<FText> Tx = A._Says.IsSet() ? A._Says : TAttribute<FText>(FText::FromString(A._Text)); FSlateFontInfo Ff = FFFace(A._Bold ? TEXT("Besley-Bold.ttf") : TEXT("Besley-Medium.ttf"), A._Px); Ff.OutlineSettings.OutlineSize = 2; Ff.OutlineSettings.OutlineColor = FLinearColor(0, 0, 0, .66f); ChildSlot [ SNew(STextBlock).Font(Ff).Text(Tx).ShadowOffset(FVector2D(0, 1.5)).ShadowColorAndOpacity(FLinearColor(0, 0, 0, .8f)).ColorAndOpacity_Lambda([this] { return FSlateColor(IsHovered() ? FLinearColor(1, 1, .96f) : FLinearColor(.76f, .72f, .63f)); }) ]; }
	virtual void OnMouseEnter(const FGeometry& G, const FPointerEvent& E) override { SCompoundWidget::OnMouseEnter(G, E); if (Over) Over(); } virtual FReply OnMouseButtonDown(const FGeometry&, const FPointerEvent&) override { return FReply::Handled(); } virtual FReply OnMouseButtonUp(const FGeometry&, const FPointerEvent&) override { if (Do) Do(); return FReply::Handled(); }
private:
	TFunction<void()> Do, Over;
};

static const TPair<const TCHAR*, const TCHAR*> Doings[] = {{TEXT("Set"), TEXT("Charge the front line")}, {TEXT("Works"), TEXT("Work the shell line")}, {TEXT("Ward"), TEXT("Try to save him")}, {TEXT("Bakery"), TEXT("Bake before dawn")}, {TEXT("News"), TEXT("Write the news")}, {TEXT("Room"), TEXT("Take a word out of it")}, {TEXT("Kitchen"), TEXT("Fill in the form")}, {TEXT("Hall"), TEXT("Stamp other people’s taxes")}, {TEXT("Road"), TEXT("Burn the evidence")}, {TEXT("Count"), TEXT("Run along the graph")}, {TEXT("Table"), TEXT("Command the platoons")}, {TEXT("Lift"), TEXT("Run the lift")}, {TEXT("Mine"), TEXT("Dig toward the tapping")}, {TEXT("Train"), TEXT("Punch the tickets")}, {TEXT("Exchange"), TEXT("Connect the calls")},
	{TEXT("Statue"), TEXT("Be the statue")}, {TEXT("Gallows"), TEXT("Stand by the lever")}, {TEXT("Queue"), TEXT("Hold your place")}, {TEXT("Pitch"), TEXT("Pitch the idea")}, {TEXT("Office"), TEXT("Run the factory floor")}, {TEXT("Date"), TEXT("Have dinner with the Clock")}, {TEXT("Senate"), TEXT("Work the Senate")}, {TEXT("Rally"), TEXT("Give the speech")}, {TEXT("Note"), TEXT("Play one note")}, {TEXT("Plan"), TEXT("Balance the plan")}, {TEXT("Silo"), TEXT("Hold the launch key")}, {TEXT("Top"), TEXT("Mop the ministry")}, {TEXT("Bed"), TEXT("Be the richest man")}, {TEXT("Reel"), TEXT("Wind the clock")}, {TEXT("Land"), TEXT("Run the country")}, {TEXT("Night"), TEXT("Play the Clock at chess")}};
FString FFKeptLand(); void FFBackToLand(AFFStage* S); bool FFCarryOn(AFFStage* S); void FFJump(AFFStage* S, const FString& Map, float At); void FFJump(AFFStage* S, int32 Down, float At); int32 FFDown(); // FFStage.cpp
bool FFInStory(const FString& Map); /* FFStage.cpp */ bool FFSolved(int32 Now = -1); // FFKeep.cpp
struct FFFWhen { const TCHAR* Map; float At; const TCHAR* Says; };
static const FFFWhen Whens[] = {{TEXT("Set"), 1000, TEXT("In the tent")}, {TEXT("Set"), 58, TEXT("Run with the others")}, {TEXT("Set"), 8, TEXT("Down in our trench")}, {TEXT("Set"), -1.2f, TEXT("Over the top")}, {TEXT("Set"), -45, TEXT("Halfway across")}, {TEXT("Set"), -84, TEXT("Into their trench")}, {TEXT("Set"), -106, TEXT("Inside the works")}, {TEXT("Works"), 1000, TEXT("Work the shell line")}, {TEXT("Works"), 2, TEXT("Something blue in the rags")}, {TEXT("Works"), 3, TEXT("Write to him")}, {TEXT("Works"), 4, TEXT("Draw on a shell")}, {TEXT("Works"), 5, TEXT("The gate, at six")}, {TEXT("Bakery"), 3, TEXT("The paper under the door")}, {TEXT("Bakery"), 4, TEXT("Nine o’clock")}, {TEXT("News"), 3, TEXT("Three words")}, {TEXT("News"), 5, TEXT("The trial")}, {TEXT("Room"), 1000, TEXT("At his desk")}, {TEXT("Room"), 2, TEXT("Monday: two words")}, {TEXT("Room"), 3, TEXT("Wednesday: up the tube")}, {TEXT("Room"), 4, TEXT("The telephone, at one")}, {TEXT("Room"), 5, TEXT("Thursday, at four")}};
static bool bTimes = false; void FFTimes(AFFStage* S, bool b) { bTimes = b; S->Held(b); } // Tab
// Two lines and nothing to choose (12-28: "You just write 5:41 on the screen and then it says press anywhere to continue"). Any key, any button; whoever has been here before carries on where they were
FFBeat AFFStage::Title(TSharedRef<bool> bGo)
{
	AFFHero& M = *Me; FString Pick_; if (FParse::Value(FCommandLine::Get(), TEXT("FFPick="), Pick_)) { if (Pick_ == TEXT("Back")) FFBackToLand(this); else if (Pick_ == TEXT("Set")) *bGo = true; else Only(Pick_); co_return; } // (a test goes straight to one of them)
	bTitle = bAtFirst = true; TSharedRef<float> Ink = MakeShared<float>(0.f); auto Words = [Ink](const TCHAR* File, float Px, const TCHAR* S, FLinearColor Of, float Under) { return SNew(STextBlock).Font(FFFace(File, Px)).Text(FText::FromString(S)).ColorAndOpacity_Lambda([Ink, Of] { FLinearColor Col = Of; Col.A = *Ink; return FSlateColor(Col); }).ShadowOffset(FVector2D(0, 2)).ShadowColorAndOpacity_Lambda([Ink, Under] { return FLinearColor(0, 0, 0, Under * *Ink); }); }; /* the time is dark on the pale sky, the line under it light on the mud */
	TWeakPtr<SWidget> Whole; TSharedRef<SDPIScaler> P = SNew(SDPIScaler).Visibility(EVisibility::HitTestInvisible) [ SNew(SOverlay) + SOverlay::Slot().HAlign(HAlign_Center).VAlign(VAlign_Center).Padding(0, 0, 0, 90) [ Words(TEXT("Besley-Bold.ttf"), 150, FFSolved() ? TEXT("5:42") : TEXT("5:41"), FLinearColor(.012f, .012f, .014f), 0) ] + SOverlay::Slot().HAlign(HAlign_Center).VAlign(VAlign_Bottom).Padding(0, 0, 0, 120) [ Words(TEXT("Besley-Regular.ttf"), 22, TEXT("Press anywhere to continue"), FLinearColor(1, 1, 1), .85f) ] ];
	Whole = P; P->SetDPIScale(TAttribute<float>::CreateLambda([Whole] { const TSharedPtr<SWidget> S = Whole.Pin(); const float Tall = S.IsValid() ? S->GetTickSpaceGeometry().GetLocalSize().Y : 0; return Tall > 100 ? Tall / 720.f : 1.f; })); if (GEngine && GEngine->GameViewport) GEngine->GameViewport->AddViewportWidgetContent(P, 14);
	M.bSeated = true; M.bOn = false; M.X = 3.2; M.Z = 9; M.Y = Ground(M.X, M.Z); M.Eye = 3.1f; M.Yaw = M.WantYaw = .10f; M.Pitch = M.WantPitch = -.02f; M.Fov = 52; M.Lid = M.LidWant = 0; const int32 Run = Every([this](float) { Me->Z = 9 - 1.6 * (1 - FMath::Exp(-Film / 45)); Me->WantYaw = .10f + FMath::Sin(Film * .05f) * .03f; });
	Pointer(false); FSlateApplication::Get().SetAllUserFocusToGameViewport(); Music(TEXT("ash")); Loop(TEXT("wind"), .25f); co_await C.Wait(.4f); Go(1.4f, [this, Ink](float K) { W->Black = 1 - K; *Ink = K; }); co_await C.Wait(.3f); M.bAny = false; M.bTold = true; const float T0 = Film;
	co_await C.Until([this, T0] { return Me->bAny || (Me->bRobot && Film - T0 > 2.5f); }); UE_LOG(LogTemp, Display, TEXT("541| the first screen (%s) is over after %.1f s, %s"), FFSolved() ? TEXT("5:42") : TEXT("5:41"), Film - T0, Me->bAny ? TEXT("by a key") : TEXT("by the script")); Me->bTold = false; { const float B0 = W->Black; Music(nullptr); co_await C.Tween(.45f, [this, Ink, B0](float K) { W->Black = FMath::Lerp(B0, 1.f, K); *Ink = FMath::Min(*Ink, 1 - K); }); }
	Stop(Run); if (GEngine && GEngine->GameViewport) GEngine->GameViewport->RemoveViewportWidgetContent(P); M.Fov = 70; Hush(TEXT("wind")); bTitle = bAtFirst = false; if (FFCarryOn(this)) co_return; Discard(); Afresh(); Fallen0(); if (FFOnPath()) { FFJump(this, 0, 1000); co_return; } *bGo = true;
}

// ---------------------------------------------------------------- stopping
class SFFHeld : public SCompoundWidget
{
public:
	SLATE_BEGIN_ARGS(SFFHeld) {} SLATE_ARGUMENT(TWeakObjectPtr<AFFStage>, On) SLATE_END_ARGS()
	void Construct(const FArguments& A)
	{
		TWeakObjectPtr<AFFStage> S = A._On; TSharedRef<SVerticalBox> Menu = SNew(SVerticalBox); auto Row = [&Menu](TSharedRef<SWidget> Wg, float Gap = 5) { Menu->AddSlot().AutoHeight().HAlign(HAlign_Center).Padding(0, Gap) [ Wg ]; }; auto Word = [](const TCHAR* T, TFunction<void()> Do) { return SNew(SFFWord).Text(T).Px(22).Do(MoveTemp(Do)); };
		Row(SNew(STextBlock).Font(FFFace(TEXT("Besley-Bold.ttf"), 40)).ColorAndOpacity(Milk).Text(FText::FromString(TEXT("Paused"))), 14);
		Row(Word(TEXT("Resume"), [S] { if (S.IsValid()) S->Held(false); })); Row(Word(TEXT("Skip this scene"), [S] { if (S.IsValid()) { S->Held(false); const bool b = FFSolved(); S->Leave(); FFSolved(b); /* gone past is not finished */ } })); Row(Word(TEXT("Jump in time"), [this] { Page->SetActiveWidgetIndex(1); })); Row(Word(TEXT("Start over"), [S] { if (S.IsValid()) { S->Held(false); AFFStage::Discard(); S->ToTitle(); } }));
		Row(SNew(SFFWord).Px(22).Says_Lambda([] { return FText::FromString(FApp::GetVolumeMultiplier() > 0 ? TEXT("Sound: on") : TEXT("Sound: off")); }).Do([] { bMute = FApp::GetVolumeMultiplier() > 0; FApp::SetVolumeMultiplier(bMute ? 0 : 1); })); Row(Word(TEXT("Quit"), [] { FPlatformMisc::RequestExit(false); }));
		Row(SNew(STextBlock).Font(FFFace(TEXT("Besley-Regular.ttf"), 13)).Justification(ETextJustify::Center).LineHeightPercentage(1.4f).ColorAndOpacity(Quiet).WrapTextAt(560).Text(FText::FromString(TEXT("Move: W A S D.  Run: Shift.  Jump: Space.  Crouch: C.  Use: E or click.  Shoot: click.  Skip talking: Space.  Jump in time: Tab."))), 22);
		TSharedRef<SHorizontalBox> Cols = SNew(SHorizontalBox); struct FRow { FString Map, Says; float At; }; TArray<FRow> L; const FString Here = S.IsValid() ? UGameplayStatics::GetCurrentLevelName(S.Get()) : FString(); for (const FFFWhen& Q : Whens) L.Add({Q.Map, Q.Says, Q.At}); if (!FFKeptLand().IsEmpty()) L.Add({TEXT("="), TEXT("Back to ") + FFKeptLand(), 1000}); for (const auto& Q : Doings) if (FFInStory(Q.Key) && FCString::Strcmp(Q.Key, TEXT("Set")) && FCString::Strcmp(Q.Key, TEXT("Works")) && FPackageName::DoesPackageExist(FString(TEXT("/Game/Maps/")) + Q.Key)) L.Add({FString(Q.Key), FString(Q.Value), 1000}); if (FFOnPath()) { L.Reset(); for (int32 I = 0; I <= FFReached(); I++) if (FFLifeAt(I)) L.Add({FString::Printf(TEXT("#%d"), I), FFLifeCalled(I), 1000}); } const int32 Half = FFOnPath() ? L.Num() : (L.Num() + 2) / 3; // on the thread: the lives there have been
		for (int32 J = 0; J < 3; J++) { TSharedRef<SVerticalBox> Col = SNew(SVerticalBox); for (int32 I = J * Half; I < FMath::Min(L.Num(), (J + 1) * Half); I++) { const FString Mp = L[I].Map; const float At = L[I].At; Col->AddSlot().AutoHeight().HAlign(HAlign_Left).Padding(0, 3.f) [ SNew(SFFWord).Text(L[I].Says).Px(15.5f).Bold(Mp == Here || Mp == FString::Printf(TEXT("#%d"), FFDown())).Do([S, Mp, At] { if (!S.IsValid()) return; S->Held(false); if (Mp.StartsWith(TEXT("#"))) FFJump(S.Get(), FCString::Atoi(*Mp + 1), At); else if (Mp == TEXT("=")) FFBackToLand(S.Get()); else if (Mp == TEXT("Land")) S->Only(Mp); else FFJump(S.Get(), Mp, At); }) ]; } Cols->AddSlot().AutoWidth().Padding(26, 0) [ Col ]; }
		TSharedRef<SWidget> Some = SNew(SVerticalBox) + SVerticalBox::Slot().AutoHeight().HAlign(HAlign_Center).Padding(0, 0, 0, 22) [ SNew(STextBlock).Font(FFFace(TEXT("Besley-Bold.ttf"), 34)).ColorAndOpacity(Milk).Text(FText::FromString(TEXT("Jump in time"))) ] + SVerticalBox::Slot().AutoHeight().HAlign(HAlign_Center) [ Cols ] + SVerticalBox::Slot().AutoHeight().HAlign(HAlign_Center).Padding(0, 16, 0, 0) [ Word(TEXT("Back"), [this] { Page->SetActiveWidgetIndex(0); }) ];
		ChildSlot [ SNew(SDPIScaler).DPIScale_Lambda([this] { const float Tall = GetTickSpaceGeometry().GetLocalSize().Y; return Tall > 100 ? Tall / 720.f : 1.f; }) [ SNew(SBorder).BorderImage(FCoreStyle::Get().GetBrush("GenericWhiteBox")).BorderBackgroundColor(FLinearColor(0, 0, 0, .80f)).HAlign(HAlign_Center).VAlign(VAlign_Center) [ SAssignNew(Page, SWidgetSwitcher) + SWidgetSwitcher::Slot().HAlign(HAlign_Center).VAlign(VAlign_Center) [ Menu ] + SWidgetSwitcher::Slot().HAlign(HAlign_Center).VAlign(VAlign_Center) [ Some ] ] ] ]; if (bTimes) { bTimes = false; Page->SetActiveWidgetIndex(1); }
	}
private:
	TSharedPtr<SWidgetSwitcher> Page;
};
// -FFTimes=Into: a test presses Tab by the road a real key takes, nine seconds in, and clicks the moment whose name begins like that
static TSharedPtr<SWidget>& Sheet_ = *new TSharedPtr<SWidget>;   // (never torn down at the very end: whoever quit with the list open left it to the last moment, when the engine's own text was gone already, and the game "quit unexpectedly": 12-28, 6:57 PM)
void FFTimesTest(float Film)
{
	static FString Name; static int32 At = -1; static double Since = 0; if (At < 0) At = FParse::Value(FCommandLine::Get(), TEXT("FFTimes="), Name) ? 1 : 0; if (At < 1 || At > 3) return;
	UWorld* World_ = GEngine && GEngine->GameViewport ? GEngine->GameViewport->GetWorld() : nullptr; APlayerController* P = World_ ? World_->GetFirstPlayerController() : nullptr; if (!P) return; const bool bOpen = Sheet_.IsValid(); const double Now = FPlatformTime::Seconds();
	if (At == 1 && Film > 9)
	{
		FSlateApplication& Ap = FSlateApplication::Get(); Ap.SetAllUserFocusToGameViewport(); /* (a game nobody sees has no keyboard until it is given one: 12-28, 4:40 PM the key went nowhere) */ At = 2; Since = Now;
		const bool bHeard = Ap.ProcessKeyDownEvent(FKeyEvent(EKeys::Tab, FModifierKeysState(), IPlatformInputDeviceMapper::Get().GetDefaultInputDevice(), false, 0, 9)); Ap.ProcessKeyDownEvent(FKeyEvent(EKeys::J, FModifierKeysState(), IPlatformInputDeviceMapper::Get().GetDefaultInputDevice(), false, 0, 38)); UE_LOG(LogTemp, Display, TEXT("541| the test presses Tab: %s, and J beside it"), bHeard ? TEXT("taken") : TEXT("not taken"));
	}
	else if (At == 2 && Now - Since > .2) { At = 3; FSlateApplication::Get().ProcessKeyUpEvent(FKeyEvent(EKeys::Tab, FModifierKeysState(), IPlatformInputDeviceMapper::Get().GetDefaultInputDevice(), false, 0, 9)); UE_LOG(LogTemp, Display, TEXT("541| Tab was %s for the game, J %s, the list is %s"), P->IsInputKeyDown(EKeys::Tab) ? TEXT("down") : TEXT("not down"), P->IsInputKeyDown(EKeys::J) ? TEXT("down") : TEXT("not down"), bOpen ? TEXT("open") : TEXT("shut"));
		if (!bOpen) for (EInputEvent E : {IE_Pressed, IE_Released}) P->InputKey(FInputKeyEventArgs(GEngine->GameViewport->Viewport, FInputDeviceId::CreateFromInternalId(0), EKeys::Tab, E, FPlatformTime::Cycles64())); } // then by the road the test's W, A, S and D take
	else if (At == 3 && Now - Since > 4) { At = 4; UE_LOG(LogTemp, Display, TEXT("541| the list is %s, a click on \"%s\""), bOpen ? TEXT("open") : TEXT("shut"), *Name); SFFWord::Click(Name); }
}
// He goes to another window: the game is held, and this Mac has all of itself back until he returns (12-28, 7:13 AM: it went on drawing at full speed behind whatever was in front of it). Not for a test nobody sees: that one is never in front
static FDelayedAutoRegisterHelper FFAway(EDelayedRegisterRunPhase::EndOfEngineInit, []
{
	if (GIsEditor || IsRunningCommandlet() || !FSlateApplication::IsInitialized() || FParse::Param(FCommandLine::Get(), TEXT("RenderOffscreen")) || FParse::Param(FCommandLine::Get(), TEXT("nullrhi"))) return;
	if (IConsoleVariable* V = IConsoleManager::Get().FindConsoleVariable(TEXT("t.IdleWhenNotForeground"))) V->Set(1, ECVF_SetByConsole);
	FSlateApplication::Get().OnApplicationActivationStateChanged().AddLambda([](bool bIn) { if (bIn) { if (bMute) FApp::SetVolumeMultiplier(0); return; } UWorld* At = GEngine && GEngine->GameViewport ? GEngine->GameViewport->GetWorld() : nullptr; AFFStage* S = At && !bAtFirst ? ::Cast<AFFStage>(UGameplayStatics::GetActorOfClass(At, AFFStage::StaticClass())) : nullptr; if (S) { S->Held(true); UE_LOG(LogTemp, Display, TEXT("541| gone to another window: held")); } });
});

void AFFStage::Held(bool b)
{
	if (b == Sheet_.IsValid() || !GEngine || !GEngine->GameViewport) return; UGameplayStatics::SetGamePaused(this, b); static bool bMouse = false; APlayerController* P = GetWorld()->GetFirstPlayerController();
	if (b) { bMouse = P && P->bShowMouseCursor; Sheet_ = SNew(SFFHeld).On(this); GEngine->GameViewport->AddViewportWidgetContent(Sheet_.ToSharedRef(), 20); Pointer(true); }
	else { GEngine->GameViewport->RemoveViewportWidgetContent(Sheet_.ToSharedRef()); Sheet_.Reset(); Pointer(bMouse); FSlateApplication::Get().SetAllUserFocusToGameViewport(); }
}
