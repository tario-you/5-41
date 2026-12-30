#pragma once
#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "FFTock.generated.h"

class USceneComponent; class UStaticMeshComponent;

// The Clock. He does times of death. Before he has said anything he is only a clock: eyes shut, hands on the hour. When he talks, the hands are a moustache
UCLASS()
class AFFTock : public AActor
{
	GENERATED_BODY()
public:
	AFFTock();
	virtual void Tick(float Dt) override;
	void Stand(double PX, double PY, double PZ, float Ry, float Size); // in the script's metres; he is two metres across at a size of one
	void Say(float S) { Talk = S; } void Ring() { Rung = 1.2f; } void Only(double H, double M) { bTime = bShut = true; Hour = H; Minute = M; } void Wake() { bTime = bShut = false; }
	float Lid = .62f, Mood = 0, Tip = 0; bool bTime = false, bShut = false, bPeek = false, bWide = false; double Hour = 5, Minute = 41; TFunction<FVector()> LookAt;
	UPROPERTY() TObjectPtr<USceneComponent> Case;
private:
	UStaticMeshComponent* Part(const TCHAR* N, USceneComponent* On, FVector P = FVector::ZeroVector);
	UPROPERTY() TArray<TObjectPtr<UStaticMeshComponent>> Eyes; UPROPERTY() TArray<TObjectPtr<UStaticMeshComponent>> Lids; UPROPERTY() TArray<TObjectPtr<UStaticMeshComponent>> Hands; UPROPERTY() TObjectPtr<UStaticMeshComponent> Hammer; UPROPERTY() TObjectPtr<UStaticMeshComponent> Hub;
	float T = 0, Talk = 0, Rung = 0, Open[2] = {}, Turn[2] = {}, Tilt[2] = {}, Hand[2] = {}, HandY = 0, HandS = 1.3f;
};
