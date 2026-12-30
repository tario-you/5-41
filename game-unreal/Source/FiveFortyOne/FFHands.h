// FFHands.h : how a hand goes somewhere, takes a thing, carries it and lets it go. One for every life (Tario, 12-29, 5:32 PM: the hands move unnaturally).
// Before, a hand was drawn to its goal by a share a second: at full speed from the first moment, one angle, one fist. Now: least jerk from wherever it is and however fast (Flash and Hogan 1985), in an arc,
// the fingers widest at two thirds of the way and closing on the thing, thumb against first and middle finger, the wrist turning on the way and dragged a little behind; the time from the distance (Fitts).
//	FFHand H; H.Here(P);                  the hand is at P (the point between thumb and fingers), in centimetres of the world
//	H.Go(P, Wide);                        it goes to P and closes on something Wide cm thick (0: takes nothing, stays half open)
//	co_await C.Sleep(H.Left());           until it is there          H.Drop()  opens
//	H.Tick(Stage, Dt);                    every picture; H.Tip is where the thing it holds has to be
#pragma once
#include "CoreMinimal.h"
#include "FFStage.h"

struct FFHand
{
	FVector Tip = FVector::ZeroVector, V = FVector::ZeroVector, A = FVector::ZeroVector, Goal = FVector::ZeroVector; // where it is, how fast, and what the arm still means to do about it
	FVector Shoulder = FVector::ZeroVector; // where the shoulder is, in the world: the arm comes from there and the hand turns with it
	int32 Side = 1; float Gap = 3, Wide = 0, Thin = .84f; bool bHolds = false, bPen = false; // the pads of thumb and fingers, this far apart; what it means to take; how much of the sleeve is seen
	bool bCalm = false; /* one movement, then still: quick to start, long soft end, 1.2 to 2.2 s, everything from the same moment, no sway (Tario, 12-29, 7:40 PM: "nobody moves like that") */ float Dip = .30f, Roll = .80f, Slow = 1; // the fingers point this far down, the palm this far to the inside (radians); 1 a calm hand, 1.4 a tired one
	void Here(FVector P) { Tip = Base = Goal = P; V = A = FVector::ZeroVector; L = 0; T = 0; }
	// Lift: how high the arc goes; below nought: as the way asks. Sec: below nought: as the distance asks
	void Go(FVector P, float Wide_ = 0, float Lift = -1, float Sec = -1)
	{
		const FVector D = P - Tip; const double Way = D.Size(); if (Way < .02 && L <= 0) { Goal = P; Wide = Wide_; return; } L = (Sec > 0 ? Sec : FMath::Clamp(.36 + .115 * FMath::Log2(1 + Way / 1.6), .32, 1.15)) * Slow; if (bCalm) L = FMath::Clamp(L * 1.6f, 1.2f, 2.2f); T = 0; Goal = P; Wide = Wide_; Gap0 = Gap; Up = Lift >= 0 ? Lift : FMath::Clamp(FVector2D(D).Size() * .17, 0., 4.5);
		const double q = L; C0 = Tip; C1 = V; C2 = A / 2; C3 = (D * 20 - V * 12 * q - A * 3 * q * q) / (2 * q * q * q); C4 = (D * -30 + V * 16 * q + A * 3 * q * q) / (2 * q * q * q * q); C5 = (D * 12 - V * 6 * q - A * q * q) / (2 * q * q * q * q * q);
	}
	void Take() { bHolds = true; } void Drop() { bHolds = false; Open = .16f; Wide = 0; }
	// a spring that comes to rest without swinging, reckoned exactly, so that no picture is too long for it. Step by step it flew apart below fifteen pictures a second, and the arm lay the wrong way round over the board (12-29, 9:19 PM)
	static void Springs(float& X, float& Xv, float W, float K, float Dt) { const float a = X - W, b = Xv + K * a, e = FMath::Exp(-K * Dt); X = W + (a + b * Dt) * e; Xv = (b - K * (a + b * Dt)) * e; }
	static double Soft(double u) { const double k = 1 - FMath::Clamp(u, 0., 1.); return 1 - k * k * k * k * (1 + 4 * (1 - k)); } // nought to one: fastest at a quarter of the way
	float Left() const { return FMath::Max(0.f, L * (bCalm ? .85f : 1.f) - T); } // (calm: the last seventh of the time is two thousandths of the way)
	float Long() const { return L; }
	void Tick(AFFStage* S, float Dt)
	{
		Age += Dt; const float U = L > 0 ? FMath::Min(1.f, T / L) : 1;
		if (L > 0 && bCalm) { T = FMath::Min(L, T + Dt); const double u = T / L, q = Soft(u), k = 1 - u; Tip = FMath::Lerp(C0, Goal, q) + C1 * T * k * k * k + FVector(0, 0, Up * 4 * q * (1 - q)); if (T >= L) { L = 0; Tip = Goal; } V = A = FVector::ZeroVector; }
		else if (L > 0)
		{
			T = FMath::Min(L, T + Dt); const double t = T, u = T / L, b = 64 * u * u * u * (1 - u) * (1 - u) * (1 - u), b1 = 192 * u * u * (1 - u) * (1 - u) * (1 - 2 * u) / L, b2 = 384 * u * (1 - u) * (1 - 5 * u + 5 * u * u) / (L * L); const FVector Z(0, 0, Up);
			Tip = C0 + (C1 + (C2 + (C3 + (C4 + C5 * t) * t) * t) * t) * t + Z * b; V = C1 + (C2 * 2 + (C3 * 3 + (C4 * 4 + C5 * 5 * t) * t) * t) * t + Z * b1; A = C2 * 2 + (C3 * 6 + (C4 * 12 + C5 * 20 * t) * t) * t + Z * b2; if (T >= L) { L = 0; Tip = Goal; V = A = FVector::ZeroVector; }
		}
		// the fingers: a little loose on the way, widest at two thirds, shut on it when it is there
		const float Rest = bPen ? .75f : 2.6f; float G; if (bHolds) G = Wide; else if (Open > 0) { Open = FMath::Max(0.f, Open - Dt); G = FMath::Min(Gap + Dt * 14, Rest + .6f); } else if (Wide > 0) { const float Peak = FMath::Max(Wide + 2.6f, 3.4f), a = FMath::SmoothStep(0.f, .66f, U), c = FMath::SmoothStep(.62f, 1.f, U); G = FMath::Lerp(FMath::Lerp(Gap0, Peak, a), Wide, c); } else G = Rest + .35f * FMath::Sin(Age * .9f); if (bCalm) G = bHolds ? Wide : FMath::Lerp(Gap0, Wide > 0 ? Wide : Rest, float(Soft(U)));
		Gap = FMath::Lerp(Gap, G, 1 - FMath::Exp(-26 * Dt));
		// the wrist: flat on the way, steeper over the thing; it drags behind, and is never quite still
		const float Dp0 = Dp, DpV0 = DpV, Rl0 = Rl, RlV0 = RlV, Yw0 = Yw, YwV0 = YwV; FVector Vs = Lag += (V - Lag) * (1 - FMath::Exp(-11 * Dt)); const float Near = (Wide > 0 || bHolds) ? FMath::SmoothStep(.35f, 1.f, U) : .25f; auto To = [Dt](float& X, float& Xv, float W) { Springs(X, Xv, W, 13, Dt); };
		To(Dp, DpV, (bPen ? .62f : FMath::Lerp(Dip, Dip + .18f, Near)) + .03f * FMath::Sin(Age * 1.3f) + float(Vs.Z) * .004f); To(Rl, RlV, (bPen ? 1.05f : FMath::Lerp(Roll + .22f, Roll, Near)) + .03f * FMath::Sin(Age * .83f + 2)); To(Yw, YwV, (bPen ? .22f : .30f) + float(FVector::DotProduct(Vs, FVector(1, 0, 0))) * .0045f + .025f * FMath::Sin(Age * .61f + 1));
		if (bCalm) { Vs = Lag = FVector::ZeroVector; auto Rests = [Dt](float& X, float& Xv, float W) { Springs(X, Xv, W, 4.5f, Dt); }; Dp = Dp0; DpV = DpV0; Rl = Rl0; RlV = RlV0; Yw = Yw0; YwV = YwV0; Rests(Dp, DpV, bPen ? .62f : Dip + (Wide > 0 || bHolds ? .18f : .04f) /* flat, and the fingers reach down: before, the whole hand hung from the wrist */); Rests(Rl, RlV, bPen ? 1.05f : Roll); Rests(Yw, YwV, bPen ? .22f : .30f); }
		Base = bPen ? Base + (Tip - Base) * (1 - FMath::Exp(-5 * Dt)) : Tip; FVector Off = (Tip - Base).GetClampedToMaxSize(1.3); Base = Tip - Off; // writing, the fingers go first and the hand comes after
		const FVector From = Shoulder - Base, Fl = FVector(-From.X, -From.Y, 0).GetSafeNormal(), Ah = Fl.RotateAngleAxis(FMath::RadiansToDegrees(Yw) * (Side ? -1 : 1), FVector::UpVector), F = (Ah * FMath::Cos(Dp) - FVector::UpVector * FMath::Sin(Dp)).GetSafeNormal(), Dn = (-FVector::UpVector + F * (F.Z)).GetSafeNormal(); FVector In = FVector::CrossProduct(FVector::UpVector, Ah) * (Side ? -1 : 1); const FVector N = (Dn * FMath::Cos(Rl) + In * FMath::Sin(Rl)).GetSafeNormal(); // the palm: down, and to the inside
		const FVector Breath(0, 0, (bCalm ? .02 : .05) * FMath::Sin(Age * 1.5)); S->Pinch(Side, Base + (bHolds ? FVector::ZeroVector : Breath), F, N, Gap, From.GetSafeNormal(), Thin, Off);
	}
private:
	FVector Base = FVector::ZeroVector, Lag = FVector::ZeroVector, C0, C1, C2, C3, C4, C5; float T = 0, L = 0, Up = 0, Gap0 = 3, Open = 0, Age = 0, Dp = .62f, DpV = 0, Rl = 1, RlV = 0, Yw = .3f, YwV = 0;
};
