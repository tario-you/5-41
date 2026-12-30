#pragma once
#include "CoreMinimal.h"
class AFFStage; class AFFFigure; class UCanvas; class UStaticMeshComponent; class USceneComponent; class UTextureRenderTarget2D; class UMaterialInstanceDynamic; class UMaterialInterface; class UProceduralMeshComponent;

// The things the book goes by (book/ch01.md and on). What is in more than one chapter is made here, once: his handwriting, the letter, the shell he drew on, the cloth of the kitchen curtain and what was sewn from it, the parcel, the bales
namespace FFBook
{
	// ---- a sheet, and what is on it
	UTextureRenderTarget2D* Blank(AFFStage* S, int32 W, int32 H); // as many points as that; linear, so that nothing is lost in the dark
	void Draw(AFFStage* S, UTextureRenderTarget2D* To, TFunctionRef<void(UCanvas*, FVector2D)> What); // what is there already stays: draw over it
	UMaterialInstanceDynamic* Skin(AFFStage* S, UTextureRenderTarget2D* T, float Rough = .92f);
	UStaticMeshComponent* Sheet(AFFStage* S, USceneComponent* On, FVector2D Cm, UMaterialInterface* M); // lies flat, face up, its upper edge towards -Y
	UStaticMeshComponent* Block(AFFStage* S, USceneComponent* On, FVector Cm, FVector At, FLinearColor Col, float Rough = .8f, FRotator Rot = FRotator::ZeroRotator, float Metal = 0);
	UStaticMeshComponent* Rod(AFFStage* S, USceneComponent* On, float Wide, float Tall, FVector At, FLinearColor Col, float Rough = .8f, float Metal = 0); // round, standing
	UStaticMeshComponent* Slab(AFFStage* S, USceneComponent* On, const TCHAR* Stuff, FVector Cm, FVector At, FRotator Rot = FRotator::ZeroRotator, FLinearColor Tint = FLinearColor(0, 0, 0, 0)); // brick, iron, timber: one of /Game/Look/Set, two metres to the picture. Tint without alpha: as it is
	USceneComponent* Joint(AFFStage* S, USceneComponent* On = nullptr, FVector At = FVector::ZeroVector); // somewhere to hang things
	void Fill(UCanvas* V, double X, double Y, double A, double B, FLinearColor Col); void Dot(UCanvas* V, double X, double Y, double Rad, FLinearColor Col); // Rad to its edge
	float Print(UCanvas* V, const FString& S, const TCHAR* Font, float Px, float X, float Y, FLinearColor Col, float Mid = 0); // set in type: Mid 0 from the left, .5 round the middle, 1 up to the right. How wide it came out

	const TCHAR* Heard(const TCHAR* New, const TCHAR* Old); // the sound made for the book, once it is in the game; till then the old one

	// ---- a hand that writes: where the pen goes, point after point, so that it can be watched. x, y in points from the upper left, z 1 where it is put down anew
	struct FHand { TArray<FVector3f> At; FVector2D Size = FVector2D::ZeroVector; int32 Num() const { return At.Num(); } void Add(const FHand& B, FVector2D Off); };
	FHand Write(const FString& Text, float Tall, float Wide = 0, float Line = 0, float Slant = .10f, int32 Seed = 41); // Tall: a capital. Wide: where it goes on in the next line
	FHand Face(float R); FHand Cat(float R, int32 Seed = 0); // round their own middle. His has a straight line for a mouth
	void Ink(UCanvas* V, const FHand& H, FVector2D At, int32 From, int32 To, FLinearColor Col, float Thick, float Chalk = 0, bool bRise = false); // the part of it from one point to another. bRise: on a picture that stands on its head (the shell's)

	// ---- his letter to A. Halloran
	extern const TCHAR* const LetterSays; FHand Letter(FVector2D& At); // on a sheet of 1200 by 1600: where it begins, and every stroke
	void OrderPad(AFFStage* S, UTextureRenderTarget2D* T); // the empty sheet: Works No. 4
	UTextureRenderTarget2D* LetterDone(AFFStage* S); // all of it written

	// ---- the front page of the Clarion, Thursday 21 March: 1200 by 1600. bBare: before the headline is set
	void Clarion(AFFStage* S, UTextureRenderTarget2D* T, bool bWet, bool bBare = false); void Bulletin(UCanvas* V, double X, double Y, double Wide); // the bulletin with its bar, in type, so wide
	void Crossword(UCanvas* V, double X, double Y, double Wide, bool bClue = true);

	// ---- the shell with the blue band
	constexpr int32 ShellPx = 2048; UTextureRenderTarget2D* ShellSkin(AFFStage* S, bool bExport); UMaterialInstanceDynamic* ShellWear(AFFStage* S, UTextureRenderTarget2D* T); void Dress(UStaticMeshComponent* Shell, UMaterialInterface* M); // the picture on it, the surface, and onto the thing itself (shellbody)
	struct FMark { FHand H; FVector2D At; int32 Circle = 0, Eyes = 0, Mouth = 0; }; FMark Sorry(); // the face, and under it the word; and at which point each part of the face is done
	FVector OnShell(const FVector2D& Px, double Off = 0); // where a point of the picture is on the shell itself, in cm
	void Chalked(UCanvas* V, int32 Kind, const FString& Word, int32 Seed, FLinearColor Col); // what the others draw: 0 a face that smiles, 1 a cat; and a word under it
	extern const FLinearColor BlueChalk;

	// ---- the curtain
	UMaterialInterface* Cloth(AFFStage* S); // blue, small white sprigs; one repeat is 32 cm
	UTextureRenderTarget2D* Tape(AFFStage* S); // A. HALLORAN, twelve to the inch, black
	USceneComponent* Trousers(AFFStage* S); // hanging from the waist, their front towards +X, 97 cm long. -Y is his left side, with the pocket
	void Legs(AFFStage* S, AFFFigure* F, bool bOn, FLinearColor Bare = FLinearColor(.30f, .27f, .20f)); // he has them on; else the overall goes down that far
	USceneComponent* Parcel(AFFStage* S, bool bTorn); // brown paper and string; upright, 40 cm, as thick as the tube
	USceneComponent* OpenSack(AFFStage* S, FVector At, float Yaw, FLinearColor What); // hessian, its mouth rolled down, 66 cm, full of something
	UProceduralMeshComponent* Heap(AFFStage* S, USceneComponent* On, FVector Cm, FLinearColor Col, int32 Seed = 1, float Steep = 3); // a mound: flour, sand, or a cloth over something
	USceneComponent* Bale(AFFStage* S, FVector At, float Yaw, int32 Seed, bool bOpen = false); // rags, 90 by 60 by 58 cm
}
USceneComponent* FFHisTrousers(AFFStage* S); // the same pair (FFKin.cpp calls them by this name)
