#pragma once
#include "CoreMinimal.h"

class AFFFigure; class AFFStage; class USceneComponent;

// Who wears what, and what a life has done to it: Content/Data/cast.json, asked for Map/Name, Name, Map/Body, Map/*, * in that order. With no such file nothing changes
struct FFFCast
{
	static FString Body(const UObject* W, const TCHAR* Was, const TCHAR* Name); // the body the script asked for, or a better one
	static void Dress(AFFFigure* F, const TCHAR* Was); // flour, dye, dirt, grey hair, a stoop
	static USceneComponent* Thing(const UObject* W, FVector At, double Within, const TCHAR* Has = nullptr); // the piece of a room whose middle is nearest to a place, so that a receiver you hold does not lie on the telephone as well
	static void Worn(AFFStage* S); // whatever in a room is one flat colour gets M_Worn, in its own colour
	static void Cap(AFFStage* S, AFFFigure* You); // your own head is off so as not to be in the way: something nobody sees throws its shadow
	static void Light(AFFStage* S, float Dt); // one light of their own for whoever is near and has a name: from the side and above, on them and on nothing else
};
