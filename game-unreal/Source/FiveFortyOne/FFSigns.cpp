// FFSigns.cpp : the thread, the paper (movie/short/story.md, 5). A long table, two flags. The sheet on it reads the same from both ends. He signs; his chair is drawn back, six servants turn the table round, he is pushed in again and signs the same sheet for the others.
// The room looks at the clock and not at him, but for one, and that one has blue wool on his sleeve. He brings something small, wound in it.
// -FFShort=v1 (with -FFPath=Paper, map Senate): the film's picture, from above.
#include "EngineUtils.h"
#include "FFLives.h"
#include "FFShop.h"
#include "FFFigure.h"
#include "Components/SkeletalMeshComponent.h"
#include "Misc/CommandLine.h"
#include "Misc/Parse.h"

void FFStraight(AFFStage* S); using namespace FFShop;

namespace
{
constexpr double PZ = -1.3, Lx = 1.75, Lz = .56, Top = .775, Sit = .92; // the table's middle, half its length and half its width, how high it is, how far from its middle he sits
constexpr int32 Pw = 880, Ph = 1240; constexpr double Cw = 40, Ch = 62; // the sheet: points, centimetres
struct FServant { AFFFigure* F = nullptr; double X = 0, Z = 0; float On = 0; };
struct FRoom
{
	AFFStage* S = nullptr; USceneComponent *Table = nullptr, *Chair = nullptr, *Gift = nullptr, *Lid = nullptr, *Cuff = nullptr; float Th = 0, Back = 0, Mins = 337.4f, T = 0, Look = 0; FServant V[6]; AFFFigure *Blue = nullptr, *Signs = nullptr, *Pull[2] = {}; TArray<AFFFigure*> Seats; FDial Clock; FPen Pen; FPalm L, Rg; UTextureRenderTarget2D* Sheet = nullptr; FFBook::FHand Sig; int32 Drawn = 0, Side = 0; float Done = 0, Hold = 0, Thread = 0; bool bTurns = false, bAsk = false, bGift = false, bFilm = false, bNear = false; UMaterialInterface* Wool = nullptr; TArray<UProceduralMeshComponent*> Wound; UProceduralMeshComponent* End = nullptr; UStaticMeshComponent* Card = nullptr;
	double Mid() const { return PZ + Sit + Back * 2.35; } // where he sits
};
TSharedPtr<FRoom> Rm;

FVector OnSheet(const FRoom& K, FVector2D Px) { return K.Table->GetComponentTransform().TransformPosition(FVector((Px.X / Pw - .5) * Cw, (Px.Y / Ph - .5) * Ch, Top * 100 + .25)); }
FVector2D Flip(FVector2D P, int32 Side) { return Side ? FVector2D(Pw - P.X, Ph - P.Y) : P; }
FFBook::FHand Signature() // a name nobody can read
{
	FFBook::FHand H; auto Add = [&H](TFunctionRef<FVector2D(double)> F, int32 N, bool bNew) { for (int32 i = 0; i <= N; i++) { const FVector2D P = F(double(i) / N); H.At.Add(FVector3f(P.X, P.Y, bNew && !i ? 1 : 0)); } };
	Add([](double u) { return FVector2D(268 + 70 * FMath::Sin(u * PI * 1.1) + 30 * u, 1052 - 118 * FMath::Sin(u * PI * .92) + 26 * u); }, 40, true); Add([](double u) { return FVector2D(300 + 205 * u + 15 * FMath::Sin(u * 2 * PI * 5.5), 1078 - (26 - 12 * u) * FMath::Cos(u * 2 * PI * 5.5) - 8 * u); }, 150, false); Add([](double u) { return FVector2D(505 + 62 * u, 1056 - 90 * FMath::Sin(u * PI) + 30 * u); }, 30, false); Add([](double u) { return FVector2D(567 - 330 * u + 18 * FMath::Sin(u * PI), 1086 + 34 * FMath::Sin(u * PI) + 14 * u); }, 44, false); return H;
}
void Half(UCanvas* V, int32 Side) // one half of what is on it; the other is the same, turned round
{
	const FLinearColor Ink(.020f, .017f, .018f, .92f), Line(.12f, .09f, .06f, .8f); FRandomStream Q(17); auto Fill = [&](double X, double Y, double A, double B, FLinearColor C) { const FVector2D P = Flip(FVector2D(X, Y), Side); FFBook::Fill(V, Side ? P.X - A : P.X, Side ? P.Y - B : P.Y, A, B, C); };
	for (int32 r = 0; r < 5; r++) { double X = 120; const double Y = 742 + r * 46; while (X < (r == 4 ? 560 : 760)) { const double W = Q.FRandRange(26, 92); for (double x = 0; x < W; x += 2) { const double y = Y + 9 * FMath::Sin((X + x) * .33 + r) * FMath::Sin((X + x) * .071 + r * 2) + 5 * FMath::Sin((X + x) * .57); Fill(X + x, y, 3, 4.5, Ink); } X += W + 16; } } Fill(200, 1112, 470, 3, Line);
	for (int32 a = 0; a < 900; a++) { const double A = a * 2 * PI / 900, R = 46 + 4 * FMath::Sin(A * 5) + 3 * FMath::Sin(A * 9); const FVector2D P = Flip(FVector2D(742 + FMath::Cos(A) * R * .5, 1084 + FMath::Sin(A) * R * .5), Side); FFBook::Dot(V, P.X, P.Y, R * .52, Side ? FLinearColor(.020f, .018f, .020f, 1) : FLinearColor(.36f, .018f, .014f, 1)); }
}
UTextureRenderTarget2D* Paper(AFFStage* S)
{
	UTextureRenderTarget2D* T = FFBook::Blank(S, Pw, Ph); FFBook::Draw(S, T, [](UCanvas* V, FVector2D Z) { FRandomStream Q(3); FFBook::Fill(V, 0, 0, Z.X, Z.Y, FLinearColor(.70f, .64f, .51f, 1)); for (int32 i = 0; i < 700; i++) { const double g = Q.FRandRange(.84, 1.04); FFBook::Fill(V, Q.FRand() * Z.X, Q.FRand() * Z.Y, Q.FRandRange(2, 20), Q.FRandRange(1, 5), FLinearColor(.68f * g, .61f * g, .48f * g, .22f)); } Half(V, 0); Half(V, 1); const FLinearColor Sep(.16f, .085f, .035f, .9f); for (double x = 90; x < Z.X - 90; x += 2) { const double y = Z.Y / 2 + 13 * FMath::Sin((x - Z.X / 2) * .019); FFBook::Fill(V, x, y - 13, 3, 3, Sep); FFBook::Fill(V, x, y + 11, 3, 3, Sep); FFBook::Fill(V, x, y - 10, 3, 21, FLinearColor(.20f, .28f, .30f, .55f)); } }); return T;
}
void Inks(FRoom& K, float Q) { const int32 Now = int32(Q * (K.Sig.Num() - 1)); if (Now > K.Drawn) { const int32 A = K.Drawn, Sd = K.Side; FFBook::FHand H = K.Sig; if (Sd) for (FVector3f& P : H.At) { P.X = Pw - P.X; P.Y = Ph - P.Y; } FFBook::Draw(K.S, K.Sheet, [&](UCanvas* V, FVector2D) { FFBook::Ink(V, H, FVector2D::ZeroVector, A, Now, FLinearColor(.012f, .016f, .060f, 1), 7.5f); }); K.Drawn = Now; } K.Pen.Want = OnSheet(K, Flip(FVector2D(K.Sig.At[Now].X, K.Sig.At[Now].Y), K.Side)); }

void Rooms(FRoom& K)
{
	AFFStage* S = K.S; USceneComponent* J = K.Table = FFBook::Joint(S, nullptr, P3(0, 0, PZ)); const FLinearColor Wood(.075f, .032f, .016f), Gilt(.55f, .36f, .11f), Baize(.022f, .060f, .040f);
	FFBook::Block(S, J, FVector(Lx * 200, Lz * 200, 5), FVector(0, 0, Top * 100 - 2.6), Wood, .22f); FFBook::Block(S, J, FVector(Lx * 200 - 14, Lz * 200 - 14, .4), FVector(0, 0, Top * 100 - .02), Baize, .97f); FFBook::Block(S, J, FVector(Lx * 200 - 16, Lz * 200 - 16, 9), FVector(0, 0, Top * 100 - 9.6), Wood, .3f); for (int32 s : {-1, 1}) { FFBook::Block(S, J, FVector(Lx * 200 + 1, 1.2, 2.2), FVector(0, s * (Lz * 100 + .2), Top * 100 - 2.6), Gilt, .3f, FRotator::ZeroRotator, .9f); FFBook::Block(S, J, FVector(1.2, Lz * 200 + 1, 2.2), FVector(s * (Lx * 100 + .2), 0, Top * 100 - 2.6), Gilt, .3f, FRotator::ZeroRotator, .9f); } FFBook::Rod(S, J, 46, 62, FVector(0, 0, 35), Wood, .3f); FFBook::Rod(S, J, 118, 7, FVector(0, 0, 3.6), Wood, .3f); FFBook::Rod(S, J, 70, 4, FVector(0, 0, 60), Gilt, .3f, .9f);
	// the flags: each lies over its own end, and stands there on a staff
	for (int32 Sd : {0, 1}) { const double s = Sd ? 1 : -1; UMaterialInterface* Fl = FFBook::Skin(S, FFFlag(S, Sd), .95f); UStaticMeshComponent* C = FFBook::Sheet(S, J, FVector2D(Lz * 200 - 8, 84), Fl); C->SetRelativeLocationAndRotation(FVector(s * (Lx * 100 - 46), 0, Top * 100 + .24), FRotator(0, s * 90, 0)); for (int32 e : {-1, 1}) if (e * s < 0) FFBook::Block(S, J, FVector(85.5, 18.2, .14), FVector(s * (Lx * 100 - 46), e * (Lz * 100 - 4 - 8.6), Top * 100 + .29), Baize, .97f); FFBook::Rod(S, J, 15, 3, FVector(s * (Lx * 100 - 104), -34, Top * 100 + 1.4), Gilt, .3f, .9f); FFBook::Rod(S, J, 1.4, 62, FVector(s * (Lx * 100 - 104), -34, Top * 100 + 31), Gilt, .3f, .9f); for (int32 b : {0, 1}) { UStaticMeshComponent* F = FFBook::Sheet(S, J, FVector2D(33, 22), Fl); F->SetRelativeLocationAndRotation(FVector(s * (Lx * 100 - 104) + 17.2, -34, Top * 100 + 50), FQuat(FVector::UpVector, b ? PI : 0) * FQuat(FVector::XAxisVector, -HALF_PI)); } }
	{ UStaticMeshComponent* C = FFBook::Block(S, J, FVector(9, 9, 5.4), FVector(33, -4, Top * 100 + 2.7), FLinearColor(.02f, .022f, .028f), .08f); FFBook::Block(S, J, FVector(4.4, 4.4, 1.6), FVector(33, -4, Top * 100 + 6), Gilt, .3f, FRotator::ZeroRotator, .9f); (void)C; }
	K.Sheet = Paper(S); UStaticMeshComponent* L = FFBook::Sheet(S, J, FVector2D(Cw, Ch), FFBook::Skin(S, K.Sheet, .8f)); L->SetRelativeLocation(FVector(0, 0, Top * 100 + .22)); K.Sig = Signature();
	// his chair
	J = K.Chair = FFBook::Joint(S, nullptr, P3(0, 0, K.Mid())); const FLinearColor Hide(.14f, .020f, .014f); FFBook::Block(S, J, FVector(54, 50, 9), FVector(0, 2, 45), Hide, .5f); FFBook::Block(S, J, FVector(54, 8, 66), FVector(0, 29, 84), Hide, .5f, FRotator(0, 0, -7)); FFBook::Block(S, J, FVector(60, 9, 6), FVector(0, 34, 119), Gilt, .3f, FRotator::ZeroRotator, .9f); for (int32 s : {-1, 1}) { FFBook::Block(S, J, FVector(5, 44, 5), FVector(s * 29, 3, 66), Wood, .3f); for (int32 q : {-1, 1}) FFBook::Block(S, J, FVector(5, 5, q > 0 ? 66 : 64), FVector(s * 27, 3 + q * 21, 32), Wood, .3f); }
	// what the clock says, over the door behind him; and the light over the table
	K.Clock = Dial(S, P3(0, 4.7, 13.55), -90, 92); Light(S, K.Clock.J, FVector(170, 0, 60), FLinearColor(1, .78f, .50f), 8, 520, 14); Cone(S, nullptr, P3(0, 6.3, PZ + .1), FVector(0, 0, -1), FLinearColor(1, .70f, .40f), 250, 1100, 23, 9, 9); Cone(S, nullptr, P3(0, 6.4, PZ - .6), FVector(0, 0, -1), FLinearColor(1, .62f, .34f), 15, 1200, 62, 20, 9, false);
	// six to turn it, two behind his chair, and the one
	static const FVector2D Spot[6] = {{-1.18, .86}, {1.18, .86}, {2.06, 0}, {1.18, -.86}, {-1.18, -.86}, {-2.06, 0}}; static const TCHAR* const Who[6] = {TEXT("clerk_Male_Adult_08"), TEXT("clerk_Business_Male_03"), TEXT("suit_Business_Male_02"), TEXT("clerk_Business_Male_06"), TEXT("suit_Male_Adult_03"), TEXT("clerk_Male_Adult_02")};
	for (int32 i = 0; i < 6; i++) { FServant& Q = K.V[i]; Q.X = Spot[i].X; Q.Z = Spot[i].Y; Q.F = S->Fig(Who[i], Q.X, PZ + Q.Z, 0, TEXT("idle")); Q.F->Tired = .5f; }
	for (int32 i : {0, 1}) { K.Pull[i] = S->Fig(i ? TEXT("clerk_Business_Male_06") : TEXT("clerk_Male_Adult_08"), i ? .30 : -.30, K.Mid() + .80, PI, TEXT("idle")); K.Pull[i]->Tired = .5f; }
	K.Blue = S->Fig(TEXT("clerk_Male_Adult_08"), 3.5, 2.6, 0, TEXT("idle"), false, TEXT("Blue")); K.Blue->Tired = .2f; K.Blue->LookAt = [S] { return S->Me->EyeAt(); }; K.Blue->bLook = true; K.Wool = Plain(S, FLinearColor(.03f, .20f, 1.0f), .97f); { TArray<FVector> P; for (int32 i = 0; i <= 18 * 4; i++) { const double a = i * 2 * PI / 18; P.Add(FVector(4.1 * FMath::Cos(a), 3.7 * FMath::Sin(a), i / 18. * .75)); } K.Cuff = Pipe(S, nullptr, P, .42, K.Wool, 6, .12); }
	// who sits there: they all see the clock behind him
	static const TCHAR *const Hes[] = {TEXT("suit_Male_Adult_03"), TEXT("suit_Business_Male_04"), TEXT("suit_Business_Male_01"), TEXT("suit_Business_Male_05"), TEXT("suit_Business_Male_07"), TEXT("suit_Medical_Male_03")}, *const Shes[] = {TEXT("granny_Female_Adult_13"), TEXT("lady_Business_Female_01"), TEXT("granny_Female_Adult_14"), TEXT("lady_Business_Female_03"), TEXT("clerk_Business_Female_04")}; FRandomStream Q(2015);
	for (int32 r = 0; r < 2; r++) for (int32 i = 1; i < 15; i++) { const double A = FMath::Lerp(-1.36, 1.36, (i + .5) / 16), Rad = r ? 7 : 5.2; AFFFigure* F = S->Fig((i + r) % 3 ? Hes[(i * 5 + r) % 6] : Shes[(i + r) % 5], FMath::Sin(A) * Rad, -FMath::Cos(A) * Rad, -A, TEXT("sit")); F->Y = (r ? .82 : .32) + .26 + Q.FRandRange(-.03f, .03f); F->Tired = Q.FRandRange(.3f, .9f); F->Size = Q.FRandRange(.96f, 1.03f); const double Ox = Q.FRandRange(-.5f, .5f); F->LookAt = [Ox] { return P3(Ox, 4.7, 13.5); }; F->bLook = true; TInlineComponentArray<UPrimitiveComponent*> Ms(F); for (UPrimitiveComponent* P : Ms) { P->SetVisibleInRayTracing(false); if (r) P->SetCastShadow(false); } K.Seats.Add(F); }
	// what he brings
	{ J = K.Gift = FFBook::Joint(S, nullptr, FVector(0, 0, -900)); const FLinearColor Pap(.33f, .22f, .115f); FFBook::Block(S, J, FVector(17, 11.5, 6.4), FVector(0, 0, 3.2), Pap, .9f); K.Lid = FFBook::Joint(S, J, FVector(0, -5.75, 6.4)); FFBook::Block(S, K.Lid, FVector(17.6, 12.1, 1), FVector(0, 6, .4), Pap * 1.08f, .9f); for (int32 i = 0; i < 9; i++) { TArray<FVector> P; const bool bX = i % 3 == 2; const double o = bX ? (i / 3 - 1) * 1.1 : (i % 3 ? 1 : -1) * (1.1 + i * .22); const FVector C(0, 0, 3.8); for (int32 k = 0; k <= 32; k++) { const double a = k * 2 * PI / 32, c = FMath::Cos(a), s = FMath::Sin(a), m = FMath::Max(FMath::Abs(c), FMath::Abs(s)), y = (bX ? 9.2 : 6.5) * c / FMath::Lerp(1., m, .86), z = 4.2 * s / FMath::Lerp(1., m, .86); P.Add(C + (bX ? FVector(y, o, z) : FVector(o, y, z))); } K.Wound.Add(Pipe(S, J, P, .36, K.Wool, 6, .12)); }
		UTextureRenderTarget2D* Tx = FFBook::Blank(S, 740, 520); FFBook::Draw(S, Tx, [](UCanvas* V, FVector2D Z) { FFBook::Fill(V, 0, 0, Z.X, Z.Y, FLinearColor(.62f, .55f, .42f, 1)); for (double k : {150., 122.}) for (int32 a = 0; a < 700; a++) { const double A = a * 2 * PI / 700; FFBook::Dot(V, Z.X / 2 + FMath::Cos(A) * k, Z.Y / 2 + FMath::Sin(A) * k, 4, FLinearColor(.36f, .030f, .024f, .85f)); } FFBook::Print(V, TEXT("5:41"), TEXT("Besley-Bold.ttf"), 66, Z.X / 2, Z.Y / 2 - 74, FLinearColor(.36f, .030f, .024f, .9f), .5f); }); K.Card = FFBook::Sheet(S, J, FVector2D(14.8, 10.4), FFBook::Skin(S, Tx)); K.Card->SetRelativeLocation(FVector(0, 0, 6.42)); K.Gift->SetVisibility(false, true); }
	K.Pen.Pen = S->Put(TEXT("pen")); { UMaterialInterface* Bk = Plain(S, FLinearColor(.006f, .006f, .007f), .72f); for (int32 i = 0; i < K.Pen.Pen->GetNumMaterials(); i++) K.Pen.Pen->SetMaterial(i, Bk); } /* black: a white one was not to be seen on the sheet */ K.Pen.Pen->SetVisibility(false);
}

FVector Dir_(double L, double U, double F) { return P3(-L, U, -F); } // his left, up, before him
void Step(FRoom& K, float Dt)
{
	AFFStage* S = K.S; AFFHero& M = *S->Me; K.T += Dt; K.Clock.Says(K.Mins); K.Table->SetRelativeRotation(FQuat(FVector::UpVector, K.Th)); K.Chair->SetWorldLocation(P3(0, 0, K.Mid()));
	for (int32 i = 0; i < 6; i++) { FServant& Q = K.V[i]; AFFFigure* F = Q.F; Q.On = To(Q.On, K.bTurns ? 1 : 0, 3.5f, Dt); const double Wx = F->X, Wz = F->Z, c = FMath::Cos(K.Th), s = FMath::Sin(K.Th), Out = 1 + .16 * (1 - Q.On), x = (Q.X * c - Q.Z * s) * Out, z = (Q.X * s + Q.Z * c) * Out; F->X = x; F->Z = PZ + z; const double L = FMath::Max(.01, FMath::Sqrt(x * x + z * z)); const FVector2D In(-x / L, -z / L), Go(-z / L, x / L), At_ = FMath::Lerp(In, Go * .92 + In * .4, double(Q.On)); F->Face(F->X + At_.X, F->Z + At_.Y, Q.On > .5f ? 0 : Dt * 3); F->Set(K.bTurns ? TEXT("walk") : TEXT("idle"), 6); if (K.bTurns && F->Anim) F->Anim->RB = FMath::Clamp(float(FMath::Sqrt(FMath::Square(F->X - Wx) + FMath::Square(F->Z - Wz))) / FMath::Max(Dt, .001f) / 1.6f, 0.f, 1.5f); // his legs go as fast as the floor goes by, and stop with the table
		if (Q.On > .35f) { const FTransform Tb = K.Table->GetComponentTransform(); for (int32 h : {0, 1}) { const double Ex = FMath::Clamp(Q.X * .84, -Lx + .05, Lx - .05), Ez = FMath::Clamp(Q.Z * .84, -Lz + .05, Lz - .05), Sp = h ? .17 : -.17; const bool bEnd = FMath::Abs(Q.X) > 1.5; const FVector Lc(bEnd ? Ex : Ex + Sp * (Q.Z > 0 ? 1 : -1), bEnd ? Sp * (Q.X > 0 ? -1 : 1) : Ez, Top + .012); const FVector P = Tb.TransformPosition(Lc * 100), Fw = P3(In.X, -.12, In.Y).GetSafeNormal(); F->Reach(h, P, Fw, FVector(0, 0, -1), .25f, false, 14); } } else F->Let();
		F->bLook = true; if (!F->LookAt) F->LookAt = [] { return P3(0, .5, PZ); }; } // what they turn round, and so their heads are still while they go
	{ for (int32 i : {0, 1}) { AFFFigure* F = K.Pull[i]; const double s = i ? 1 : -1; F->X = s * .30; F->Z = K.Mid() + .80; F->Face(F->X, F->Z - 1); for (int32 h : {0, 1}) F->Reach(h, P3(s * .19 + (h ? .10 : -.10), 1.205, K.Mid() + .335), P3(0, -.35, -1).GetSafeNormal(), FVector(0, 0, -1), .45f, false, 16); F->bLook = true; if (!F->LookAt) F->LookAt = [&K] { return P3(0, .9, K.Mid() - 1.6); }; } } // two behind his chair
	{ const FVector H = K.Blue->Body->GetSocketLocation(K.Blue->Bone(TEXT("RHand"))), E = K.Blue->Body->GetSocketLocation(K.Blue->Bone(TEXT("RForeArm"))), D = (E - H).GetSafeNormal(); K.Cuff->SetWorldLocationAndRotation(H + D * 5.5, FRotationMatrix::MakeFromZ(D).ToQuat()); }
	if (K.bFilm) return;
	M.X = 0; M.Z = K.Mid() - .16; const FVector E = M.EyeAt(); K.Pen.Tick(S, E + P3(.23, -.30, .06), Dt); K.L.Tick(S, 0, Dt); if (!K.Pen.bOn) K.Rg.Tick(S, 1, Dt);
}
FFBeat Turns(FRoom* Kp) // the chair back, the table round, the chair in
{
	FRoom& K = *Kp; AFFStage* S = K.S; S->Sfx(TEXT("wood"), .5f); S->Go(1.8f, [&K](float U) { K.Back = Soft(U); }); co_await S->C.Sleep(.62f); K.bTurns = true; Mark(S, TEXT("v1 turn")); S->Sfx(TEXT("l5_table_turned"), .6f, 0, .35f); S->Sfx(TEXT("tune_l5_roll"), .5f, 0, .35f); S->Sfx(TEXT("squeak"), .3f); co_await S->C.Sleep(.35f); const float A = K.Th; S->Go(3.8f, [&K, A](float U) { const double k = 1 - U; K.Th = A + PI * (1 - k * k * k * (1 + 3 * U)); }); co_await S->C.Sleep(3.4f); S->Sfx(TEXT("thud"), .4f); co_await S->C.Sleep(.42f); K.bTurns = false; K.Th = A + PI; S->Go(1.8f, [&K](float U) { K.Back = 1 - Soft(U); }); S->Sfx(TEXT("wood"), .4f); co_await S->C.Sleep(1.3f); K.Side = 1 - K.Side; K.Drawn = 0;
}
// holding does it: the pen comes, goes along the line, and leaves
FFBeat Writes_(FRoom* Kp)
{
	FRoom& K = *Kp; AFFStage* S = K.S; AFFHero& M = *S->Me; K.Done = 0; K.Hold = 0; const int32 It = M.Item([&K] { return K.Done >= 1 ? FVector(0, 0, -9e4) : OnSheet(K, Flip(FVector2D(430, 1040), K.Side)); }, [] { return FString(TEXT(" ")); }, nullptr, 2.2f, .14f, [&K](float) { K.Hold = .12f; });
	bool bNib = false; while (K.Done < 1) { const float Dt = FMath::Min(.05f, S->GetWorld()->GetDeltaSeconds()); K.Hold -= Dt; const bool b = K.Hold > 0 || M.bRobot; if (b && !K.Pen.bOn) { K.Pen.Comes(OnSheet(K, Flip(FVector2D(K.Sig.At[0].X, K.Sig.At[0].Y), K.Side)) + FVector(0, 0, .5)); K.L.Go(0, [&K](FVector& P, FVector& F, FVector& N) { P = K.Table->GetComponentTransform().TransformPosition(FVector(K.Side ? 21 : -21, K.Side ? -23 : 23, Top * 100 + 1.6)); F = FVector(.42, -.9, -.12); N = FVector(.05, .05, -1); }, .16f, .8f); } if (K.Pen.There() && b) { if (!bNib) { bNib = true; S->Sfx(K.Side ? TEXT("l5_signs_again") : TEXT("l5_signs"), .6f); S->Sfx(K.Side ? TEXT("tune_l5_march_back") : TEXT("tune_l5_march"), .5f); } const float Q = K.Done; K.Done = FMath::Min(1.f, Q + Dt / 2.5f); Inks(K, K.Done); if (int32(Q * 7) != int32(K.Done * 7)) S->Sfx(TEXT("nib"), .4f); } co_await S->C.Wait(0); }
	M.Forget(It); co_await S->C.Sleep(.22f); K.Pen.Goes(); K.L.Away(); co_await S->C.Sleep(.7f);
}
FFBeat Brings_(FRoom* Kp) // the one who looks at him
{
	FRoom& K = *Kp; AFFStage* S = K.S; AFFFigure* F = K.Blue; K.Gift->SetVisibility(true, true); TSharedRef<bool> bHas = MakeShared<bool>(true); const int32 Id = S->Every([&K, F, bHas](float) { if (!*bHas) return; const FVector Fw(FMath::Sin(F->Ry), FMath::Cos(F->Ry), 0), Rt(-FMath::Cos(F->Ry), FMath::Sin(F->Ry), 0), C = F->Head() * FVector(1, 1, 0) + Fw * 36 + FVector(0, 0, F->Head().Z - 52); K.Gift->SetWorldLocationAndRotation(C, FRotationMatrix::MakeFromXZ(Rt, FVector::UpVector).ToQuat()); for (int32 h : {0, 1}) F->Reach(h, C + Rt * (h ? 9.2 : -9.2) + FVector(0, 0, 1.5), (Fw + Rt * (h ? -.35 : .35)).GetSafeNormal(), (Rt * (h ? -1 : 1) + FVector(0, 0, .5)).GetSafeNormal(), .4f, false, 16); });
	F->Set(TEXT("walk"), 5); const FVector2D To_(.98, PZ + Sit + .10); co_await S->C.UntilOr([S, F, To_] { const float Dt = FMath::Min(.05f, S->GetWorld()->GetDeltaSeconds()); const FVector2D D(To_.X - F->X, To_.Y - F->Z); const double L = D.Size(); if (L < .05) return true; const double Vv = FMath::Min(1.15, .25 + L * 1.4); F->X += D.X / L * FMath::Min(L, Vv * Dt); F->Z += D.Y / L * FMath::Min(L, Vv * Dt); F->Face(F->X + D.X, F->Z + D.Y, Dt * 3); return false; }, 9); F->Set(TEXT("idle"), 5); S->Go(.6f, [S, F](float) { F->Face(0, PZ + .25, S->GetWorld()->GetDeltaSeconds() * 4); }); co_await S->C.Sleep(.7f);
	*bHas = false; const FVector A = K.Gift->GetComponentLocation(), B = P3(.02, Top + .004, PZ + .30); const FQuat Qa = K.Gift->GetComponentQuat(), Qb = FRotator(0, -8, 0).Quaternion(); co_await S->C.Tween(1.0f, [&K, F, A, B, Qa, Qb](float U) { const double q = MJ(U); const FVector C = FMath::Lerp(A, B, q) + FVector(0, 0, 8 * FMath::Sin(q * PI)); K.Gift->SetWorldLocationAndRotation(C, FQuat::Slerp(Qa, Qb, q)); const FVector Rt = P3(0, 0, -1), Fw = P3(-1, 0, 0); for (int32 h : {0, 1}) F->Reach(h, C + Rt * (h ? 7.4 : -7.4) + FVector(4, 0, 3), (Fw + Rt * (h ? -.3 : .3)).GetSafeNormal(), (Rt * (h ? -1 : 1) + FVector(0, 0, .2)).GetSafeNormal(), .4f, false, 30); }); S->Sfx(TEXT("thud"), .25f); S->Stop(Id); co_await S->C.Sleep(.25f); F->Let(); K.bGift = true;
}
FFBeat Unwinds(FRoom* Kp) // he pulls at the thread, and it comes
{
	FRoom& K = *Kp; AFFStage* S = K.S; AFFHero& M = *S->Me; K.Thread = 0; K.Hold = 0; const FVector G = K.Gift->GetComponentLocation(); auto Hand_ = [&K, G]() -> FVector { const double q = K.Thread; return G + FVector(5 + 17 * FMath::Frac(q * 3 - 1e-4) * (q < 1 ? 1 : 0), 7 + 7 * FMath::Frac(q * 3 - 1e-4), 6.5 + 7 * FMath::Sin(FMath::Frac(q * 3) * PI * .5)); };
	const int32 It = M.Item([&K, G] { return K.Thread >= 1 ? FVector(0, 0, -9e4) : G + FVector(3, 3, 6); }, [] { return FString(TEXT(" ")); }, nullptr, 2.2f, .14f, [&K](float) { K.Hold = .12f; }); FFHand H; H.Here(G + FVector(26, 34, 6)); bool bOn = false; UStaticMeshComponent* Th = FFBook::Rod(S, nullptr, .6, 10, FVector(0, 0, -900), Black_); Th->SetMaterial(0, K.Wool);
	const int32 Ev = S->Every([&](float Dt) { if (!bOn) return; H.Shoulder = M.EyeAt() + P3(.23, -.30, .06); if (H.Left() <= 0) { H.bHolds = true; H.Wide = .5f; H.Tip = H.Goal = FMath::Lerp(H.Tip, Hand_(), 1 - FMath::Exp(-Dt * 18)); Between(Th, G + FVector(1, 2, 6.2), H.Tip, .6); } H.Tick(S, Dt); });
	while (K.Thread < 1) { const float Dt = FMath::Min(.05f, S->GetWorld()->GetDeltaSeconds()); K.Hold -= Dt; const bool b = K.Hold > 0 || M.bRobot; if (b && !bOn) { bOn = true; H.Go(Hand_(), .5f); S->Sfx(TEXT("clue"), .35f, .4f); } if (bOn && b && H.Left() <= 0) { const float Q = K.Thread; K.Thread = FMath::Min(1.f, Q + Dt / 3.0f); const int32 N = int32(K.Thread * K.Wound.Num()); for (int32 i = 0; i < N; i++) K.Wound[K.Wound.Num() - 1 - i]->SetVisibility(false); if (int32(Q * 9) != int32(K.Thread * 9)) { S->Sfx(TEXT("thread"), .5f); K.Gift->AddWorldRotation(FRotator(0, S->Rnd(-2, 2), 0)); } } co_await S->C.Wait(0); } S->Stop(Ev); M.Forget(It);
	S->Sfx(TEXT("click"), .9f); S->Sfx(TEXT("l5_clock_541"), .7f, 0, .1f); co_await S->C.Tween(.34f, [&K](float U) { K.Lid->SetRelativeRotation(FRotator(0, 0, 38 * U * U)); K.Card->SetRelativeLocation(FVector(0, 0, 6.42 + 2 * U)); K.Mins = 340 + U; }); co_await S->C.Sleep(1.35f); // one can read it
}

void Build_(AFFStage* S)
{
	Rm = MakeShared<FRoom>(); FRoom& K = *Rm; K.S = S; AFFHero& M = *S->Me; for (TActorIterator<AActor> I(S->GetWorld()); I; ++I) { FVector O, X; I->GetActorBounds(false, O, X); if (X.IsNearlyZero() || X.GetMax() > 130 || I->IsA<AFFFigure>() || FMath::Abs(O.X) > 420 || O.Y < -560 || O.Y > 330 || O.Z > 260 || O.Z + X.Z < 25) continue; const bool bPit = FVector2D(O.X, O.Y - PZ * 100).Size() < 330; UE_LOG(LogTemp, Display, TEXT("541| the paper: in the pit %s at %.0f %.0f %.0f, half %.0f %.0f %.0f%s"), *I->GetActorNameOrLabel(), O.X, O.Y, O.Z, X.X, X.Y, X.Z, bPit ? TEXT(", put away") : TEXT("")); if (bPit) I->SetActorHiddenInGame(true); } S->Land = [](double, double) { return 0.0; }; AFFFigure::Floor = S->Land; M.Ground = [](float, float) { return 0.f; }; S->Gloom = [](const FVector&) { return .9f; }; Dusk(S, .05f, .16f); Rooms(K); S->Every([&K](float Dt) { if (Dt > 0) Step(K, FMath::Min(Dt, .1f)); });
}
FFBeat Shot(FRoom* Kp) // v1: three pictures with black between them. The hand writes; the table is turned round; the same hand writes the same thing
{
	FRoom& K = *Kp; AFFStage* S = K.S; AFFHero& M = *S->Me; K.bFilm = true; M.bOn = false; M.bSeated = true; M.Sway = M.Bob = 0; S->W->Black = 1; K.Blue->At(2.9, 0, PZ + 1.9, 0); K.Blue->Face(0, PZ); AFFFigure* F = K.Signs = S->Fig(TEXT("suit_Business_Male_05"), 0, K.Mid(), PI, TEXT("sit")); F->Tired = .4f; F->bLook = true; F->LookAt = [] { return P3(0, Top, PZ + .10); };
	TSharedRef<float> Tk = MakeShared<float>(0), Q0 = MakeShared<float>(0); S->Every([S](float) { S->OwnBody(0); });
	S->Every([&K, S, &M, F, Tk, Q0](float Dt)
	{
		*Tk += Dt; const double t = *Tk, q = *Q0; auto Eye = [&M](double Y, double Z, float Fov) { M.X = 0; M.Z = Z; M.Y = 0; M.Eye = Y; M.Yaw = M.WantYaw = 0; M.Pitch = M.WantPitch = -1.40f; M.Fov = Fov; M.Tilt = 0; M.Sync(); };
		if (K.bNear) { Eye(1.25 - .012 * t, PZ + .277, 56); K.Pen.Tick(S, P3(.23, 1.02, PZ + Sit - .12), Dt); K.L.Tick(S, 0, Dt); return; }
		const double u = Soft(t / 2.4); Eye(FMath::Lerp(2.75, 5.65, u), PZ + FMath::Lerp(.42, .46, u), 74);
		// his one movement: it is taken from under his hands, they come back to his knees, and he sits up
		F->At(0, .02, K.Mid() - .02, PI); F->Stoop = float(FMath::Lerp(.45, .05, q)); for (int32 h : {0, 1}) { const double hs = h ? 1 : -1; F->Reach(h, FMath::Lerp(h ? P3(.08, Top + .02, PZ + .33) : P3(-.20, Top + .02, PZ + .42), P3(hs * .15, .63, K.Mid() - .36), q), Dir_(hs * .25, -.10, 1).GetSafeNormal(), FVector(0, 0, -1), .35f, false, 40); }
	});
	auto Near = [&K, S, F, Tk](bool b) { S->W->Black = 1; K.bNear = b; *Tk = 0; F->Show(!b); for (AFFFigure* Q : K.Pull) Q->Show(!b); K.Pen.Pen->SetVisibility(b); if (!b) { S->Ungrip(0); S->Ungrip(1); K.Pen.bOn = K.L.bOn = false; return; } K.Pen.Comes(OnSheet(K, Flip(FVector2D(K.Sig.At[0].X, K.Sig.At[0].Y), K.Side)) + FVector(0, 0, .5)); K.L.Go(0, [&K](FVector& P, FVector& Fi, FVector& N) { P = K.Table->GetComponentTransform().TransformPosition(FVector(K.Side ? 20 : -20, K.Side ? -20 : 20, Top * 100 + 1.6)); Fi = FVector(.42, -.9, -.12); N = FVector(.05, .05, -1); }, .16f, .8f); };
	Near(true); co_await S->C.Sleep(2.6f); *Tk = 0; S->W->Black = 0; Sizes(S); Mark(S, nullptr); Mark(S, TEXT("v1 sign")); co_await S->C.Tween(1.9f, [&K](float U) { Inks(K, U); }, false); co_await S->C.Sleep(.40f);
	Near(false); co_await S->C.Sleep(1.4f); *Tk = 0; S->W->Black = 0; Mark(S, TEXT("v1 wide")); co_await S->C.Sleep(.25f); S->Go(1.9f, [Q0](float U) { *Q0 = float(Soft(U)); }); Mark(S, TEXT("v1 back")); co_await Turns(Kp); Mark(S, TEXT("v1 in")); co_await S->C.Sleep(.9f);
	Near(true); co_await S->C.Sleep(2.2f); *Tk = 0; S->W->Black = 0; Mark(S, TEXT("v1 sign2")); co_await S->C.Tween(1.9f, [&K](float U) { Inks(K, U); }, false); co_await S->C.Sleep(.9f); UE_LOG(LogTemp, Display, TEXT("541| short over")); S->W->Black = 1; co_await S->C.Sleep(3);
}
FFBeat Live_(AFFStage* S)
{
	FRoom& K = *Rm; AFFHero& M = *S->Me; if (FString Sh; FParse::Value(FCommandLine::Get(), TEXT("FFShort="), Sh)) { co_await Shot(&K); co_return; }
	S->Loop(TEXT("murmur_low"), .25f); S->Sfx(TEXT("l5_the_room"), .4f); S->Cut(0, K.Mid() - .16, 1.24f, OnSheet(K, FVector2D(440, 900)), 66, true); M.bLimYaw = true; M.YawLo = -2.7f; M.YawHi = 2.7f; S->Every([S](float) { S->OwnBody(0); }); co_await FFWakes(S); M.bOn = true; S->Every([S, &K, Was = 0](float Dt) mutable { const int32 Now = int32(K.T); if (Now != Was) { Was = Now; S->Sfx(TEXT("l5_clock_tick"), .22f); } K.Mins = FMath::Min(340.f, K.Mins + Dt * .05f); });
	if (M.bRobot) { co_await S->C.Sleep(1.2f); S->Turn(P3(-1.2, 1.35, -6), 1.2f); co_await S->C.Sleep(1.7f); S->Turn(OnSheet(K, FVector2D(440, 1010)), 1.0f); co_await S->C.Sleep(1.0f); } co_await Writes_(&K);
	if (M.bRobot) S->Turn(P3(0, .95, PZ), 1.0f); co_await Turns(&K); if (M.bRobot) S->Turn(OnSheet(K, Flip(FVector2D(440, 1010), K.Side)), .9f); co_await S->C.Sleep(.5f); co_await Writes_(&K); K.Mins = 339.6f; S->Sfx(TEXT("tune_l5_held"), .5f, 0, .5f);
	co_await S->C.Sleep(.9f); if (M.bRobot) S->Turn(P3(2.9, 1.5, 1.6), 1.3f); S->C.Run(Brings_(&K)); if (M.bRobot) { co_await S->C.Sleep(1.6f); for (int32 i = 0; i < 40 && !K.bGift; i++) { S->Turn(K.Gift->GetComponentLocation(), .5f); co_await S->C.Sleep(.2f); } } co_await S->C.UntilOr([&K] { return K.bGift; }, 14); if (M.bRobot) { S->Turn(K.Blue->Head(), .8f); co_await S->C.Sleep(1.6f); S->Turn(K.Gift->GetComponentLocation(), .8f); co_await S->C.Sleep(.8f); }
	co_await Unwinds(&K); co_await FFDies(S, .05f);
}
const FFLifeIs Is_(TEXT("Paper"), TEXT("Senate"), TEXT("suit_Business_Male_05"), &Build_, &Live_);
}
