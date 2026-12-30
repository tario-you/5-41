#include "FFHerd.h"
#include "FFHero.h"
#include "FFLand.h"
#include "Animation/AnimSequence.h"
#include "Animation/AnimSequenceTransformProviderData.h"
#include "Animation/AnimSequenceTransformProviderBuilder.h"
#include "Components/InstancedSkinnedMeshComponent.h"
#include "Engine/SkeletalMesh.h"
#include "Engine/SkeletalMeshSocket.h"
#include "Engine/SkinnedAsset.h"
#include "Animation/Skeleton.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Materials/MaterialInterface.h"
#include "Engine/World.h"
#include "Misc/PackageName.h"

AFFHerd::AFFHerd() { PrimaryActorTick.bCanEverTick = true; RootComponent = CreateDefaultSubobject<USceneComponent>(TEXT("Root")); }

void AFFHerd::Play(FMan& M, int32 Move, float Rate, float From, float Blend, bool bLoop)
{
	if (!Tracks[M.Part]) return; FAnimSequenceTrackAutoPlayData D; D.SequenceIndex = Move; D.Position = From; D.PlayRate = Rate; D.BlendTime = Blend; D.LoopMode = bLoop ? EAnimSequenceTrackLoopMode::Loop : EAnimSequenceTrackLoopMode::Clamp; Tracks[M.Part]->SetAutoPlayData(M.Track, 0, D);
}

static int32 Joint(const FReferenceSkeleton& R, const TCHAR* N)
{
	for (int32 i = 0; i < R.GetNum(); i++) { FString K = R.GetBoneName(i).ToString(), C; K.ReplaceInline(TEXT("Bip01"), TEXT("")); for (TCHAR c : K) if (FChar::IsAlnum(c)) C.AppendChar(c); if (C == N) return i; } return INDEX_NONE;
}
static FTransform JointAt(const UAnimSequence* S, const FReferenceSkeleton& R, int32 B, double T) { FTransform X; for (int32 i = B; i != INDEX_NONE; i = R.GetParentIndex(i)) { FTransform L; S->GetBoneTransform(L, FSkeletonPoseBoneIndex(i), FAnimExtractContext(T), false); X = X * L; } return X; }

// where the hips are when it is over
FVector RestOf(const UAnimSequence* S) { if (!S || !S->GetSkeleton()) return FVector::ZeroVector; const FReferenceSkeleton& R = S->GetSkeleton()->GetReferenceSkeleton(); const int32 P = Joint(R, TEXT("Pelvis")); return P == INDEX_NONE ? FVector::ZeroVector : JointAt(S, R, P, S->GetPlayLength()).GetLocation(); }

// where the rifle sits in the right hand, read off the run itself: from one hand to the other
static bool Palm(USkeletalMesh* M, const UAnimSequence* S, const TCHAR* Name = TEXT("Rifle"), float High = .5f)
{
	if (!M || !S || !S->GetSkeleton() || M->FindSocket(Name)) return M && M->FindSocket(Name);
	const FReferenceSkeleton& R = S->GetSkeleton()->GetReferenceSkeleton(); const int32 H = Joint(R, TEXT("RHand")), A = Joint(R, TEXT("RFinger1")), B = Joint(R, TEXT("LFinger1")); if (H == INDEX_NONE || A == INDEX_NONE || B == INDEX_NONE) { UE_LOG(LogTemp, Warning, TEXT("541| no hands on %s"), *M->GetName()); return false; }
	FVector At = FVector::ZeroVector; FQuat Q0 = FQuat::Identity; FVector4 Sum(0, 0, 0, 0); const int32 N = 8; for (int32 i = 0; i < N; i++) { const double T = S->GetPlayLength() * i / N; const FVector PA = JointAt(S, R, A, T).GetLocation(), PB = JointAt(S, R, B, T).GetLocation(); const FQuat Q = FRotationMatrix::MakeFromXZ((PB - PA).GetSafeNormal(), FVector::UpVector).ToQuat(); const FTransform G(Q, PA + Q.RotateVector(FVector(29.5f, 0, High))), L = G.GetRelativeTransform(JointAt(S, R, H, T)); FQuat K = L.GetRotation(); if (!i) Q0 = K; else if ((K | Q0) < 0) K = K * -1.f; At += L.GetLocation() / N; Sum += FVector4(K.X, K.Y, K.Z, K.W); }
	USkeletalMeshSocket* K = NewObject<USkeletalMeshSocket>(M); K->SocketName = Name; K->BoneName = R.GetBoneName(H); K->RelativeLocation = At; K->RelativeRotation = FQuat(Sum.X, Sum.Y, Sum.Z, Sum.W).GetNormalized().Rotator(); K->RelativeScale = FVector::OneVector;
#if WITH_EDITOR
	M->AddSocket(K);
#else
	M->GetMeshOnlySocketList().Add(K); M->RebuildSocketMap(); // the same thing, as an app of its own may do it
#endif
	return true;
}

// how far past the way he faces the rifle points in a stance, in degrees: from the right hand to the left it ran 35 degrees to the side, and everybody who aimed at you aimed past you (measured in a picture, 12-28, 12:20 PM)
static float Past(const UAnimSequence* S)
{
	if (!S || !S->GetSkeleton()) return 0; const FReferenceSkeleton& R = S->GetSkeleton()->GetReferenceSkeleton(); const int32 A = Joint(R, TEXT("RFinger1")), B = Joint(R, TEXT("LFinger1")); if (A == INDEX_NONE || B == INDEX_NONE) return 0;
	FVector D = FVector::ZeroVector; for (int32 i = 0; i < 8; i++) { const double T = S->GetPlayLength() * i / 8; D += JointAt(S, R, B, T).GetLocation() - JointAt(S, R, A, T).GetLocation(); } return D.Size2D() < 1 ? 0.f : float(FRotator::NormalizeAxis(FMath::RadiansToDegrees(FMath::Atan2(D.Y, D.X)) - 90));
}

FVector FFStick(const FVector& C, const FVector& Along, double Half, TFunctionRef<double(double, double)> Of, double& Push); FQuat FFOnSide(const FVector& Along, const FVector& Lies, bool bOver); bool FFWet(double X, double Z); // how a stick lies on uneven ground (FFFigure.cpp)
void AFFHerd::Hold(FMan& M, bool bHold)
{
	if (!Guns || !M.bArmed || M.bHeld == bHold) return; M.bHeld = bHold; if (bHold) { M.GunAt = FVector(0, 0, -1e6); Guns->SetInstanceTransform(M.Gun, FTransform::Identity, false); Guns->SetInstanceBoneAttachment(M.Gun, M.Id, Parts[M.Part], TEXT("Rifle")); return; }
	// it lands where he does, more or less
	Guns->ClearInstanceBoneAttachment(M.Gun); double X = 0, Z = 0; for (int32 i = 0; i < 9; i++) { const float Off = .7f + .13f * i; X = M.X + R.FRandRange(-Off, Off) * M.Size; Z = M.Z + R.FRandRange(-Off, Off) * M.Size; if (!FFWet(X, Z)) break; } /* not in the water, if there is a dry place: "take the rifle", and nothing to see but a pond */ const double Tn = R.FRandRange(0, 2 * PI); const FVector Along(FMath::Cos(Tn), FMath::Sin(Tn), 0); FVector C(X * 100, Z * 100, 0), Lies = FVector::ZeroVector; if (Ground) for (int32 i = 0; i < 3; i++) { double Push = 0; Lies = FFStick(C, Along, 61 * M.Size, [this](double A, double B) { return Ground(A / 100, B / 100) * 100; }, Push); if (FMath::Abs(Push) < 1) break; C += Along * Push; } C.Z = Lies.X + 3.5 * M.Size; /* on what is under it, end to end: level, the one you are told to take stuck out over the hole (12-28, 8:30 PM) */ const FTransform T(FFOnSide(Along, Lies, R.FRand() < .5f), C, FVector(M.Size)); Guns->SetInstanceTransforms(M.Gun, T, T, true); M.GunAt = T.GetLocation();
}

bool AFFHerd::Rob(FMan& M) { if (!Guns || !M.bArmed || M.bHeld || M.bTaken) return false; M.bTaken = true; const FTransform T(FVector(0, 0, -9000)); Guns->SetInstanceTransforms(M.Gun, T, T, true); return true; }

void AFFHerd::Stand(FMan& M, bool bAim)
{
	if ((M.bStands == bAim && !M.bWaits && !M.bKneels) || M.bDead || M.bHid) return; M.bStands = bAim; M.bWaits = M.bKneels = false; const bool bUp = bAim && Aims.IsValidIndex(M.Part) && Aims[M.Part] != INDEX_NONE; if (bUp) Play(M, Aims[M.Part], 1, R.FRandRange(0, .8f), .18f, true); else Run(M, .18f);
	// held up it lies another way in his hand than on the run: fitted to the run alone it hung a hand's width under his cheek, with his left hand open beside it (12-28, 9:50 AM)
	M.Fit = .09f; // when his arms are half way: changed at once, it dropped a hand's width while they were still up (12-28, 10:52 AM)
}

bool AFFHerd::Kneel(FMan& M) { if (M.bKneels) return true; if (M.bDead || M.bHid || !Kneels.IsValidIndex(M.Part) || Kneels[M.Part] == INDEX_NONE) return false; M.bKneels = M.bStands = true; M.bWaits = false; Play(M, Kneels[M.Part], 1, R.FRandRange(0, .8f), .28f, true); M.Fit = .12f; return true; }

void AFFHerd::Wait(FMan& M) { if (M.bWaits || M.bDead || M.bHid) return; if (!Idles.IsValidIndex(M.Part) || Idles[M.Part] == INDEX_NONE) { Stand(M, true); return; } M.bWaits = M.bStands = true; M.bKneels = false; Play(M, Idles[M.Part], R.FRandRange(.8f, 1.1f), R.FRandRange(0, 2.f), .25f, true); M.Fit = .09f; }

void AFFHerd::Grasp(FMan& M)
{
	M.Fit = 0; const bool bUp = M.bStands && !M.bWaits && Aims.IsValidIndex(M.Part) && Aims[M.Part] != INDEX_NONE; const USkeletalMesh* B = ::Cast<USkeletalMesh>(Parts[M.Part]->GetSkinnedAsset());
	if (Guns && M.bArmed && M.bHeld && B && B->FindSocket(TEXT("Sights"))) Guns->SetInstanceBoneAttachment(M.Gun, M.Id, Parts[M.Part], bUp ? TEXT("Sights") : TEXT("Rifle"));
}

void AFFHerd::Dye(UMeshComponent* On, FLinearColor Wool) { if (On) for (int32 i = 0; i < On->GetNumMaterials(); i++) { UMaterialInterface* K = On->GetMaterial(i); FLinearColor Was; if (!K || !K->GetVectorParameterValue(FHashedMaterialParameterInfo(TEXT("Wool")), Was)) continue; UMaterialInstanceDynamic* I = UMaterialInstanceDynamic::Create(K, On); I->SetVectorParameterValue(TEXT("Wool"), Wool); I->SetScalarParameterValue(TEXT("Weave"), 1.05f); I->SetScalarParameterValue(TEXT("Fold"), .82f); I->SetScalarParameterValue(TEXT("Wet"), .30f); /* as light as this coat is, it looked like satin from close by with the numbers of the dark one (12-28) */ On->SetMaterial(i, I); } }
void AFFHerd::Coat(FLinearColor Wool) { for (UInstancedSkinnedMeshComponent* C : Parts) Dye(C, Wool); }

void AFFHerd::Again(FMan& M) { M.bHid = true; M.bDead = M.bTaken = M.bStands = M.bWaits = M.bKneels = M.bMet = M.bSent = false; M.Down = 0; M.VX = M.VZ = M.VY = M.Stun = M.KX = M.KZ = 0; M.St = M.Knocks = 0; M.Tg = -1; Hold(M, true); M.Fit = .001f; Run(M, 0); Place(M, true); }

void AFFHerd::Lay(FMan& M, double X, double Z)
{
	M.X = X; M.Z = Z; M.Y = Ground ? Ground(X, Z) : 0; M.Yaw = R.FRandRange(0, 6.28f); M.bHid = false; Hold(M, true); Fell(M); Play(M, Runs + M.Fall, 1, 60, 0, false); M.Down = 9; Place(M, true);
}

void AFFHerd::Crowd(float Dt, float Room)
{
	TMap<FIntPoint, TArray<int32, TInlineAllocator<4>>> Cell; for (const FMan& M : Men) if (!M.bHid && !M.bDead) Cell.FindOrAdd(FIntPoint(FMath::FloorToInt(M.X), FMath::FloorToInt(M.Z))).Add(M.I);
	for (FMan& M : Men) { if (M.bHid || M.bDead) continue; const FIntPoint C(FMath::FloorToInt(M.X), FMath::FloorToInt(M.Z)); for (int32 i = -1; i < 2; i++) for (int32 j = -1; j < 2; j++) if (const auto* L = Cell.Find(C + FIntPoint(i, j))) for (int32 K : *L) { if (K <= M.I) continue; FMan& Q = Men[K]; const double DX = Q.X - M.X, DZ = Q.Z - M.Z, D = FMath::Sqrt(DX * DX + DZ * DZ); if (D > Room) continue; const double P = (Room - D) * FMath::Min(1.f, Dt * 6) * .5, S = DX < 0 ? -1 : 1; M.X -= S * P; Q.X += S * P; if (DZ < 0) M.Z += P * .4; else Q.Z += P * .4; } }
}

void AFFHerd::Muster(const TArray<FFFBody>& Bodies, int32 Count, int32 InRuns, int32 Seed, USkinnedAsset* RifleMesh, UMaterialInterface* Wood)
{
	R.Initialize(Seed); Runs = InRuns;
#if WITH_EDITOR
	for (const FFFBody& B : Bodies) if (const USkeletalMesh* Sk = ::Cast<USkeletalMesh>(B.Mesh.Get())) if (const FSkeletalMeshLODInfo* L = Sk->GetLODInfo(0)) if (!L->BuildSettings.bOptimizeForInstancing) UE_LOG(LogTemp, Warning, TEXT("541| crowd: %s is not marked as one of many and will stand there with his arms out (folk.py body NAME makes one that is)"), *Sk->GetName()); // twice now: 6:12 and 10:16 AM, 12-28
#endif
	for (const FFFBody& B : Bodies)
	{
		if (!B.Mesh) continue; Falls = FMath::Max(1, B.Moves.Num() - Runs);
		UInstancedSkinnedMeshComponent* C = NewObject<UInstancedSkinnedMeshComponent>(this); C->SetupAttachment(RootComponent); C->SetMobility(EComponentMobility::Movable); C->SetSkinnedAssetAndUpdate(B.Mesh); C->SetCollisionEnabled(ECollisionEnabled::NoCollision); C->SetCastShadow(true); C->SetReceivesDecals(false); /* a pool of blood was laid on the boots of whoever stood in it, red to the ankles (12-28) */ C->SetHasPerInstancePrevTransforms(true); C->SetAnimationMinScreenSize(.006f); // or the engine stops their legs at thirty metres
		UAnimSequenceTransformProviderDataInstance* T = nullptr; TArray<FText> Why;
		if (UAnimSequenceTransformProviderBuilder* K = UAnimSequenceTransformProviderBuilder::MakeBuilder(B.Mesh)) { K->SetEnableBlendTracking(true); for (UAnimSequence* S : B.Moves) { FAnimSequenceTransformProviderSequence Q; Q.Sequence = S; K->AddSequence(Q); }
			UAnimSequence* Aim = LoadObject<UAnimSequence>(nullptr, *(FPackageName::GetLongPackagePath(B.Mesh->GetOutermost()->GetName()) / TEXT("Moves/MF_Rifle_Idle_ADS.MF_Rifle_Idle_ADS")), nullptr, LOAD_Quiet | LOAD_NoWarn); if (Aim) { UAnimSequence* Laid = LoadObject<UAnimSequence>(nullptr, *(FPackageName::GetLongPackagePath(B.Mesh->GetOutermost()->GetName()) / TEXT("Moves/MM_Aim.MM_Aim")), nullptr, LOAD_Quiet | LOAD_NoWarn); if (Laid) Kept.Add(Laid); /* the same stance with his left hand on the wood (aims.py); where the rifle is, is still read off the first one: hand to hand (12-28, 8:10 PM) */ FAnimSequenceTransformProviderSequence Q; Q.Sequence = Laid ? Laid : Aim; K->AddSequence(Q); Kept.Add(Aim); if (RifleMesh) Palm(::Cast<USkeletalMesh>(B.Mesh.Get()), Aim, TEXT("Sights"), 2.2f); } Aims.Add(Aim ? B.Moves.Num() : INDEX_NONE); Veers.Add(Past(Aim)); if (Aim) UE_LOG(LogTemp, Display, TEXT("541| aims: %s would point %.0f degrees past, turned back by that"), *B.Mesh->GetName(), Veers.Last());
			{ TArray<FGait>& L = Gaits.AddDefaulted_GetRef(); const FString Dir = FPackageName::GetLongPackagePath(B.Mesh->GetOutermost()->GetName()) / TEXT("Moves"); int32 At = B.Moves.Num() + (Aim ? 1 : 0); UAnimSequence* Idle = Runs == 2 && Aim ? LoadObject<UAnimSequence>(nullptr, *(Dir / TEXT("MM_Idle.MM_Idle")), nullptr, LOAD_Quiet | LOAD_NoWarn) : nullptr; Idles.Add(Idle ? At : INDEX_NONE); if (Idle) { FAnimSequenceTransformProviderSequence Q; Q.Sequence = Idle; K->AddSequence(Q); Kept.Add(Idle); At++; }
				UAnimSequence* Low = Runs == 2 && Aim ? LoadObject<UAnimSequence>(nullptr, *(Dir / TEXT("MM_Kneel.MM_Kneel")), nullptr, LOAD_Quiet | LOAD_NoWarn) : nullptr; Kneels.Add(Low ? At : INDEX_NONE); if (Low) { FAnimSequenceTransformProviderSequence Q; Q.Sequence = Low; K->AddSequence(Q); Kept.Add(Low); At++; }
				if (Runs == 2 && B.Moves.Num() && B.Moves[0] && B.Moves[0]->GetName().Contains(TEXT("Jog"))) for (int32 i = 1; i < 10; i++) { const FString N = i < 8 ? FString::Printf(TEXT("MM_Run_%02d"), i) : FString::Printf(TEXT("MM_Bare_%02d"), i - 7); const float V = Covers(Dir, *N); UAnimSequence* S = V > 0 ? LoadObject<UAnimSequence>(nullptr, *(Dir / N + TEXT(".") + N), nullptr, LOAD_Quiet | LOAD_NoWarn) : nullptr; if (!S) continue; FAnimSequenceTransformProviderSequence Q; Q.Sequence = S; K->AddSequence(Q); Kept.Add(S); FGait G; G.Move = At++; G.Covers = V; G.Long = S->GetPlayLength(); G.bArmed = i < 8; L.Add(G); } }
			T = K->Build(C, Why); } else { Aims.Add(INDEX_NONE); Idles.Add(INDEX_NONE); Kneels.Add(INDEX_NONE); Veers.Add(0); Gaits.AddDefaulted(); }
		for (const FText& W : Why) UE_LOG(LogTemp, Warning, TEXT("541| crowd: %s"), *W.ToString());
		{ TArray<FVector> Q; for (int32 i = Runs; i < B.Moves.Num(); i++) Q.Add(RestOf(B.Moves[i])); Rest.Add(Q); }
		if (T) C->SetTransformProvider(T); C->RegisterComponent(); Parts.Add(C); Tracks.Add(T);
	}
	if (!Parts.Num()) { UE_LOG(LogTemp, Warning, TEXT("541| nobody to run")); return; }
	bool bHands = RifleMesh != nullptr; if (bHands) for (const FFFBody& B : Bodies) bHands &= Palm(Cast<USkeletalMesh>(B.Mesh.Get()), B.Moves.Num() ? B.Moves[0].Get() : nullptr);
	if (bHands) { Guns = NewObject<UInstancedSkinnedMeshComponent>(this); Guns->SetupAttachment(RootComponent); Guns->SetMobility(EComponentMobility::Movable); Guns->SetSkinnedAssetAndUpdate(RifleMesh); Guns->SetCollisionEnabled(ECollisionEnabled::NoCollision); Guns->SetCastShadow(true); Guns->SetReceivesDecals(false); Guns->SetHasPerInstancePrevTransforms(true); Guns->SetAnimationMinScreenSize(.006f); if (Wood) for (int32 i = 0; i < Guns->GetNumMaterials(); i++) Guns->SetMaterial(i, Wood); Guns->RegisterComponent(); }
	Men.SetNum(Count); Was.SetNum(Count);
	for (int32 i = 0; i < Count; i++)
	{
		FMan& M = Men[i]; M.I = i; M.Part = i % Parts.Num(); M.Track = Tracks[M.Part] ? Tracks[M.Part]->AllocateTrack() : 0; M.Lx = R.FRandRange(-1, 1); M.Sp = R.FRandRange(.88f, 1.14f); M.Size = R.FRandRange(.93f, 1.055f); M.Wide = R.FRandRange(.95f, 1.07f); M.A = R.FRandRange(0, 6.28f); M.Yaw = PI; M.Y = -40;
		Was[i] = FTransform(FRotator::ZeroRotator, FFSpace::P(M.X, -40, M.Z), FVector(M.Size * M.Wide, M.Size * M.Wide, M.Size)); M.Id = Parts[M.Part]->AddInstance(Was[i], M.Track, true); M.bArmed = Guns && R.FRand() < Armed; 
		{ TArray<int32, TInlineAllocator<9>> Can; if (Gaits.IsValidIndex(M.Part)) for (int32 k = 0; k < Gaits[M.Part].Num(); k++) if (Gaits[M.Part][k].bArmed == M.bArmed) Can.Add(k); M.Gait = Can.Num() ? Can[R.RandRange(0, Can.Num() - 1)] : -1; } Run(M, 0);
		if (M.bArmed) { M.Gun = Guns->AddInstance(FTransform::Identity, 0, false); Hold(M, true); }
	}
	UE_LOG(LogTemp, Display, TEXT("541| %d men in %d kinds of body, %d ways of running"), Count, Parts.Num(), Gaits.Num() ? Gaits[0].Num() : 0);
}

// every man runs his own way (gaits.py made nine out of one), from anywhere in the stride; a body without them jogs as before
void AFFHerd::Run(FMan& M, float Blend)
{
	const FGait* G = Gaits.IsValidIndex(M.Part) && Gaits[M.Part].IsValidIndex(M.Gait) ? &Gaits[M.Part][M.Gait] : nullptr; if (!G) { Play(M, M.bArmed || Runs < 2 ? 0 : 1, M.Sp * (Blend > 0 ? 1.05f : 1.f), R.FRandRange(0, .8f), Blend, true); return; }
	M.Rate = 1; M.Went = G->Covers * M.Size; Play(M, G->Move, 1, R.FRandRange(0, G->Long), Blend, true);
}

// his feet go as fast as the ground does, so a planted one stays where it is
void AFFHerd::Feet(FMan& M, float Gone, float Dt)
{
	if (M.bStands || M.bDead || M.bHid || !Gaits.IsValidIndex(M.Part) || !Gaits[M.Part].IsValidIndex(M.Gait) || !Tracks[M.Part]) return;
	M.Went = FMath::Lerp(M.Went, Gone / FMath::Max(Dt, .001f), 1 - FMath::Exp(-7 * Dt)); const float K = FMath::Clamp(M.Went / (Gaits[M.Part][M.Gait].Covers * M.Size), .4f, 1.5f); if (FMath::Abs(K - M.Rate) > .05f) { M.Rate = K; Tracks[M.Part]->SetPlayRate(M.Track, 0, K); }
}

void AFFHerd::Pace(FMan& M, float K) { if (Gaits.IsValidIndex(M.Part) && Gaits[M.Part].IsValidIndex(M.Gait)) return; if (Tracks[M.Part]) Tracks[M.Part]->SetPlayRate(M.Track, 0, K); }

// facing: the script turns a man by an angle about the vertical, nought looking towards the tents
void AFFHerd::Place(FMan& M, bool bJump)
{
	FTransform T(FRotator(0, -FMath::RadiansToDegrees(M.Yaw) - M.Veer, 0), FFSpace::P(M.X, M.bHid ? -40 : M.Y, M.Z)); if (M.bDead && !M.bHid && Ground && Rest.IsValidIndex(M.Part) && Rest[M.Part].IsValidIndex(M.Fall)) T = FFLand::Lie(T.GetLocation(), T.GetRotation(), Rest[M.Part][M.Fall] * M.Size, FMath::SmoothStep(.25f, 1.f, M.Down), Ground, .55 * M.Size); T.SetScale3D(FVector(M.Size * M.Wide, M.Size * M.Wide, M.Size)); Parts[M.Part]->SetInstanceTransforms(M.Id, T, bJump ? T : Was[M.I], true); Was[M.I] = T;
	// his hand carries it, on the graphics side; here the engine is only told where to look for it. All the rifles of a side were filed in the middle of the field, and with that out of sight the grey ones came at you with empty hands (12-28, 9:47 AM)
	if (Guns && M.bArmed && M.bHeld) if (const FVector At = T.TransformPosition(FVector(0, 0, 115)); FVector::DistSquared(At, M.GunAt) > 1600) { M.GunAt = At; const FTransform G(T.GetRotation(), At, T.GetScale3D()); Guns->SetInstanceTransforms(M.Gun, G, G, true); }
}

FVector2D AFFHerd::Lies(const FMan& M) const
{
	if (!Rest.IsValidIndex(M.Part) || !Rest[M.Part].IsValidIndex(M.Fall)) return FVector2D(M.X, M.Z); const FVector P = FRotator(0, -FMath::RadiansToDegrees(M.Yaw) - M.Veer, 0).RotateVector(Rest[M.Part][M.Fall] * M.Size) / 100; return FVector2D(M.X + P.X, M.Z + P.Y);
}
void AFFHerd::Fell(FMan& M, float PX, float PZ, float PY)
{
	if (M.bDead || M.bHid) return; M.bDead = true; Hold(M, false); M.Down = 0; M.VX = PX; M.VZ = PZ; M.VY = PY; M.Fall = R.RandRange(0, Falls - 1); Play(M, Runs + M.Fall, R.FRandRange(.95f, 1.2f), 0, .1f, false);
}

AFFHerd::FMan* AFFHerd::Near(double X, double Z) { FMan* B = nullptr; double D = 1e9; for (FMan& M : Men) if (!M.bHid && !M.bDead) { const double Q = FMath::Square(M.X - X) + FMath::Square(M.Z - Z); if (Q < D) { D = Q; B = &M; } } return B; }

int32 AFFHerd::Blast(double X, double Z, float Rad)
{
	int32 N = 0; for (FMan& M : Men) { if (M.bHid || M.bDead) continue; const float DX = M.X - X, DZ = M.Z - Z, L = FMath::Sqrt(DX * DX + DZ * DZ); if (L > Rad) continue; const float K = FMath::Lerp(9.f, 1.5f, L / Rad) / FMath::Max(L, .3f); Fell(M, DX * K, DZ * K, FMath::Lerp(6.5f, 1.f, L / Rad)); N++; } return N;
}

AFFHerd::FMan* AFFHerd::Shot(FVector P, FVector D, float Reach, FVector& Hit)
{
	FMan* B = nullptr; float T = Reach; for (FMan& M : Men) { if (M.bHid || M.bDead) continue; const FVector C = FFSpace::P(M.X, M.Y + 1.1, M.Z) - P; const float K = FVector::DotProduct(C, D); if (K < 60 || K > T) continue; const FVector Q = D * K - C; if (FVector2D(Q.X, Q.Y).Size() < 34 && FMath::Abs(Q.Z) < 80) { B = &M; T = K; } } if (B) Hit = P + D * T; return B;
}

void AFFHerd::Tick(float Dt)
{
	Super::Tick(Dt); if (!Parts.Num()) return; Dt = FMath::Min(Dt, .1f); /* as the stage does: at .05 a slow frame moved the legs further than the men, 169 cm a second of sliding against 27 (the faces chat, 12-28) */ Up = 0; for (const FMan& M : Men) Up += !M.bHid && !M.bDead;
	TArray<double> OX, OZ; OX.SetNumUninitialized(Men.Num()); OZ.SetNumUninitialized(Men.Num()); TArray<bool> Hid; Hid.SetNumUninitialized(Men.Num()); for (int32 i = 0; i < Men.Num(); i++) { OX[i] = Men[i].X; OZ[i] = Men[i].Z; Hid[i] = Men[i].bHid; }
	if (Step) Step(*this, Dt);
	for (FMan& M : Men)
	{
		if (M.bHid && Hid[M.I]) continue;
		if (M.bDead) { M.Down += Dt;
			// shot in their trench he turns as he falls and comes to lie along it, on its boards. Straight forward he lay across the wall with his legs in the air (12-28, 2:14 PM). FFFigure's Tick does the same for those with a body of their own
			if (M.Down < .9f && M.Z < -97.4 && M.Z > -100.7 && Ground && Ground(M.X, -99.15) < -1.5) { const FVector Q = Rest.IsValidIndex(M.Part) && Rest[M.Part].IsValidIndex(M.Fall) ? Rest[M.Part][M.Fall] : FVector::ZeroVector; if (Q.Size2D() > 15) { const float A = float(FMath::Atan2(Q.Y, Q.X)) - M.Yaw - FMath::DegreesToRadians(M.Veer); M.Yaw -= (FMath::RoundToFloat(A / PI) * PI - A) * (1 - FMath::Exp(-7 * Dt)); } M.VZ = 0; M.Z += (-99.15 - M.Z) * (1 - FMath::Exp(-6 * Dt)); if (M.Down + Dt >= .9f) UE_LOG(LogTemp, Display, TEXT("541| laid at x %.1f z %.2f y %.2f, lies along %.0f"), M.X, M.Z, M.Y, Q.Size2D() > 15 ? FMath::RadiansToDegrees(FMath::Atan2(Q.Y, Q.X) - M.Yaw) - M.Veer : 0.); }
			if (M.Down > 3 && M.VX == 0 && M.VY == 0) continue; M.X += M.VX * Dt; M.Z += M.VZ * Dt; M.VY -= 9.8f * Dt; M.Y += M.VY * Dt; const double G = Ground ? Ground(M.X, M.Z) : 0; if (M.Y < G) { M.Y = G; M.VY = 0; const float K = FMath::Exp(-7 * Dt); M.VX *= K; M.VZ *= K; if (FMath::Abs(M.VX) + FMath::Abs(M.VZ) < .05f) M.VX = M.VZ = 0; } }
		if (M.Fit > 0 && (M.Fit -= Dt) <= 0) Grasp(M);
		if (!M.bDead) M.Veer = FMath::FInterpTo(M.Veer, M.bStands && !M.bWaits && M.bArmed && Aims.IsValidIndex(M.Part) && Aims[M.Part] != INDEX_NONE && Veers.IsValidIndex(M.Part) ? Veers[M.Part] : 0.f, Dt, 12); // as his arms go up
		if (!Hid[M.I]) Feet(M, FMath::Sqrt(FMath::Square(M.X - OX[M.I]) + FMath::Square(M.Z - OZ[M.I])), Dt);
		Place(M, Hid[M.I] || FMath::Abs(M.Z - OZ[M.I]) > 2 || FMath::Abs(M.X - OX[M.I]) > 2);
	}
}
