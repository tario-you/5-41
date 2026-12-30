#pragma once
#include "CoreMinimal.h"
class AFFStage; class UPointLightComponent;

// Fire. It spreads, it lights whatever is beside it, and it does not ask who is in there
struct FFFBurn { FVector P = FVector::ZeroVector; float S = 1, A = 0; };
struct FFFFire
{
	TArray<FFFBurn> At; UPointLightComponent* Glow[3] = {}; float Since = 0, Each = 2.6f, T = 0; double X0 = -5.4, X1 = 5.4, Z0 = -15.4, Z1 = -1; int32 Most = 26; bool bSpreads = true;
	void Build(AFFStage* S); void Add(double X, double Z, float Size) { At.Add({FVector(X, 0, Z), Size, 0}); }
	float Tick(AFFStage* S, float Dt); // how far off the nearest of it is
	void Out();
};
