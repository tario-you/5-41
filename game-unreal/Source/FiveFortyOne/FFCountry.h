#pragma once
#include "CoreMinimal.h"
#include "FFRealm.h"

class USceneComponent; class UStaticMeshComponent; class UInstancedStaticMeshComponent; class UProceduralMeshComponent; class UDirectionalLightComponent; class USkyLightComponent; class UExponentialHeightFogComponent; class UPointLightComponent; class UMaterialInstanceDynamic; class UMaterialParameterCollection; class SFFDesk; class AFFStage;

inline FString Tx(const std::string& S) { return FString(UTF8_TO_TCHAR(S.c_str())); }
inline std::string Ut(const FString& S) { return std::string(TCHAR_TO_UTF8(*S)); }
FString Tolars(double V); // ₥1,234
FString Many(double V);   // 1,234

// one building, standing there
struct FFFBuilt { TWeakObjectPtr<USceneComponent> At; TArray<TWeakObjectPtr<USceneComponent>> Moves; float Grow = 1, Em = 0; int32 Kind = 0; };
// what arrives at the desk
struct FFFSlip { int32 Id = 0; FString Text; int32 Kind = 0; float Life = 14; TFunction<void()> Go; }; // 0 plain, 1 red, 2 the clock
struct FFFWayOut { FString T, S; bool bOff = false; };
struct FFFTable { FString Title, From, Body, Foot; TArray<FFFWayOut> Ways; TFunction<void(int32)> Then; TFunction<void(const FString&)> Write; FString Own = TEXT("Something else"), OwnS = TEXT("Write your own answer"), Blank = TEXT("In your own words"), Send = TEXT("Send it"); TArray<int32> Lamps; float LampT = 0; float Secs = 0; int32 Late = 0; }; // a choice, in front of everything else
struct FFFDayPlan { const TCHAR* Name; TArray<const TCHAR*> Adds; const TCHAR* Goal; TFunction<bool(const Realm::FCountry&)> Met; double Pay; TArray<const TCHAR*> Hi, Mid; int32 Wires; bool bWar; double Tense; };

struct FFFCountry
{
	Realm::FCountry& S; explicit FFFCountry(Realm::FCountry& In) : S(In) {}
	static Realm::FCountry& Kept(bool bNew = false); // the one there is, from one life to the next
	static constexpr double TL = 370; static double Wx(double V) { return (V - Realm::N / 2 + .5) * TL; }
	// where you look from, in tiles
	double X = 1, Z = 6, D = 34, Yaw = .55, CX = 1, CZ = 6, CD = 34, CY = .55; double Pit = -1, Up = 0;
	bool bOn = false; float Speed = 1, Acc = 0, Clock = 0, Run = 0, Grid = 0, Wrong = 0, DayK = 1; int32 Plan = 0;
	// what is in your hand
	int32 Tool = -1, Dir = 0; bool bDown = false, bPan = false; FIntPoint From{-1, -1}; FVector2D Mouse{0, 0}; float Moved = 0; FString Why; TOptional<FIntPoint> Finger; // where the mouse is, when nobody is holding one
	int32 Look = 0; // the building being looked at
	// what stands there
	TMap<int32, FFFBuilt> Built; int32 Rev = -1, Folk = -1, Woods = -1; bool bAsh = false; TArray<FVector> Pots; TArray<FVector2D> Smoulder; TArray<FVector4> Hill; double Ox = 0; TArray<float> Giant; int32 GW = 0, GH = 0;
	TWeakObjectPtr<UInstancedStaticMeshComponent> Belts, Hoods, Goods[Realm::GOODS], Houses[12], Ruins[12], Yards[4], Snags, Firs, Shades, Rocks[3], Tiles, Arrows; int32 Was[Realm::GOODS] = {}; TWeakObjectPtr<UStaticMeshComponent> Ghost, Sea; int32 GhostOf = -1; TWeakObjectPtr<UMaterialInstanceDynamic> GhostM, ArrowM, Smoke;
	TWeakObjectPtr<UProceduralMeshComponent> Field; TArray<FVector> FP, FN; TArray<FVector2D> F0, F1, F2, F3; TArray<FColor> FC;
	TWeakObjectPtr<UDirectionalLightComponent> Sun, Moon; TWeakObjectPtr<USkyLightComponent> Heaven; TWeakObjectPtr<UExponentialHeightFogComponent> Haze; TArray<TWeakObjectPtr<UPointLightComponent>> Fires; TWeakObjectPtr<UMaterialParameterCollection> Air;
	struct FPart { FString Mesh; FVector At; float Ry; }; struct FChimney { FVector At; float S; }; struct FLook { TArray<FPart> Moves; TArray<FChimney> Smoke; TArray<TPair<FVector, FLinearColor>> Lights; bool bWhite = false; }; TArray<FLook> Looks;
	// who is about, and whose field is whose (FFStreets.cpp)
	struct FWalk { FVector2D P{0, 0}, Via{0, 0}, Dir{0, 1}; int32 I = 0, J = 0, Sx = 1, Sy = 1, Dx = 1, Dy = 0, Kind = 0; float V = .2f, Own = 0, Ph = 0, Tint = 1, When = 0; bool bCart = false, bVia = false, bLost = false; }; TArray<FWalk> Walks; TArray<FVector4> Rail; double TownR = 8; TWeakObjectPtr<UInstancedStaticMeshComponent> Crowd[10], Edges[7], Lamps, Monument; TWeakObjectPtr<class UTexture2D> FieldT;
	bool Free(int32 X_, int32 Y) const; bool Way(int32 I, int32 J, int32 Dx, int32 Dy) const; bool Stands(double Px, double Py) const; double Rise(double Px, double Py) const; FVector2D Corner(const FWalk& W) const; void Onward(FWalk& W, FRandomStream& R) const; void Peopled(FRandomStream& R); void Stroll(float Dt, double H, FRandomStream& R); void Fields();
	// what goes up
	struct FShroom { FVector P; double K = 1, T = 0; struct FBit { int32 Kind; float A, B, M, F, H, S, R, W; }; TArray<FBit> L; }; TArray<FShroom> Clouds; TWeakObjectPtr<UInstancedStaticMeshComponent> CloudM; float Blast = 0, Burning = 0; FVector BlastAt = FVector::ZeroVector; TWeakObjectPtr<UPointLightComponent> BlastL; void Hit(double Tx_, double Tz, double Size, FRandomStream& R); void Boil(AFFStage* St, float Dt); bool bBurning = false;
	// what is on the desk
	TArray<FFFSlip> Slips; int32 SlipId = 0; TOptional<FFFTable> Table; int32 TableId = 0; struct FCall { int32 Nt = 0; TArray<TPair<bool, FString>> L; bool bWait = false, bOver = false; }; TOptional<FCall> Call; int32 CallId = 0; TSharedPtr<SFFDesk> Desk; FString Tip; float TipT = 0; int32 Tab = -1, Cat = 0; TSet<FName> Open; bool bGoal = false; FString Goal, Who; TFunction<void()> Enough;
	TArray<TSharedPtr<class FJsonObject>> Wires; TArray<int32> Used;
	bool Has(const TCHAR* K) const { return !Open.Num() || Open.Contains(FName(K)); } bool Busy() const { return Table.IsSet() || Call.IsSet(); }
	void Slip(const FString& T, int32 Kind = 0, float Life = 14, TFunction<void()> Go = nullptr); void Ask(FFFTable T); void Choose(int32 I); void Answer(const FString& T);
	// ---- what the desk can do, whoever's hand it is
	void Ring(int32 Nation); void Speak(const FString& T); void HangUp(); void Declare(int32 Nation); void Fight(int32 Nation); void Legislate(const FString& T, bool bSkip, TFunction<void()> Done); void Dissolve(); void Sound(const TCHAR* N, float V = .7f); AFFStage* On = nullptr; int32 Fresh = 0; // Fresh: something the drawer shows has changed
	double Coast(double Ty) const; double Height(double Px, double Pz, double& Gi, double& V) const; TArray<FIntVector> Cells(const TOptional<FIntPoint>& At) const;
};
