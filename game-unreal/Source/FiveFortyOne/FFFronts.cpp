// The houses round a square, at a man's height: shopfronts, steps, lamps, bricks of their true size (Tools/land/front.py), where the first drawing had flat fronts with windows on them (12-28). They stand on the outline of the old ones, which are only hidden: the places themselves are not touched
#include "FFStage.h"
#include "FFHero.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "EngineUtils.h"
#include "Materials/MaterialParameterCollection.h"
#include "Materials/MaterialParameterCollectionInstance.h"
struct FFFFront { const TCHAR* Mesh; double X, Z, W; int32 Floors; double Ry; bool bWas; double Up = 0; };   // the middle of its front, in metres; bWas: a house of the first drawing stands here
static const double Q_ = UE_DOUBLE_HALF_PI;
static const TCHAR* Twelve(int32 Floors, bool bOther) { switch (Floors) { case 3: return bOther ? TEXT("f_m3") : TEXT("f_n3"); case 4: return bOther ? TEXT("f_m4") : TEXT("f_n4"); case 5: return bOther ? TEXT("f_m5") : TEXT("f_n5"); case 6: return bOther ? TEXT("f_m6") : TEXT("f_n6"); default: return TEXT("f_n7"); } }
static const TCHAR* Eighteen(int32 Floors, bool bOther) { return Floors == 5 ? (bOther ? TEXT("f_v5") : TEXT("f_c5")) : Floors == 6 ? (bOther ? TEXT("f_v6") : TEXT("f_w6")) : TEXT("f_w7"); }
// two rows that face each other, and one across the end: how many floors each had is what the first drawing threw its dice for
static TArray<FFFFront> Square(double Side, double Z0, double Step, TArray<int32> Left, TArray<int32> Right, double EndX, double EndZ, TArray<int32> End)
{
	TArray<FFFFront> L; for (int32 s = 0; s < 2; s++) { const TArray<int32>& F = s ? Right : Left; for (int32 I = 0; I < F.Num(); I++) L.Add({Twelve(F[I], (I + s) % 2 == 1), s ? Side : -Side, Z0 - I * Step, 12, F[I], s ? -Q_ : Q_, true}); } for (int32 I = 0; I < End.Num(); I++) L.Add({Eighteen(End[I], I % 2 == 1), EndX + I * 18.2, EndZ, 18, End[I], 0, true}); return L;
}
static TArray<FFFFront> Row(const FString& Place)
{
	if (Place == TEXT("Queue")) { TArray<FFFFront> L = Square(4.4, 7, 12.1, {3, 5, 4, 3}, {4, 3, 5, 4}, 0, 0, {}); L.Add({TEXT("f_b4"), 0, -26, 15, 4, 0, true, 3.0}); return L; }
	if (Place == TEXT("Note")) return Square(24, -10, 12.2, {5, 4, 6, 7, 4, 4, 6}, {6, 6, 6, 4, 7, 5, 6}, -27, -92, {7, 6, 6, 7});
	if (Place == TEXT("Rally")) return Square(35.5, -6, 12.2, {5, 4, 6, 7, 4, 4, 6, 6, 6}, {6, 4, 7, 5, 6, 6, 6, 6, 7}, -37, -122, {7, 5, 5, 7, 6});
	if (Place == TEXT("Gallows")) return {{TEXT("f_b4"), -15, -19, 15, 4, .5, true}, {TEXT("f_a5"), 0, -23.4, 15, 5, 0, true}, {TEXT("f_d4"), 15.4, -19, 15, 4, -.5, true}, {TEXT("f_c4"), 20.6, -3.6, 18, 4, -Q_, true}, {TEXT("f_b5"), 20.6, 14.2, 15, 5, -Q_, true}, {TEXT("f_c5"), -20.4, -3, 18, 5, Q_, true}, {TEXT("f_a4"), -20.4, 15, 15, 4, Q_, true},
		{TEXT("f_c5"), 41, -6, 18, 5, -Q_, false}, {TEXT("f_a4"), 31, -33, 15, 4, -.5, false}, {TEXT("f_b5"), -3, -44, 15, 5, 0, false}, {TEXT("f_c4"), 16, -43, 18, 4, -.1, false}, {TEXT("f_d4"), -23, -40, 15, 4, .35, false}, {TEXT("f_a5"), 39, 15, 15, 5, -Q_, false}, {TEXT("f_c4"), 24, 31, 18, 4, -2.6, false}, {TEXT("f_a4"), -38, -20, 15, 4, 1.2, false}, {TEXT("f_b5"), 40, 34, 15, 5, -2.1, false}, {TEXT("f_c5"), 4, 33, 18, 5, UE_DOUBLE_PI, false}, {TEXT("f_b4"), -41, 2, 15, 4, Q_, false}};
	if (Place == TEXT("Statue")) return {{TEXT("f_e4"), 0, -27, 27, 4, 0, true}, {TEXT("f_b5"), -21, -21.5, 15, 5, .8, true}, {TEXT("f_a6"), 21, -21.5, 15, 6, -.8, true}, {TEXT("f_g5"), -27.4, -4, 21, 5, Q_, true}, {TEXT("f_g4"), 27.4, -4, 21, 4, -Q_, true}, {TEXT("f_c4"), -27.4, 17, 18, 4, Q_, true}, {TEXT("f_c5"), 27.4, 17, 18, 5, -Q_, true}, {TEXT("f_h5"), 0, 30, 36, 5, UE_DOUBLE_PI, true},
		{TEXT("f_g5"), 4, -47, 21, 5, 0, false}, {TEXT("f_a5"), 31, -43, 15, 5, -.35, false}, {TEXT("f_a4"), -30, -42, 15, 4, .4, false}, {TEXT("f_e4"), 44, -14, 27, 4, -Q_, false}, {TEXT("f_d4"), 41, -30, 15, 4, -1.1, false}, {TEXT("f_a6"), -41, -30, 15, 6, 1.1, false}, {TEXT("f_e4"), -46, -8, 27, 4, Q_, false}, {TEXT("f_a6"), 12, -68, 15, 6, .1, false}, {TEXT("f_b5"), -16, -66, 15, 5, -.1, false}, {TEXT("f_g4"), 36, 43, 21, 4, -2.43, false}, {TEXT("f_a6"), -31, 37, 15, 6, 2.43, false}};
	return {};
}
bool FFFronts(AFFStage* S, const TCHAR* Place, double Y, const TCHAR* PlasterN)
{
	const TArray<FFFFront> L = Row(Place); if (!L.Num() || FParse::Param(FCommandLine::Get(), TEXT("FFOldFronts"))) return false;
	TMap<FString, UStaticMesh*> Ms; for (const FFFFront& H : L) if (!Ms.Contains(H.Mesh)) { UStaticMesh* M = LoadObject<UStaticMesh>(nullptr, *FString::Printf(TEXT("/Game/Land/%s.%s"), H.Mesh, H.Mesh), nullptr, LOAD_Quiet | LOAD_NoWarn); if (!M) { UE_LOG(LogTemp, Display, TEXT("541| fronts: %s is not here, the old houses stay"), H.Mesh); return false; } Ms.Add(H.Mesh, M); }
	const auto Frame = [Y](const FFFFront& H) { return FTransform(FRotator(0, -FMath::RadiansToDegrees(H.Ry), 0), FFSpace::P(H.X, Y + H.Up, H.Z)); }; const bool bNight = FString(Place) == TEXT("Rally") || FString(Place) == TEXT("Note");
	if (UMaterialParameterCollection* Air = LoadObject<UMaterialParameterCollection>(nullptr, TEXT("/Game/Land/Weather.Weather"), nullptr, LOAD_Quiet | LOAD_NoWarn)) { S->Keep.Add(Air); if (UMaterialParameterCollectionInstance* A = S->GetWorld()->GetParameterCollectionInstance(Air)) { A->SetScalarParameterValue(TEXT("Day"), bNight ? 0 : 1); A->SetScalarParameterValue(TEXT("Power"), 1); A->SetScalarParameterValue(TEXT("Ash"), 0); } }
	// the old ones: whatever hangs on their fronts, and the four surfaces only their sides, roofs and chimneys are made of (plaster, slates, brick, pots: one after another)
	FString Stem, Num; FString(PlasterN).Split(TEXT("_"), &Stem, &Num, ESearchCase::IgnoreCase, ESearchDir::FromEnd); TSet<FString> Theirs; for (int32 I = 0; I < 4; I++) Theirs.Add(FString::Printf(TEXT("%s_%d"), *Stem, FCString::Atoi(*Num) + I)); TArray<FTransform> In; TArray<const FFFFront*> Of; for (const FFFFront& H : L) if (H.bWas) { In.Add(Frame(H)); Of.Add(&H); }
	int32 Hid = 0, Mixed = 0; for (TObjectIterator<UStaticMeshComponent> It; It; ++It)
	{
		UStaticMeshComponent* C = *It; if (C->GetWorld() != S->GetWorld() || !C->IsRegistered() || !C->GetStaticMesh() || !C->GetOwner() || C->GetOwner() == S) continue; bool bTheirs = false; for (UMaterialInterface* M : C->GetMaterials()) if (M && Theirs.Contains(M->GetName())) bTheirs = true;
		const FBoxSphereBounds B = C->GetStaticMesh()->GetBounds(); if (!bTheirs && B.BoxExtent.GetMax() <= 260)
		{
			TArray<FTransform> Ats; if (const UInstancedStaticMeshComponent* I = ::Cast<UInstancedStaticMeshComponent>(C)) { for (int32 i = 0; i < I->GetInstanceCount(); i++) { FTransform T; I->GetInstanceTransform(i, T, true); Ats.Add(T); } } else Ats.Add(C->GetComponentTransform());
			int32 Yes = 0; for (const FTransform& T : Ats) for (int32 h = 0; h < In.Num(); h++) { const FVector P = In[h].InverseTransformPosition(T.TransformPosition(B.Origin)); if (FMath::Abs(P.X) < Of[h]->W * 50 + 40 && P.Y < 90 && P.Y > -940 && P.Z > -40) { Yes++; break; } } if (Ats.Num() && Yes == Ats.Num()) bTheirs = true; else if (Yes) Mixed++;
		}
		else if (!bTheirs && !C->IsA<UInstancedStaticMeshComponent>())   // a side or a roof of one house: big, and wholly inside its outline
		{
			const FTransform T = C->GetComponentTransform(); for (int32 h = 0; h < In.Num() && !bTheirs; h++) { bool bAll = true; for (int32 c = 0; c < 8 && bAll; c++) { const FVector P = In[h].InverseTransformPosition(T.TransformPosition(B.Origin + B.BoxExtent * FVector(c & 1 ? 1 : -1, c & 2 ? 1 : -1, c & 4 ? 1 : -1))); bAll = FMath::Abs(P.X) < Of[h]->W * 50 + 60 && P.Y < 90 && P.Y > -980 && P.Z > -40; } bTheirs = bAll; }
		}
		if (bTheirs) { C->SetVisibility(false); C->SetCastShadow(false); Hid++; }
	}
	UMaterialInterface* Few = LoadObject<UMaterialInterface>(nullptr, TEXT("/Game/Land/MI_pane_few.MI_pane_few"), nullptr, LOAD_Quiet | LOAD_NoWarn); TMap<FString, UInstancedStaticMeshComponent*> Is;
	for (const FFFFront& H : L)
	{
		UInstancedStaticMeshComponent*& I = Is.FindOrAdd(H.Mesh); if (!I) { I = NewObject<UInstancedStaticMeshComponent>(S); I->SetStaticMesh(Ms[H.Mesh]); I->SetMobility(EComponentMobility::Movable); I->SetCollisionEnabled(ECollisionEnabled::NoCollision); I->SetCastShadow(!bNight); I->SetupAttachment(S->GetRootComponent()); I->RegisterComponent(); S->Keep.Add(I); const int32 G = I->GetMaterialIndex(TEXT("t_pane")); if (Few && G >= 0) I->SetMaterial(G, Few); } I->AddInstance(Frame(H), true);
	}
	UE_LOG(LogTemp, Display, TEXT("541| fronts in %s: %d houses of %d kinds, %d old pieces hidden, %d only partly theirs and left"), Place, L.Num(), Ms.Num(), Hid, Mixed); return true;
}
