#pragma once
#include "CoreMinimal.h"
#include "UObject/WeakObjectPtr.h"
class AFFStage; class UAudioComponent;
// The mixing desk. Whatever a scene asks for (Sfx, Loop, Hush, Music) passes through here, and here it is decided whether it is heard, and how loud (Content/Data/mix.json, written by Tools/sound/table.py).
// One bed of air at a time; never more than two things on top of it, a voice being one of them; what only colours a place waits until nobody has spoken and nothing has sounded for a while.
// He, 12-28, 4:05 PM: "it's so noisy. there's so many voices going on". 588 sounds had been asked for in 71 seconds of the charge
struct FFFMix
{
	FFFMix(AFFStage& Of); void Tick(); void Sfx(const FString& N, float V, float Pan, float Pitch) { Put(N, V, Pan, Pitch, false); } void Loop(const FString& N, float V); void Hush(const FString& N); void Music(const FString& N);
	void Keep(); void Away(float Over); // the music that plays now stays until the scene stops it; it goes, as slowly as this
private:
	struct FRow { float From, Times, Gap; int32 Rank; }; struct FOn { float End; int32 Rank; TWeakObjectPtr<UAudioComponent> A; }; struct FFar { FString N; float V, Lo, Hi; }; struct FHere { float V; TArray<FString> With; int32 When; };
	AFFStage& S; TMap<FString, TArray<FRow>> Rows; TMap<FString, float> Beds, Secs, Last, Asked, Brief, Next; TMap<FString, FVector2f> Moments, Tunes; TMap<FString, FFar> Far; TMap<FString, FOn> On; FString Bed, Tune; float Quiet = -9, TuneEnd = 0, Rest = 2.5f; int32 Most = 2; bool bSpoke = false;
	TMap<FString, FHere> Here; TMap<FString, FVector3f> HereTunes; TSet<FString> Lies; FString Want; float Again = 1e9f, Light = -1; void Sky(); // a place where nobody speaks: what lies under it, by day and after dark
	int32 Talk() const; bool Put(const FString& N, float V, float Pan, float Pitch, bool bFar); void Stop(const FString& G, float Over = .2f); void Under(); void Start(const FString& N, float V); void End(const FString& N, float Over);
};
