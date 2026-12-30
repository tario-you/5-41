// FFTown.h : the small town of the new story (movie/short/story2.md), about 1917: a narrow river, a stone bridge with a clock on it, sixty-two houses on both banks, his room and hers window to window, and the cellar with the town built small upon a chessboard.
// Places in it are given as in its model: x along the river (to the right, seen from his window), y from his bank to hers, z up, metres. The two windows are at x 0, y -17 and +17, their floors at 3.35. A story scene builds it with FFTownBuilds(S) and moves what it needs by name.
#pragma once
#include "CoreMinimal.h"
class AFFStage; class AFFFigure; class UStaticMeshComponent; class UPointLightComponent; class UMaterialInstanceDynamic;
struct FFTown
{
	AFFStage* S = nullptr; TMap<FString, UStaticMeshComponent*> Piece; struct FMan { UStaticMeshComponent* C; int32 Board; TCHAR Is; int32 Square; }; TArray<FMan> Men; // Board: 0 his, 1 hers, 2 the cellar's; Square: a1 is nought, h8 is 63
	UPointLightComponent *His = nullptr, *Hers = nullptr, *Lantern = nullptr; TArray<UStaticMeshComponent*> Hands[2]; UMaterialInstanceDynamic* Sky = nullptr; float Flame[3] = {1, 1, 1}; // each lamp: nought is out
	static FVector P(double X, double Y, double Z); static FVector Cellar(double X, double Y, double Z); // to where it stands in the world, in centimetres
	static FVector On(int32 Board, int32 Square); // the middle of a square, on the wood
	void Clock(float Minutes); // 341 is 5:41
	void Swing(const TCHAR* Door, float Degrees); // his_door, her_door: into the room
	AFFFigure* Stands(const TCHAR* Body, double X, double Y, double Floor, float ToY, const TCHAR* Pose, const TCHAR* Name = TEXT("")); // ToY: 1 looks to her bank, -1 to his
	void Eye(FVector At, FVector To, float Fov) const;
};
TSharedRef<FFTown> FFTownBuilds(AFFStage* S);
