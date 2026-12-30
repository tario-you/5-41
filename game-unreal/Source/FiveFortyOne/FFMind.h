#pragma once
#include "CoreMinimal.h"
class FJsonObject;

// Somebody with a mind of their own: the game's own server on this Mac, which asks this Mac's own model. When it isn't up, or somebody else is using it, Then hears nothing and says what was written
struct FFMind
{
	static void Ask(const FString& Who, const FString& Scene, const FString& Rules, const FString& Said, TFunction<void(const FString&)> Then);
	static void Ready(); // somebody is about to type: the model takes half a minute to come up, so it comes up now (once a minute at most)
	static void Json(const TCHAR* Kind, const TCHAR* Tier, const FString& Prompt, float Secs, TFunction<void(TSharedPtr<FJsonObject>)> Then); // the whole answer, or nothing
};
