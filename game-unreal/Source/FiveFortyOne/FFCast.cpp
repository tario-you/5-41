#include "FFCast.h"
#include "FFFigure.h"
#include "FFHero.h"
#include "FFStage.h"
#include "Camera/PlayerCameraManager.h"
#include "Components/DirectionalLightComponent.h"
#include "Components/PointLightComponent.h"
#include "Components/SkeletalMeshComponent.h"
#include "Components/SpotLightComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Engine/StaticMeshActor.h"
#include "Materials/MaterialInstanceConstant.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "EngineUtils.h"
#include "Dom/JsonObject.h"
#include "Engine/SkeletalMesh.h"
#include "Engine/Texture.h"
#include "Kismet/GameplayStatics.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Misc/FileHelper.h"
#include "Misc/PackageName.h"
#include "Misc/Paths.h"
#include "Serialization/JsonReader.h"
#include "Serialization/JsonSerializer.h"
#include "UObject/UObjectIterator.h"

void FFWho(AFFFigure* F, const TCHAR* Who, bool bBare);

namespace
{
	using FObj = TSharedPtr<FJsonObject>;
	FObj Book()
	{
		static FObj J; static bool bRead = false; if (bRead) return J; bRead = true; FString S, P = FPaths::ProjectContentDir() / TEXT("Data/cast.json"); FParse::Value(FCommandLine::Get(), TEXT("FFCast="), P);
		if (FFileHelper::LoadFileToString(S, *P) && (!FJsonSerializer::Deserialize(TJsonReaderFactory<>::Create(S), J) || !J || !J->HasTypedField<EJson::Object>(TEXT("people")))) { UE_LOG(LogTemp, Warning, TEXT("541| cast.json does not read")); J = nullptr; } return J;
	}
	// what is written about somebody: their own words first, then those of whoever they are like
	TArray<FObj> Lines(const UObject* W, const FString& Was, const FString& Name)
	{
		TArray<FObj> Out; const FObj J = Book(); if (!J) return Out; const FObj P = J->GetObjectField(TEXT("people")); const FString Map = UGameplayStatics::GetCurrentLevelName(W); const auto Find = [&P](const FString& K) { const FObj* O = nullptr; return P->TryGetObjectField(K, O) ? *O : FObj(); }; FObj E;
		for (const FString& K : {Name.IsEmpty() ? FString() : Map / Name, Name, Map / Was, Map / TEXT("*"), FString(TEXT("*"))}) if (!K.IsEmpty() && (E = Find(K))) break;
		for (int32 i = 0; E && i < 4; i++) { Out.Add(E); FString L; E = E->TryGetStringField(TEXT("like"), L) ? Find(L) : FObj(); }
		for (int32 i = 0, N = Out.Num(); i < N; i++) if (FString L; Out[i]->TryGetStringField(TEXT("wear"), L)) { const FObj *A = nullptr, *B = nullptr; if (J->TryGetObjectField(TEXT("wears"), A) && (*A)->TryGetObjectField(L, B)) Out.Add(*B); break; }
		return Out;
	}
	double Num(const TArray<FObj>& L, const TCHAR* K, double Or) { for (const FObj& O : L) if (double V; O->TryGetNumberField(K, V)) return V; return Or; }
	FLinearColor Col(const TArray<TSharedPtr<FJsonValue>>& A) { return FLinearColor(A[0]->AsNumber(), A[1]->AsNumber(), A[2]->AsNumber()); }
	struct FFKeyed { TWeakObjectPtr<AFFFigure> F; TWeakObjectPtr<USpotLightComponent> L; float Much = 1, W = 0, Room = 0; double Far = 0; FVector Way = FVector::ZeroVector, Main = FVector::ZeroVector; };
	TArray<FFKeyed>& Keys() { static TArray<FFKeyed> K; return K; }
}

FString FFFCast::Body(const UObject* W, const TCHAR* Was, const TCHAR* Name)
{
	static TMap<FString, bool> Here; const auto Has = [](const FString& B) { if (const bool* b = Here.Find(B)) return *b; const bool b = FPackageName::DoesPackageExist(FString::Printf(TEXT("/Game/People/%s/%s"), *B, *B)); if (!b) UE_LOG(LogTemp, Warning, TEXT("541| no such body in this copy: %s"), *B); return Here.Add(B, b); }; // (the list goes into a copy at once, a new body only with the next pack)
	for (const FObj& O : Lines(W, Was, Name)) if (FString B; O->TryGetStringField(TEXT("body"), B)) return Has(B) ? B : FString(Was); return Was;
}

void FFFCast::Dress(AFFFigure* F, const TCHAR* Was)
{
	const TArray<FObj> L = Lines(F, Was, F->Name); if (!L.Num() || !F->Body->GetSkeletalMeshAsset()) return;
	FString As; for (const FObj& O : L) if (const FObj* P; As.IsEmpty() && O->TryGetObjectField(TEXT("paint"), P)) (*P)->TryGetStringField(TEXT("as"), As);
	UTexture* Pic = As.IsEmpty() ? nullptr : LoadObject<UTexture>(nullptr, *FString::Printf(TEXT("/Game/Look/Cast/T_%s.T_%s"), *As, *As)); if (!As.IsEmpty() && !Pic) UE_LOG(LogTemp, Warning, TEXT("541| no picture of %s"), *As);
	bool bVary = false; for (const FObj& O : L) bVary |= O->HasField(TEXT("vary")); static FRandomStream R(541); const float Own = R.FRand(); // everybody in a crowd has a coat of their own
	static const FLinearColor Dyes[] = {{.070f, .045f, .028f}, {.022f, .028f, .046f}, {.026f, .036f, .023f}, {.052f, .050f, .047f}, {.016f, .015f, .015f}, {.150f, .120f, .082f}, {.052f, .018f, .018f}, {.096f, .062f, .022f}, {.040f, .048f, .056f}, {.052f, .062f, .080f}, {.085f, .072f, .060f}}; static int32 Nth = 0; const FLinearColor Dye = Dyes[bVary ? Nth++ % UE_ARRAY_COUNT(Dyes) : 0]; const bool bGrey = bVary && R.FRand() < .35f; const float Pale = R.FRandRange(.80f, 1.04f), Hue = R.FRandRange(.55f, 1.3f);
	for (int32 i = 0; i < F->Body->GetNumMaterials(); i++)
	{
		UMaterialInterface* M = F->Body->GetMaterial(i); if (!M) continue; const FString N = M->GetName(); const bool bBody = N.EndsWith(TEXT("_body")), bHair = N.EndsWith(TEXT("_hair")); if (!bBody && !bHair) continue; UMaterialInstanceDynamic* D = F->Body->CreateDynamicMaterialInstance(i, M); if (!D) continue; if (Pic) D->SetTextureParameterValue(TEXT("Colour"), Pic);
		if (bHair) { if (bVary) D->SetVectorParameterValue(TEXT("Tint"), bGrey ? FLinearColor(2.1f, 2.2f, 2.35f) : FLinearColor(.9f, .9f, .9f) * Hue); for (const FObj& O : L) if (const TArray<TSharedPtr<FJsonValue>>* A; O->TryGetArrayField(TEXT("hair"), A) && A->Num() > 2) { D->SetVectorParameterValue(TEXT("Tint"), Col(*A)); break; } continue; }
		if (bVary) { D->SetScalarParameterValue(TEXT("Drab"), .82f); D->SetVectorParameterValue(TEXT("Wool"), Dye); D->SetVectorParameterValue(TEXT("Skin"), FLinearColor(.86f, .84f, .84f) * Pale); }
		for (int32 k = L.Num() - 1; k >= 0; k--) for (const auto& V : L[k]->Values) // the last word is their own
		{
			const FString K(*V.Key); if (K.IsEmpty() || !FChar::IsUpper(K[0])) continue; if (V.Value->Type == EJson::Array) { if (V.Value->AsArray().Num() > 2) D->SetVectorParameterValue(*K, Col(V.Value->AsArray())); } else D->SetScalarParameterValue(*K, V.Value->AsNumber());
		}
	}
	if (bVary) F->Body->SetCustomPrimitiveDataFloat(0, Own); if (const float Z = Num(L, TEXT("size"), bVary ? R.FRandRange(.95f, 1.05f) : 1); Z != 1) { F->Size *= Z; F->Sync(); }
	const float Key = F->Name.IsEmpty() || F->Name == TEXT("You") ? 0 : Num(L, TEXT("key"), 0); if (Key > 0) { FFKeyed K; K.F = F; K.Much = Key; Keys().Add(K); }
	[Key](auto& Q, float St) { if constexpr (requires { Q.Stoop; }) Q.Stoop = St; if constexpr (requires { Q.Glow; }) if (Key > 0) Q.Glow = .25f; }(*F, Num(L, TEXT("stoop"), 0)); // (the faces chat's, once they are there)
	for (const FObj& O : L) if (FString Wh; O->TryGetStringField(TEXT("who"), Wh)) { FFWho(F, *Wh, O->HasField(TEXT("bare"))); break; } // painted by Tools/port/dress.py instead of age.py (never both)
}

// seventy large surfaces in ten rooms had one flat colour and no picture at all: paper, cabinets, shopfronts, a car, a desk (12-28, near.py counted them). What the lives themselves turn, tint or light up has a tag, and is left alone
void FFFCast::Worn(AFFStage* S)
{
	if (!FPackageName::DoesPackageExist(TEXT("/Game/Look/M_Worn"))) return; UMaterialInterface* W = LoadObject<UMaterialInterface>(nullptr, TEXT("/Game/Look/M_Worn.M_Worn")); if (!W) return;
	TMap<UMaterialInterface*, UMaterialInstanceDynamic*> New; int32 N = 0; for (TActorIterator<AStaticMeshActor> It(S->GetWorld()); It; ++It)
	{
		UStaticMeshComponent* C = It->GetStaticMeshComponent(); if (!C || It->Tags.Num() || C->Bounds.BoxExtent.GetMax() < 12) continue;
		for (int32 I = 0; I < C->GetNumMaterials(); I++)
		{
			UMaterialInterface* M = C->GetMaterial(I); UMaterialInstanceConstant* Mi = ::Cast<UMaterialInstanceConstant>(M); if (!Mi) continue; UMaterialInstanceDynamic*& D = New.FindOrAdd(M, nullptr);
			if (!D)
			{
				FLinearColor Col, Em = FLinearColor::Black; if (Mi->GetBlendMode() != BLEND_Opaque || Mi->TextureParameterValues.Num() || !Mi->GetVectorParameterValue(FHashedMaterialParameterInfo(TEXT("BaseColorFactor")), Col)) continue; if (const UMaterialInstance* Up = ::Cast<UMaterialInstance>(Mi->Parent); Up && Up->TextureParameterValues.Num()) continue;
				if (Mi->GetVectorParameterValue(FHashedMaterialParameterInfo(TEXT("EmissiveFactor")), Em) && Em.GetLuminance() > .001f) continue; float R = .7f, Me = 0; Mi->GetScalarParameterValue(FHashedMaterialParameterInfo(TEXT("RoughnessFactor")), R); Mi->GetScalarParameterValue(FHashedMaterialParameterInfo(TEXT("MetallicFactor")), Me);
				D = UMaterialInstanceDynamic::Create(W, C); D->SetVectorParameterValue(TEXT("BaseColorFactor"), Col); D->SetScalarParameterValue(TEXT("RoughnessFactor"), R); D->SetScalarParameterValue(TEXT("MetallicFactor"), Me);
			}
			C->SetMaterial(I, D); N++;
		}
	}
	UE_LOG(LogTemp, Display, TEXT("541| %d flat surfaces worn"), N);
}

USceneComponent* FFFCast::Thing(const UObject* W, FVector At, double Within, const TCHAR* Has)
{
	USceneComponent* B = nullptr; double D = Within; for (TActorIterator<AStaticMeshActor> It(W->GetWorld()); It; ++It) if (UStaticMeshComponent* C = It->GetStaticMeshComponent(); C && C->GetStaticMesh() && (!Has || C->GetStaticMesh()->GetName().Contains(Has))) if (const double Q = FVector::Dist(C->Bounds.Origin, At); Q < D && C->Bounds.BoxExtent.GetMax() < 30) { D = Q; B = C; }
	UE_LOG(LogTemp, Display, TEXT("541| the piece at %s: %s, %.1f cm off"), *At.ToCompactString(), B ? *::Cast<UStaticMeshComponent>(B)->GetStaticMesh()->GetName() : TEXT("none"), D); return B;
}

// on the door in the records office stood the shadow of a man without a head (12-28)
void FFFCast::Cap(AFFStage* S, AFFFigure* You)
{
	static TWeakObjectPtr<UStaticMeshComponent> C; const bool bOn = You && You->Shown() && You->Body->CastShadow;
	if (bOn && (!C.IsValid() || C->GetWorld() != S->GetWorld())) if (UStaticMesh* Ball = LoadObject<UStaticMesh>(nullptr, TEXT("/Engine/BasicShapes/Sphere.Sphere"))) { UStaticMeshComponent* Q = NewObject<UStaticMeshComponent>(S); Q->SetStaticMesh(Ball); Q->SetMobility(EComponentMobility::Movable); Q->SetCollisionEnabled(ECollisionEnabled::NoCollision); Q->SetupAttachment(S->GetRootComponent()); Q->SetHiddenInGame(true); Q->SetCastHiddenShadow(true); Q->bAffectDynamicIndirectLighting = false; Q->RegisterComponent(); Q->SetWorldScale3D(FVector(.165, .20, .34)); C = Q; }
	if (C.IsValid() && C->GetWorld() == S->GetWorld()) { if (C->CastShadow != bOn) C->SetCastShadow(bOn); if (bOn) C->SetWorldLocationAndRotation(You->Head() + FVector(0, 0, -1.75), You->GetActorRotation()); }
}

void FFFCast::Light(AFFStage* S, float Dt)
{
	// a room whose walls are black is a shelf of things in the dark: "rooms" in cast.json gives each life the light that comes back off its walls. x, y, z, candela, reach in metres, red, green, blue. No shadows, no shine
	if (static TWeakObjectPtr<AFFStage> Of; Of.Get() != S)
	{
		Of = S; Worn(S); const FObj J = Book(); const FObj *Rs = nullptr, *Rm = nullptr; const TArray<TSharedPtr<FJsonValue>>* Fill = nullptr; int32 N = 0;
		if (J && J->TryGetObjectField(TEXT("rooms"), Rs) && (*Rs)->TryGetObjectField(UGameplayStatics::GetCurrentLevelName(S), Rm) && (*Rm)->TryGetArrayField(TEXT("fill"), Fill)) for (const auto& E : *Fill)
		{
			const auto& A = E->AsArray(); if (A.Num() < 8) continue; UPointLightComponent* L = NewObject<UPointLightComponent>(S); L->SetMobility(EComponentMobility::Movable); L->SetupAttachment(S->GetRootComponent()); L->SetIntensityUnits(ELightUnits::Candelas); L->SetIntensity(A[3]->AsNumber()); L->SetAttenuationRadius(A[4]->AsNumber() * 100); L->SetLightColor(FLinearColor(A[5]->AsNumber(), A[6]->AsNumber(), A[7]->AsNumber())); L->SetSourceRadius(60); L->SetSpecularScale(0); L->SetCastShadows(false); L->SetVolumetricScatteringIntensity(0); L->SetAffectGlobalIllumination(false); L->RegisterComponent(); L->SetWorldLocation(FFSpace::P(A[0]->AsNumber(), A[1]->AsNumber(), A[2]->AsNumber())); N++;
		}
		// "dim": a lamp of the room that burns a face, by where it hangs: x, y, z, how much of it is left
		int32 Less = 0; if (const TArray<TSharedPtr<FJsonValue>>* Dim = nullptr; Rm && (*Rm)->TryGetArrayField(TEXT("dim"), Dim)) for (const auto& E : *Dim) { const auto& A = E->AsArray(); if (A.Num() < 4) continue; const FVector At = FFSpace::P(A[0]->AsNumber(), A[1]->AsNumber(), A[2]->AsNumber()); for (TObjectIterator<UPointLightComponent> It; It; ++It) if (It->GetWorld() == S->GetWorld() && It->IsRegistered() && FVector::Dist(It->GetComponentLocation(), At) < 30) { It->SetIntensity(It->Intensity * A[3]->AsNumber()); Less++; } }
		if (N || Less) UE_LOG(LogTemp, Display, TEXT("541| %d lights off the walls, %d lamps turned down"), N, Less);
	}
	TArray<FFKeyed>& Ks = Keys(); Ks.RemoveAll([](const FFKeyed& K) { return !K.F.IsValid(); }); if (!Ks.Num()) return; const APlayerCameraManager* Pc = UGameplayStatics::GetPlayerCameraManager(S, 0); if (!Pc) return;
	const FMinimalViewInfo& V = Pc->GetCameraCacheView(); const float Bias = V.PostProcessSettings.bOverride_AutoExposureBias ? V.PostProcessSettings.AutoExposureBias : 0, Unit = FMath::Pow(2.f, -Bias); static float Strong = [] { float Q = 1.7f; FParse::Value(FCommandLine::Get(), TEXT("FFKey="), Q); return Q; }();
	// the four nearest who can be seen
	TArray<TPair<double, int32>> Near; const double Zoom = FMath::Min(1., FMath::Tan(FMath::DegreesToRadians(FMath::Clamp(V.FOV, 2.f, 160.f) / 2)) / 1.2); /* a face brought near by the lens is near: Tam, 9 m off and filling the picture, had no light (12-28, 11:10 PM) */ for (int32 i = 0; i < Ks.Num(); i++) { AFFFigure* F = Ks[i].F.Get(); const double D = FVector::Dist(V.Location, F->Head()) * Zoom; if (F->GetWorld() == S->GetWorld() && F->Shown() && !F->bHeld && D < 700) Near.Add({D, i}); } Near.Sort([](const auto& A, const auto& B) { return A.Key < B.Key; });
	static float Look = 0; static TArray<TWeakObjectPtr<ULightComponent>> Lamps; if ((Look -= Dt) < 0 && Near.Num()) { Look = 1.5f; Lamps.Reset(); for (TObjectIterator<ULightComponent> It; It; ++It) if (It->GetWorld() == S->GetWorld() && It->IsRegistered() && It->IsVisible() && !Cast<AFFFigure>(It->GetOwner())) Lamps.Add(*It); }
	for (int32 i = 0; i < Ks.Num(); i++)
	{
		FFKeyed& K = Ks[i]; AFFFigure* F = K.F.Get(); const int32 At = Near.IndexOfByPredicate([i](const auto& Q) { return Q.Value == i; }); const bool bWant = At != INDEX_NONE && At < 4; K.W = FMath::FInterpTo(K.W, bWant ? 1.f : 0.f, FMath::Min(Dt, .1f), bWant ? 3.f : 5.f); USpotLightComponent* L = K.L.Get(); if (K.W < .01f) { if (L) L->SetVisibility(false); continue; }
		const FVector H = F->Head(); FVector Best = FVector::ZeroVector; float Most = 0, Sum = 0; // where the light in this room comes from, and how much of it there is already
		for (const auto& Lw : Lamps) if (const ULightComponent* Q = Lw.Get(); Q && Q->IsVisible() && Q->Intensity > 0)
		{
			float E = 0; FVector To; const float Lum = Q->GetLightColor().GetLuminance(); if (const auto* Sun = Cast<UDirectionalLightComponent>(Q)) { To = -Sun->GetForwardVector(); E = Q->Intensity * Lum; }
			else if (const auto* Po = Cast<UPointLightComponent>(Q)) { To = Q->GetComponentLocation() - H; const double D = FMath::Max(30.0, To.Size()); To /= D; if (D > Po->AttenuationRadius) continue; E = Q->Intensity * Lum / FMath::Square(D / 100) * FMath::Square(1 - FMath::Pow(D / Po->AttenuationRadius, 4)); if (const auto* Sp = Cast<USpotLightComponent>(Q)) E *= FMath::SmoothStep(FMath::Cos(FMath::DegreesToRadians(Sp->OuterConeAngle)), FMath::Cos(FMath::DegreesToRadians(FMath::Min(Sp->InnerConeAngle, Sp->OuterConeAngle - 1))), float(-To | Q->GetForwardVector())); }
			Sum += E; if (E > Most) { Most = E; Best = To; }
		}
		K.Room = K.Way.IsZero() ? Sum : FMath::FInterpTo(K.Room, Sum, Dt, 1.5f); K.Main = K.Way.IsZero() || K.Main.IsZero() ? Best : FMath::VInterpTo(K.Main, Best, Dt, 1);
		// from that side, but never along his own look: 35 to 80 degrees off it, and 25 to 55 up
		const FVector E0 = (V.Location - H).GetSafeNormal2D(); double Off = FMath::FindDeltaAngleRadians(FMath::Atan2(E0.Y, E0.X), FMath::Atan2(K.Main.Y, K.Main.X)); if (K.Main.Size2D() < .05) Off = .9; Off = (Off < 0 ? -1 : 1) * FMath::Clamp(FMath::Abs(Off), .62, 1.38); const double Up = FMath::Clamp(FMath::Asin(FMath::Clamp(K.Main.Z, -1., 1.)), .45, .95), A = FMath::Atan2(E0.Y, E0.X) + Off; const FVector Way(FMath::Cos(A) * FMath::Cos(Up), FMath::Sin(A) * FMath::Cos(Up), FMath::Sin(Up)); K.Way = K.Way.IsZero() ? Way : FMath::VInterpTo(K.Way, Way, Dt, 1.6f).GetSafeNormal();
		if (!L) { L = NewObject<USpotLightComponent>(F); L->SetMobility(EComponentMobility::Movable); L->SetIntensityUnits(ELightUnits::Candelas); L->SetSourceRadius(9); L->SetSoftSourceRadius(14); L->SetLightColor(FLinearColor(1, .88f, .74f)); L->SetVolumetricScatteringIntensity(0); L->SetAffectGlobalIllumination(false); L->SetLightingChannels(false, true, false); L->SetOuterConeAngle(40); L->SetInnerConeAngle(16); L->SetAttenuationRadius(330); L->SetCastShadows(true); L->RegisterComponent(); F->Body->SetLightingChannels(true, true, false); K.L = L; UE_LOG(LogTemp, Display, TEXT("541| a light for %s: the room gives %.2f, wanted %.2f, exposure %.2f"), *F->Name, K.Room, Strong * K.Much * Unit, Bias); }
		const double D = 125; const float Lack = FMath::Max(Strong * K.Much * Unit - K.Room * .5f, Strong * K.Much * Unit * .22f); L->SetVisibility(true); L->SetCastShadows(At == 0); L->SetWorldLocationAndRotation(H + K.Way * D, (-K.Way).Rotation()); if (At != INDEX_NONE) K.Far = Near[At].Key; /* who has just walked off is on no list, and his light is still going out (it crashed there, 12-28, 7:48 AM) */ L->SetIntensity(Lack * K.W * FMath::Square(D / 100) * FMath::Clamp(float(700 - K.Far) / 200, 0.f, 1.f));
	}
}
