#pragma once
#include "CoreMinimal.h"

// What a face does while somebody speaks. Tools/port/faces.py listened to every recording and wrote it down: thirty times a second what the mouth is doing, what the actor was told to feel, and when he sighs
enum EFFFeel : uint8 { FeelAnger, FeelFear, FeelGrief, FeelWarmth, FeelAmusement, FeelDisgust, FeelTired, FeelWhisper, FeelShout, FeelWonder, FeelN };
enum EFFMoment : uint8 { DoSigh, DoLaugh, DoGasp, DoWince, DoThroat, DoScoff, DoSniff, DoCough, DoSwallow, DoN };
// What Epic's Speech2Face saw in the same recording (Tools/mh/speak.py, Tools/port/act.py): the whole face, left and right apart, and the head. Where a line has this, the actor's face is this and not what we make up from his note
enum EFFActs : uint8 { AcJaw, AcShut, AcFunnel, AcPurse, AcSmileL, AcSmileR, AcWideL, AcWideR, AcFrownL, AcFrownR, AcUpL, AcUpR, AcLow, AcTeeth, AcInL, AcInR, AcOutL, AcOutR, AcDownL, AcDownR, AcKnit, AcBlinkL, AcBlinkR, AcWidenL, AcWidenR, AcSquintL, AcSquintR, AcCheekL, AcCheekR, AcNose, AcChin, AcDimple, AcAside, AcPitch, AcYaw, AcRoll, AcN };
struct FFFTrack
{
	struct FFeel { float T = 0; float V[FeelN] = {}; }; struct FDone { float T = 0, Len = .6f; int32 Kind = 0; };
	TArray<uint8> M, X; /* X: AcN bytes a picture, or nothing; the last four are signed round 128 */ int32 N = 0; TArray<FFeel> Feel; TArray<FDone> Done; float Len() const { return N / 30.f; }
	static const FFFTrack* Find(const FString& Voice); // V_xxxxxxxx, as the sound is called
};

// Where the skin is pulled, bone by bone, in centimetres as the head was made: x to his left, y forward, z up
struct FFFPull
{
	enum EBone : uint8 { LCorner, RCorner, UpLip, LowLip, LUpLip, RUpLip, LLow, RLow, LCheek, RCheek, LCanine, RCanine, Nose, LOutBrow, ROutBrow, LInBrow, RInBrow, LLowLid, RLowLid, MidBrow, BoneN };
	static const TCHAR* const Names[BoneN]; FVector3f Move[BoneN]; FQuat4f Eye = FQuat4f::Identity; bool bOn = false;
};

class FFFFace
{
public:
	void Speak(const FFFTrack* Line) { Now = Line; At = 0; Moment = 0; } void Hush() { Now = nullptr; }
	bool Speaking() const { return Now != nullptr; } float Lively() const { return Mood; }
	struct FIn { float Real = 0, Dt = 0, Mouth = 0, Tired = 0, LidWant = 0; bool bAlive = true, bSees = false, bCharge = false, bLidHeld = false; float LookY = 0, LookP = 0; }; // LookY, LookP: how far round from where the head is now
	struct FOut { float Jaw = 0, SmileL = 0, SmileR = 0, Frown = 0, Funnel = 0, BrowUp = 0, BrowDownL = 0, BrowDownR = 0, Wide = 0, Lid = 0; float NodP = 0, NodY = 0, NodR = 0; FFFPull Pull; };
	void Step(const FIn& I, FOut& O);
private:
	const FFFTrack* Now = nullptr; float At = 0; int32 Moment = 0; float F[FeelN] = {}, Do[DoN] = {}, DoT[DoN] = {}, DoLen[DoN] = {}; float Mood = 0, T = FMath::FRand() * 50, Seed = FMath::FRand() * 90, Lop = FMath::FRandRange(-.22f, .22f);
	float M[5] = {0, .5f, 0, 0, 0}, X[AcN] = {}, Acts = 0, Jaw = 0, EyeY = 0, EyeP = 0, GoY = 0, GoP = 0, Hold = .5f, Lid = 0, Y = 0, P = 0, R = 0, Say = 0;
};
