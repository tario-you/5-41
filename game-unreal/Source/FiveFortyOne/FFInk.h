#pragma once
#include "CoreMinimal.h"
class UTextureRenderTarget2D; class AFFHero;

// What is printed, and what somebody has taken out of it
namespace FFInk
{
	TCHAR Keyed(const AFFHero* M); // the key that went down this frame, as a letter
	FString& Head(); // what the columnist wrote, for whoever comes after
	int32 Taken(const FString& Head); // which word goes
	void Front(UObject* On, UTextureRenderTarget2D* To, const FString& Head, const FString& By, int32 Cut, bool bOnlyLine = false, FVector4f* Where = nullptr); // the front page; the word is blacked out, or only underlined, and this is where it is (x, y, width, height, nought to one)
}
