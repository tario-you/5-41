#pragma once
#include "CoreMinimal.h"
#include "Animation/AnimInstance.h"
#include "Animation/AnimInstanceProxy.h"
#include "GameFramework/Actor.h"
#include "FFFace.h"
#include "FFFigure.generated.h"

class UAnimSequence; class USkeletalMeshComponent; class USkeletalMesh; class UStaticMeshComponent; class UStaticMesh; class USpotLightComponent;

// One of our own poses, recorded joint by joint from the first version of the game: how far each joint has turned from standing straight
struct FFFClip { float Fps = 8, Hip = 1; TArray<TArray<FQuat>> Turn; TArray<FVector> Root; TArray<FTransform> Gun; float Len() const { return Turn.Num() / Fps; } };

// A hand that is wanted somewhere: where the palm goes, which way the fingers point, which way the palm faces, how far it has closed
struct FFFReach { bool bPinch = false; /* thumb against fingers (FFHands.h): To is the point between their pads */ float Gap = 3, Thin = 1; FVector Off = FVector::ZeroVector, OffTo = FVector::ZeroVector, From = FVector::ZeroVector, FromTo = FVector::ZeroVector; float W = 0, Want = 0, Curl = .3f, CurlWant = .3f, Rate = 14; float Thumb = 0; /* 1: it closes round what he holds, against the first finger */ bool bLens = false, bAside = false; /* his own arm comes in from the side, not from below */ FVector To = FVector::ZeroVector, ToF = FVector(0, 1, 0), ToN = FVector(0, 0, -1), At = FVector::ZeroVector, F = FVector(0, 1, 0), N = FVector(0, 0, -1), Pole = FVector(0, -.35, -1), Eye = FVector::ZeroVector, Rim = FVector::ZeroVector; /* his own: where the lens is, and which way is out of the picture through its lower edge */ };

// How a body is borne in a shot that has it written down, picture by picture (Tools/port/short.py): lower, middle and upper back, neck, head, left and right shoulder. The head as it stands in the room, the others besides what the pose does; the eyes as they lie in the head
struct FFFBear { bool bOn = false; FQuat Turn[7] = {FQuat::Identity, FQuat::Identity, FQuat::Identity, FQuat::Identity, FQuat::Identity, FQuat::Identity, FQuat::Identity}; FVector Sway = FVector::ZeroVector; FQuat4f Eye = FQuat4f::Identity; };

USTRUCT()
struct FFFAnimProxy : public FAnimInstanceProxy
{
	GENERATED_BODY()
	FFFAnimProxy() {}
	FFFAnimProxy(UAnimInstance* I) : FAnimInstanceProxy(I) {}
	virtual void PreUpdate(UAnimInstance* I, float Dt) override;
	virtual bool Evaluate(FPoseContext& Out) override;
	struct FSide { UAnimSequence* S = nullptr; const FFFClip* C = nullptr; float T = 0; bool L = true; }; FSide A, B; float W = 1; FQuat Neck = FQuat::Identity; FVector Eye = FVector::ZeroVector; float EyeW = 0, Hip = 95, Stoop = 0, Lift = 0, LiftTo = 0; TArray<FName> Joint, Limb[2]; FFFReach Hand[2]; FFFPull Pull; FFFBear Bear; TArray<FName> Skin; TArray<FQuat4f> SkinUp; int32 Made = 0;
	void Take(const FSide& Q, FPoseContext& P) const; void Stretch(FPoseContext& P, int32 Side) const; void Features(FPoseContext& P) const;
};

// What a body is doing fading into what it does next
UCLASS(Transient)
class UFFAnim : public UAnimInstance
{
	GENERATED_BODY()
public:
	virtual FAnimInstanceProxy* CreateAnimInstanceProxy() override { return new FFFAnimProxy(this); }
	virtual void NativeUpdateAnimation(float Dt) override;
	void Play(UAnimSequence* S, const FFFClip* C, float Blend, float Rate, bool bLoop, float From);
	UPROPERTY() TObjectPtr<UAnimSequence> SA; UPROPERTY() TObjectPtr<UAnimSequence> SB; const FFFClip* CA = nullptr; const FFFClip* CB = nullptr;
	float TA = 0, TB = 0, RA = 1, RB = 1, W = 1, BlendTime = .15f, Hip = 95; float Pace = -1; /* over 0: as fast as the ground goes by, whatever was asked for */ bool LA = true, LB = true; FQuat Neck = FQuat::Identity; FVector Eye = FVector::ZeroVector; float EyeW = 0, Stoop = 0, Lift = 0, LiftTo = 0; /* Lift: how much of the way his face goes up to somebody higher than he is, whatever his pose does with his chin */ TArray<FName> Joint, Limb[2]; FFFReach Hand[2]; // our seventeen, by their names on this skeleton; and each arm, down to the fingertips
	FFFBear Bear; FFFPull Pull; TArray<FName> Skin; TArray<FQuat4f> SkinUp; int32 Made = 0; // the bones a face is pulled by, the two eyes last, and how each one's parent was turned when the head was made
};

// Somebody. A body, a face, a rifle if they were given one, and a name. Placed in the script's metres; turned so that nought looks at the tents
UCLASS()
class AFFFigure : public AActor
{
	GENERATED_BODY()
public:
	AFFFigure();
	virtual void Tick(float Dt) override;
	void Wear(USkeletalMesh* M, const FString& MovesPath);
	void Set(FName Pose, float K = 9, float Rate = 1);
	void Die(int32 Way = -1);
	void Face(double PX, double PZ, float Dt = 0);
	void Talk(float S) { Mouth = S; } void Speak(const FString& Voice); void Hush() { Act.Hush(); Mouth = 0; Says.Reset(); }
	void Give(UStaticMesh* M, FVector Grip, FRotator Hold); void Drop();
	void Once(const TCHAR* MoveName, float Rate = 1); // plays it through, then goes back to what he was doing
	void Hide(const TCHAR* B, bool bHide = true);
	void HatOff(FVector Push = FVector::ZeroVector); // his helmet, if his is one that comes off (NAME_helmet beside his body): Die does it by itself
	void Reach(int32 Side, FVector To, FVector Fingers, FVector Palm, float Curl = .5f, bool bLens = false, float Rate = 14, bool bAside = false); void Pinch(int32 Side, FVector At, FVector Fingers, FVector Palm, float Gap, FVector From, float Thin, FVector Off); void Let(int32 Side = -1); bool Reaching() const; // his left is nought. In the world, or in front of the eyes he is fixed to
	void At(double PX, double PY, double PZ, float R) { X = PX; Y = PY; Z = PZ; Ry = R; Sync(); }
	void Sync(); void Show(bool b) { SetActorHiddenInGame(!b); } bool Shown() const { return !IsHidden(); }
	FName Bone(const TCHAR* N) const; FVector Head() const; FTransform Palm() const, Joint(const TCHAR* Child, const TCHAR* Parent) const; // his left palm, seen from his left wrist: x along the fingers, z out of the palm
	static const FFFClip* Clip(FName N); static TFunction<double(double, double)> Floor;
	UPROPERTY() TObjectPtr<USkeletalMeshComponent> Body; UPROPERTY() TObjectPtr<UStaticMeshComponent> Gun; UPROPERTY() TObjectPtr<UStaticMeshComponent> Hat; UPROPERTY() TObjectPtr<UFFAnim> Anim;
	double X = 0, Y = 0, Z = 0; float Ry = 0, Rx = 0, Rz = 0, Size = 1; FString Name, Dir, Says; FName Pose; float Tired = .35f, Mouth = 0, LidSet = -1, Ox = 0, Oz = 0, End = -999, Speed = 1, Stoop = 0 /* an old back, nought to one */, Glow = 1 /* the light beside the lens, times this */, Cold = 0 /* over nought: hunches and shivers */; bool bFaceless = false /* no head to be seen: your own body, your own arms */, bLook = false, bAlive = true, bHold = false, bWake = false, bHeld = false, bFine = false; TFunction<FVector()> LookAt;
private:
	float OnceT = 0, Down = 0, InSight = 0; bool bShaped = false; double WasX = 0, WasZ = 0; float Going = 0, Own = 0, Man = 0, Tall = 1, Wide = 1, Stands = -1; /* Own: metres a second his run covers at its own pace; Man: his own number, for the wear on him, his build and the way he runs */ FName After; FVector Lain = FVector::ZeroVector;
	UPROPERTY() TArray<TObjectPtr<UMaterialInterface>> Skin1; UPROPERTY() TArray<TObjectPtr<UMaterialInterface>> Skin2; bool bIsFresh = true;
	FVector HatC = FVector::ZeroVector, HatV = FVector::ZeroVector, HatW = FVector::ZeroVector; double HatLow = 0; bool bHatOff = false, bHatLies = false; void HatFalls(float Dt); /* where its middle is, how it flies and turns, and the floor it comes down on */
	UAnimSequence* Move(const TCHAR* N) const; FTransform HoldAt() const; FTransform Grip; FVector OnGun[2] = {FVector(1e9), FVector(1e9)}; float Veer = 0; /* degrees he is turned back by while he aims, so that the rifle and not his chest points at you */
public:
	bool bGunAt = false; FTransform GunAt; /* your own rifle lies where it is told to and the hands go to it (FFOpening.cpp, OwnBody) */
private:
	float Lid = 0, NextBlink = 2, BlinkT = -1, T = 0, GazeY = 0, GazeP = 0, Shine = 0; TMap<FName, FName> Bones; FFFFace Act; UPROPERTY() TObjectPtr<USpotLightComponent> Glint; void Lit(float Real, const FVector& Eye, double Far, bool bWant);
};
