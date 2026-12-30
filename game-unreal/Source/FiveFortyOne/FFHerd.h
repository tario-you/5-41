#pragma once
#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "FFHerd.generated.h"

class USkinnedAsset; class UAnimSequence; class UInstancedSkinnedMeshComponent; class UAnimSequenceTransformProviderDataInstance;

// What one kind of body looks like and can do. Runs first, then falls
USTRUCT(BlueprintType)
struct FFFBody
{
	GENERATED_BODY()
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "541") TObjectPtr<USkinnedAsset> Mesh;
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "541") TArray<TObjectPtr<UAnimSequence>> Moves;
};

FVector RestOf(const UAnimSequence* S);
float Covers(const FString& Dir, const TCHAR* N); // metres a second at its own pace, from gaits.json (FFFigure.cpp)

// Everybody who is running, in the script's metres. Each man keeps his own lane, pace, stumble and end
UCLASS()
class AFFHerd : public AActor
{
	GENERATED_BODY()
public:
	struct FMan { double X = 0, Y = 0, Z = 0; float Lx = 0, Sp = 1, Yaw = 0, Veer = 0, Size = 1, A = 0, Down = 0, VX = 0, VZ = 0, VY = 0; int32 I = 0, Part = 0, Track = 0, Fall = 0; bool bHid = true, bDead = false, bMet = false, bUsed = false, bArmed = false, bHeld = false; FPrimitiveInstanceId Id, Gun;
		float StT = 0, KX = 0, KZ = 0, Stun = 0, Flinch = 0, Swing = 0; int32 St = 0, Tg = -1, Hits = 0, Knocks = 0; FVector GunAt = FVector::ZeroVector; bool bStands = false, bTaken = false, bSent = false; float Wide = 1, Went = 0, Rate = 1, Fit = 0; int32 Gait = -1; double Tx = 0, Tz = 0; bool bWaits = false, bKneels = false; }; // in a fight: running or taking aim, at whom, how long; what knocked him about; whether somebody has had his rifle
	AFFHerd();
	void Muster(const TArray<FFFBody>& Bodies, int32 Count, int32 Runs, int32 Seed, USkinnedAsset* Rifle = nullptr, class UMaterialInterface* Wood = nullptr);
	void Crowd(float Dt, float Room = .62f); // nobody stands in anybody
	void Hold(FMan& M, bool bHold);
	virtual void Tick(float Dt) override;
	void Fell(FMan& M, float PX = 0, float PZ = 0, float PY = 0); FVector2D Lies(const FMan& M) const; /* where a dead man lies, in metres: not where he stood */
	FMan* Near(double X, double Z);
	int32 Blast(double X, double Z, float R);
	FMan* Shot(FVector P, FVector D, float Reach, FVector& Hit);
	void Place(FMan& M, bool bJump = false);
	void Pace(FMan& M, float K);
	void Stand(FMan& M, bool bAim); // stops and looks along his rifle; or runs on
	bool Kneel(FMan& M); // down on one knee, his rifle up; false: this body has never learned it
	void Wait(FMan& M); // stands there with it at his side
	void Lay(FMan& M, double X, double Z); // was here already, and dead
	void Coat(FLinearColor Wool); static void Dye(class UMeshComponent* On, FLinearColor Wool); // what colour their coats are
	void Again(FMan& M); // somebody else in the same coat
	bool Rob(FMan& M); // his rifle is gone from beside him
	FVector Beside(const FMan& M) const { return M.GunAt; }
	TFunction<void(AFFHerd&, float)> Step; TFunction<double(double, double)> Ground; TArray<FMan> Men; int32 Up = 0; float Facing = -1, Armed = 1; void Play(FMan& M, int32 Move, float Rate, float From, float Blend, bool bLoop); FRandomStream R{541};
private:
	UPROPERTY() TArray<TObjectPtr<UInstancedSkinnedMeshComponent>> Parts; UPROPERTY() TArray<TObjectPtr<UAnimSequenceTransformProviderDataInstance>> Tracks; UPROPERTY() TObjectPtr<UInstancedSkinnedMeshComponent> Guns; UPROPERTY() TArray<TObjectPtr<UObject>> Kept; int32 Runs = 2, Falls = 6; TArray<int32> Aims, Idles, Kneels; TArray<float> Veers; struct FGait { int32 Move = 0; float Covers = 0, Long = .8f; bool bArmed = true; }; TArray<TArray<FGait>> Gaits; void Run(FMan& M, float Blend); void Grasp(FMan& M); void Feet(FMan& M, float Gone, float Dt); TArray<TArray<FVector>> Rest; TArray<FTransform> Was;
};
