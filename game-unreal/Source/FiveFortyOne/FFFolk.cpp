#include "FFFolk.h"
#include "Animation/AnimSequence.h"
#include "Animation/AnimSequenceTransformProviderData.h"
#include "Animation/AnimSequenceTransformProviderBuilder.h"
#include "Components/InstancedSkinnedMeshComponent.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Engine/SkeletalMesh.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "Materials/MaterialInterface.h"
#include "Misc/DelayedAutoRegister.h"
#include "Misc/PackageName.h"
#include "RenderingThread.h"
#include "UObject/UObjectGlobals.h"

// A place is left: first the last picture is drawn to its end, then the engine throws the crowd's ways of moving away. It does not wait by itself (AnimSequence.cpp, BeginDestroy), and the Rally ended in a crash while its last picture still read them (12-29, 12:42 PM)
static FDelayedAutoRegisterHelper FFLeave(EDelayedRegisterRunPhase::ObjectSystemReady, [] { FCoreUObjectDelegates::PreLoadMap.AddLambda([](const FString&) { FlushRenderingCommands(); }); });

static const TCHAR* const WHO_[] = {TEXT("woman_Female_Adult_02"), TEXT("worker_Construction_Male_02"), TEXT("granny_Female_Adult_11"), TEXT("man_Male_Adult_05"), TEXT("workwoman_Female_Adult_04"), TEXT("clerk_Male_Adult_02"), TEXT("woman_Female_Adult_09"), TEXT("man_Male_Adult_13"), TEXT("granny_Business_Female_02"), TEXT("worker_Construction_Male_03"), TEXT("clerk_Business_Female_04"), TEXT("man_Male_Adult_07"), TEXT("woman_Female_Adult_15"), TEXT("suit_Male_Adult_03"), TEXT("workwoman_Female_Adult_07"), TEXT("worker_Construction_Male_04"), TEXT("granny_Female_Adult_14"), TEXT("man_Male_Adult_14"), TEXT("lady_Business_Female_03"), TEXT("clerk_Male_Adult_08"), TEXT("man_Wood_Male_01"), TEXT("suit_Business_Male_04")};
static const TCHAR* const DOES_[] = {TEXT("Stand"), TEXT("StandB"), TEXT("Wait"), TEXT("MM_Idle"), TEXT("Cheer"), TEXT("CheerB"), TEXT("Leap"), TEXT("LeapB"), TEXT("Point"), TEXT("Nod"), TEXT("Wrist"), TEXT("Torch"), TEXT("MF_Unarmed_Jog_Fwd")};
static constexpr int32 WAYS = 14, LIGHTS = 4; // how many ways of moving one kind of person has at a time, and how many more for those with a light

AFFFolk::AFFFolk() { PrimaryActorTick.bCanEverTick = true; RootComponent = CreateDefaultSubobject<USceneComponent>(TEXT("Root")); RootComponent->SetMobility(EComponentMobility::Movable); }

// Whoever moves has their shadow drawn anew in every frame, once for each lamp that reaches them: in One note 6 ms of 25 (12-29, at the size of his screen). Nobody of them stands closer than twelve metres, and from there nobody can tell whether a shadow shifts its weight:
// so a still body inside each of them throws it: legs, trunk and head, seen by nobody, drawn once and kept
static void Still(AFFFolk* F, const TArray<FTransform>& At)
{
	if (!At.Num()) return; struct FBit { const TCHAR* Shape; FVector P, S; }; static const FBit Bits[] = {{TEXT("Cylinder"), FVector(0, 0, 46), FVector(.13, .26, .92)}, {TEXT("Cylinder"), FVector(0, 0, 118), FVector(.20, .34, .52)}, {TEXT("Sphere"), FVector(0, 0, 160), FVector(.17, .15, .21)}};
	for (const FBit& B : Bits)
	{
		UInstancedStaticMeshComponent* I = NewObject<UInstancedStaticMeshComponent>(F); I->SetStaticMesh(LoadObject<UStaticMesh>(nullptr, *FString::Printf(TEXT("/Engine/BasicShapes/%s.%s"), B.Shape, B.Shape))); I->SetMobility(EComponentMobility::Movable); I->SetCollisionEnabled(ECollisionEnabled::NoCollision); I->SetCastShadow(true); I->bCastHiddenShadow = true; I->SetHiddenInGame(true); I->SetVisibleInRayTracing(false); I->SetAffectDistanceFieldLighting(false); I->ShadowCacheInvalidationBehavior = EShadowCacheInvalidationBehavior::Static; I->SetupAttachment(F->GetRootComponent()); I->RegisterComponent();
		TArray<FTransform> X; X.Reserve(At.Num()); for (const FTransform& T : At) X.Add(FTransform(FQuat::Identity, B.P, B.S) * T); I->AddInstances(X, false, true);
	}
}

AFFFolk* AFFFolk::Gather(UWorld* W, const TArray<FTransform>& At, int32 Seed, float InLoud, const TSet<int32>& Lights, float Shade)
{
	AFFFolk* F = W->SpawnActor<AFFFolk>(); if (!F) return nullptr; F->R.Initialize(Seed); F->Loud = InLoud; const int32 N = UE_ARRAY_COUNT(WHO_); TMap<int32, int32> Of; TArray<int32> Deal; int32 Made = 0; TArray<FTransform> Stood; const bool bFar = Shade < 1e8f; // (whoever asks for no end to the shadows has them close by: those keep their own)
	if (!FPackageName::DoesPackageExist(TEXT("/Game/Folk/Ready"))) // the last thing folk.py makes. Without it: the plaster ones, as they were
	{
		UInstancedStaticMeshComponent* C[4]; for (int32 I = 0; I < 4; I++) { C[I] = NewObject<UInstancedStaticMeshComponent>(F); C[I]->SetStaticMesh(LoadObject<UStaticMesh>(nullptr, *FString::Printf(TEXT("/Game/Props/crowd%d/crowd%d.crowd%d"), I + 1, I + 1, I + 1))); C[I]->SetMobility(EComponentMobility::Movable); C[I]->SetCollisionEnabled(ECollisionEnabled::NoCollision); C[I]->SetupAttachment(F->RootComponent); C[I]->RegisterComponent(); }
		for (int32 I = 0; I < At.Num(); I++) C[(I * 7 + I / 5) % 4]->AddInstance(At[I], true); UE_LOG(LogTemp, Warning, TEXT("541| the crowd is plaster: nobody has run folk.py")); return F;
	}
	for (int32 I = 0; I < At.Num(); I++)
	{
		// dealt like cards, so nobody stands beside themself
		if (!Deal.Num()) { for (int32 K = 0; K < N; K++) Deal.Add(K); for (int32 K = N - 1; K > 0; K--) Deal.Swap(K, F->R.RandRange(0, K)); } const int32 Kind = Deal.Pop(); const bool bThrows = -At[I].GetLocation().Y < Shade * 100, bShade = bThrows && !bFar; const int32 Key = Kind * 2 + bThrows; int32* Was = Of.Find(Key);
		if (!Was)
		{
			const FString Dir = FString(TEXT("/Game/Folk/")) + WHO_[Kind]; USkeletalMesh* M = LoadObject<USkeletalMesh>(nullptr, *(Dir + TEXT("/Body.Body"))); if (!M) { UE_LOG(LogTemp, Warning, TEXT("541| nobody called %s"), WHO_[Kind]); Of.Add(Key, -1); continue; }
			UInstancedSkinnedMeshComponent* C = NewObject<UInstancedSkinnedMeshComponent>(F); C->SetupAttachment(F->RootComponent); C->SetMobility(EComponentMobility::Movable); C->SetSkinnedAssetAndUpdate(M); C->SetCollisionEnabled(ECollisionEnabled::NoCollision); C->SetCastShadow(bShade); C->SetVisibleInRayTracing(false); C->SetAnimationMinScreenSize(-1); // or the far ones stand with their arms out
			for (int32 K = 0; K < M->GetMaterials().Num(); K++) { const FString Slot = M->GetMaterials()[K].MaterialSlotName.ToString().ToLower(); const TCHAR* Of_ = Slot.Contains(TEXT("hair")) ? TEXT("MI_hair") : Slot.Contains(TEXT("body")) ? TEXT("MI_body") : nullptr; if (UMaterialInterface* Mt = Of_ ? LoadObject<UMaterialInterface>(nullptr, *FString::Printf(TEXT("%s/%s.%s"), *Dir, Of_, Of_), nullptr, LOAD_Quiet | LOAD_NoWarn) : nullptr) C->SetMaterial(K, Mt); else UE_LOG(LogTemp, Warning, TEXT("541| %s has nothing of their own for %s"), WHO_[Kind], *Slot); }
			TStaticArray<int32, MOVES> Can; for (int32& V : Can) V = INDEX_NONE; UAnimSequenceTransformProviderDataInstance* Tr = nullptr; TArray<FText> Why; int32 Nm = 0;
			if (UAnimSequenceTransformProviderBuilder* B = UAnimSequenceTransformProviderBuilder::MakeBuilder(M)) { B->SetEnableBlendTracking(true); for (int32 K = 0; K < MOVES; K++) { const FString Path = K == IDLE || K == RUN ? FString::Printf(TEXT("/Game/People/%s/Moves/%s.%s"), WHO_[Kind], DOES_[K], DOES_[K]) : FString::Printf(TEXT("%s/%s.%s"), *Dir, DOES_[K], DOES_[K]); if (UAnimSequence* S = LoadObject<UAnimSequence>(nullptr, *Path, nullptr, LOAD_Quiet | LOAD_NoWarn)) { FAnimSequenceTransformProviderSequence Q; Q.Sequence = S; Can[K] = B->AddSequence(Q); F->Kept.Add(S); Nm++; } } if (Nm) Tr = B->Build(C, Why); }
			for (const FText& T_ : Why) UE_LOG(LogTemp, Warning, TEXT("541| folk: %s"), *T_.ToString()); if (Tr) C->SetTransformProvider(Tr); C->RegisterComponent(); Was = &Of.Add(Key, F->Parts.Add(C)); F->Tracks.Add(Tr); F->Has.Add(Can); F->Back.AddDefaulted(); F->Gone.Add(!bThrows && Kind % 2); TArray<FTurn>& L = F->Turns.AddDefaulted_GetRef();
			for (int32 K = 0; K < WAYS + LIGHTS && Tr; K++) { FTurn U; U.Id = Tr->AllocateTrack(); U.bLight = K >= WAYS; U.Th = U.bLight ? 2 : (K + F->R.FRand()) / WAYS; U.Rate = F->R.FRandRange(.82f, 1.18f); const float D = F->R.FRand(); U.Down = D < .34f ? STAND : D < .62f ? STANDB : D < .84f ? WAIT : IDLE; const float P = F->R.FRand(); U.Up = P < .26f ? CHEER : P < .50f ? CHEERB : P < .70f ? LEAP : P < .88f ? LEAPB : POINT; U.bUp = U.Th < InLoud; F->Do(F->Parts.Num() - 1, U, U.bLight ? TORCH : U.bUp ? U.Up : U.Down, true, 0); L.Add(U); }
		}
		if (*Was < 0) continue; const TArray<FTurn>& L = F->Turns[*Was]; const int32 Tk = !L.Num() ? 0 : L[Lights.Contains(I) ? WAYS + F->R.RandRange(0, LIGHTS - 1) : F->R.RandRange(0, WAYS - 1)].Id; const FPrimitiveInstanceId Id = F->Parts[*Was]->AddInstance(At[I], Tk, true); if (F->Gone[*Was]) F->Back[*Was].Emplace(Id, At[I]); if (bThrows && !bShade) Stood.Add(At[I]); Made++;
	}
	Still(F, Stood); UE_LOG(LogTemp, Display, TEXT("541| %d have come to look, %d kinds of them, %d ways of moving; %d with a still shadow"), Made, Of.Num(), F->Kept.Num(), Stood.Num()); return F;
}

void AFFFolk::Do(int32 Part, FTurn& U, int32 Move, bool bLoop, float Blend)
{
	if (!Tracks.IsValidIndex(Part) || !Tracks[Part]) return; int32 S = Has[Part][Move]; if (S == INDEX_NONE) S = FMath::Max(0, Has[Part][STAND]);
	FAnimSequenceTrackAutoPlayData D; D.SequenceIndex = S; D.Position = bLoop ? R.FRandRange(0, 4) : 0; D.PlayRate = U.Rate; D.BlendTime = Blend; D.LoopMode = bLoop ? EAnimSequenceTrackLoopMode::Loop : EAnimSequenceTrackLoopMode::Clamp; Tracks[Part]->SetAutoPlayData(U.Id, 0, D);
}

void AFFFolk::All(int32 Move, float Over) { for (int32 P = 0; P < Turns.Num(); P++) for (int32 I = 0; I < Turns[P].Num(); I++) if (!Turns[P][I].bLight) Due.Add({T + R.FRandRange(0, Over), P, I, Move}); }
void AFFFolk::Wrists(float Over) { All(WRIST, Over); }
void AFFFolk::Nod(float Over) { All(NOD, Over); }

void AFFFolk::Off(float Metres)
{
	for (int32 P = 0; P < Parts.Num(); P++) if (Gone[P])
	{
		if (!bOff) { for (auto& [Id, A] : Back[P]) { FTransform Q = A; Q.SetRotation(FRotator(0, 90 + R.FRandRange(-12.f, 12.f), 0).Quaternion()); Parts[P]->SetInstanceTransform(Id, Q, true); } for (FTurn& U : Turns[P]) Do(P, U, RUN, true, .3f); }
		Parts[P]->SetWorldLocation(FVector(-Metres * 100, 0, 0));
	}
	bOff = true;
}

void AFFFolk::Tick(float Dt)
{
	Super::Tick(Dt); T += Dt;
	for (int32 I = Due.Num() - 1; I >= 0; I--) if (Due[I].At <= T) { const FDue D = Due[I]; Due.RemoveAtSwap(I); if (bOff && Gone[D.Part]) continue; FTurn& U = Turns[D.Part][D.Turn]; Do(D.Part, U, D.Move, false, .3f); U.Busy = T + (D.Move == WRIST ? 3.0f : 1.35f) / U.Rate; }
	// somebody is always changing their mind
	Think -= Dt; const bool bThink = Think < 0; if (bThink) { Think = .12f; if (Turns.Num()) { TArray<FTurn>& L = Turns[R.RandRange(0, Turns.Num() - 1)]; if (L.Num() > 1) { FTurn &A = L[R.RandRange(0, WAYS - 1)], &B = L[R.RandRange(0, WAYS - 1)]; Swap(A.Th, B.Th); } } }
	for (int32 P = 0; P < Turns.Num(); P++) for (FTurn& U : Turns[P]) { if (U.bLight || (bOff && Gone[P])) continue; if (U.Busy > 0) { if (T < U.Busy) continue; U.Busy = 0; U.bUp = false; Do(P, U, U.Down, true, .4f); continue; } const bool bUp = U.Th < Loud; if (bThink && bUp != U.bUp) { U.bUp = bUp; Do(P, U, bUp ? U.Up : U.Down, true, .45f); } }
}
