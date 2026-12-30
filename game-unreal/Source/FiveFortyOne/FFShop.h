// FFShop.h : what the works, the paper and the post have in common: a hand that takes hold of something wide, round things laid along points, lamps, a clock, a pen in the hand.
#pragma once
#include "CoreMinimal.h"
#include "FFBook.h"
#include "FFHands.h"
#include "FFHero.h"
#include "FFStage.h"
#include "Camera/CameraComponent.h"
#include "Components/PointLightComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/Canvas.h"
#include "Engine/StaticMesh.h"
#include "Engine/TextureRenderTarget2D.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "ProceduralMeshComponent.h"
#include "FFFigure.h"
#include "EngineUtils.h"
#include "Components/SpotLightComponent.h"
#include "Components/SkyLightComponent.h"
#include "Components/DirectionalLightComponent.h"
#include "Components/LocalLightComponent.h"

namespace FFShop { namespace {
double Shot0 = 0; [[maybe_unused]] void Mark(AFFStage* S, const TCHAR* N) { if (!N) { Shot0 = S->T; return; } if (Shot0 > 0) UE_LOG(LogTemp, Display, TEXT("541| mark %s %.2f"), N, S->T - Shot0); } // for the sound: the second of the shot in which it happens; without a name the shot begins
[[maybe_unused]] void Sizes(AFFStage* S) { if (FParse::Param(FCommandLine::Get(), TEXT("FFSizes"))) S->After(1.2f, [S] { GEngine->Exec(S->GetWorld(), TEXT("rhi.DumpResourceMemory 60 all")); }); } // what fills the graphics chip's memory, into the log
[[maybe_unused]] void Tune(AFFStage* S, const TCHAR* Life, int32 I, float V, float Pan = 0) { S->Sfx(*FString::Printf(TEXT("tune_%s_%d"), Life, I % 5 + 1), V, Pan); } // each right thing the hands do sounds the next of the tune's five notes (Notes/lives-names.md)
double Soft(double u) { return FFHand::Soft(u); } // one movement: quick to start, long soft end
double MJ(double u) { u = FMath::Clamp(u, 0., 1.); return u * u * u * (10 - 15 * u + 6 * u * u); }
double Sm(double a, double b, double x) { x = FMath::Clamp((x - a) / (b - a), 0., 1.); return x * x * (3 - 2 * x); }
float To(float A, float B, float K, float Dt) { return FMath::Lerp(A, B, 1 - FMath::Exp(-K * Dt)); }
FVector P3(double X, double Y, double Z) { return FFSpace::P(X, Y, Z); }

// ---- a hand that takes hold of something as wide as a palm (what is small goes through FFHands.h): least jerk, in an arc, open widest at two thirds, shut on the thing; it stays on it while the thing moves
struct FPalm
{
	TFunction<void(FVector&, FVector&, FVector&)> Want; FVector P, F, N, P0, F0, N0; float Curl = .3f, C0 = .3f, C1 = .5f, T = 0, L = 1, Arc = 5; bool bOn = false, bAway = false; TWeakObjectPtr<AFFFigure> Mine; float Worst = 0, Told = 0;
	static void Rest(int32 Sd, FVector& P, FVector& F, FVector& N) { P = FVector(24, Sd ? 25 : -25, -60); F = FVector(.85f, Sd ? -.2f : .2f, .1f); N = FVector(0, Sd ? -.6f : .6f, -.8f); }
	void Go(int32 Sd, TFunction<void(FVector&, FVector&, FVector&)> W, float Shut, float Sec = .8f, float High = 5) { if (!bOn) { Rest(Sd, P, F, N); Curl = .3f; } bOn = true; bAway = false; Want = MoveTemp(W); P0 = P; F0 = F; N0 = N; C0 = Curl; C1 = Shut; T = 0; L = Sec * 1.5f; Arc = High * .5f; } // after Sec it is 95 hundredths of the way there, and settles
	void Away(float Sec = .65f) { if (!bOn || bAway) return; bAway = true; Want = nullptr; P0 = P; F0 = F; N0 = N; C0 = Curl; C1 = .3f; T = 0; L = Sec * 1.5f; Arc = 1; }
	void Tick(AFFStage* S, int32 Sd, float Dt)
	{
		if (!bOn) return; T += Dt; const FTransform Ln = S->Me->Cam->GetComponentTransform(); const double u = FMath::Min(1.f, T / L), s = Soft(u), s1 = s, Up = 4 * s * (1 - s); FVector p, f, n; if (Want) { Want(p, f, n); p = Ln.InverseTransformPosition(p); f = Ln.InverseTransformVectorNoScale(f); n = Ln.InverseTransformVectorNoScale(n); } else Rest(Sd, p, f, n);
		P = FMath::Lerp(P0, p, s) + FVector(0, 0, Arc * Up); F = FMath::Lerp(F0, f, T > L * 1.1f ? 1. : s1).GetSafeNormal(); N = FMath::Lerp(N0, n, T > L * 1.1f ? 1. : s1).GetSafeNormal(); Curl = FMath::Lerp(C0, C1, float(s));
		if (bAway && u >= 1) { S->Ungrip(Sd); bOn = bAway = false; return; } S->Grip(Sd, Ln.TransformPosition(P), Ln.TransformVectorNoScale(F), Ln.TransformVectorNoScale(N), Curl, false, 60);
		// In a film's log: how far the hand really turns from its forearm. The limit itself, 28 degrees, is in the arm (AFFFigure, "a wrist does not fold"): one more of it here turned the hand where the elbow should have given, and the sleeve lay over the card (12-29, 9:13 PM)
		static const bool bTell = FCString::Strifind(FCommandLine::Get(), TEXT("-FFShort=")) != nullptr; if (!bTell || T < L) return; if (!Mine.IsValid() && S->Me->Rig) for (USceneComponent* X : S->Me->Rig->GetAttachChildren()) if (AFFFigure* A = X ? Cast<AFFFigure>(X->GetOwner()) : nullptr; A && A->bHeld) { Mine = A; break; }
		if (UFFAnim* An = Mine.IsValid() ? Mine->Anim : nullptr; An && An->Limb[Sd].Num() > 9) { auto At_ = [&](int32 k) { return Mine->Body->GetSocketLocation(An->Limb[Sd][k]); }; const FVector Wr = At_(2), Hd = ((At_(6) + At_(9) + At_(12) + At_(15)) / 4 - Wr).GetSafeNormal(); Worst = FMath::Max(Worst, float(FMath::RadiansToDegrees(FMath::Acos(FMath::Clamp((Wr - At_(1)).GetSafeNormal() | Hd, -1., 1.))))); Told += Dt; if (Told > .5f) { UE_LOG(LogTemp, Display, TEXT("541| wrist %d: %.0f degrees at most"), Sd, Worst); Told = Worst = 0; } }
	}
};

UProceduralMeshComponent* Mesh(AFFStage* S, USceneComponent* On, const TArray<FVector>& V, const TArray<int32>& I, const TArray<FVector>& N, const TArray<FVector2D>& U, const TArray<FProcMeshTangent>& Tg, UMaterialInterface* M)
{ UProceduralMeshComponent* Q = NewObject<UProceduralMeshComponent>(S); Q->SetMobility(EComponentMobility::Movable); Q->SetupAttachment(On ? On : S->GetRootComponent()); Q->SetCollisionEnabled(ECollisionEnabled::NoCollision); Q->RegisterComponent(); Q->CreateMeshSection(0, V, I, N, U, TArray<FColor>(), Tg, false); Q->SetMaterial(0, M); S->Keep.Add(Q); return Q; }
// something round, laid along these points
UProceduralMeshComponent* Pipe(AFFStage* S, USceneComponent* On, const TArray<FVector>& P, double Rad, UMaterialInterface* M, int32 Sg = 8, double Ply = 0)
{
	TArray<FVector> V, N; TArray<int32> I; TArray<FVector2D> U; TArray<FProcMeshTangent> Tg; FVector Sd(1, 0, 0); for (int32 i = 0; i < P.Num(); i++) { const FVector G = (P[FMath::Min(i + 1, P.Num() - 1)] - P[FMath::Max(i - 1, 0)]).GetSafeNormal(); FVector A = Sd - G * (Sd | G); if (A.SizeSquared() < 1e-4) A = FVector::CrossProduct(G, FVector(0, 1, 0)); A.Normalize(); Sd = A; const FVector B = FVector::CrossProduct(G, A); for (int32 k = 0; k <= Sg; k++) { const double a = 2 * PI * k / Sg; const FVector R = A * FMath::Cos(a) + B * FMath::Sin(a); V.Add(P[i] + R * Rad * (1 + Ply * FMath::Sin(3 * a + i * .8))); N.Add(R); U.Add(FVector2D(double(k) / Sg, i * .1)); Tg.Add(FProcMeshTangent(G, false)); } }
	for (int32 i = 0; i + 1 < P.Num(); i++) for (int32 k = 0; k < Sg; k++) { const int32 a = i * (Sg + 1) + k, b = a + Sg + 1; I.Append({a, a + 1, b, a, b, a + 1, a + 1, b + 1, b, a + 1, b, b + 1}); } return Mesh(S, On, V, I, N, U, Tg, M);
}
UMaterialInterface* Stuff(const TCHAR* N) { return LoadObject<UMaterialInterface>(nullptr, *FString::Printf(TEXT("/Game/Look/Set/%s.%s"), N, N), nullptr, LOAD_Quiet | LOAD_NoWarn); }
UMaterialInterface* Plain(AFFStage* S, FLinearColor Col, float Rough, float Metal = 0) { return FFBook::Block(S, nullptr, FVector(.1), FVector(0, 0, -900), Col, Rough, FRotator::ZeroRotator, Metal)->GetMaterial(0); }
UMaterialInstanceDynamic* Shine(AFFStage* S, FLinearColor Col, float Bright) { UMaterialInstanceDynamic* I = UMaterialInstanceDynamic::Create(S->Look(TEXT("M_Glow")), S); I->SetVectorParameterValue(TEXT("Colour"), Col); I->SetScalarParameterValue(TEXT("Bright"), Bright); S->Keep.Add(I); return I; }
UPointLightComponent* Light(AFFStage* S, USceneComponent* On, FVector At, FLinearColor Col, float Cd, float Far, float Src = 5, bool bShade = false) { UPointLightComponent* L = NewObject<UPointLightComponent>(S); L->SetupAttachment(On ? On : S->GetRootComponent()); L->SetMobility(EComponentMobility::Movable); L->SetIntensityUnits(ELightUnits::Candelas); L->SetIntensity(Cd); L->SetLightColor(Col); L->SetAttenuationRadius(Far); L->SetSourceRadius(Src); L->SetCastShadows(bShade); L->SetSpecularScale(.4f); L->SetVolumetricScatteringIntensity(0); L->RegisterComponent(); L->SetRelativeLocation(At); S->Keep.Add(L); return L; }
void Between(UStaticMeshComponent* R, FVector A, FVector B, double Cm) { const FVector D = B - A; R->SetWorldTransform(FTransform(FQuat::FindBetweenNormals(FVector::UpVector, D.GetSafeNormal()), (A + B) / 2, FVector(Cm, Cm, FMath::Max(.1, D.Size())) / 100)); } // a rod from one place to another
const FLinearColor Black_(.030f, .031f, .033f), Steel(.36f, .36f, .37f), Brass(.52f, .34f, .10f), Oak(.20f, .125f, .065f), Green(.045f, .075f, .055f);
// a lamp under a shade: what it does not shine on stays dark
[[maybe_unused]] USpotLightComponent* Cone(AFFStage* S, USceneComponent* On, FVector At, FVector Down, FLinearColor Col, float Cd, float Far, float Half = 50, float Core = 14, float Src = 5, bool bShade = true) { USpotLightComponent* L = NewObject<USpotLightComponent>(S); L->SetupAttachment(On ? On : S->GetRootComponent()); L->SetMobility(EComponentMobility::Movable); L->SetIntensityUnits(ELightUnits::Candelas); L->SetIntensity(Cd); L->SetLightColor(Col); L->SetAttenuationRadius(Far); L->SetOuterConeAngle(Half); L->SetInnerConeAngle(Core); L->SetSourceRadius(Src); L->SetCastShadows(bShade); L->SetSpecularScale(.5f); L->SetVolumetricScatteringIntensity(.5f); L->RegisterComponent(); L->SetRelativeLocationAndRotation(At, FRotationMatrix::MakeFromX(Down.GetSafeNormal()).Rotator()); S->Keep.Add(L); return L; }
[[maybe_unused]] USpotLightComponent* Hangs(AFFStage* S, FVector At, double Cord, float Cd, float Half = 54, float Far = 620) // enamel, green outside; a bulb; a cord up into the dark
{
	static const FLinearColor Warm(1, .60f, .27f); auto Turn_ = [S, At](std::initializer_list<FVector2D> Pr, UMaterialInterface* M) { const TArray<FVector2D> P(Pr); TArray<FVector> V, N; TArray<int32> I; TArray<FVector2D> U; TArray<FProcMeshTangent> Tg; constexpr int32 A = 32; for (int32 j_ = 0; j_ < P.Num(); j_++) { const FVector2D D = (P[FMath::Min(j_ + 1, P.Num() - 1)] - P[FMath::Max(0, j_ - 1)]).GetSafeNormal(); for (int32 k = 0; k <= A; k++) { const double a = k * 2 * PI / A; const FVector R(FMath::Cos(a), FMath::Sin(a), 0); V.Add(R * P[j_].X + FVector(0, 0, P[j_].Y)); N.Add(R * -D.Y + FVector(0, 0, D.X)); U.Add(FVector2D(double(k) / A * 3, j_ * .2)); Tg.Add(FProcMeshTangent(1, 0, 0)); } } for (int32 j_ = 0; j_ + 1 < P.Num(); j_++) for (int32 k = 0; k < A; k++) { const int32 a = j_ * (A + 1) + k, b = a + A + 1; I.Append({a, b, a + 1, a + 1, b, b + 1, a, a + 1, b, a + 1, b + 1, b}); } UProceduralMeshComponent* Q = Mesh(S, nullptr, V, I, N, U, Tg, M); Q->SetWorldLocation(At); Q->SetCastShadow(false); };
	Turn_({{2.2, 13}, {4, 12.5}, {5, 9}, {13, 5}, {19, 0}, {19.4, -.8}}, Plain(S, FLinearColor(.012f, .030f, .020f), .25f, .2f)); Turn_({{18.6, -.6}, {12.6, 4.2}, {4.4, 8.4}, {1, 9}}, Shine(S, FLinearColor(1, .62f, .30f), 1.6f)); UStaticMeshComponent* B = FFBook::Rod(S, nullptr, 6, 6, At + FVector(0, 0, 2), Black_); B->SetStaticMesh(LoadObject<UStaticMesh>(nullptr, TEXT("/Engine/BasicShapes/Sphere.Sphere"))); B->SetMaterial(0, Shine(S, FLinearColor(1, .70f, .38f), 34)); B->SetCastShadow(false); FFBook::Rod(S, nullptr, .9, Cord, At + FVector(0, 0, 13 + Cord / 2), Black_)->SetCastShadow(false); return Cone(S, nullptr, At + FVector(0, 0, -1), FVector(0, 0, -1), Warm, Cd, Far, Half, 16, 5);
}
[[maybe_unused]] void Dusk(AFFStage* S, float Lamps, float Sky) // the place's own lamps, turned down before mine are lit
{
	int32 N = 0; for (TActorIterator<AActor> I(S->GetWorld()); I; ++I) { if (*I == S || I->IsA<APawn>()) continue; TArray<ULocalLightComponent*> L; I->GetComponents(L); for (ULocalLightComponent* Q : L) { Q->SetIntensity(Q->Intensity * Lamps); N++; } if (USkyLightComponent* K = I->FindComponentByClass<USkyLightComponent>()) K->SetIntensity(K->Intensity * Sky); if (UDirectionalLightComponent* D = I->FindComponentByClass<UDirectionalLightComponent>()) D->SetIntensity(D->Intensity * Lamps); } UE_LOG(LogTemp, Display, TEXT("541| dusk: %d of the place's lamps at %.2f"), N, Lamps);
}

// a clock: x comes out of its face, z is up; nothing on it but strokes
struct FDial { USceneComponent *J = nullptr, *Hr = nullptr, *Mn = nullptr; void Says(float Mins) { Hr->SetRelativeRotation(FQuat(FVector::XAxisVector, Mins / 60 * PI / 6)); Mn->SetRelativeRotation(FQuat(FVector::XAxisVector, FMath::Fmod(Mins, 60.f) * PI / 30)); } };
FDial Dial(AFFStage* S, FVector At, float Yaw, double R)
{
	FDial C; USceneComponent* J = C.J = FFBook::Joint(S, nullptr, At); J->SetRelativeRotation(FRotator(0, Yaw, 0)); const double q = R / 39; UTextureRenderTarget2D* Tx = FFBook::Blank(S, 512, 512); FFBook::Draw(S, Tx, [](UCanvas* V, FVector2D Z) { FFBook::Fill(V, 0, 0, Z.X, Z.Y, FLinearColor(.66f, .61f, .49f, 1)); for (int32 i = 0; i < 60; i++) { const double a = i * PI / 30; for (double r = i % 5 ? 226 : 196; r < 240; r += 3) FFBook::Dot(V, 256 + r * FMath::Sin(a), 256 - r * FMath::Cos(a), i % 5 ? 3 : 7, FLinearColor(.02f, .016f, .014f, 1)); } });
	UStaticMeshComponent* D = FFBook::Rod(S, J, 84 * q, 8, FVector::ZeroVector, Black_, .5f, .5f); D->SetRelativeRotation(FRotator(90, 0, 0)); TArray<FVector> V, N; TArray<int32> I; TArray<FVector2D> U; TArray<FProcMeshTangent> Tg; V.Add(FVector(5, 0, 0)); N.Add(FVector(1, 0, 0)); U.Add(FVector2D(.5, .5)); Tg.Add(FProcMeshTangent(0, 1, 0)); for (int32 i = 0; i <= 48; i++) { const double a = i * 2 * PI / 48; V.Add(FVector(5, -R * FMath::Sin(a), R * FMath::Cos(a))); N.Add(FVector(1, 0, 0)); U.Add(FVector2D(.5 + .5 * FMath::Sin(a), .5 - .5 * FMath::Cos(a))); Tg.Add(FProcMeshTangent(0, 1, 0)); if (i) I.Append({0, i, i + 1, 0, i + 1, i}); } Mesh(S, J, V, I, N, U, Tg, FFBook::Skin(S, Tx, .6f));
	C.Hr = FFBook::Joint(S, J, FVector(6, 0, 0)); FFBook::Block(S, C.Hr, FVector(1, 4.4 * q, 26 * q), FVector(0, 0, 9 * q), Black_, .6f); C.Mn = FFBook::Joint(S, J, FVector(7.4, 0, 0)); FFBook::Block(S, C.Mn, FVector(1, 2.8 * q, 40 * q), FVector(0, 0, 14 * q), Black_, .6f); return C;
}

// a pen in his right hand (FFHands.h does the fingers): Want is where the nib has to be
const FVector PenLean = FVector(.36, .30, .88).GetSafeNormal(); // back over the hand, between thumb and forefinger
struct FPen
{
	FFHand H; FVector Want = FVector::ZeroVector, Nib = FVector::ZeroVector; UStaticMeshComponent* Pen = nullptr; bool bOn = false, bGoes = false; float Yaw = 0; // Yaw: which way he sits, in degrees; nought looks to -z
	FVector Lean() const { return PenLean.RotateAngleAxis(Yaw, FVector::UpVector); }
	void Comes(FVector To) { H.bCalm = true; bOn = true; bGoes = false; Want = To; H.bPen = true; H.bHolds = true; H.Side = 1; Nib = To + FVector(21, 30, 8).RotateAngleAxis(Yaw, FVector::UpVector); H.Here(Nib + Lean() * 3.4); H.Go(To + Lean() * 3.4); if (Pen) Pen->SetVisibility(true); }
	void Goes() { bGoes = true; Want = Nib + FVector(20, 34, 9).RotateAngleAxis(Yaw, FVector::UpVector); H.Go(Want + Lean() * 3.4); }
	bool There() const { return bOn && !bGoes && H.Left() <= 0; }
	void Tick(AFFStage* S, FVector Shoulder, float Dt) { if (!bOn) return; const FVector Up_ = Lean() * 3.4, To_ = Want + Up_; H.Shoulder = Shoulder; if (!bGoes && FVector::Dist(H.Tip, To_) < 1.8 && H.Left() <= 0) H.Tip = H.Goal = FMath::Lerp(H.Tip, To_, 1 - FMath::Exp(-Dt * 30)); else if (!H.Goal.Equals(To_, .02)) H.Go(To_); H.Tick(S, Dt); Nib = H.Tip - Up_; if (Pen) Pen->SetWorldLocationAndRotation(Nib - Lean() * (Pen->GetStaticMesh() ? Pen->GetStaticMesh()->GetBoundingBox().Min.Z : 0), FRotationMatrix::MakeFromZ(Lean()).ToQuat()); /* its lowest point is the nib; taken for its middle it stood 6.5 cm up its own length, beside the fingers (till 12-29, 8:15 PM) */ if (bGoes && H.Left() <= 0) { bOn = false; if (Pen) Pen->SetVisibility(false); S->Ungrip(1); } }
};
} }
