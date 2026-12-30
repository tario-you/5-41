#pragma once
#include "CoreMinimal.h"
#include "GameFramework/Pawn.h"
#include "FFHero.generated.h"

class UCameraComponent; class UMaterialInstanceDynamic; class UPointLightComponent;

// The script speaks in metres: x to the right, y up, z towards the tent. Unreal hears centimetres
struct FFSpace
{
	static FVector P(double X, double Y, double Z) { return FVector(X * 100, Z * 100, Y * 100); }
	static float Yaw(float Rad) { return -90.f - FMath::RadiansToDegrees(Rad); }
};

// Something you could touch
struct FFFItem { TFunction<FVector()> Pos; TFunction<FString()> Label; TFunction<void()> Do; TFunction<void(float)> Hold; float Reach = 2.3f, Bias = 0; int32 Id = 0; };

// The body you are wearing at the moment
UCLASS()
class AFFHero : public APawn
{
	GENERATED_BODY()
public:
	AFFHero();
	virtual void Tick(float Dt) override;
	virtual void SetupPlayerInputComponent(UInputComponent* I) override;

	UPROPERTY() TObjectPtr<UCameraComponent> Cam; UPROPERTY() TObjectPtr<USceneComponent> Rig; UPROPERTY() TObjectPtr<UPointLightComponent> Flash; UPROPERTY() TObjectPtr<UMaterialInstanceDynamic> Eyes; UPROPERTY() TObjectPtr<UMaterialInstanceDynamic> Dive;

	// where you are, in the script's metres
	double X = 0, Y = 0, Z = 0; float VX = 0, VY = 0, VZ = 0, Yaw = 0, Pitch = 0, WantYaw = 0, WantPitch = 0, Eye = 1.62f, Tilt = 0, Speed = 2.5f, Bob = 1, Sway = 1, Stride = 3.1f, Fov = 70;
	bool bOn = false, bSeated = false, bRun = false; float Drive = 0, Side = 2.1f; // the run you cannot stop
	float Carry = 0, Fast = 1.6f, Low = 0; bool bJumps = true, bClicks = false, bAny = false, bTold = false, bSkips = false, bDuck = false; /* he gets his head down by himself: standing still in a hole */ // how fast the crowd takes you along; what Shift is worth; how far down you are; whether Space jumps, whether a click is as good as E, and whether any key has gone down
	float Dark = 0; int32 Things() const { return Items.Num(); } // eyes shut is the dark, and nothing in between (he hated the blinking, 12-28)
	TArray<FVector4f> Walls; TArray<float> WallTop; void Block(float CX, float CZ, float WX, float WZ, float Top = 9) { Walls.Add(FVector4f(CX - WX / 2, CX + WX / 2, CZ - WZ / 2, CZ + WZ / 2)); WallTop.Add(Top); }
	float OffY = 0, OffP = 0, OffT = 0; // where he looks while a scene has hold of him, beside where the scene looks
	TFunction<bool(FVector&)> Mark; // whoever a person would be aiming at now (the fight says; the robot with the mouse asks)
	bool bLimYaw = false; float YawLo = 0, YawHi = 0; bool bBounds = false; float X0 = 0, X1 = 0, Z0 = 0, Z1 = 0;
	TFunction<float(float, float)> Ground; TFunction<void(bool, float)> OnStep; TFunction<void()> OnClick;
	// what the picture suffers
	float Pupil = 0, PupilWant = 0, PupilBase = 0, DarkBase = .85f /* how hard this room's shadows are */; float Lid = 1, LidWant = -1, LidRate = 9, Shake = 0, Blood = 0, Blur = 0, Double = 0, Kick = 0; bool bBlinks = false; FVector2f HitAt{0, 0}; /* where the last of it came from: x to the right, y ahead */
	static float Heavy; float Weary = 0, Droop = 0; TFunction<void(int32)> OnLids; // how tired this one is, how far they have come down, and what happens: nought they are going, one you got them up, two you were away for a second
	// what you hold
	float Zoom = 0; /* the rifle up at his eye: the right button */ int32 Hands = 0; float Lean = 1, Jolt = 0, Recoil = 0, Bolt = -1; bool bJam = false;

	int32 Item(TFunction<FVector()> Pos, TFunction<FString()> Label, TFunction<void()> Do, float Reach = 2.3f, float Bias = 0, TFunction<void(float)> Hold = nullptr); void Forget(int32 Id);
	FVector EyeAt() const; FVector Fwd() const; void Look(FVector At);
	bool Key(const TCHAR* K) const; bool Pressed(const TCHAR* K) const; // held now; went down this frame
	bool Raw(const TCHAR* K) const; bool Taken(bool bEnter) const { return T - (bEnter ? AskE : AskS) < .3f; } mutable float AskS = -9, AskE = -9; // a scene that listens for Space (or Enter) has it for itself: it skips nothing while it does
	void Sync();
	FString Prompt; int32 Best = 0;
	UPROPERTY() float Sens = 1;
	bool bRobot = false, bGo = false; float RobotX = 0; // the one who plays it when nobody is watching
	void Drop() { Items.Reset(); }
	bool bHands = false; TArray<FVector2D>* Way = nullptr; int32 Taps = 0; void Fingers(float Dt); // the one who plays it with a keyboard and a mouse when nobody is watching
private:
	void Slide(double DX, double DZ);
	TArray<FFFItem> Items; int32 NextId = 1; float Ph = 0, By = 0, Rz = 0, T = 0, NextBlink = 2, Bk = 0, ShX = 0, ShY = 0; void Turn(float V); void Tip(float V); void Click(); void AnyKey() { bAny = true; } double SmY = 0; TMap<FString, bool> Down; float Idle = 0, HandT = 0, Slid = 0, SaidT = 0, StuckT = 0, StuckX = 0, StuckZ = 0, SideT = 0; int32 Tries = 0;
};
