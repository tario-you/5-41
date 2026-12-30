#pragma once
#include "FFFigure.h"
#include "FFScript.h"
#include "FFWalk.generated.h"

class AFFStage;
// A take: one man, one scene, every bone, thirty pictures a second, made out of recorded movement by Tools/walk/take.py. Whoever is given one goes through it; his face stays his own
struct FFTakeOf { int32 N = 0; float Fps = 30; TArray<FName> Bone; TArray<FTransform> At; /* picture after picture */ TArray<FTransform> Lamp; TArray<FVector> Hips; TArray<FVector2D> Down[2]; float Len() const { return (N - 1) / Fps; } static TSharedPtr<const FFTakeOf> Read(const FString& Path); };

struct FFTakeProxy : public FFFAnimProxy
{
	FFTakeProxy(UAnimInstance* I) : FFFAnimProxy(I) {}
	virtual void PreUpdate(UAnimInstance* I, float Dt) override; virtual bool Evaluate(FPoseContext& Out) override;
	TSharedPtr<const FFTakeOf> Take; float When = 0; TArray<int32> Of; int32 Bones = -1; // Of: which bone of the take each of his is
};

UCLASS(Transient)
class UFFTakeAnim : public UFFAnim
{
	GENERATED_BODY()
public:
	virtual FAnimInstanceProxy* CreateAnimInstanceProxy() override { return new FFTakeProxy(this); }
	TSharedPtr<const FFTakeOf> Take; float When = 0; // the second of the take he is at
};

UFFTakeAnim* FFTakes(AFFFigure* F, TSharedPtr<const FFTakeOf> T); // from now on he goes through this one: set When
FFBeat FFWalks(AFFStage* S, FString N); // walk_VIEW_BODY, out of -FFWalk=SCENE.json (Tools/walk)
