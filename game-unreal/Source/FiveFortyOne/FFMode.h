#pragma once
#include "CoreMinimal.h"
#include "GameFramework/GameModeBase.h"
#include "FFMode.generated.h"

// Starts the scene: somebody to be, and somebody to run it. -FFStill leaves the world empty, for photographs
UCLASS()
class AFFMode : public AGameModeBase
{
	GENERATED_BODY()
public:
	AFFMode();
	virtual void StartPlay() override;
};
