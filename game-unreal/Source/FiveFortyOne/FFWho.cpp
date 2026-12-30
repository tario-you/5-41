// Somebody painted by Tools/port/dress.py and brought in by Tools/who.py: their own face and cloth over the scan's, and what they have on their head. Content in /Game/Who/NAME. Called by FFFCast::Dress for whoever has "who" in Content/Data/cast.json
#include "FFFigure.h"
#include "Components/SkeletalMeshComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/SkeletalMesh.h"
#include "Engine/StaticMesh.h"
#include "Engine/Texture.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "ReferenceSkeleton.h"

void FFWho(AFFFigure* F, const TCHAR* Who, bool bBare)
{
	USkeletalMesh* M = F && F->Body ? F->Body->GetSkeletalMeshAsset() : nullptr; if (!M) return;
	const auto Path = [Who](const TCHAR* N) { return FString::Printf(TEXT("/Game/Who/%s/%s.%s"), Who, N, N); };
	UTexture* Colour = LoadObject<UTexture>(nullptr, *Path(TEXT("Colour")), nullptr, LOAD_Quiet | LOAD_NoWarn); UTexture* Normal = LoadObject<UTexture>(nullptr, *Path(TEXT("Normal")), nullptr, LOAD_Quiet | LOAD_NoWarn); UTexture* Mask = LoadObject<UTexture>(nullptr, *Path(TEXT("Mask")), nullptr, LOAD_Quiet | LOAD_NoWarn);
	if (!Colour) { UE_LOG(LogTemp, Warning, TEXT("541| nobody has painted %s"), Who); return; }
	const TArray<FSkeletalMaterial>& Slots = M->GetMaterials(); int32 Did = 0;
	for (int32 i = 0; i < Slots.Num(); i++)
	{
		const FString S = Slots[i].MaterialSlotName.ToString().ToLower(); const bool bSkin = S.Contains(TEXT("body")); if (!bSkin && !S.Contains(TEXT("hair"))) continue; UMaterialInterface* Now = F->Body->GetMaterial(i); if (!Now) continue;
		UMaterialInstanceDynamic* D = ::Cast<UMaterialInstanceDynamic>(Now); if (!D) D = F->Body->CreateDynamicMaterialInstance(i, Now); if (!D) continue; D->SetTextureParameterValue(TEXT("Colour"), Colour); if (bSkin && Normal) D->SetTextureParameterValue(TEXT("Normal"), Normal); if (bSkin && Mask) D->SetTextureParameterValue(TEXT("Mask"), Mask); if (!bSkin) D->SetScalarParameterValue(TEXT("Rough"), .95f); Did++; // (loose strands lie flat and gave a lamp back like patent leather, 12-28)
	}
	// what they wear was made on the body standing straight, so it goes back by where that bone was then
	static const TCHAR* const Things[][2] = {{TEXT("Hat"), TEXT("Head")}, {TEXT("Kerchief"), TEXT("Head")}, {TEXT("Glasses"), TEXT("Head")}, {TEXT("Scarf"), TEXT("Neck")}, {TEXT("Skirt"), TEXT("Pelvis")}}; const FReferenceSkeleton& R = M->GetRefSkeleton(); int32 On = 0;
	for (const auto& T : Things)
	{
		if (bBare) break; UStaticMesh* Ms = LoadObject<UStaticMesh>(nullptr, *Path(T[0]), nullptr, LOAD_Quiet | LOAD_NoWarn); if (!Ms) continue; const FString Want(T[1]); int32 B = INDEX_NONE; for (int32 i = 0; i < R.GetNum() && B < 0; i++) { FString N = R.GetBoneName(i).ToString(); N.ReplaceInline(TEXT(" "), TEXT("")); N.ReplaceInline(TEXT("-"), TEXT("")); N.ReplaceInline(TEXT("_"), TEXT("")); if (N == TEXT("Bip01") + Want) B = i; }
		if (B < 0) { UE_LOG(LogTemp, Warning, TEXT("541| %s has no %s to hang a %s on"), Who, *Want, T[0]); continue; }
		FTransform At = FTransform::Identity; for (int32 i = B; i >= 0; i = R.GetParentIndex(i)) At = At * R.GetRefBonePose()[i];
		UStaticMeshComponent* C = NewObject<UStaticMeshComponent>(F); C->SetStaticMesh(Ms); C->SetMobility(EComponentMobility::Movable); C->SetCollisionEnabled(ECollisionEnabled::NoCollision); C->SetupAttachment(F->Body, R.GetBoneName(B)); C->SetRelativeTransform(At.Inverse()); C->SetLightingChannels(true, true, false); C->RegisterComponent(); F->AddInstanceComponent(C); On++;
	}
	UE_LOG(LogTemp, Display, TEXT("541| %s: painted %d, wears %d"), Who, Did, On);
}
