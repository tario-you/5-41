#pragma once
#include "CoreMinimal.h"

// The ground, as numbers. The same sums that shaped the mud, so a boot lands where the mud is. Metres: x right, z towards the tents
namespace FFLand
{
	inline double Lerp(double A, double B, double T) { return A + (B - A) * T; }
	inline double Clamp(double V, double A = 0, double B = 1) { return V < A ? A : V > B ? B : V; }
	inline double Step(double A, double B, double X) { X = Clamp((X - A) / (B - A)); return X * X * (3 - 2 * X); }
	inline double Noise(double X, double Y)
	{
		auto H = [](double I, double J) { const double S = FMath::Sin(I * 127.1 + J * 311.7) * 43758.5453; return S - FMath::Floor(S); };
		const double I = FMath::Floor(X), J = FMath::Floor(Y), U = X - I, V = Y - J, A = U * U * (3 - 2 * U), B = V * V * (3 - 2 * V); return Lerp(Lerp(H(I, J), H(I + 1, J), A), Lerp(H(I, J + 1), H(I + 1, J + 1), A), B);
	}
	inline double Fbm(double X, double Y, int32 O) { double S = 0, A = .5; for (int32 i = 0; i < O; i++) { S += A * Noise(X, Y); X = X * 2.03 + 17.1; Y = Y * 2.03 + 9.7; A *= .5; } return S; }
	// the same dice, rolled in the same order
	struct FDice { uint32 S; explicit FDice(uint32 In) : S(In) {} double operator()() { S += 0x6D2B79F5u; uint32 T = (S ^ (S >> 15)) * (1u | S); T = (T + (T ^ (T >> 7)) * (61u | T)) ^ T; return double(T ^ (T >> 14)) / 4294967296.0; } };
	struct FHole { double X, Z, R, D; };
	inline const TArray<FHole>& Holes()
	{
		static const TArray<FHole> H = [] { TArray<FHole> O; FDice R(541); for (int32 i = 0; i < 74; i++) { const double X = R() * 84 - 42, Z = -7 - R() * 84, A = R(), B = R(), D = R(); O.Add({X, Z, 1.7 + A * B * 4.2, .5 + D * 1.15}); } O.Add({-3.6, -30, 3.4, 1.4}); O.Add({2.6, -52, 3.9, 1.5}); O.Add({-5.4, -73, 3.4, 1.35}); O.Add({6, -22, 2.8, 1.2}); return O; }(); return H;
	}
	inline double Field(double X, double Z)
	{
		double H = (Fbm(X * .075 + 3, Z * .075 + 9, 4) - .5) * 1.5 + .05; for (const FHole& C : Holes()) { const double Q = FMath::Sqrt((X - C.X) * (X - C.X) + (Z - C.Z) * (Z - C.Z)) / C.R; if (Q < 1.6) H += Q < 1 ? -C.D * (1 - Q * Q) : C.D * .3 * FMath::Sin((Q - 1) / .6 * UE_DOUBLE_PI); }
		return Lerp(H, .22, FMath::Max(Step(-5, -.6, Z), Step(-90, -96.5, Z)));
	}
	// the same field as it is seen, with the torn lips and thrown earth field.py gave it: up to 80 cm beside the sums above, and boots, bodies and rifles went under there (12-28, 8:40 PM). A table (Content/Data/ground.bin, made by Tools/place/seen.py; read in FFFigure.cpp); without it, the sums. field.py itself goes on starting from Field
	inline double (*Seen)(double X, double Z) = nullptr;
	inline double Camp(double X, double Z) { return .25 + (Fbm(X * .13 + 40, Z * .13 + 7, 3) - .5) * .42 * Step(3, 9, Z) * Step(2.4, 5, FMath::Sqrt(X * X + (Z - 64) * (Z - 64))); }
	inline FTransform Lie(const FVector& O, const FQuat& Yaw, const FVector& Rest, float K, TFunctionRef<double(double, double)> G, double D = .55)
	{
		const FTransform A(Yaw, O); if (K <= 0) return A; const FVector C = O + Yaw.RotateVector(FVector(Rest.X, Rest.Y, 0)); const double X = C.X / 100, Z = C.Y / 100, HX = FMath::Clamp(G(X + D, Z) - G(X - D, Z), -D, D), HZ = FMath::Clamp(G(X, Z + D) - G(X, Z - D), -D, D);
		const FQuat Q = FQuat::FindBetweenNormals(FVector::UpVector, FVector(-HX, -HZ, 2 * D).GetSafeNormal()) * Yaw; const FTransform B(Q, FVector(C.X, C.Y, G(X, Z) * 100) - Q.RotateVector(FVector(Rest.X, Rest.Y, 0))); if (K >= 1) return B; FTransform M; M.Blend(A, B, K); return M;
	}
	// from the tents, down into our own trench (field.py cut0: 2.10 deep, boards on its floor), up and across, and down into theirs
	static constexpr double Floor0 = -1.97;
	inline double Run(double X, double Z)
	{
		if (Z > 2.56) return Camp(X, Z) + (Z < 61 && FMath::Abs(X) < .8 ? .03 : 0);
		if (Z > .10) return Floor0;
		if (Z > -97.8) return Seen ? Seen(X, Z) : Field(X, Z);
		return Z > -100.5 ? (X > -5.18 && X < -1.46 && Z < -98.62 ? Lerp(-1.8, 0, Clamp((-98.62 - Z) / 1.84)) : -1.8) : 0;
	}
}
