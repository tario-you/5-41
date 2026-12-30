#include "FFHero.h"
#include "Misc/App.h"
#include "Camera/CameraComponent.h"
#include "Components/InputComponent.h"
#include "Components/PointLightComponent.h"
#include "Engine/GameViewportClient.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "FFFigure.h"
#include "FFHerd.h"
#include "GameFramework/PlayerController.h"
#include "InputKeyEventArgs.h"
#include "Kismet/GameplayStatics.h"
#include "Materials/MaterialInstanceDynamic.h"

static float Damp(float A, float B, float K, float Dt) { return FMath::Lerp(A, B, 1 - FMath::Exp(-K * Dt)); }
static float Clamp01(float V) { return FMath::Clamp(V, 0.f, 1.f); }

float AFFHero::Heavy = 0;
void FFTold(bool bGoal, const FString& S);
AFFHero::AFFHero()
{
	FFTold(false, FString()); FFTold(true, FString()); // a new life: nobody has told him anything yet. "SPACE wrench them open", from the night, was still in his ear in the bakery, and he hopped through all of it (12-28, the film of 10:01 PM)
	PrimaryActorTick.bCanEverTick = true; AutoPossessPlayer = EAutoReceiveInput::Player0; RootComponent = CreateDefaultSubobject<USceneComponent>(TEXT("Root"));
	Cam = CreateDefaultSubobject<UCameraComponent>(TEXT("Cam")); Cam->SetupAttachment(RootComponent); Cam->bUsePawnControlRotation = false; Cam->SetFieldOfView(100);
	Rig = CreateDefaultSubobject<USceneComponent>(TEXT("Rig")); Rig->SetupAttachment(Cam);
	Flash = CreateDefaultSubobject<UPointLightComponent>(TEXT("Flash")); Flash->SetupAttachment(Rig); Flash->SetRelativeLocation(FVector(125, 0, 6)); Flash->SetIntensity(0); Flash->SetLightColor(FLinearColor(1, .62f, .22f)); Flash->SetAttenuationRadius(900);
}

void AFFHero::SetupPlayerInputComponent(UInputComponent* I)
{
	Super::SetupPlayerInputComponent(I); I->BindAxisKey(EKeys::MouseX, this, &AFFHero::Turn); I->BindAxisKey(EKeys::MouseY, this, &AFFHero::Tip); I->BindKey(EKeys::LeftMouseButton, IE_Pressed, this, &AFFHero::Click); I->BindKey(EKeys::AnyKey, IE_Pressed, this, &AFFHero::AnyKey).bConsumeInput = false;
}
// a mouse moves the picture in the same frame. Only a scene that turns your head for you does it slowly
// and while a scene has hold of you, your head is still your own: a third of a turn either way, and it comes back by itself when you let go of the mouse (12-28, "I can't move around")
void AFFHero::Turn(float V) { if (bRobot) return; if (!bOn) { if (V != 0) OffT = 0; OffY = FMath::Clamp(OffY - V * .031f * Sens, -.66f, .66f); return; } const float W0 = WantYaw; WantYaw -= V * .031f * Sens * (1 - .42f * Zoom); if (bLimYaw) WantYaw = FMath::Clamp(WantYaw, YawLo, YawHi); Yaw += WantYaw - W0; }
void AFFHero::Tip(float V) { if (bRobot) return; if (!bOn) { if (V != 0) OffT = 0; OffP = FMath::Clamp(OffP + V * .031f * Sens, -.38f, .38f); return; } const float W0 = WantPitch; WantPitch = FMath::Clamp(WantPitch + V * .031f * Sens * (1 - .42f * Zoom), -1.35f, 1.35f); Pitch += WantPitch - W0; }
void AFFHero::Click() { bAny = true; if (bOn && OnClick) OnClick(); }
bool AFFHero::Key(const TCHAR* K) const { const APlayerController* P = Cast<APlayerController>(Controller); return P && P->IsInputKeyDown(FKey(K)); }
bool AFFHero::Pressed(const TCHAR* K) const { if (!FCString::Strcmp(K, TEXT("SpaceBar"))) AskS = T; else if (!FCString::Strcmp(K, TEXT("Enter"))) AskE = T; return Raw(K); }
bool AFFHero::Raw(const TCHAR* K) const { const APlayerController* P = Cast<APlayerController>(Controller); return P && P->WasInputKeyJustPressed(FKey(K)); }

int32 AFFHero::Item(TFunction<FVector()> Pos, TFunction<FString()> Label, TFunction<void()> Do, float Reach, float Bias, TFunction<void(float)> Hold) { FFFItem I; I.Pos = MoveTemp(Pos); I.Label = MoveTemp(Label); I.Do = MoveTemp(Do); I.Hold = MoveTemp(Hold); I.Reach = Reach; I.Bias = Bias; I.Id = NextId++; const int32 Id = I.Id; Items.Add(MoveTemp(I)); return Id; }
void AFFHero::Forget(int32 Id) { Items.RemoveAll([Id](const FFFItem& I) { return !Id || I.Id == Id; }); }

FVector AFFHero::EyeAt() const { return Cam->GetComponentLocation(); }
FVector AFFHero::Fwd() const { return Cam->GetForwardVector(); }
void AFFHero::Look(FVector At) { const FVector D = At - EyeAt(); WantYaw = Yaw + FMath::FindDeltaAngleRadians(Yaw, float(FMath::Atan2(-D.X, -D.Y))); WantPitch = FMath::Atan2(D.Z, FVector2D(D.X, D.Y).Size()); }

// walls stop you with your shoulder, not your nose. A wall lower than your feet does not stop you
void AFFHero::Slide(double DX, double DZ)
{
	const double OX = X, OZ = Z; X += DX; Z += DZ; const float Rad = .28f; for (int32 i = 0; i < Walls.Num(); i++)
	{
		const FVector4f& B = Walls[i]; auto In = [&B, Rad](double PX, double PZ) { return PX > B.X - Rad && PX < B.Y + Rad && PZ > B.Z - Rad && PZ < B.W + Rad; }; if (Y > WallTop[i] - .05 || !In(X, Z)) continue;
		// a scene may lean you closer to a thing than you could have walked. From there you may only come away from it, by the short side, and never through it
		if (In(OX, OZ)) { const double L = OX - B.X, H = B.Y - OX, N = OZ - B.Z, S = B.W - OZ, M = FMath::Min(FMath::Min(L, H), FMath::Min(N, S)); if (M == L) X = FMath::Min(X, OX); else if (M == H) X = FMath::Max(X, OX); else if (M == N) Z = FMath::Min(Z, OZ); else Z = FMath::Max(Z, OZ); continue; }
		if (DX > 0) X = B.X - Rad; else if (DX < 0) X = B.Y + Rad; if (DZ > 0) Z = B.Z - Rad; else if (DZ < 0) Z = B.W + Rad;
	}
}

void AFFHero::Tick(float Dt)
{
	Super::Tick(Dt); Dt = FMath::Min(Dt, .05f); const float Now = FMath::Min(float(FApp::GetDeltaTime()), .05f); T += Dt; if (bLimYaw) WantYaw = FMath::Clamp(WantYaw, YawLo, YawHi);
	if (bOn && (OffY != 0 || OffP != 0)) { const float Wide = FMath::Clamp((Fov - 24) / 40, 0.f, 1.f); OffY *= Wide; OffP *= Wide; WantYaw += OffY; Yaw += OffY; WantPitch = FMath::Clamp(WantPitch + OffP, -1.35f, 1.35f); Pitch += OffP; OffY = OffP = 0; } else if (!bOn && (OffT += Now) > 1.2f) { OffY = Damp(OffY, 0, 1.5f, Now); OffP = Damp(OffP, 0, 1.5f, Now); }
	Yaw = Damp(Yaw, WantYaw, 30, Now); Pitch = Damp(Pitch, WantPitch, 30, Now);
	const bool bFree = bOn && !bSeated; float MX = 0, MZ = 0; Low = Damp(Low, bFree && !bRun && (bDuck || Key(TEXT("C")) || Key(TEXT("LeftControl"))) ? 1 : 0, 11, Dt); if (bFree) { MX = (Key(TEXT("D")) || Key(TEXT("Right")) ? 1 : 0) - (Key(TEXT("A")) || Key(TEXT("Left")) ? 1 : 0); MZ = (Key(TEXT("W")) || Key(TEXT("Up")) ? 1 : 0) - (Key(TEXT("S")) || Key(TEXT("Down")) ? 1 : 0); if (bRobot && !bRun) MZ = bGo ? 1 : 0; }
	const float L = FMath::Max(1.f, FMath::Sqrt(MX * MX + MZ * MZ)), Sp = Speed * (Key(TEXT("LeftShift")) ? Fast : 1) * (1 - Low * .5f), S = FMath::Sin(Yaw), C = FMath::Cos(Yaw);
	float WX = (MX * C - MZ * S) / L * Sp, WZ = (-MX * S - MZ * C) / L * Sp; if (bRobot && bRun) MX = FMath::Clamp((RobotX - float(X)) * 1.5f, -1.f, 1.f);
	if (bRun) { WX = (bRobot ? MX : MX * C - MZ * S) * Side; WZ = Drive * (1 + .10f * FMath::Clamp(MZ * C + MX * S, -1.f, 1.f)); }
	// in the thick of a crowd everybody takes you along: with them you are as fast as you like, against them only slower
	else if (Carry > 0 && bFree) WZ = WZ < 0 ? FMath::Min(WZ, -Carry) : FMath::Min(WZ * .8f - Carry, -Carry * .15f);
	VX = Damp(VX, WX, 13, Dt); VZ = Damp(VZ, WZ, 13, Dt); double Gr = Y;
	if (!bSeated)
	{
		Slide(VX * Dt, 0); Slide(0, VZ * Dt); if (bBounds) { X = FMath::Clamp(X, double(X0), double(X1)); Z = FMath::Clamp(Z, double(Z0), double(Z1)); }
		const float G = Ground ? Ground(X, Z) : 0; Gr = G; if (bJumps && bFree && !bRun && VY <= .01f && Y - G < .14 && Pressed(TEXT("SpaceBar"))) VY = 3.9f; VY -= 9.8f * Dt; Y += VY * Dt; if (Y < G) { Y = Y < G - .5 ? Damp(Y, G, 14, Dt) : G; VY = 0; } else if (Y - G < .35 && VY <= 0) Y = Damp(Y, G, 12, Dt);
	}
	// the eye rides over rough ground, it does not hit every stone
	SmY = bFree && FMath::Abs(Y - SmY) < .9 ? Damp(SmY, Y, VY > .01f || Y - Gr > .25 ? 30 : 9, Dt) : Y;
	const float V = FMath::Sqrt(VX * VX + VZ * VZ), O = FMath::Sin(Ph); Ph += V * Dt * Stride; if (V > .4f && FMath::Sign(FMath::Sin(Ph)) != FMath::Sign(O) && OnStep) OnStep(O > 0, V);
	By = Damp(By, V > .3f ? FMath::Abs(FMath::Sin(Ph)) * .009f * FMath::Min(Bob, 1.f) : 0, 14, Dt); Rz = Damp(Rz, 0, 6, Dt);
	// lids: a script may hold them, otherwise they blink the way tired people do
	if (LidWant >= 0) Lid = Lid < LidWant ? FMath::Min(LidWant, Lid + LidRate * Dt) : FMath::Max(LidWant, Lid - LidRate * Dt); else
	{	// tired: they come down by themselves, and it takes a key to get them up again
		if (Weary > 0 && Heavy > 0 && bOn && !bRun) { const float D0 = Droop; Droop += Dt * (.012f + .024f * Weary) * Heavy * (1 + .35f * FMath::Sin(T * .31f)); if (Pressed(TEXT("F")) || (bRobot && Droop > .8f)) { Droop = FMath::Max(0.f, Droop - .62f); if (OnLids && D0 > .3f) OnLids(1); } if (D0 < .55f && Droop >= .55f && OnLids) OnLids(0); if (Droop > 1.16f) { Droop = .12f; Shake = .35f; if (OnLids) OnLids(2); } }
		else Droop = FMath::Max(0.f, Droop - Dt * .4f);
		const float Dn = FMath::SmoothStep(.42f, 1.12f, Droop) * (1 - .16f * FMath::Max(0.f, FMath::Sin(T * 2.7f))); Lid = FMath::Max(Dn, Lid - Dt * 1.6f);
	}
	Dark = FMath::Clamp(Dark + (Lid > .93f ? Now * 5 : -Now * 2.6f), 0.f, 1.f);
	Shake = FMath::Max(0.f, Shake - Dt * 1.5f); Blood = FMath::Max(0.f, Blood - Dt * .10f); HitAt *= FMath::Max(0.f, 1 - Dt * .35f); Recoil = Damp(Recoil, 0, 9, Dt); Jolt = Damp(Jolt, 0, 6, Dt); Kick = Damp(Kick, 0, 10, Dt);
	// hands: bob with the step, tuck in at a run, jump when it fires
	extern float FFRifleDown; /* one of ours is speaking to you close by (FFFight): it sinks to the bottom edge, and is up again at once when you fire, take aim, or he is dead. Bram stood behind its muzzle for the whole of his last words (12-28, 10:34 PM) */ static float Shot_ = 9; static bool bSank = false; Shot_ = FMath::Abs(Recoil) > .3f || Zoom > .05f ? 0 : Shot_ + Dt; const bool bSinks = Hands && FFRifleDown > 0 && Shot_ > 1.2f; FFRifleDown -= Dt; bSank = bSinks || (bSank && Lean > .01f);
	Lean = Damp(Lean, !Hands ? 1 : bSinks ? .42f : 0, bSinks ? 6 : bSank ? 18 : 8, Dt); const float B = Bolt >= 0 ? FMath::Sin(FMath::Min(1.f, Bolt) * PI) : 0; if (Bolt >= 0 && (Bolt += Dt / .75f) > 1) Bolt = -1;
	Rig->SetRelativeLocation(FVector(-Recoil * 7.5f + 0, FMath::Sin(Ph) * 1.1f * FMath::Min(1.f, V / 3) * (1 - .85f * Zoom) + Jolt * 2 * FMath::Sin(T * 60), -FMath::Abs(FMath::Sin(Ph)) * 1.2f * FMath::Min(1.f, V / 3) * (1 - .85f * Zoom) - B * 2 - Lean * 50)); Rig->SetRelativeRotation(FRotator(Recoil * 3 - Lean * 20, 0, FMath::RadiansToDegrees(B * .32f + Jolt * .25f * FMath::Sin(T * 34)))); Flash->SetIntensity(FMath::Max(0.f, Flash->Intensity - Dt * 60000));
	// going from the light into the dark, eyes take a second or two
	Pupil = Damp(Pupil, PupilWant, PupilWant > Pupil ? .9f : 2.2f, Dt); Cam->PostProcessSettings.bOverride_MotionBlurAmount = true; Cam->PostProcessSettings.MotionBlurAmount = 0; /* nothing smears when he turns his head: at 40 frames a second that reads as lag */ Cam->PostProcessSettings.bOverride_AutoExposureBias = true; Cam->PostProcessSettings.AutoExposureBias = PupilBase + Pupil; Cam->PostProcessSettings.bOverride_LocalExposureShadowContrastScale = true; Cam->PostProcessSettings.LocalExposureShadowContrastScale = DarkBase * FMath::Lerp(1.f, .73f, Clamp01(Pupil / 1.5f)); /* (his own eyes have the last word over the room: a value set only in the room's volume never arrived, 12-28) */
	Sync();
	{ auto& Lens = Cam->PostProcessSettings.WeightedBlendables.Array; if (Eyes && Lens.Num() > 0) Lens[0].Weight = Blur > .001f || Blood > .001f || Double > .001f ? 1 : 0; }   // (nothing in his eyes: nothing drawn over the picture)
	if (Eyes) { Eyes->SetScalarParameterValue(TEXT("Lid"), 0); Eyes->SetScalarParameterValue(TEXT("Blur"), Blur); Eyes->SetScalarParameterValue(TEXT("Blood"), Blood); Eyes->SetVectorParameterValue(TEXT("From"), FLinearColor(HitAt.X, HitAt.Y, 0)); Eyes->SetScalarParameterValue(TEXT("Double"), Double); }
	// something here waits for a hand and the hand is not his: where that goes on for long, somebody with a mouse is stuck for good though the robot is not (the censor's crate, 12-28)
	static float HeldT = 0; if (bRobot && !bOn && Items.Num()) { if ((HeldT += Dt) > 6) { HeldT = -1e6f; UE_LOG(LogTemp, Display, TEXT("541| HELD six seconds with something to do: %s"), *Items.Last().Label()); } } else HeldT = 0;
	// what you could touch
	Best = 0; Prompt.Reset(); float Top = .80f; const FVector E = EyeAt(), F = Fwd(); FFFItem* It = nullptr; if (bOn) for (FFFItem& I : Items) { const FVector D = (I.Pos() - E) / 100; const float N = D.Size(); if (N > I.Reach) continue; const float A = FVector::DotProduct(D.GetSafeNormal(), F) + (N < .9f ? .12f : 0) + I.Bias; if (A > Top) { Top = A; It = &I; } }
	if (bRobot && bOn && !bGo && !bRun) { if (It || !Items.Num()) Idle = 0; else if ((Idle += Dt) > .9f) { const FFFItem* Nr = nullptr; double Nd = 1e9; for (const FFFItem& I : Items) { const double N = FVector::Dist(I.Pos(), E) / 100; if (N < I.Reach && N < Nd) { Nd = N; Nr = &I; } } if (Nr) Look(Nr->Pos()); } } // nothing in front of him: he looks round for whatever he could be using
	if (It) { Best = It->Id; Prompt = It->Label(); const bool bM = bClicks && (!Hands || Hands == 3 /* his own two, that a scene moves: a click was nothing there */), bE = Pressed(TEXT("E")) || (bM && Pressed(TEXT("LeftMouseButton"))), bHeld = Key(TEXT("E")) || bRobot || (bM && Key(TEXT("LeftMouseButton"))); auto Do = It->Do; auto Hold = It->Hold; if (Hold && bHeld) Hold(Dt); if (Do && (bE || (bRobot && FMath::Fmod(T, 1.1f) < Dt))) Do(); }
}

// -FFHands : it reads the words a player reads and has what a player has, a keyboard and a mouse, and both go in by the road Unreal keeps for them
// What the screen tells the player to do: the goal's second line, and the last hint (FFStage.cpp says it). The robot with a keyboard does what it reads there and nothing else, so where it stands still a person would too
static FString ToldGoal, ToldHint; void FFTold(bool bGoal, const FString& S) { (bGoal ? ToldGoal : ToldHint) = S; }
static bool Reads(const TCHAR* Word) { const FString S = TEXT(" ") + ToldGoal + TEXT(" ") + ToldHint + TEXT(" "); const int32 N = FCString::Strlen(Word); for (int32 I = S.Find(Word, ESearchCase::CaseSensitive); I != INDEX_NONE; I = S.Find(Word, ESearchCase::CaseSensitive, ESearchDir::FromStart, I + 1)) if (!FChar::IsAlnum(S[I - 1]) && !FChar::IsAlnum(S[I + N])) return true; return false; }
int32 FFFire(); // FFFight.cpp
void AFFHero::Fingers(float Dt)
{
	APlayerController* P = ::Cast<APlayerController>(Controller); if (!P || Dt <= 0) return; HandT += Dt; UGameViewportClient* V = GetWorld()->GetGameViewport(); FViewport* View = V ? V->Viewport : nullptr; const FInputDeviceId Dev = FInputDeviceId::CreateFromInternalId(0);
	auto Press = [&](const TCHAR* K, bool bDown) { bool& Is = Down.FindOrAdd(K); if (Is == bDown) return; Is = bDown; Taps += bDown; P->InputKey(FInputKeyEventArgs(View, Dev, FKey(K), bDown ? IE_Pressed : IE_Released, FPlatformTime::Cycles64())); };
	auto Mouse = [&](const TCHAR* K, float By_) { P->InputKey(FInputKeyEventArgs(View, Dev, FKey(K), By_, Dt, 1, FPlatformTime::Cycles64())); Slid += FMath::Abs(By_); };
	auto Beat = [this](float Every, float On, float Off = 0) { return FMath::Fmod(HandT + Off, Every) < On; };
	static const bool bPasses = FParse::Param(FCommandLine::Get(), TEXT("FFSkips")); const bool bLast = bPasses && UGameplayStatics::GetCurrentLevelName(this) == TEXT("End"); // the credits listen for Space themselves, so nobody says "skip" there: it presses all the same
	const bool bStopped = UGameplayStatics::IsGamePaused(this); if ((SaidT += Dt) > 4) { SaidT = 0; UE_LOG(LogTemp, Display, TEXT("541| hands at %.0f s: %d presses, mouse %.0f, looking %.2f %.2f, standing at %.2f %.2f, %s, \"%s\""), HandT, Taps, Slid, Yaw, Pitch, X, Z, bStopped ? TEXT("stopped") : bRun ? TEXT("running") : bSeated ? TEXT("held") : TEXT("free"), *Prompt); }
	extern bool FFHoldFire; /* he keeps aiming, and waits (FFEmil) */
	// -FFReel, the film he watches in place of playing (12-28, 8:50 PM: the player of the tests went back for every point he had run past, fired at nothing twice a second and stood about in front of a machine gun): he runs when their gun is silent, lies in a hole when it is not, and shoots at whoever he sees
	static const bool bActs = FCString::Stristr(FCommandLine::Get(), TEXT("FFReel=")) != nullptr; static float Eng = 0, Tired = 0, Sure = 0, Trig = 0, Mx_ = 0, My_ = 0, Still = 0, Heard = 99; static bool bStands = false; /* stands and looks */ const int32 War = bActs ? FFFire() : 0; const bool bArmed_ = Hands == 1 || Hands == 2, bField = (War & 1) && Z < -3 && Z > -89, bHot = (War & 2) != 0, bDud = (War & 4) != 0; bool bHole = false, bShoot = false; FVector Tgt = FVector::ZeroVector;
	if (bField && Ground) { const double G0 = Ground(X, Z); double Rim = -9; for (int32 i = 0; i < 5; i++) Rim = FMath::Max(Rim, double(Ground(X + (i - 2) * .5, Z - 1.6 - (i % 2) * .7))); bHole = Rim - G0 > .42; }
	auto Tall_ = [this](const FVector& A) { const FVector E = EyeAt(); const double L = FVector::Dist(A, E); double Low_ = 180; if (!Ground) Low_ = 0; else for (double H = 170; H > 0; H -= 20) { const FVector P = A + FVector(0, 0, H - 115); bool bClear = true; for (int32 i = 1; i < 30 && bClear; i++) { const FVector Q = FMath::Lerp(E, P, i / 30.); bClear = Ground(Q.X / 100, Q.Y / 100) * 100 < Q.Z; } if (!bClear) break; Low_ = H; } return (180 - Low_) / FMath::Max(50., L) / .7 * 540; }; /* how much of him one sees over the ground, in points of 1080: at the end of the field he aimed for seconds at the tops of two helmets, 17 to 26 points (12-28, the film of 10:25 PM) */
	const bool bWaits_ = bField && bHot && bHole; if (bActs) { Tired -= Dt; Trig -= Dt; const bool bSee = bArmed_ && !bRun && !bDud && bOn && Mark && Mark(Tgt) && (!bField || FVector::DistXY(Tgt, EyeAt()) < 4500) && (Z > -86 || Tall_(Tgt) > 40); /* farther off he aimed for seconds at nobody one could make out */ if (bSee && !(bField && bHot && !bHole) && (Tired <= 0 || !bField)) { bShoot = true; Eng += Dt; if (bField && Eng > 2.4f) { Eng = 0; Tired = 4.5f; } } else { Eng = 0; Sure = 0; } if (bWaits_ || bShoot || bStands) StuckT = 0; }
	if (!bActs) Press(TEXT("Escape"), (HandT > 30 && HandT < 30.3f) || (HandT > 32 && HandT < 32.3f)); if (bStopped) return;
	// nose to a wall for a while: a step to one side, then a longer one to the other
	if (bRun || bSeated || !bOn || FMath::Abs(X - StuckX) + FMath::Abs(Z - StuckZ) > .4) { StuckT = 0; StuckX = X; StuckZ = Z; } else if ((StuckT += Dt) > 3.5f && Prompt.IsEmpty()) { StuckT = 0; SideT = (Tries % 2 ? 1 : -1) * 1.1f * (1 + Tries / 2); Tries++; if (Way && Way->Num() > 1) { static FVector2D At_; static int32 N_ = 0; N_ = At_ == (*Way)[0] ? N_ + 1 : 1; At_ = (*Way)[0]; if (N_ >= 2) { UE_LOG(LogTemp, Display, TEXT("541| the hands give up on %.1f %.1f and go on"), At_.X, At_.Y); Way->RemoveAt(0); N_ = 0; } } /* he fell past it: 80 s with his nose to the trench wall, 12-28 */ } SideT = SideT > 0 ? FMath::Max(0.f, SideT - Dt) : FMath::Min(0.f, SideT + Dt);
	const bool bSaw = Reads(TEXT("A, D, A, D")), bSteer = !bSaw && Reads(TEXT("A")) && Reads(TEXT("D")), bBack = Reads(TEXT("S")) && !Reads(TEXT("W")), bWipe = Reads(TEXT("wipe")) || Reads(TEXT("brush")) || Reads(TEXT("Hold the mouse button")), bClick = Reads(TEXT("Click")) || Reads(TEXT("click")) || Reads(TEXT("mouse"));
	const bool bTent = bActs && Z > 60 && HandT < 15.5f; /* a look round before he goes: the clock, the uniform, the mirror */ const bool bLeave = (bTent && Prompt == TEXT("Unzip")) || (bActs && bArmed_ && !bDud && (War & 1) && Prompt.StartsWith(TEXT("Take")) && !Prompt.Contains(TEXT("’s"))); Press(TEXT("E"), bTent ? !Prompt.IsEmpty() && !bLeave && Beat(4.8f, .3f, 2.6f) : Reads(TEXT("Hold E")) ? Beat(6, 5.7f) : ((!Prompt.IsEmpty() && !bLeave) || Reads(TEXT("E"))) && Beat(1.25f, 1.05f)); static bool bAhead = false; /* there is somewhere to go, and he is not there yet */ Press(TEXT("W"), !bRun && !bBack && !(bActs && (Reads(TEXT("Type")) || Reads(TEXT("type")))) /* THERE ISW NO SHORTAGE, 12-28, 9:20 PM */ && (bActs && !bSeated ? (bWaits_ || bShoot || bTent || (bStands && !Reads(TEXT("W"))) ? false : bField || bAhead || Beat(3, 1.2f)) : bActs && Reads(TEXT("W")) ? Beat(1.2f, .7f) : Beat(3, bSeated ? .25f : 1.2f))); Press(TEXT("S"), bBack && Beat(1.5f, 1.2f)); Press(TEXT("A"), Reads(TEXT("Hold A")) ? Beat(1.4f, 1.25f) : bSaw ? Beat(.5f, .2f) : (bRun && Beat(4.4f, 1.2f)) || SideT < 0 || (bSteer && Beat(5, .8f))); Press(TEXT("D"), Reads(TEXT("Hold D")) ? Beat(1.4f, 1.25f) : bSaw ? Beat(.5f, .2f, .25f) : (bRun && Beat(4.4f, 1.2f, 2.2f)) || SideT > 0 || (bSteer && Beat(5, .8f, 2.5f)));
	Press(TEXT("F"), bActs ? Reads(TEXT("F")) && Beat(1.1f, .1f, .5f) : Prompt.IsEmpty() && Beat(1.1f, .1f, .5f)); bool bPull = false; if (bActs && bShoot) { const FVector D = Tgt - EyeAt(); const float Off = FMath::Abs(FMath::FindDeltaAngleRadians(Yaw, float(FMath::Atan2(-D.X, -D.Y)))) + FMath::Abs(Pitch - float(FMath::Atan2(D.Z, FVector2D(D.X, D.Y).Size()))); Sure = Off < .03f ? Sure + Dt : 0; bPull = Sure > .22f && Trig <= 0 && !FFHoldFire; if (bPull) Trig = 1.15f; } Press(TEXT("RightMouseButton"), bActs ? Hands == 1 && bShoot && FVector::DistXY(Tgt, EyeAt()) > 600 : Hands == 1 && Beat(8, 3.2f)); Press(TEXT("LeftMouseButton"), bWipe ? Beat(3, 2.6f) : bActs && bArmed_ ? bPull : (Hands > 0 || bClick) && Beat(.7f, .1f)); Press(TEXT("SpaceBar"), ((bSkips || Reads(TEXT("Space")) || Reads(TEXT("SPACE"))) && Beat(.55f, .12f)) || (bTold && Beat(2.6f, .12f)) || (bLast && HandT > 8 && Beat(4, .12f))); Press(TEXT("Q"), Reads(TEXT("Q")) && Beat(4, .1f)); { static const TCHAR* const Nr[] = {TEXT("One"), TEXT("Two"), TEXT("Three"), TEXT("Four"), TEXT("Five")}, * const Dg[] = {TEXT("1"), TEXT("2"), TEXT("3"), TEXT("4"), TEXT("5")}; for (int32 I = 0; I < 5; I++) Press(Nr[I], Reads(Dg[I]) && Beat(3.5f, .1f, I * 1.3f)); }
	// push the mouse until the next thing there is to look at is in the middle; when there is nothing, straight on
	if (!bOn) return; float WY = 0, WP = 0; const bool bGun = Hands == 1 || Hands == 2; FVector Pt; TArray<const FFFItem*> See; for (const FFFItem& I : Items) if ((!bTent || I.Label() != TEXT("Unzip")) && (!bGun || !I.Label().StartsWith(TEXT("Take")) || (bActs && (bDud || (I.Label().Contains(TEXT("’s")) && !bHot && FVector::DistXY(I.Pos(), EyeAt()) < 600)))) && FVector::DistXY(I.Pos(), EyeAt()) < (bGun ? 800 : 6000)) See.Add(&I); /* nor does he walk back 150 m to a coat hook in his tent (12-28: a hundred seconds of it); with a gun in his hands nobody goes on staring at the guns on the ground: he looks for somebody to shoot, or where he is going (12-28: a minute of firing into the mud) */
	bAhead = false; if (bActs && Way) while (Way->Num() && ((FVector2D(X, Z) - (*Way)[0]).Size() < (bField ? 1.5 : .6) || (Way->Num() > 1 && (bField || (FVector2D(X, Z) - (*Way)[0]).Size() < 1.3) && FVector2D::DotProduct(FVector2D(X, Z) - (*Way)[0], (*Way)[1] - (*Way)[0]) > 0) /* indoors he may not cut a corner: he was in the wrong aisle of Records for good (12-28, 9:08 PM) */ || (bField && Z < (*Way)[0].Y))) Way->RemoveAt(0); // run past is as good as reached
	// how high the earth stands before him that way, in radians over his eye
	auto Rim_ = [this](float Yw, float Far) { if (!Ground) return -1.f; const FVector E = EyeAt(); double Hi = -1; for (double d = .8; d < Far; d += d < 4 ? .4 : 1) Hi = FMath::Max(Hi, FMath::Atan2(double(Ground(X - FMath::Sin(Yw) * d, Z - FMath::Cos(Yw) * d)) * 100 - E.Z, d * 100)); return float(Hi); };
	if (bActs && bWaits_ && !bShoot) // in the hole: at one of ours who is in sight, each for a while; with nobody there, over the rim. It was a wall of mud for a minute (12-28, 9:06 PM)
	{
		static TWeakObjectPtr<AFFHerd> InH; static TWeakObjectPtr<AFFFigure> InF; static int32 InI = -1; static float InT = 0; const FVector E = EyeAt(); FVector At_ = FVector::ZeroVector;
		auto Sees_ = [&](const FVector& A) { const FVector D = A - E; const double L = FVector2D(D.X, D.Y).Size(); if (L < 200 || L > 1800 || FMath::Abs(FMath::FindDeltaAngleRadians(0.f, float(FMath::Atan2(-D.X, -D.Y)))) > 1.15f) return false; if (Ground) for (int32 i = 1; i < 14; i++) { const FVector Q = E + D * (i / 14.); if (Ground(Q.X / 100, Q.Y / 100) * 100 > Q.Z - 3) return false; } return true; };
		auto Now_ = [&] { if (InF.IsValid()) { At_ = InF->Head(); return !InF->IsHidden(); } if (!InH.IsValid() || !InH->Men.IsValidIndex(InI)) return false; const AFFHerd::FMan& Q = InH->Men[InI]; At_ = FFSpace::P(Q.X, Q.Y + 1.25, Q.Z); return !Q.bHid && !Q.bDead; };
		if ((InT -= Dt) < 0 || !Now_() || !Sees_(At_))
		{
			InT = 2.2f; const AFFHerd* H0 = InH.Get(); const AFFFigure* F0 = InF.Get(); const int32 I0 = InI; InH = nullptr; InF = nullptr; InI = -1; double Nd = 1e9;
			for (TActorIterator<AFFHerd> H(GetWorld()); H; ++H) for (int32 i = 0; i < H->Men.Num(); i++) { const AFFHerd::FMan& Q = H->Men[i]; if (Q.bHid || Q.bDead) continue; const FVector A = FFSpace::P(Q.X, Q.Y + 1.25, Q.Z); const double L = FVector::Dist(A, E) + (*H == H0 && i == I0 ? 700 : 0); if (L < Nd && Sees_(A)) { Nd = L; InH = *H; InI = i; InF = nullptr; } }
			for (TActorIterator<AFFFigure> F(GetWorld()); F; ++F) if (!F->IsHidden() && !F->bHeld) { const double L = FVector::Dist(F->Head(), E) + (*F == F0 ? 700 : 0); if (L < Nd && Sees_(F->Head())) { Nd = L; InF = *F; InH = nullptr; } }
			if (!Now_()) { InF = nullptr; InH = nullptr; }
		}
		if (InF.IsValid() || InH.IsValid()) { const FVector D = At_ - E; WY = FMath::Atan2(-D.X, -D.Y); WP = FMath::Atan2(D.Z, FVector2D(D.X, D.Y).Size()); } else { WY = .24f * FMath::Sin(HandT * .55f); WP = FMath::Clamp(Rim_(WY, 9) + .11f, -.05f, .62f); }
	}
	else if (bActs ? bShoot && (Pt = Tgt, true) : bGun && !bRun && Mark && Mark(Pt)) { const FVector D = Pt - EyeAt(); WY = FMath::Atan2(-D.X, -D.Y); WP = FMath::Atan2(D.Z, FVector2D(D.X, D.Y).Size()); } else if (See.Num() && !bRun && !(bField && bHot)) { const FFFItem* I_ = See[int32(HandT / (bTent ? 4.8f : 6.f)) % See.Num()]; if (bActs && bField) for (const FFFItem* Q : See) if (FVector::DistXY(Q->Pos(), EyeAt()) < FVector::DistXY(I_->Pos(), EyeAt())) I_ = Q; const FVector D = I_->Pos() - EyeAt(); bAhead = Prompt.IsEmpty() && FVector2D(D.X, D.Y).Size() > I_->Reach * 55; WY = FMath::Atan2(-D.X, -D.Y); WP = FMath::Atan2(D.Z, FVector2D(D.X, D.Y).Size()); }
	else if (Way && Way->Num() && !bRun && !bSeated) { FVector2D D((*Way)[0].X - X, (*Way)[0].Y - Z); if (D.Size() < .6) Way->RemoveAt(0); else { WY = FMath::Atan2(-D.X, -D.Y); bAhead = true; if (bActs) { WY += .02f * FMath::Sin(HandT * 1.7f); WP = -.04f + .015f * FMath::Sin(HandT * 1.1f); if (bField) WP = FMath::Clamp(Rim_(WY, 4) + .06f, WP, .5f); /* and climbing out he looks where he will come out */ } } if (bClick && !bGun) WP = -.62f + .16f * FMath::Sin(HandT * 2.3f); } // somebody who can see where the way goes looks that way
	else if (bGun && !bRun) { WY = .3f * FMath::Sin(HandT * .8f); WP = -.03f; }
	if (bClick && !bGun && !Items.Num() && !bRun && !(Way && Way->Num())) { WY = (bLimYaw ? (YawLo + YawHi) / 2 : 0) + .40f * FMath::Sin(HandT * 1.1f); WP = -.45f + .38f * FMath::Sin(HandT * .37f); } // told to click and nothing says where: he looks all over the page
	// nothing to use and nowhere to go: he looks at whoever is talking near him, and else leaves his eyes where the scene has turned them. They went to minus z whatever was there: a black wall, while the boy in the ward died and the clock spoke (12-28, 8:57 PM). Five seconds of nothing, sixteen after a word: then straight on, as before
	const bool bNone = bActs && !bRun && !bGun && !bTent && !bField && !bClick && !bWipe && !See.Num() && !(Way && Way->Num()); Heard += Dt; if (!bNone) { Still = 0; bStands = false; } else { Still += Dt; const AFFFigure* Who_ = nullptr; double Nd = 900; for (TActorIterator<AFFFigure> I(GetWorld()); I; ++I) if (I->Mouth > 0 && !I->IsHidden()) { const double N = FVector::Dist(I->Head(), EyeAt()); if (N > 45 && N < Nd) { Nd = N; Who_ = *I; } } if (Who_) Heard = 0; bStands = Still < 5 || Heard < 16; if (Who_) { const FVector D = Who_->Head() - EyeAt(); WY = FMath::Atan2(-D.X, -D.Y); WP = FMath::Atan2(D.Z, FVector2D(D.X, D.Y).Size()); } else if (bStands) { WY = WantYaw; WP = WantPitch; } }
	// somebody begins to speak and he has something else before him: he looks up for as long as it takes to see who it is, then goes back to it. The censor's secretary and the clerk's Mr Ledger spoke from beside the picture (every line of 29 lives, judged without drawing: 12-28, 9:56 PM)
	{ static TWeakObjectPtr<const AFFFigure> Last_; static float Up_ = 99; const AFFFigure* Sp = nullptr; double Nq = 900; if (bActs && !bNone && !bRun && !bGun && !bTent && !bField && !bClick && !bWipe && !(Way && Way->Num()) && !Reads(TEXT("Hold"))) for (TActorIterator<AFFFigure> I(GetWorld()); I; ++I) if (I->Mouth > 0 && !I->IsHidden()) { const double N = FVector::Dist(I->Head(), EyeAt()); if (N > 45 && N < Nq) { Nq = N; Sp = *I; } } if (Sp != Last_.Get()) { if (Sp) Up_ = 0; Last_ = Sp; } Up_ += Dt; if (Sp && Up_ < 2.4f) { const FVector D = Sp->Head() - EyeAt(); WY = FMath::Atan2(-D.X, -D.Y); WP = FMath::Atan2(D.Z, FVector2D(D.X, D.Y).Size()); bAhead = false; } }
	if (bWipe) { WY += .24f * FMath::Sin(HandT * 4); WP += .10f * FMath::Cos(HandT * 5.3f); } const float Px = .15f / (.031f * .07f); const float Lx = -FMath::FindDeltaAngleRadians(WantYaw, WY) * Px, Ly = (WP - WantPitch) * Px; if (bActs) { const float Top = bShoot ? 44 : 30; Mx_ += (FMath::Clamp(Lx * .8f, -Top, Top) - Mx_) * .38f; My_ += (FMath::Clamp(Ly * .8f, -Top, Top) - My_) * .38f; Mouse(TEXT("MouseX"), Mx_); Mouse(TEXT("MouseY"), My_); return; } /* a hand gathers speed and slows down */ Mouse(TEXT("MouseX"), FMath::Clamp(Lx, -40.f, 40.f)); Mouse(TEXT("MouseY"), FMath::Clamp(Ly, -40.f, 40.f));
}

void AFFHero::Sync()
{
	ShX = FMath::PerlinNoise1D(T * 17) * Shake * .3f; ShY = FMath::PerlinNoise1D(T * 14 + 40) * Shake * .3f; SetActorLocation(FFSpace::P(X, Y, Z)); const FVector At = FFSpace::P(X, (bOn && !bSeated && FMath::Abs(Y - SmY) < .9 ? SmY : Y) + Eye * (1 - Low * .38f) + By, Z);
	const float Wide = bOn ? 0 : FMath::Clamp((Fov - 24) / 40, 0.f, 1.f); // up close there is only the one thing to see
	Cam->SetWorldLocationAndRotation(At + FVector(ShX, 0, ShY) * 3, FRotator(FMath::RadiansToDegrees(FMath::Clamp(Pitch + OffP * Wide, -1.4f, 1.4f) + Kick) + ShY * 1.6f, FFSpace::Yaw(Yaw + OffY * Wide) + ShX * 1.6f, -FMath::RadiansToDegrees(Rz + Tilt) + ShX * 1.2f));
	// the script gives the angle from top to bottom; Unreal wants it from side to side
	Cam->SetFieldOfView(FMath::RadiansToDegrees(2 * FMath::Atan(FMath::Tan(FMath::DegreesToRadians(Fov * (1 - .30f * FMath::SmoothStep(0.f, 1.f, Zoom)) / 2)) * (16.f / 9))));
}
