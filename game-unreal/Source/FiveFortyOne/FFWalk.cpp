// FFWalk.cpp : somebody walks, and it is a recording (Tools/walk/take.py puts it on his bones and plants his feet in this room). The orderly: in by the door, the lamp onto the table, a moment, and out.
// -FFPath=Exchange -FFShort=walk_room_bare+walk_feet_boots+... (walk_VIEW_FEET) -FFWalk=/full/path/SCENE.json . The feet are a part of their own on his bones (/Game/People/orderly/feet_FEET), so the same man goes barefoot, in boots and in shoes; so are his clothes, trousers and all (top_FEET). Room, light and lens are read from that file, so nothing here has to be built again for them. Its measure is the take's: cm, x to his left, y ahead of him, z up
#include "FFWalk.h"
#include "FFBook.h"
#include "FFHero.h"
#include "FFLives.h"
#include "Animation/AnimInstance.h"
#include "BonePose.h"
#include "Camera/CameraComponent.h"
#include "Components/PointLightComponent.h"
#include "Components/SkeletalMeshComponent.h"
#include "Components/SpotLightComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Dom/JsonObject.h"
#include "Engine/SkeletalMesh.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Misc/CommandLine.h"
#include "Misc/FileHelper.h"
#include "Misc/PackageName.h"
#include "Misc/Parse.h"
#include "Misc/Paths.h"
#include "Serialization/JsonReader.h"
#include "Serialization/JsonSerializer.h"
void FFStraight(AFFStage* S); // FFUp.cpp
USceneComponent* FFChess(AFFStage* S, FVector At, float Yaw, const TCHAR* Fen, float Scale); // FFShort.inl: a board with a game on it

using FObj = TSharedPtr<FJsonObject>; using FRow = TArray<TSharedPtr<FJsonValue>>;
static FObj Reads(const FString& Path) { FString S; FObj J; if (!FFileHelper::LoadFileToString(S, *Path) || !FJsonSerializer::Deserialize(TJsonReaderFactory<>::Create(S), J)) { UE_LOG(LogTemp, Warning, TEXT("541| walk: %s cannot be read"), *Path); return nullptr; } return J; }
static double Num(const FObj& J, const TCHAR* K, double Else = 0) { double V = Else; J->TryGetNumberField(K, V); return V; }
static FString Str(const FObj& J, const TCHAR* K, const TCHAR* Else = TEXT("")) { FString V = Else; J->TryGetStringField(K, V); return V; }
static bool Vec(const FObj& J, const TCHAR* K, FVector& V) { const FRow* A; if (!J->TryGetArrayField(K, A) || A->Num() < 3) return false; V = FVector((*A)[0]->AsNumber(), (*A)[1]->AsNumber(), (*A)[2]->AsNumber()); return true; }
static FTransform Trans(const FRow& V, int32 O = 0) { auto N = [&](int32 i) { return V[O + i]->AsNumber(); }; return FTransform(FQuat(N(3), N(4), N(5), N(6)).GetNormalized(), FVector(N(0), N(1), N(2))); }

TSharedPtr<const FFTakeOf> FFTakeOf::Read(const FString& Path)
{
	static TMap<FString, TSharedPtr<const FFTakeOf>> All; if (const auto* H = All.Find(Path)) return *H; const FObj J = Reads(Path); if (!J) return nullptr; TSharedRef<FFTakeOf> T = MakeShared<FFTakeOf>(); T->Fps = Num(J, TEXT("fps"), 30); T->N = int32(Num(J, TEXT("n")));
	for (const auto& B : J->GetArrayField(TEXT("bones"))) T->Bone.Add(FName(*B->AsString())); T->At.Reserve(T->N * T->Bone.Num()); for (const auto& P : J->GetArrayField(TEXT("local"))) for (const auto& B : P->AsArray()) T->At.Add(Trans(B->AsArray()));
	const FRow* L; if (J->TryGetArrayField(TEXT("lamp"), L)) for (const auto& P : *L) T->Lamp.Add(Trans(P->AsArray())); for (const auto& P : J->GetArrayField(TEXT("hips"))) { const FRow& V = P->AsArray(); T->Hips.Add(FVector(V[0]->AsNumber(), V[1]->AsNumber(), V[2]->AsNumber())); }
	if (J->TryGetArrayField(TEXT("down"), L)) for (int32 S = 0; S < 2; S++) for (const auto& C : (*L)[S]->AsArray()) T->Down[S].Add(FVector2D(C->AsArray()[0]->AsNumber(), C->AsArray()[1]->AsNumber()));
	if (T->At.Num() != T->N * T->Bone.Num()) { UE_LOG(LogTemp, Warning, TEXT("541| walk: %s is not whole"), *Path); return nullptr; } UE_LOG(LogTemp, Display, TEXT("541| walk: %d pictures, %d bones"), T->N, T->Bone.Num()); return All.Add(Path, T);
}

void FFTakeProxy::PreUpdate(UAnimInstance* I, float Dt) { FFFAnimProxy::PreUpdate(I, Dt); const UFFTakeAnim* U = CastChecked<UFFTakeAnim>(I); if (Take != U->Take) { Take = U->Take; Bones = -1; } When = U->When; }

bool FFTakeProxy::Evaluate(FPoseContext& Out)
{
	Out.ResetToRefPose(); if (!Take || Take->N < 1) return true; const FBoneContainer& C = Out.Pose.GetBoneContainer(); const int32 K = Take->Bone.Num();
	if (Bones != Out.Pose.GetNumBones()) { Bones = Out.Pose.GetNumBones(); Of.Init(INDEX_NONE, Bones); for (FCompactPoseBoneIndex I : Out.Pose.ForEachBoneIndex()) Of[I.GetInt()] = Take->Bone.IndexOfByKey(C.GetReferenceSkeleton().GetBoneName(C.MakeMeshPoseIndex(I).GetInt())); }
	const float F = FMath::Clamp(When * Take->Fps, 0.f, Take->N - 1.f); const int32 A0 = FMath::Min(int32(F + .001f), Take->N - 1), A1 = FMath::Min(A0 + 1, Take->N - 1); const float U = FMath::Clamp(F - A0, 0.f, 1.f);
	for (FCompactPoseBoneIndex I : Out.Pose.ForEachBoneIndex()) if (const int32 B = Of[I.GetInt()]; B != INDEX_NONE) { FTransform X; X.Blend(Take->At[A0 * K + B], Take->At[A1 * K + B], U); X.SetScale3D(Out.Pose[I].GetScale3D()); Out.Pose[I] = X; }
	Features(Out); return true;
}

UFFTakeAnim* FFTakes(AFFFigure* F, TSharedPtr<const FFTakeOf> T)
{
	UFFTakeAnim* A = Cast<UFFTakeAnim>(F->Anim); if (!A && F->Anim)
	{
		const TArray<FName> J = F->Anim->Joint, L0 = F->Anim->Limb[0], L1 = F->Anim->Limb[1], Sk = F->Anim->Skin; const TArray<FQuat4f> Up = F->Anim->SkinUp; const float Hip = F->Anim->Hip; const int32 Made = F->Anim->Made; F->Body->SetAnimInstanceClass(UFFTakeAnim::StaticClass()); A = Cast<UFFTakeAnim>(F->Body->GetAnimInstance()); if (!A) return nullptr;
		A->Joint = J; A->Limb[0] = L0; A->Limb[1] = L1; A->Skin = Sk; A->SkinUp = Up; A->Hip = Hip; A->Made = Made; F->Anim = A;
	}
	if (A) { A->Take = T; F->Body->VisibilityBasedAnimTickOption = EVisibilityBasedAnimTickOption::AlwaysTickPoseAndRefreshBones; F->Body->SetBoundsScale(3); } return A;
}

namespace
{
struct FView { FVector Eye = FVector(420, -150, 120), To = FVector(0, -110, 88); double Fov = 50, Stop = 5.6, Goes = 0, Focus = 0; };
struct FRoom { AFFFigure* He = nullptr; UFFTakeAnim* An = nullptr; TSharedPtr<const FFTakeOf> T; UStaticMeshComponent* Lamp = nullptr; TArray<UPointLightComponent*> On; TArray<FVector> OnAt; TArray<double> OnCd; float T0 = 0; bool bRuns = false; int32 Said[2] = {0, 0}; FTransform W; FView V; double LampK = 1; }; TSharedPtr<FRoom> Rm;
UPointLightComponent* Light(AFFStage* S, const FObj& J, const FTransform& W)
{
	FVector At(0, 0, 200), To, Col(1, .7, .42); Vec(J, TEXT("at"), At); Vec(J, TEXT("col"), Col); const bool bSpot = Vec(J, TEXT("to"), To); UPointLightComponent* L = bSpot ? NewObject<USpotLightComponent>(S) : NewObject<UPointLightComponent>(S); L->SetupAttachment(S->GetRootComponent()); L->SetMobility(EComponentMobility::Movable); L->SetIntensityUnits(ELightUnits::Candelas); L->SetIntensity(Num(J, TEXT("cd"), 5)); L->SetLightColor(FLinearColor(Col.X, Col.Y, Col.Z)); L->SetAttenuationRadius(Num(J, TEXT("rad"), 700)); L->SetSourceRadius(Num(J, TEXT("soft"), 3)); L->SetCastShadows(Num(J, TEXT("shadow"), 1) > 0); L->SetIndirectLightingIntensity(Num(J, TEXT("bounce"), 1)); L->SetSpecularScale(Num(J, TEXT("shine"), 1)); L->ContactShadowLength = Num(J, TEXT("contact")); L->ContactShadowLengthInWS = true; /* cm: closes the bright line between a sole and its shadow */
	if (USpotLightComponent* P = Cast<USpotLightComponent>(L)) { P->SetInnerConeAngle(Num(J, TEXT("inner"), 20)); P->SetOuterConeAngle(Num(J, TEXT("outer"), 38)); } L->RegisterComponent(); L->SetWorldLocation(W.TransformPosition(At)); if (bSpot) L->SetWorldRotation((W.TransformPosition(To) - W.TransformPosition(At)).Rotation()); S->Keep.Add(L); return L;
}
void Lens(AFFStage* S)
{
	FRoom& R = *Rm; AFFHero& M = *S->Me; const float Q = R.bRuns ? FMath::Max(0.f, S->T - R.T0) : 0; FVector G = FVector::ZeroVector; if (R.V.Goes > 0 && R.T->Hips.Num()) { const float F = FMath::Clamp(Q * R.T->Fps, 0.f, R.T->Hips.Num() - 1.f); const int32 I = int32(F); const FVector H = FMath::Lerp(R.T->Hips[I], R.T->Hips[FMath::Min(I + 1, R.T->Hips.Num() - 1)], double(F - I)); G = FVector(0, H.Y * R.V.Goes, 0); }
	const FVector P = R.W.TransformPosition(R.V.Eye + G), To = R.W.TransformPosition(R.V.To + G); M.X = P.X / 100; M.Eye = float(P.Z / 100); M.Z = P.Y / 100; M.Y = 0; M.Fov = float(R.V.Fov); M.bLimYaw = false; M.bSeated = true; M.Sync(); M.Look(To); M.Yaw = M.WantYaw; M.Pitch = M.WantPitch; M.Sync(); FPostProcessSettings& Pp = M.Cam->PostProcessSettings; Pp.bOverride_DepthOfFieldFocalDistance = Pp.bOverride_DepthOfFieldFstop = true; Pp.DepthOfFieldFocalDistance = float(R.V.Focus > 0 ? R.V.Focus : FVector::Dist(P, To)); Pp.DepthOfFieldFstop = float(R.V.Stop);
}
void Plays(AFFStage* S) // before his bones are asked for in this picture (his body waits for the stage)
{
	FRoom& R = *Rm; if (!R.An || !R.T) return; const float Q = R.bRuns ? FMath::Max(0.f, S->T - R.T0) : 0; R.An->When = Q;
	if (R.Lamp && R.T->Lamp.Num()) { const float F = FMath::Clamp(Q * R.T->Fps, 0.f, R.T->Lamp.Num() - 1.f); const int32 I = FMath::Min(int32(F + .001f), R.T->Lamp.Num() - 1); FTransform X; X.Blend(R.T->Lamp[I], R.T->Lamp[FMath::Min(I + 1, R.T->Lamp.Num() - 1)], FMath::Clamp(F - I, 0.f, 1.f)); const FTransform Y = X * R.W; R.Lamp->SetWorldLocationAndRotation(Y.GetLocation(), Y.GetRotation()); for (int32 i = 0; i < R.On.Num(); i++) { R.On[i]->SetWorldLocation(Y.TransformPosition(R.OnAt[i])); R.On[i]->SetIntensity(R.OnCd[i] * (1 + .05 * FMath::PerlinNoise1D(S->T * 5.1f + i * 7) + .03 * FMath::PerlinNoise1D(S->T * 13.f + 40 + i * 9))); } }
	if (R.bRuns) for (int32 s : {0, 1}) while (R.Said[s] < R.T->Down[s].Num() && R.T->Down[s][R.Said[s]].X <= Q) { const double At = R.T->Down[s][R.Said[s]++].X; if (At > 0) UE_LOG(LogTemp, Display, TEXT("541| mark foot %s %.2f"), s ? TEXT("right") : TEXT("left"), At); }
}
}

FFBeat FFWalks(AFFStage* S, FString N)
{
	FString Path; FParse::Value(FCommandLine::Get(), TEXT("FFWalk="), Path); const FObj J = Reads(Path); if (!J) co_return; AFFHero& M = *S->Me; M.bOn = false; M.bBounds = false; M.Sway = 0; S->W->Black = 1; S->W->White = 0; if (AFFFigure* H = FFMyHands(S)) H->Show(false);
	FString View, Feet, Who = Str(J, TEXT("man"), TEXT("cook_Gardener_Male_01")); if (!N.RightChop(5).Split(TEXT("_"), &View, &Feet)) View = N.RightChop(5); const FString Shoe = Str(J, TEXT("feet"), TEXT("/Game/People/orderly/feet_")) + Feet; const bool bNew = !Rm.IsValid();
	if (bNew)
	{
		Rm = MakeShared<FRoom>(); FRoom& R = *Rm; R.W = FTransform(FQuat(FVector::UpVector, FMath::DegreesToRadians(Num(J, TEXT("turned")))), FVector(-6000, 0, 0)); const FTransform W = R.W;
		const FRow* A; if (J->TryGetArrayField(TEXT("slabs"), A)) for (const auto& V : *A) { const FObj B = V->AsObject(); FVector Cm(100, 100, 5), At, Rot(0, 0, 0), Ti; Vec(B, TEXT("cm"), Cm); Vec(B, TEXT("at"), At); Vec(B, TEXT("rot"), Rot); const FRotator Ro = (W.GetRotation() * FRotator(Rot.X, Rot.Y, Rot.Z).Quaternion()).Rotator(); const FVector P = W.TransformPosition(At); const FString Of = Str(B, TEXT("of")); const bool bTi = Vec(B, TEXT("tint"), Ti); if (Of.IsEmpty()) FFBook::Block(S, nullptr, Cm, P, FLinearColor(Ti.X, Ti.Y, Ti.Z), Num(B, TEXT("rough"), .85), Ro, Num(B, TEXT("metal"))); else FFBook::Slab(S, nullptr, *Of, Cm, P, Ro, bTi ? FLinearColor(Ti.X, Ti.Y, Ti.Z) : FLinearColor(0, 0, 0, 0)); }
		if (J->TryGetArrayField(TEXT("things"), A)) for (const auto& V : *A) { const FObj B = V->AsObject(); FVector At, Rot(0, 0, 0); Vec(B, TEXT("at"), At); Vec(B, TEXT("rot"), Rot); if (const FString Fen = Str(B, TEXT("game")); !Fen.IsEmpty()) { FFChess(S, W.TransformPosition(At), float(W.Rotator().Yaw + Rot.Y), *Fen, float(Num(B, TEXT("size"), 1))); continue; } UStaticMeshComponent* C = S->Put(*Str(B, TEXT("is")), W.TransformPosition(At), (W.GetRotation() * FRotator(Rot.X, Rot.Y, Rot.Z).Quaternion()).Rotator(), Num(B, TEXT("size"), 1)); C->SetCastShadow(Num(B, TEXT("shadow"), 1) > 0); }
		if (const FObj* L; J->TryGetObjectField(TEXT("lamp"), L)) { R.LampK = Num(*L, TEXT("size"), .5); R.Lamp = S->Put(*Str(*L, TEXT("is"), TEXT("oillamp")), W.GetLocation(), FRotator::ZeroRotator, R.LampK); R.Lamp->SetCastShadow(Num(*L, TEXT("shadow")) > 0); /* its own posts before its own flame */ for (const TCHAR* K : {TEXT("flame"), TEXT("glass")}) if (double V = 0; (*L)->TryGetNumberField(K, V)) if (const int32 I = R.Lamp->GetMaterialIndex(K); I != INDEX_NONE) if (UMaterialInstanceDynamic* Y = R.Lamp->CreateDynamicMaterialInstance(I)) Y->SetScalarParameterValue(TEXT("Glow"), float(V)); /* how bright the flame and the glass before it */ const FBoxSphereBounds B = R.Lamp->GetStaticMesh() ? R.Lamp->GetStaticMesh()->GetBounds() : FBoxSphereBounds(ForceInit); UE_LOG(LogTemp, Display, TEXT("541| walk: the lamp is %s, from %.1f to %.1f"), *(B.BoxExtent * 2 * R.LampK).ToString(), (B.Origin.Z - B.BoxExtent.Z) * R.LampK, (B.Origin.Z + B.BoxExtent.Z) * R.LampK); }
		if (J->TryGetArrayField(TEXT("lights"), A)) for (const auto& V : *A) { const FObj B = V->AsObject(); UPointLightComponent* L = Light(S, B, W); if (Str(B, TEXT("on")) == TEXT("lamp")) { FVector At; Vec(B, TEXT("at"), At); R.On.Add(L); R.OnAt.Add(At); R.OnCd.Add(Num(B, TEXT("cd"), 5)); } }
		S->Every([S](float) { if (Rm->An) { Plays(S); Lens(S); } }); FFStraight(S);
	}
	FRoom& R = *Rm; R.bRuns = false; if (R.He) R.He->Show(false); FString Take = Str(J, TEXT("take")); { const FObj* B; if (J->TryGetObjectField(TEXT("takes"), B)) (*B)->TryGetStringField(Feet, Take); } R.T = FFTakeOf::Read(Take); if (!R.T) co_return; R.An = nullptr;
	R.He = S->Fig(*Who, 0, 0, 0, TEXT("idle"), false, TEXT("Orderly")); { const FVector P = R.W.GetLocation(); R.He->At(P.X / 100, P.Z / 100, P.Y / 100, -FMath::DegreesToRadians(Num(J, TEXT("turned")))); } for (const FString& Part : {Shoe, FString(TEXT("/Game/People/orderly/top_")) + Feet}) if (!Feet.IsEmpty() && FPackageName::DoesPackageExist(Part)) if (USkeletalMesh* F = LoadObject<USkeletalMesh>(nullptr, *(Part + TEXT(".") + FPaths::GetBaseFilename(Part)))) { USkeletalMeshComponent* C = NewObject<USkeletalMeshComponent>(R.He); C->SetMobility(EComponentMobility::Movable); C->SetupAttachment(R.He->Body); C->SetSkeletalMeshAsset(F); C->SetCollisionEnabled(ECollisionEnabled::NoCollision); C->SetLeaderPoseComponent(R.He->Body); C->SetBoundsScale(3); C->RegisterComponent(); UE_LOG(LogTemp, Display, TEXT("541| walk: he wears %s, %d bones"), *Part, C->GetNumBones()); } R.He->Tired = .3f; R.An = FFTakes(R.He, R.T); R.He->Body->AddTickPrerequisiteActor(S); R.He->bLook = false; if (R.An) R.An->When = 0; R.W = R.He->Body->GetComponentTransform();
	R.V = FView(); { const FObj* B; const FObj* V; if (J->TryGetObjectField(TEXT("views"), B) && (*B)->TryGetObjectField(View, V)) { Vec(*V, TEXT("eye"), R.V.Eye); Vec(*V, TEXT("to"), R.V.To); R.V.Fov = Num(*V, TEXT("fov"), 50); R.V.Stop = Num(*V, TEXT("stop"), 5.6); R.V.Goes = Num(*V, TEXT("goes")); R.V.Focus = Num(*V, TEXT("focus")); } }
	co_await S->C.Wait(2.5f); FFStraight(S); UE_LOG(LogTemp, Display, TEXT("541| walk: he stands at %s, turned %s"), *R.W.GetLocation().ToString(), *R.W.GetRotation().Rotator().ToString()); S->W->Black = 0; UE_LOG(LogTemp, Display, TEXT("541| short begins")); R.Said[0] = R.Said[1] = 0; R.T0 = S->T; R.bRuns = true; co_await S->C.Wait(R.T->Len()); S->W->Black = 1; R.bRuns = false;
}
