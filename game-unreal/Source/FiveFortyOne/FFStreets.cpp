// The town and the fields, as far as anybody is about in them: who walks where, what is driven, which lamp stands at which corner, whose field ends where. None of it counts for anything: the numbers are FFRealm's
#include "FFCountry.h"
#include "FFStage.h"
#include "Async/ParallelFor.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Engine/Texture2D.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "ProceduralMeshComponent.h"
#include "TextureResource.h"

using namespace Realm; static constexpr double TL = FFFCountry::TL; static constexpr int32 HF = N / 2;
static double Ss(double A, double B, double V) { const double K = FMath::Clamp((V - A) / (B - A), 0., 1.); return K * K * (3 - 2 * K); }
static uint32 Mix(uint32 A) { A ^= A >> 16; A *= 0x7feb352dU; A ^= A >> 15; A *= 0x846ca68bU; return A ^ A >> 16; }
static double Lot(uint32 A) { return Mix(A) / 4294967296.; }
static void Fill(UInstancedStaticMeshComponent* I, const TArray<FTransform>& X) { if (!I) return; I->ClearInstances(); if (X.Num()) I->AddInstances(X, false, true); }
static float Facing(const FVector2D& D) { return FMath::RadiansToDegrees(FMath::Atan2(-D.X, D.Y)); } // everything is made looking along +y

// ---------------------------------------------------------------- streets: a crossing every four tiles, counted from the ministry
bool FFFCountry::Free(int32 Tx_, int32 Ty) const { if (!Realm::FCountry::Ok(Tx_, Ty)) return false; const int32 I = Realm::FCountry::I(Tx_, Ty); return !S.Occ[I] && S.T[I] != 1 && S.T[I] != 2 && S.T[I] != 5; }
bool FFFCountry::Way(int32 I, int32 J, int32 Dx, int32 Dy) const { const int32 Tx_ = 26 + I * 4, Ty = 26 + J * 4; if (FMath::Max(FMath::Abs(I + Dx), FMath::Abs(J + Dy)) * 4 > TownR + 1.5) return false; for (int32 K = 0; K <= 4; K++) if (!Free(Tx_ + Dx * K, Ty + Dy * K)) return false; return true; }
FVector2D FFFCountry::Corner(const FWalk& W) const { return W.bCart ? FVector2D(W.I * 4 - .5, W.J * 4 - .5) + FVector2D(-W.Dy, W.Dx) * .15 : FVector2D(W.I * 4 - .5 + W.Sx * (.43 + W.Own), W.J * 4 - .5 + W.Sy * (.43 + W.Own)); }
void FFFCountry::Onward(FWalk& W, FRandomStream& R) const
{
	static const int32 Ex[] = {1, 0, -1, 0}, Ey[] = {0, 1, 0, -1}; float Sum = 0, Wt[4] = {};
	for (int32 K = 0; K < 4; K++) { const int32 Dot = Ex[K] * W.Dx + Ey[K] * W.Dy; const bool bCross = !W.bCart && (Ex[K] ? Ex[K] != W.Sx : Ey[K] != W.Sy); if (!bCross && (!Way(W.I, W.J, Ex[K], Ey[K]) || (W.bCart && (Ex[K] ? !W.J : !W.I)))) continue; Wt[K] = Dot > 0 ? 6 : Dot < 0 ? (W.bCart ? .01f : .2f) : bCross ? 1.f : 2.f; Sum += Wt[K]; }
	if (Sum <= 0) { W.bLost = true; return; } float Q = R.FRand() * Sum; int32 K = 0; while (K < 3 && (Q -= Wt[K]) > 0) K++; while (Wt[K] <= 0) K = (K + 3) % 4;
	if (W.bCart) { W.Via = Corner(W) + FVector2D(-Ey[K], Ex[K]) * (Ex[K] * W.Dx + Ey[K] * W.Dy == 0 ? .15 : 0); W.bVia = true; W.Dx = Ex[K]; W.Dy = Ey[K]; W.I += Ex[K]; W.J += Ey[K]; return; }
	const bool bCross = Ex[K] ? Ex[K] != W.Sx : Ey[K] != W.Sy; W.Dx = Ex[K]; W.Dy = Ey[K]; if (Ex[K]) { W.I += bCross ? 0 : Ex[K]; W.Sx = bCross ? Ex[K] : -Ex[K]; } else { W.J += bCross ? 0 : Ey[K]; W.Sy = bCross ? Ey[K] : -Ey[K]; }
}
void FFFCountry::Peopled(FRandomStream& R) // after every change to what stands there
{
	TArray<FTransform> L; const int32 M = FMath::Min(5, int32((TownR + 1.5) / 4)); TArray<FIntPoint> Cs; for (int32 I = -M; I <= M; I++) for (int32 J = -M; J <= M; J++) if (Free(26 + I * 4, 26 + J * 4)) { if (Way(I, J, 1, 0) || Way(I, J, -1, 0) || Way(I, J, 0, 1) || Way(I, J, 0, -1)) Cs.Add(FIntPoint(I, J)); for (int32 Q = 0; Q < 4; Q++) { const double Px = I * 4 - .5 + (Q & 1 ? .37 : -.37), Py = J * 4 - .5 + (Q & 2 ? .37 : -.37); if (!S.bAsh || Lot(I * 91 + J * 7 + Q) < .3) L.Add(FTransform(FRotator(S.bAsh ? Lot(I * 5 + J + Q) * 30 : 0, Q * 90, 0), FVector(Px, Py, 0) * TL)); } }
	Fill(Lamps.Get(), L); if (!Cs.Num()) { Walks.Reset(); return; } auto Set = [&](FWalk& W) { const FIntPoint C = Cs[R.RandRange(0, Cs.Num() - 1)]; W.I = C.X; W.J = C.Y; W.Sx = R.FRand() < .5f ? 1 : -1; W.Sy = R.FRand() < .5f ? 1 : -1; W.Dx = R.FRand() < .5f ? 1 : -1; W.Dy = 0; W.bLost = false; W.bVia = false; W.P = Corner(W); Onward(W, R); if (!W.bLost && !W.bVia) W.P = FMath::Lerp(W.P, Corner(W), R.FRand()); };
	const int32 Want = S.bAsh ? 40 : int32(FMath::Clamp(S.Pop / 38000 * 250, 0., 270.)), Carts = S.bAsh ? 0 : FMath::Min(16, Cs.Num() / 2); int32 Np = 0, Nc = 0; for (int32 I = Walks.Num() - 1; I >= 0; I--) { int32& Nn = Walks[I].bCart ? Nc : Np; if (++Nn > (Walks[I].bCart ? Carts : Want)) { Nn--; Walks.RemoveAt(I); } }
	while (Np < Want) { Np++; FWalk W; static const int8 Of[] = {0, 1, 2, 5, 0, 1, 5, 4, 3, 1, 0, 2, 5, 3, 0, 1}; W.Kind = Of[R.RandRange(0, 15)]; W.V = R.FRandRange(.17f, .27f) * (W.Kind == 4 ? 1.25f : 1.f); W.Own = R.FRandRange(-.055f, .085f); W.Ph = R.FRand() * 6; W.Tint = R.FRandRange(.65f, 1.35f); W.When = R.FRand(); Set(W); if (!W.bLost) Walks.Add(W); }
	while (Nc < Carts) { Nc++; FWalk W; W.bCart = true; W.Kind = 6 + (Nc * 7 % 5 == 0 ? 2 : Nc % 3 == 1 ? 1 : 0); W.V = W.Kind == 8 ? .75f : W.Kind == 7 ? .20f : .30f; W.Tint = R.FRandRange(.75f, 1.2f); W.When = R.FRand(); Set(W); if (!W.bLost) Walks.Add(W); }
	for (FWalk& W : Walks) if (!Way(W.I, W.J, -W.Dx, -W.Dy) && !Free(26 + W.I * 4, 26 + W.J * 4)) Set(W); // somebody built on their way
	Rail.Reset(); static const int32 Ex[] = {1, 0, -1, 0}, Ey[] = {0, 1, 0, -1}; for (int32 K = 0; K < 4; K++) { int32 A = 4; while (A < 6 && !Free(26 + Ex[K] * A, 26 + Ey[K] * A)) A++; int32 B = A; while (B <= TownR + 2 && Free(26 + Ex[K] * B, 26 + Ey[K] * B) && !S.At[Realm::FCountry::I(26 + Ex[K] * B, 26 + Ey[K] * B)]) B++; if (B - A >= 5 && !S.bAsh) Rail.Add(FVector4(Ex[K], Ey[K], A + .4, B - 1.4)); }
}
void FFFCountry::Stroll(float Dt, double H, FRandomStream& R)
{
	const double Go = Dt * (Speed <= 0 ? 0 : Speed <= 1 ? 1 : Speed <= 2 ? 1.6 : 2.4) * (S.Strike ? .35 : 1), About = FMath::Clamp(.10 + .75 * Ss(5, 6.5, H) * (1 - Ss(19, 22.5, H)) + .30 * FMath::Exp(-FMath::Square((H - 6.8) / .8)) + .30 * FMath::Exp(-FMath::Square((H - 18) / 1.)), 0., 1.); TArray<FTransform> Xs[10]; TArray<float> Ds[10];
	auto Put = [&](int32 Kd, const FVector2D& P, float Yaw, float Ph, float Tint, float Sz = 1) { const FTransform T(FRotator(0, Yaw, 0), FVector(P.X * TL, P.Y * TL, 3.5), FVector(Sz)); Xs[Kd].Add(T); const float A = FMath::DegreesToRadians(Yaw); Ds[Kd].Append({Ph, -FMath::Sin(A), FMath::Cos(A), Tint}); };
	for (FWalk& W : Walks)
	{
		if (W.bLost || W.When > About) continue; double Left = W.V * Go; for (int32 Q = 0; Q < 4 && Left > 0; Q++) { const FVector2D To = W.bVia ? W.Via : Corner(W), V = To - W.P; const double L = V.Size(); if (L <= Left + 1e-4) { W.P = To; Left -= L; if (W.bVia) W.bVia = false; else Onward(W, R); if (W.bLost) break; continue; } const FVector2D N2 = V / L; W.Dir = L > .02 ? FMath::Lerp(W.Dir, N2, 1 - FMath::Exp(-Go * (W.bCart ? 3.5 : 9))).GetSafeNormal() : W.Dir; W.P += N2 * Left; Left = 0; }
		if (Go > 0) W.Ph = FMath::Fmod(W.Ph + float(W.V * Go * TL / (W.Kind == 6 ? 120 : 62) * 6.2832), 6.2832f * 64) ; Put(W.Kind, W.P, Facing(W.Dir), W.Ph, W.Tint, W.bCart ? 1 : .94f + .12f * W.When);
	}
	// a queue: from the ministry's gate along its railings, and nobody remembers for what
	if (H > 5.5 && H < 20 && !S.bAsh) { constexpr int32 Num = 34; const double T = Clock / 9., Step = FMath::FloorToDouble(T) + Ss(.72, 1, FMath::Frac(T)); for (int32 I = 0; I < Num; I++) { const double Q = FMath::Fmod(I - Step + 1e6 * Num, double(Num)); const uint32 Hs = I * 977 + 5; const FVector2D P(-.72 + Q * .105 + Lot(Hs + 3) * .03, 1.09 + (Lot(Hs) - .5) * .06); if (!Free(FMath::FloorToInt32(P.X + HF), 28)) continue; const bool bMoves = FMath::Frac(T) > .72; Put(int32(Lot(Hs + 1) * 5.99) == 3 ? 1 : int32(Lot(Hs + 1) * 5.99), P, 90 + float(Lot(Hs + 2) - .5) * 50, bMoves ? float(Clock * 8 + I) : 0, .65f + .6f * float(Lot(Hs + 4))); } }
	if (!S.bAsh) for (int32 I = 0; I < 4; I++) Put(3, FVector2D(-1 + (I < 2 ? -1 : 1) * (I % 2 ? .62 : 1.02), I % 2 ? .955 : 1.03), I < 2 ? 4.f : -5.f, 0, .9f); // who guards it
	for (int32 I = 0; I < Rail.Num() && I < 3; I++) { const FVector4& Q = Rail[I]; const double L = Q.W - Q.Z, T = FMath::Fmod(Clock * .55 + I * 7, 2 * (L + 3)), A = T < L + 3 ? FMath::Clamp(T - 1.5, 0., L) : L - FMath::Clamp(T - L - 4.5, 0., L), V = Q.Z + L * Ss(0, 1, A / L); const bool bBack = T >= L + 3; Put(9, FVector2D(Q.X * V - .5, Q.Y * V - .5), Facing(FVector2D(Q.X, Q.Y) * (bBack ? -1 : 1)), 0, 1); }
	static const FTransform None(FQuat::Identity, FVector(0, 0, -9000), FVector(.0001)); for (int32 K = 0; K < 10; K++) if (UInstancedStaticMeshComponent* I = Crowd[K].Get()) { const int32 Num = Xs[K].Num(); if (I->GetInstanceCount() < Num) { TArray<FTransform> More; More.Init(None, Num + 12 - I->GetInstanceCount()); I->AddInstances(More, false, true); } while (Xs[K].Num() < I->GetInstanceCount()) { Xs[K].Add(None); Ds[K].Append({0, 0, 1, 1}); } for (int32 Q = 0; Q < Xs[K].Num(); Q++) I->SetCustomData(Q, MakeArrayView(Ds[K].GetData() + Q * 4, 4), false); if (Xs[K].Num()) I->BatchUpdateInstancesTransforms(0, Xs[K], true, false, true); }
}

// ---------------------------------------------------------------- fields: the land cut in two, and each half again, until a farmer can plough what is left before dinner. The lines are a little crooked, like the farmers
static FVector2D Bent(const FVector2D& P) { const double U = P.X * .978 + P.Y * .208, V = P.Y * .978 - P.X * .208; return {U + .75 * FMath::Sin(V * .11 + 1.7) + .20 * FMath::Sin(V * .47 + U * .13), V + .80 * FMath::Sin(U * .09 + .4) + .18 * FMath::Sin(U * .39 + V * .17 + 2)}; }
static FVector2D Straight(const FVector2D& Q) { FVector2D P(Q.X * .978 - Q.Y * .208, Q.Y * .978 + Q.X * .208); for (int32 I = 0; I < 9; I++) { const FVector2D E = Q - Bent(P); P += FVector2D(E.X * .978 - E.Y * .208, E.Y * .978 + E.X * .208) * .9; } return P; }
void FFFCountry::Fields()
{
	constexpr int32 G = 281, Sz = 1024; if (FC.Num() != G * G) return; struct FCut { FBox2D B; int32 A = -1, C = -1; bool bX = false; double At = 0; }; static TArray<FCut> Tree; static uint32 Of = 0;
	if (!Tree.Num() || Of != uint32(S.Seed) + 1) { Of = uint32(S.Seed) + 1; Tree.Reset(); Tree.Add({FBox2D(FVector2D(-90, -100), FVector2D(90, 80))}); for (int32 I = 0; I < Tree.Num() && Tree.Num() < 4000; I++) { const FBox2D B = Tree[I].B; const FVector2D L = B.GetSize(); const double Big = 26 + 44 * Lot(I * 3 + Of); if (L.X * L.Y < Big) continue; const bool bX = L.X > L.Y * (.8 + .5 * Lot(I * 3 + 1 + Of)); const double At_ = bX ? B.Min.X + L.X * (.34 + .32 * Lot(I * 3 + 2 + Of)) : B.Min.Y + L.Y * (.34 + .32 * Lot(I * 3 + 2 + Of)); FCut P, Q; P.B = Q.B = B; if (bX) P.B.Max.X = Q.B.Min.X = At_; else P.B.Max.Y = Q.B.Min.Y = At_; Tree[I].bX = bX; Tree[I].At = At_; Tree[I].A = Tree.Num(); Tree[I].C = Tree.Num() + 1; Tree.Add(P); Tree.Add(Q); } }
	auto Leaf = [](const FVector2D& Q) { int32 I = 0; while (Tree[I].A >= 0) I = (Tree[I].bX ? Q.X : Q.Y) < Tree[I].At ? Tree[I].A : Tree[I].C; return I; }; auto Kind = [this](int32 I) { const double V = Lot(I * 13 + Of); return V < .20 ? 0 : V < .38 ? 1 : V < .55 ? 2 : V < .72 ? 3 : V < .84 ? 4 : V < .93 ? 5 : 6; };
	TArray<float> Good_; Good_.SetNumUninitialized(G * G); ParallelFor(G, [&](int32 J) { for (int32 I = 0; I < G; I++) { const int32 Q = J * G + I; const double Up_ = FP[Q].Z / TL; Good_[Q] = float((1 - FMath::Min(1., FC[Q].A / 255. * 2.2)) * (1 - FMath::Min(1., FC[Q].B / 255. * 3)) * (1 - FMath::Min(1., (F1[Q].X + F1[Q].Y + F2[Q].X + F2[Q].Y) * 3)) * (1 - Ss(.5, 1.6, Up_)) * (Up_ > -.05 ? 1 : 0)); } });
	auto At_ = [&](const TFunctionRef<double(int32)>& F, double Px, double Py) { const double A = FMath::Clamp((Px + 70) * 2, 0., G - 1.001), B = FMath::Clamp((Py + 80) * 2, 0., G - 1.001); const int32 I = int32(A), J = int32(B); const double a = A - I, b = B - J; return (F(J * G + I) * (1 - a) + F(J * G + I + 1) * a) * (1 - b) + (F((J + 1) * G + I) * (1 - a) + F((J + 1) * G + I + 1) * a) * b; }; auto Good2 = [&](double Px, double Py) { return At_([&](int32 Q) { return double(Good_[Q]); }, Px, Py); };
	if (!FieldT.IsValid()) { UTexture2D* T = UTexture2D::CreateTransient(Sz, Sz, PF_B8G8R8A8); T->SRGB = false; T->Filter = TF_Bilinear; T->AddressX = T->AddressY = TA_Clamp; T->NeverStream = true; FieldT = T; On->Keep.Add(T); }
	if (UTexture2D* T = FieldT.Get()) { FColor* Px = static_cast<FColor*>(T->GetPlatformData()->Mips[0].BulkData.Lock(LOCK_READ_WRITE)); ParallelFor(Sz, [&](int32 J) { for (int32 I = 0; I < Sz; I++) { const FVector2D P((I + .5) / Sz * 140 - 70, (J + .5) / Sz * 140 - 80), Q = Bent(P); const int32 F = Leaf(Q); const FBox2D& B = Tree[F].B; const double E = FMath::Min(FMath::Min(Q.X - B.Min.X, B.Max.X - Q.X), FMath::Min(Q.Y - B.Min.Y, B.Max.Y - Q.Y)); const double An = (B.GetSize().X > B.GetSize().Y ? -.21 : PI / 2 - .21) + (Lot(F * 5 + 2) - .5) * .12; Px[J * Sz + I] = FColor(uint8(Kind(F) * 32 + int32(Lot(F * 7 + 1) * 31)), uint8(FMath::Clamp(E / 2 * 255, 0., 255.)), uint8(FMath::Frac(An / PI + 2) * 255), uint8(Good2(P.X, P.Y) * 255)); } }); T->GetPlatformData()->Mips[0].BulkData.Unlock(); T->UpdateResource(); if (UProceduralMeshComponent* Pm = Field.Get()) { UMaterialInstanceDynamic* Dm = ::Cast<UMaterialInstanceDynamic>(Pm->GetMaterial(0)); if (!Dm) { Dm = Pm->CreateDynamicMaterialInstance(0); On->Keep.Add(Dm); } if (Dm) Dm->SetTextureParameterValue(TEXT("Fields"), T); } }
	TArray<FTransform> Es[7]; if (!S.bAsh) for (int32 F = 0; F < Tree.Num(); F++)
	{
		if (Tree[F].A >= 0) continue; const FBox2D& B = Tree[F].B; if (Kind(F) == 4 || Kind(F) == 2) for (int32 I = 0; I < 6; I++) { const FVector2D Q = B.Min + B.GetSize() * FVector2D(.2 + .6 * Lot(F * 31 + I), .2 + .6 * Lot(F * 37 + I)), P = Straight(Q); if (Lot(F * 41 + I) < .6 && Stands(P.X, P.Y) && Good2(P.X, P.Y) > .8) Es[5].Add(FTransform(FRotator(0, I * 77, 0), FVector(P.X, P.Y, 0) * TL + FVector(0, 0, Rise(P.X, P.Y)), FVector(.8 + .4 * Lot(F + I)))); }
		for (int32 Sd = 0; Sd < 2; Sd++)
		{
			const double L = Sd ? B.GetSize().X : B.GetSize().Y, How = Lot(F * 17 + Sd + Of); if (How > .84) continue; const int32 Num = int32(L / .53), Gate = int32(Lot(F * 19 + Sd) * Num); for (int32 I = 0; I < Num && Es[0].Num() + Es[1].Num() + Es[2].Num() + Es[3].Num() < 2200; I++) { const double V = (I + .5) * L / Num; const FVector2D Q = Sd ? FVector2D(B.Min.X + V, B.Min.Y) : FVector2D(B.Min.X, B.Min.Y + V), P = Straight(Q), P2 = Straight(Q + (Sd ? FVector2D(.1, 0) : FVector2D(0, .1))), Al = (P2 - P).GetSafeNormal(); const uint32 Hs = F * 1009 + I * 7 + Sd; if (Lot(Hs) < .05 || !Stands(P.X, P.Y) || Good2(P.X, P.Y) < .55) continue; const int32 K = I == Gate ? 6 : How > .66 ? 3 : Lot(Hs + 1) < .10 ? 2 : int32(Lot(Hs + 2) * 2); Es[K].Add(FTransform(FRotator(0, FMath::RadiansToDegrees(FMath::Atan2(Al.Y, Al.X)) + (K < 3 && Lot(Hs + 3) < .5 ? 180 : 0), 0), FVector(P.X, P.Y, 0) * TL + FVector(0, 0, Rise(P.X, P.Y) - 2), FVector(1, 1, K < 3 ? .8 + .5 * Lot(Hs + 4) : 1))); if (K < 3 && Lot(Hs + 5) < .035) Es[4].Add(FTransform(FRotator(0, Lot(Hs + 6) * 360, 0), FVector(P.X, P.Y, 0) * TL + FVector(0, 0, Rise(P.X, P.Y) - 3), FVector(.7 + .5 * Lot(Hs + 7)))); }
		}
	}
	if (!S.bAsh) for (int32 I = 0; I < 20; I++) { const double U = (I % 5) * 1.32 - 3.62; const FVector2D P = I < 5 ? FVector2D(-3.62, U + .3) : I < 10 ? FVector2D(2.55, U + .3) : I < 15 ? FVector2D(U + .4, -3.62) : FVector2D(-1 + (I % 2 ? -1 : 1) * (I < 17 ? 1.35 : I < 19 ? 2.35 : 9), 2.35); if (Free(FMath::FloorToInt32(P.X + HF), FMath::FloorToInt32(P.Y + HF))) Es[4].Add(FTransform(FRotator(0, I * 73, 0), FVector(P.X, P.Y, 0) * TL, FVector(.60 + .14 * Lot(I * 3 + 1)))); } // planes round the ministry
	for (int32 K = 0; K < 7; K++) Fill(Edges[K].Get(), Es[K]); UE_LOG(LogTemp, Display, TEXT("541| fields: %d hedges, %d walls, %d trees, %d stacks, %d gates"), Es[0].Num() + Es[1].Num() + Es[2].Num(), Es[3].Num(), Es[4].Num(), Es[5].Num(), Es[6].Num());
}
double FFFCountry::Rise(double Px, double Py) const { double Gi, V; return FMath::Abs(Px) < HF && FMath::Abs(Py) < HF ? 0 : Height(Px, Py, Gi, V) * TL; }
bool FFFCountry::Stands(double Px, double Py) const // is there room for a hedge
{
	if (FMath::Abs(Px + .5) < .42 || FMath::Abs(Py + .5) < .42) return false; if (FMath::Max(FMath::Abs(Px + .5), FMath::Abs(Py + .5)) < TownR + 1.6) return false; const int32 X_ = FMath::FloorToInt32(Px + HF), Y = FMath::FloorToInt32(Py + HF); if (!Realm::FCountry::Ok(X_, Y)) return Px < 24; for (int32 A = -1; A < 2; A++) for (int32 B = -1; B < 2; B++) if (Realm::FCountry::Ok(X_ + A, Y + B) && (S.Occ[Realm::FCountry::I(X_ + A, Y + B)] || (!A && !B && S.At[Realm::FCountry::I(X_, Y)]))) return false; return true;
}
