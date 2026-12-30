#pragma once
#include "CoreMinimal.h"
#include "Subsystems/WorldSubsystem.h"
#include "FFEye.generated.h"


// Takes the player's own view. -FFShot=/path/name.png -FFAfter=240 : lets the picture settle for that many frames, saves it, logs the speed, quits.
UCLASS()
class UFFEye : public UTickableWorldSubsystem
{
	GENERATED_BODY()
public:
	virtual bool DoesSupportWorldType(const EWorldType::Type T) const override { return T == EWorldType::Game; }
	virtual void OnWorldBeginPlay(UWorld& W) override;
	virtual void Tick(float Dt) override;
	virtual TStatId GetStatId() const override { RETURN_QUICK_DECLARE_CYCLE_STAT(UFFEye, STATGROUP_Tickables); }
private:
	FString Path; TArray<FString> Cams; int32 After = 240, N = 0, Shot = 0; double T0 = 0; bool bOn = false;
	TMap<FName, float> Was; void Aim(int32 I);
	void Squad();
};
