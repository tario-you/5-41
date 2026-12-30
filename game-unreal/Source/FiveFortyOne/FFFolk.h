#pragma once
#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "InstanceDataTypes.h"
#include "FFFolk.generated.h"

class UAnimSequence; class UInstancedSkinnedMeshComponent; class UAnimSequenceTransformProviderDataInstance;

// Everybody who has come to look: twenty-two real people over and over, each in clothes dyed their own way, who shift their weight, cheer, hold a light up, nod, and want to know what time it is.
// Tools/folk.py makes them. Those of a kind who move alike share one movement, so nine thousand cost what a few hundred do
UCLASS()
class AFFFolk : public AActor
{
	GENERATED_BODY()
public:
	AFFFolk();
	static AFFFolk* Gather(UWorld* W, const TArray<FTransform>& At, int32 Seed, float Loud = .3f, const TSet<int32>& Lights = {}, float Shade = 1e9f); // Lights: which of them hold one up. Shade: metres from the balcony (z nought) beyond which nobody has a shadow
	void Mood(float InLoud) { Loud = InLoud; } // how many have an arm in the air: nought to one
	void Wrists(float Over); void Nod(float Over); // all of them, one after another, within so many seconds
	void Off(float Metres); // half of those at the back turn and run off to the left, this far by now
	virtual void Tick(float Dt) override;
private:
	enum { STAND, STANDB, WAIT, IDLE, CHEER, CHEERB, LEAP, LEAPB, POINT, NOD, WRIST, TORCH, RUN, MOVES };
	struct FTurn { float Th = 0, Rate = 1; int32 Down = STAND, Up = CHEER, Id = 0; bool bUp = false, bLight = false; float Busy = 0; }; struct FDue { float At; int32 Part, Turn, Move; };
	UPROPERTY() TArray<TObjectPtr<UInstancedSkinnedMeshComponent>> Parts; UPROPERTY() TArray<TObjectPtr<UAnimSequenceTransformProviderDataInstance>> Tracks; UPROPERTY() TArray<TObjectPtr<UAnimSequence>> Kept;
	TArray<TArray<FTurn>> Turns; TArray<TStaticArray<int32, MOVES>> Has; TArray<FDue> Due; TArray<TArray<TPair<FPrimitiveInstanceId, FTransform>>> Back; TArray<bool> Gone; bool bOff = false; float Loud = .3f, T = 0, Think = 0; FRandomStream R{541};
	void Do(int32 Part, FTurn& U, int32 Move, bool bLoop, float Blend); void All(int32 Move, float Over);
};
