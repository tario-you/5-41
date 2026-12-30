// The game by post: Book/ch01.md to ch11.md, the two cards at the head of each chapter. H. S. to E. T., one move to a card, over three years and a front line. Two tables that never see each other: every board is one card behind the other. You play both of them.
// A move that is not the one on the card can be made. Then the days run, and it is played on to where it leads, and then it is before that again
#include "FFHands.h"
#include "FFLives.h"
#include "FFFilm.h"
#include "FFStage.h"
#include "FFBook.h"
#include "FFFigure.h"
#include "FFHero.h"
#include "ProceduralMeshComponent.h"
#include "Camera/CameraComponent.h"
#include "Components/PointLightComponent.h"
#include "Components/SkyLightComponent.h"
#include "Components/SpotLightComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/Canvas.h"
#include "Engine/StaticMesh.h"
#include "Engine/TextureCube.h"
#include "Engine/TextureRenderTarget2D.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Misc/PackageName.h"

void FFStraight(AFFStage* S); // FFUp.cpp: a cut, not a blink

// ================================================================ chess
struct FPos { int8 S[64] = {}; }; struct FMv { int8 F = -1, T = -1; }; using FMvs = TArray<FMv, TInlineAllocator<64>>; // over nought is White: 1 pawn, 2 knight, 3 bishop, 4 rook, 5 queen, 6 king; a1 is nought, h8 is 63
static bool OnIt(int32 F, int32 R) { return F >= 0 && F < 8 && R >= 0 && R < 8; }
static const int32 Leaps[8][2] = {{1, 2}, {2, 1}, {2, -1}, {1, -2}, {-1, -2}, {-2, -1}, {-2, 1}, {-1, 2}}, Ways[8][2] = {{1, 0}, {0, 1}, {-1, 0}, {0, -1}, {1, 1}, {-1, 1}, {-1, -1}, {1, -1}};
static bool Hit(const FPos& B, int32 Q, int32 By) // can that side take what stands there
{
	const int32 F = Q & 7, R = Q >> 3; for (int32 d : {-1, 1}) if (OnIt(F + d, R - By) && B.S[(R - By) * 8 + F + d] == By) return true;
	for (const auto& L : Leaps) if (OnIt(F + L[0], R + L[1]) && B.S[(R + L[1]) * 8 + F + L[0]] == By * 2) return true;
	for (int32 w = 0; w < 8; w++) for (int32 k = 1; k < 8; k++) { const int32 X = F + Ways[w][0] * k, Y = R + Ways[w][1] * k; if (!OnIt(X, Y)) break; const int32 P = B.S[Y * 8 + X] * By; if (!P) continue; if (P == 5 || (P == 6 && k == 1) || P == (w < 4 ? 4 : 3)) return true; break; }
	return false;
}
static bool InCheck(const FPos& B, int32 Side) { for (int32 q = 0; q < 64; q++) if (B.S[q] == Side * 6) return Hit(B, q, -Side); return true; }
static FPos Made(FPos B, FMv M) { B.S[M.T] = B.S[M.F]; B.S[M.F] = 0; return B; }
static void Legal(const FPos& B, int32 Side, FMvs& O) // no castling, nothing in passing and no pawn that gets to the end: the game needs none of it
{
	auto Try = [&](int32 F, int32 T) { const FMv M{int8(F), int8(T)}; if (!InCheck(Made(B, M), Side)) O.Add(M); };
	for (int32 q = 0; q < 64; q++)
	{
		const int32 P = B.S[q] * Side, F = q & 7, R = q >> 3; if (P <= 0) continue;
		if (P == 1) { const int32 Y = R + Side; if (Y > 0 && Y < 7) { if (!B.S[Y * 8 + F]) { Try(q, Y * 8 + F); if (R == (Side > 0 ? 1 : 6) && !B.S[(Y + Side) * 8 + F]) Try(q, (Y + Side) * 8 + F); } for (int32 d : {-1, 1}) if (OnIt(F + d, Y) && B.S[Y * 8 + F + d] * Side < 0) Try(q, Y * 8 + F + d); } continue; }
		if (P == 2) { for (const auto& L : Leaps) if (OnIt(F + L[0], R + L[1]) && B.S[(R + L[1]) * 8 + F + L[0]] * Side <= 0) Try(q, (R + L[1]) * 8 + F + L[0]); continue; }
		for (int32 w = P == 3 ? 4 : 0; w < (P == 4 ? 4 : 8); w++) for (int32 k = 1; k < (P == 6 ? 2 : 8); k++) { const int32 X = F + Ways[w][0] * k, Y = R + Ways[w][1] * k; if (!OnIt(X, Y)) break; const int32 C = B.S[Y * 8 + X] * Side; if (C > 0) break; Try(q, Y * 8 + X); if (C < 0) break; }
	}
}
static int32 Worth(const FPos& B) { static const int32 V[7] = {0, 100, 310, 325, 500, 910, 0}; int32 N = 0; for (int32 q = 0; q < 64; q++) if (const int32 P = B.S[q]) { const int32 F = q & 7, R = q >> 3, C = 6 - FMath::Abs(2 * F - 7) / 2 - FMath::Abs(2 * R - 7) / 2; N += (P > 0 ? 1 : -1) * (V[FMath::Abs(P)] + (FMath::Abs(P) == 6 ? -4 * C : 3 * C)); } return N; }
static int32 Think(const FPos& B, int32 Side, int32 Deep, int32 A, int32 Z, FMv* Best = nullptr)
{
	FMvs L; Legal(B, Side, L); if (!L.Num()) return InCheck(B, Side) ? -90000 - Deep : 0; if (Deep <= 0) return Worth(B) * Side;
	L.Sort([&B](const FMv& X, const FMv& Y) { return FMath::Abs(B.S[X.T]) > FMath::Abs(B.S[Y.T]); }); for (const FMv& M : L) { const int32 V = -Think(Made(B, M), -Side, Deep - 1, -Z, -A); if (V > A) { A = V; if (Best) *Best = M; } else if (Best && Best->F < 0) *Best = M; if (A >= Z) break; } return A;
}

// ================================================================ what they wrote
struct FCard { const TCHAR *Move, *Says; }; // the move; the rest of the card as it is in the book
static const FCard Cards[] = {
	{TEXT("e2e4 e4."), TEXT("Your advertisement says you will play anybody. I am anybody.")}, {TEXT("e7e5 e5."), TEXT("So am I.")},
	{TEXT("b1c3 Nc3."), TEXT("I ought to say that I am not very good. I like the horses.")}, {TEXT("f8c5 Bc5."), TEXT("It is the same with me. I learned it off my wife.")},
	{TEXT("c3a4 Na4."), TEXT("My wife used to say that I put my horses where they can see the view.")}, {TEXT("c5f2 Bxf2, check."), TEXT("I am sorry about this. It looked better on the back of the envelope.")},
	{TEXT("e1f2 Kxf2."), TEXT("You have given me a bishop. I have looked at it from all sides, and I can’t see what is wrong with it.")}, {TEXT("d8h4 Qh4, check."), TEXT("No more could I. I just wanted to see your king come out.")},
	{TEXT("f2e3 Ke3."), TEXT("He seems to like it out here.")}, {TEXT("h4f4 Qf4, check."), TEXT("He is letting the cold in.")},
	{TEXT("e3d3 Kd3."), TEXT("They have asked me at the office why I smile at the post.")}, {TEXT("d7d5 d5."), TEXT("Tell them that it is from a lady.")},
	{TEXT("d3c3 Kc3."), TEXT("My king has now been further than I have. Do you travel?")}, {TEXT("f4e4 Qxe4."), TEXT("Only to work.")},
	{TEXT("c3b3 Kb3."), TEXT("I find that I look forward to these more than is quite sensible.")}, {TEXT("b8a6 Na6."), TEXT("The carter says that you want a stronger envelope.")},
	{TEXT("a2a3 a3."), TEXT("I have shut the gate after him, so that he can have some peace.")}, {TEXT("e4a4 Qxa4, check."), TEXT("That is my queen. I know. I have been looking at it all night and I can’t think of anything else I’d rather do with her.")},
	{TEXT("b3a4 Kxa4."), TEXT("I have taken her. I must say I don’t feel very proud of it.")}, {TEXT("a6c5 Nc5, check."), TEXT("Don’t be. She would have hated to be kept in a box.")},
	{TEXT("a4b4 Kb4."), TEXT("You have two knights and a bishop left, and you are still coming at me as if you had an army. May I ask what you do?")}, {TEXT("a7a5 a5, check."), TEXT("I am in filling. It is mostly standing up. What about you?")},
	{TEXT("b4c5 Kxc5."), TEXT("I’m in an office. It is mostly maps. I have your knight, by the way, and I have now lost count of what you’ve given me. Are you quite well?")}, {TEXT("g8e7 Ne7."), TEXT("I am sorry this is so late. My wife has died. It was in the autumn. I did not like to write it on a card.")},
	{TEXT("f1b5 Bb5, check,"), TEXT("but only when you feel like it. Please take as long as you like. My king is quite comfortable where he is. Mine was eleven years ago in April. I still lay a place. I have not told anybody that.")}, {TEXT("e8d8 Kd8."), TEXT("Thank you. I do the same but she does not eat with me as she is my daughter and out most evenings.")},
	{TEXT("b5c6 Bc6."), TEXT("I had to go to a funeral, and I worked this out during the sermon. I believe that my king is in your kitchen.")}, {TEXT("b7b6 b6, check."), TEXT("He is. My daughter says does he want anything.")},
	{TEXT("c5b5 Kb5."), TEXT("Tell her that he takes two sugars.")}, {TEXT("e7c6 Nxc6."), TEXT("She says he will be lucky.")},
	{TEXT("b5c6 Kxc6."), TEXT("I dreamed about this last night. I was walking about by myself in your country in my dressing gown, and everybody was very civil.")}, {TEXT("c8b7 Bb7, check."), TEXT("That is my last one that I can hurt you with. You can have him if you want him.")}};
static const int32 Till[] = {0, 10, 22, 32}; // cards 1 to 5 after the ward, 6 to 11 after the censor, 12 to 16 before the Colonel. The last two are at his own table
static FMv Meant(int32 I) { const TCHAR* C = Cards[I].Move; return {int8((C[1] - '1') * 8 + C[0] - 'a'), int8((C[3] - '1') * 8 + C[2] - 'a')}; }
static FString Wrote(int32 I) { return FString(Cards[I].Move + 5) + TEXT(" ") + Cards[I].Says; }

// ================================================================ the men: turned out of box and ebony, with a peg
static const TArray<FVector2D>& Turned0(int32 Kind) // from the axis, up
{
	static const TArray<FVector2D> P[7] = {{}, {{.78, 0}, {.78, .16}, {.58, .34}, {.34, .66}, {.27, 1.12}, {.47, 1.24}, {.27, 1.34}, {.40, 1.54}, {.45, 1.74}, {.38, 1.95}, {.2, 2.1}, {0, 2.14}},
		{{.88, 0}, {.88, .18}, {.72, .36}, {.72, .52}, {0, .54}}, {{.88, 0}, {.88, .18}, {.62, .42}, {.36, .85}, {.27, 1.75}, {.52, 1.9}, {.28, 2.02}, {.46, 2.35}, {.43, 2.65}, {.2, 3.0}, {.1, 3.06}, {.13, 3.16}, {0, 3.24}},
		{{.9, 0}, {.9, .18}, {.68, .4}, {.5, .75}, {.44, 1.65}, {.66, 1.8}, {.66, 2.28}, {.46, 2.28}, {.46, 2.08}, {0, 2.08}}, {{.95, 0}, {.95, .2}, {.68, .46}, {.38, 1.0}, {.29, 2.2}, {.56, 2.36}, {.3, 2.48}, {.42, 2.9}, {.62, 3.35}, {.4, 3.28}, {.18, 3.42}, {.15, 3.58}, {0, 3.64}},
		{{.98, 0}, {.98, .2}, {.7, .46}, {.4, 1.0}, {.31, 2.35}, {.58, 2.52}, {.32, 2.64}, {.44, 3.05}, {.6, 3.5}, {.3, 3.64}, {0, 3.7}}}; return P[Kind];
}
struct FMeshed { TArray<FVector> V, N; TArray<int32> I; TArray<FVector2D> U; TArray<FProcMeshTangent> T; void Tri(int32 a, int32 b, int32 c) { I.Append({a, b, c, a, c, b}); } int32 Add(FVector P, FVector M, FVector2D Q) { V.Add(P); N.Add(M.GetSafeNormal()); U.Add(Q); T.Add(FProcMeshTangent(FVector::CrossProduct(FVector::UpVector, N.Last()).GetSafeNormal(), false)); return V.Num() - 1; } };
static void Boxed(FMeshed& K, FVector A, FVector B) { for (int32 a = 0; a < 3; a++) for (int32 s : {0, 1}) { FVector M = FVector::ZeroVector; M[a] = s ? 1 : -1; int32 Q[4]; for (int32 i = 0; i < 4; i++) { FVector P; P[a] = s ? B[a] : A[a]; P[(a + 1) % 3] = (i & 1) ? B[(a + 1) % 3] : A[(a + 1) % 3]; P[(a + 2) % 3] = (i & 2) ? B[(a + 2) % 3] : A[(a + 2) % 3]; Q[i] = K.Add(P, M, FVector2D(i & 1, i >> 1)); } K.Tri(Q[0], Q[1], Q[2]); K.Tri(Q[1], Q[3], Q[2]); } }
static const FMeshed& Man(int32 Kind)
{
	static FMeshed All[7]; FMeshed& K = All[Kind]; if (K.V.Num()) return K; const TArray<FVector2D>& P = Turned0(Kind); constexpr int32 Sg = 28;
	for (int32 j = 0; j + 1 < P.Num(); j++) { const FVector2D D = P[j + 1] - P[j]; const FVector2D M(D.Y, -D.X); int32 At = K.V.Num(); for (int32 k = 0; k <= Sg; k++) { const double A = 2 * PI * k / Sg; const FVector R(FMath::Cos(A), FMath::Sin(A), 0); for (int32 e : {0, 1}) K.Add(R * P[j + e].X + FVector(0, 0, P[j + e].Y), R * M.X + FVector(0, 0, M.Y), FVector2D(double(k) / Sg, P[j + e].Y / 4)); } for (int32 k = 0; k < Sg; k++) { const int32 a = At + k * 2; K.Tri(a, a + 1, a + 2); K.Tri(a + 1, a + 3, a + 2); } }
	if (Kind == 6) { Boxed(K, FVector(-.09, -.09, 3.62), FVector(.09, .09, 4.3)); Boxed(K, FVector(-.26, -.08, 3.92), FVector(.26, .08, 4.08)); }
	if (Kind == 5) for (int32 i = 0; i < 8; i++) { const double A = i * PI / 4; const FVector C(FMath::Cos(A) * .54, FMath::Sin(A) * .54, 3.4); Boxed(K, C - FVector(.07, .07, .12), C + FVector(.07, .07, .1)); }
	if (Kind == 3) Boxed(K, FVector(.18, -.03, 2.55), FVector(.44, .03, 2.86));
	if (Kind == 2) // the horse is sawn out of a board, and looks to his left
	{
		static const FVector2D Q[] = {{-.62, .5}, {.62, .5}, {.6, .85}, {.3, 1.25}, {.32, 1.6}, {.6, 1.5}, {.94, 1.42}, {1.1, 1.62}, {1.0, 1.92}, {.66, 2.34}, {.42, 2.64}, {.34, 3.02}, {.14, 2.74}, {-.24, 2.6}, {-.62, 2.16}, {-.8, 1.56}, {-.74, .95}}; constexpr int32 Nn = UE_ARRAY_COUNT(Q); TArray<int32> L; for (int32 i = 0; i < Nn; i++) L.Add(i); auto Cr = [](FVector2D A, FVector2D B, FVector2D C) { return (B.X - A.X) * (C.Y - A.Y) - (B.Y - A.Y) * (C.X - A.X); }; int32 Face[2]; for (int32 s : {0, 1}) { Face[s] = K.V.Num(); for (const FVector2D& P0 : Q) K.Add(FVector(P0.X, s ? .30 : -.30, P0.Y), FVector(0, s ? 1 : -1, 0), P0 / 4); }
		for (int32 Go = 0; L.Num() > 2 && Go < 200; Go++) for (int32 i = 0; i < L.Num(); i++) { const int32 a = L[(i + L.Num() - 1) % L.Num()], b = L[i], c = L[(i + 1) % L.Num()]; if (Cr(Q[a], Q[b], Q[c]) <= 0) continue; bool bIn = false; for (int32 o : L) if (o != a && o != b && o != c && Cr(Q[a], Q[b], Q[o]) >= 0 && Cr(Q[b], Q[c], Q[o]) >= 0 && Cr(Q[c], Q[a], Q[o]) >= 0) bIn = true; if (bIn) continue; for (int32 s : {0, 1}) K.Tri(Face[s] + a, Face[s] + b, Face[s] + c); L.RemoveAt(i); break; }
		for (int32 i = 0; i < Nn; i++) { const FVector2D A = Q[i], B = Q[(i + 1) % Nn], D = B - A; const FVector M(D.Y, 0, -D.X); const int32 a = K.Add(FVector(A.X, -.3, A.Y), M, FVector2D(0, A.Y / 4)), b = K.Add(FVector(B.X, -.3, B.Y), M, FVector2D(0, B.Y / 4)), c = K.Add(FVector(A.X, .3, A.Y), M, FVector2D(.2, A.Y / 4)), d = K.Add(FVector(B.X, .3, B.Y), M, FVector2D(.2, B.Y / 4)); K.Tri(a, b, c); K.Tri(b, d, c); }
	}
	return K;
}

// ================================================================ two tables
static const TCHAR* Peg() { static const bool b = FPackageName::DoesPackageExist(TEXT("/Game/Sound/peg1")); return b ? TEXT("peg") : TEXT("wood"); } // the peg finds its hole
static constexpr double Top = .76, Cell = 3.0; static constexpr int32 PW = 1184, PH = 840; // the top of either table; a field, in cm; a card, in points: 14.8 by 10.5 cm
struct FMan { UProceduralMeshComponent* M = nullptr; int32 Kind = 0, Sq = -1; bool bWhite = true; FVector At = FVector::ZeroVector; FRotator Rot = FRotator::ZeroRotator; };
struct FSideOf
{
	double X = 0; bool bWhite = true; USceneComponent* Board = nullptr; TArray<FMan> Men; int32 Out = 0, Seen = 0; AFFFigure* Hand = nullptr; USpotLightComponent* Sun = nullptr; UPointLightComponent* Lamp = nullptr; UStaticMeshComponent *Pen = nullptr, *Card = nullptr, *Came = nullptr, *Wax = nullptr, *Cup = nullptr, *Extra = nullptr; USceneComponent* Sugar = nullptr; float Cd = 0;
	int32 On(int32 Sq) const { for (int32 i = 0; i < Men.Num(); i++) if (Men[i].Sq == Sq) return i; return -1; }
};
struct FPost { FFHand H; float Grab = 0; /* what the hand is on its way to is this thick */ FSideOf D[2]; FPos B; int32 At = 0, Carry = -1; FVector Tip = FVector::ZeroVector, Want = FVector::ZeroVector; bool bPen = false, bHand = false; TFunction<void(int32)> Sits; UMaterialInterface* Wood[2] = {}; UTextureRenderTarget2D* Last = nullptr; TMap<int32, int32> Of; bool bHolds = false, bOwnPen = false, bAsks = true; };
static const FVector PenLean = FVector(.30, .46, .84).GetSafeNormal(); // how a pen lies in the hand
static TSharedPtr<FPost> Ps;
static FVector Field(int32 Sq) { return FVector(((Sq & 7) - 3.5) * Cell, (3.5 - (Sq >> 3)) * Cell, .1); } // on the board itself
static FVector World(int32 Side, int32 Sq, double Up = 0) { return Ps->D[Side].Board->GetComponentTransform().TransformPosition(Field(Sq) + FVector(0, 0, Up)); }
static void Stand(FMan& M) { M.M->SetRelativeLocationAndRotation(M.At, M.Rot); }
static void SetUp(FSideOf& D) { static const int32 Row[] = {4, 2, 3, 5, 6, 3, 2, 4}; D.Out = 0; for (int32 i = 0; i < 32; i++) { FMan& M = D.Men[i]; M.bWhite = i < 16; const int32 F = i & 7; M.Kind = (i & 8) ? 1 : Row[F]; M.Sq = M.bWhite ? ((i & 8) ? 8 + F : F) : ((i & 8) ? 48 + F : 56 + F); M.At = Field(M.Sq); FRandomStream Q(i * 7 + 3 + (D.bWhite ? 0 : 99)); M.Rot = FRotator(0, (M.bWhite ? 0 : 180) + Q.FRandRange(-14, 14), 0); } }
static void Aside(FSideOf& D, FMan& M) { M.Sq = -1; const int32 N = D.Out++; const double S = D.bWhite ? 1 : -1; M.At = FVector(S * (15.4 + (N & 1) * 2.3), S * (10.5 - (N / 2) * 2.6), .55); M.Rot = FRotator(84, 37 * N + 11, 0); } // lying beside the board
static void Set(FSideOf& D, FMv V) { if (const int32 T = D.On(V.T); T >= 0) Aside(D, D.Men[T]); if (const int32 F = D.On(V.F); F >= 0) { D.Men[F].Sq = V.T; D.Men[F].At = Field(V.T); } }
static void AllStand(FSideOf& D) { for (FMan& M : D.Men) Stand(M); }

// the light goes over the table from the left to behind you, and that was a day. Night_: in the dark between two of them
static void SunAt(FSideOf& D, float Q) { const float A = Q * PI, Hi = FMath::Sin(A); D.Sun->SetWorldLocation(FFSpace::P(D.X - 4.3, 1.30 + 2.3 * Hi, FMath::Lerp(-3.4, 1.9, double(Q)))); D.Sun->SetWorldRotation((FFSpace::P(D.X - .05, Top, .02) - D.Sun->GetComponentLocation()).Rotation()); D.Sun->SetIntensity(D.Cd * FMath::Pow(FMath::Max(0.f, Hi), .7f)); D.Sun->SetLightColor(FMath::Lerp(FLinearColor(1, .42f, .16f), FLinearColor(1, .93f, .82f), FMath::Min(1.f, Hi * 1.4f))); }
static FFBeat Days(AFFStage* S, int32 Side, int32 N, float Each, TFunction<void(int32)> Night_ = nullptr, bool bBack = false)
{
	S->Loop(TEXT("days"), .8f); TSharedRef<int32> Was = MakeShared<int32>(0); co_await S->C.Tween(N * Each, [Side, N, Night_, Was, bBack](float Q) { const float A = Q * N; const int32 K = FMath::Min(N, int32(A)); while (*Was < K) { (*Was)++; if (Night_) Night_(*Was); } const float F = Q >= 1 ? 1 : FMath::Frac(A); SunAt(Ps->D[Side], bBack ? 1 - F : F); }, false); Ps->D[Side].Sun->SetIntensity(0); S->Hush(TEXT("days"));
}

// ================================================================ his hand
static void Hand(AFFStage* S, float Dt)
{
	FPost& P = *Ps; FSideOf& D = P.D[P.At]; AFFHero& M = *S->Me; if (!P.bHand) return; if (M.bOn) if (const int32* Q = P.Of.Find(M.Best)) P.Want = World(P.At, *Q, P.Carry >= 0 ? 2.6 : 3.2);
	FFHand& H = P.H; const FVector Up_ = P.bPen ? PenLean * 3.4 : FVector::ZeroVector; if (H.bPen != P.bPen) { H.bPen = P.bPen; P.Tip = H.Tip - Up_; } else if (!P.Tip.Equals(H.Tip - Up_, .01)) H.Here(P.Tip + Up_); H.bHolds = P.Carry >= 0 || P.bPen || P.bHolds; H.Shoulder = FFSpace::P(D.X + (P.At ? .21 : .25), Top + (P.At ? .15 : .24), .60); H.Thin = P.At ? .74f : .82f; const FVector To = P.Want + Up_;
	if (P.bPen && FVector::Dist(H.Tip, To) < 1.8 && H.Left() <= 0) { H.Tip = H.Goal = FMath::Lerp(H.Tip, To, 1 - FMath::Exp(-Dt * 30)); } else if (!H.Goal.Equals(To, .02)) H.Go(To, P.Grab); H.Tick(S, Dt); P.Tip = H.Tip - Up_; if (P.bPen && P.bOwnPen && D.Pen->IsVisible()) D.Pen->SetWorldLocationAndRotation(P.Tip + PenLean * 6.5, FRotationMatrix::MakeFromZ(PenLean).ToQuat());
	if (P.Carry >= 0) { FMan& C = D.Men[P.Carry]; C.M->SetWorldLocation(P.Tip - FVector(0, 0, C.Kind == 1 ? 1.7 : 2.6)); }
}
static const TCHAR* Called(int32 Kind) { static const TCHAR* const N[] = {TEXT(""), TEXT("Pawn"), TEXT("Horse"), TEXT("Bishop"), TEXT("Rook"), TEXT("Queen"), TEXT("King")}; return N[Kind]; }
static void Views(AFFStage* S, int32 Side, FVector At, float Fov, float Sec) { const float F0 = S->Me->Fov; S->Turn(At, Sec); S->Go(Sec, [S, F0, Fov](float Q) { S->Me->Fov = FMath::Lerp(F0, Fov, Q * Q * (3 - 2 * Q)); }); }
// one man from where he stands to where he belongs, in an arc
static FFBeat Goes(AFFStage* S, int32 Side, int32 I, float Sec) { const FTransform A = Ps->D[Side].Men[I].M->GetRelativeTransform(); co_await S->C.Tween(Sec, [Side, I, A](float Q) { FMan& M = Ps->D[Side].Men[I]; M.M->SetRelativeLocationAndRotation(FMath::Lerp(A.GetLocation(), M.At, double(Q)) + FVector(0, 0, FMath::Sin(Q * PI) * 2.4), FQuat::Slerp(A.GetRotation(), M.Rot.Quaternion(), Q)); }); }

// what comes of the other move: up to three each, fast, one a day, and where nobody can move any more a king lies down. Then all of it backwards
static FFBeat Otherwise(AFFStage* S, int32 Side, FMv First)
{
	FPost& P = *Ps; FSideOf& D = P.D[Side]; const TArray<FMan> Were = D.Men; const int32 Out0 = D.Out; FPos B = P.B; int32 Who = Side ? -1 : 1; FMv V = First; int32 N = 0; const int32 W0 = Worth(B); P.bHand = false; S->Ungrip(); S->Me->bOn = false; Views(S, Side, World(Side, 27), 56, .6f);
	UE_LOG(LogTemp, Display, TEXT("541| post: another move, %c%d to %c%d"), 'a' + (V.F & 7), (V.F >> 3) + 1, 'a' + (V.T & 7), (V.T >> 3) + 1);
	for (;;)
	{
		const int32 I = D.On(V.F), Tk = D.On(V.T); if (I < 0) break; if (Tk >= 0) { Aside(D, D.Men[Tk]); S->C.Run(Goes(S, Side, Tk, .26f)); } D.Men[I].Sq = V.T; D.Men[I].At = Field(V.T); S->C.Run(Goes(S, Side, I, N ? .3f : .2f)); S->After(N ? .28f : .18f, [S] { S->Sfx(Peg(), .6f); }); B = Made(B, V); Who = -Who; N++; co_await Days(S, Side, 1, N < 2 ? .55f : .42f);
		V = FMv(); const int32 Val = Think(B, Who, 3, -99999, 99999, &V); if (V.F < 0) { if (InCheck(B, Who)) for (int32 i = 0; i < 32; i++) if (D.Men[i].Kind == 6 && D.Men[i].bWhite == (Who > 0)) { D.Men[i].Rot.Pitch = 86; D.Men[i].At.Z = .9; S->C.Run(Goes(S, Side, i, .5f)); S->Sfx(TEXT("thud"), .35f, 0, .3f, 1.6f); } break; }
		if (N >= 7 || (N >= 5 && FMath::Abs(Worth(B) - W0) > 280 && FMath::Abs(Val) < 80000)) break;
	}
	co_await S->C.Sleep(1.1f); TArray<FTransform> Now; for (const FMan& M : D.Men) Now.Add(M.M->GetRelativeTransform()); D.Men = Were; D.Out = Out0; S->C.Run(Days(S, Side, FMath::Max(1, N), 1.f / FMath::Max(1, N), nullptr, true)); S->Sfx(TEXT("whoosh"), .3f);
	co_await S->C.Tween(1, [Side, Now](float Q) { FSideOf& E = Ps->D[Side]; for (int32 i = 0; i < 32; i++) { const FMan& M = E.Men[i]; const bool bMoved = !Now[i].GetLocation().Equals(M.At, .02); M.M->SetRelativeLocationAndRotation(FMath::Lerp(Now[i].GetLocation(), M.At, double(Q)) + FVector(0, 0, bMoved ? FMath::Sin(Q * PI) * 1.6 : 0), FQuat::Slerp(Now[i].GetRotation(), M.Rot.Quaternion(), Q)); } });
	AllStand(D);
}

// your move, whoever you are. His eyes are on the man he has been thinking of
static FFBeat Plays(AFFStage* S, int32 Ply)
{
	FPost& P = *Ps; const int32 Side = Ply & 1; FSideOf& D = P.D[Side]; AFFHero& M = *S->Me; const FMv R = Meant(Ply); int32 Wrong = 0;
	for (;;)
	{
		FMvs L; Legal(P.B, Side ? -1 : 1, L); TSet<int32> From; for (const FMv& V : L) if (Wrong < 2 || V.F == R.F) From.Add(V.F); TSharedRef<int32> Got = MakeShared<int32>(-1); TArray<int32> Ids; P.Of.Reset(); P.Carry = -1; P.bPen = false;
		if (!P.bHand) { P.bHand = true; P.Tip = P.Want = World(Side, R.F, 7) + FVector(9, 12, 0); } P.Want = World(Side, R.F, 3.4); Views(S, Side, World(Side, R.F, 1), 40, .7f); co_await S->C.Sleep(.7f);
		for (const int32 Q : From) { const FString N = Called(FMath::Abs(P.B.S[Q])); const int32 Id = M.Item([Side, Q] { return World(Side, Q, 1.5); }, [N] { return N; }, [Got, Q] { *Got = Q; }, 2.3f, Q == R.F ? .0015f : 0); Ids.Add(Id); P.Of.Add(Id, Q); }
		M.bOn = true; co_await S->C.Until([Got] { return *Got >= 0; }); for (const int32 I : Ids) M.Forget(I); Ids.Reset(); P.Of.Reset(); const int32 F = *Got; P.Tip = P.Want = World(Side, F, 3); P.Carry = D.On(F); S->Sfx(Peg(), .3f, 0, 0, 1.25f);
		TSharedRef<int32> To = MakeShared<int32>(-1); const FMv Rt = F == R.F ? R : FMv(); for (const FMv& V : L) if (V.F == F) { if (Wrong >= 2 && V.T != R.T) continue; const int32 T = V.T; const FString N = FString::Printf(TEXT("%c%d"), 'a' + (T & 7), (T >> 3) + 1) + (P.B.S[T] ? FString(TEXT(", take the ")) + FString(Called(FMath::Abs(P.B.S[T]))).ToLower() : FString()); const int32 Id = M.Item([Side, T] { return World(Side, T, 1); }, [N] { return N; }, [To, T] { *To = T; }, 2.3f, T == Rt.T ? .0015f : 0); Ids.Add(Id); P.Of.Add(Id, T); }
		{ const int32 Id = M.Item([Side, F] { return World(Side, F, 1); }, [] { return FString(TEXT("Put it back")); }, [To, F] { *To = F; }, 2.3f, -.002f); Ids.Add(Id); P.Of.Add(Id, F); }
		if (Rt.T >= 0) { if (!M.bRobot && !Wrong) co_await S->C.UntilOr([To] { return *To >= 0; }, 1.6f); if (*To < 0) S->Turn(World(Side, Rt.T, 1), .7f); } co_await S->C.Until([To] { return *To >= 0; }); for (const int32 I : Ids) M.Forget(I); P.Of.Reset(); const int32 C = P.Carry; P.Want = World(Side, *To, 2.6); P.Tip = P.Want; P.Carry = -1;
		if (*To == F) { co_await Goes(S, Side, C, .2f); continue; } if (F != R.F || *To != R.T) { co_await Otherwise(S, Side, {int8(F), int8(*To)}); Wrong++; continue; }
		const int32 Tk = D.On(R.T); if (Tk >= 0) { Aside(D, D.Men[Tk]); S->C.Run(Goes(S, Side, Tk, .4f)); } D.Men[C].Sq = R.T; D.Men[C].At = Field(R.T); co_await Goes(S, Side, C, .16f); S->Sfx(Peg(), .9f); P.B = Made(P.B, R); D.Seen = Ply + 1; M.bOn = false; break;
	}
}

// and he writes it down, and something under it
static UTextureRenderTarget2D* Paper(AFFStage* S, int32 Ply)
{
	UTextureRenderTarget2D* T = FFBook::Blank(S, PW, PH); FFBook::Draw(S, T, [Ply](UCanvas* V, FVector2D Z) { FFBook::Fill(V, 0, 0, Z.X, Z.Y, (Ply & 1) ? FLinearColor(.50f, .42f, .29f, 1) : FLinearColor(.66f, .61f, .50f, 1)); FFBook::Print(V, FString::Printf(TEXT("%s, card %d."), (Ply & 1) ? TEXT("E. T. to H. S.") : TEXT("H. S. to E. T."), Ply / 2 + 1), TEXT("Besley-Medium.ttf"), 30, 56, 40, FLinearColor(.06f, .05f, .05f, 1)); FFBook::Fill(V, 56, 92, Z.X - 112, 2, FLinearColor(.10f, .08f, .07f, 1)); }); return T;
}
static FFBeat Answers(AFFStage* S, int32 Ply)
{
	FPost& P = *Ps; const int32 Side = Ply & 1; FSideOf& D = P.D[Side]; const FString Text = Wrote(Ply); UTextureRenderTarget2D* T = Paper(S, Ply); if (D.Card) D.Card->DestroyComponent(); D.Card = FFBook::Sheet(S, nullptr, FVector2D(14.8, 10.5), FFBook::Skin(S, T)); P.Last = T;
	const FVector At = FFSpace::P(D.X + .225, Top + .006, .09); const FRotator Rt(0, -7, 0); const TCHAR* Bar = nullptr; const FString Nm = FString::Printf(TEXT("card_%s_%c"), Side ? TEXT("et") : TEXT("hs"), 'a' + Ply / 2); Bar = *Nm; S->Sfx(Bar, .9f);
	Views(S, Side, At, 32, .7f); P.bPen = true; P.Want = At + FVector(-6, -3, 2); co_await S->C.Tween(.45f, [&D, At, Rt](float Q) { D.Card->SetWorldLocationAndRotation(At + FVector(26 * (1 - Q), 6 * (1 - Q), .4 * (1 - Q)), Rt); });
	const FFBook::FHand H = Side ? FFBook::Write(Text, 40, 1050, 82, .10f, 41) : FFBook::Write(Text, 34, 1050, 76, .22f, 7); const FVector2D In(62, 118); const FLinearColor Ink = Side ? FLinearColor(.030f, .045f, .16f, 1) : FLinearColor(.010f, .010f, .018f, 1); const float Sec = FMath::Clamp(Text.Len() * .042f, 1.5f, 7.5f); D.Pen->SetVisibility(true); TSharedRef<int32> Was = MakeShared<int32>(0); const TCHAR* Who = Side ? TEXT("E. T.") : TEXT("H. S."); S->C.Run(S->Say(Who, Text)); S->Sfx(TEXT("nib"), .4f);
	co_await S->C.Tween(Sec, [S, T, H, In, Ink, Side, Was, At, Rt](float Q) { FPost& K = *Ps; const int32 Now = int32(Q * H.Num()); if (Now > *Was) { FFBook::Draw(S, T, [&](UCanvas* V, FVector2D) { FFBook::Ink(V, H, In, *Was, Now, Ink, Side ? 5.2f : 3.8f, Side ? .35f : 0); }); *Was = Now; } const FVector3f& C = H.At[FMath::Clamp(Now, 0, H.Num() - 1)]; K.Want = At + Rt.RotateVector(FVector(((In.X + C.X) / PW - .5) * 14.8, ((In.Y + C.Y) / PH - .5) * 10.5, .1)); const FVector Lean = FVector(.30, .46, .84).GetSafeNormal(); K.D[Side].Pen->SetWorldLocationAndRotation(K.Tip + Lean * 6.5, FRotationMatrix::MakeFromZ(Lean).ToQuat()); }, false);
	co_await S->Said(Who, .1f, 9); co_await S->C.Sleep(.5f); D.Pen->SetVisibility(false); P.bPen = false; P.bHand = false; S->Ungrip();
}

// from one table to the other. What came lies there in the morning, and what he played stands on this board too
static FFBeat Visits(AFFStage* S, int32 Ply, bool bFirst)
{
	FPost& P = *Ps; const int32 Side = Ply & 1; FSideOf& D = P.D[Side]; AFFHero& M = *S->Me; P.At = Side; P.bHand = false; P.Carry = -1; P.Sits(Side); M.X = D.X; M.Y = 0; M.Z = .46; M.Eye = 1.24f; M.Fov = 56; M.Sync(); M.Look(FFSpace::P(D.X, Top, -.045)); FFStraight(S); if (D.Card) D.Card->SetVisibility(false);
	for (; D.Seen < Ply - 1; D.Seen++) Set(D, Meant(D.Seen)); AllStand(D); // as he left it
	auto Comes = [S, Side, Ply] { FPost& K = *Ps; FSideOf& E = K.D[Side]; if (E.Seen < Ply) { Set(E, Meant(E.Seen)); E.Seen++; AllStand(E); } if (Ply && K.Last) { E.Came->SetMaterial(0, FFBook::Skin(S, K.Last)); E.Came->SetVisibility(true); } S->Sfx(TEXT("sheet"), .5f); if (E.Cup) E.Cup->AddWorldRotation(FRotator(0, 70, 0)); if (E.Wax) { FVector Z = E.Wax->GetRelativeScale3D(); Z.Z = Z.Z < .045 ? .11 : Z.Z * .88; E.Wax->SetRelativeScale3D(Z); FVector Q = E.Wax->GetRelativeLocation(); Q.Z = Top * 100 + Z.Z * 50; E.Wax->SetRelativeLocation(Q); E.Lamp->SetWorldLocation(FVector(Q.X, Q.Y, Top * 100 + Z.Z * 100 + 2.4)); } if (E.Extra) E.Extra->SetVisibility(Ply >= 26); if (E.Sugar) { const bool b = Ply >= 29; E.Sugar->SetVisibility(b, true); for (const FMan& Q : E.Men) if (b && Q.Kind == 6 && Q.bWhite) E.Sugar->SetRelativeLocation(Q.At + FVector(1.5, -1.2, 0)); } };
	const int32 N = Ply == 0 ? 1 : Ply == 24 ? 11 : Ply == 23 ? 6 : 2; bool bCame = false; if (Ply == 0) Comes(); if (bFirst) { S->W->Black = 1; S->Go(.7f, [S](float Q) { S->W->Black = 1 - Q; }); }
	co_await Days(S, Side, N, N > 4 ? .40f : .62f, [Comes, N, &bCame](int32 K) { if (K == N - 1 && !bCame) { bCame = true; Comes(); } }); if (Ply && !bCame) Comes();
	if (Ply == 0) { Views(S, Side, D.Came->GetComponentLocation(), 30, .8f); co_await S->C.Sleep(3); }
	co_await Plays(S, Ply); co_await Answers(S, Ply);
}

#include "FFShort.inl"
static UTextureRenderTarget2D* BoardFace(AFFStage* S)
{
	UTextureRenderTarget2D* Fc = FFBook::Blank(S, 1024, 1024); FFBook::Draw(S, Fc, [](UCanvas* V, FVector2D Z) { const double E = 74, C = (Z.X - 2 * E) / 8; FFBook::Fill(V, 0, 0, Z.X, Z.Y, FLinearColor(.085f, .038f, .018f, 1)); FFBook::Fill(V, E - 8, E - 8, C * 8 + 16, C * 8 + 16, FLinearColor(.30f, .19f, .08f, 1)); FRandomStream Q(5); for (int32 r = 0; r < 8; r++) for (int32 f = 0; f < 8; f++) { const bool bDk = (f + r) % 2 == 0; const float K = Q.FRandRange(.86f, 1.1f); FFBook::Fill(V, E + f * C, E + (7 - r) * C, C, C, (bDk ? FLinearColor(.062f, .030f, .016f, 1) : FLinearColor(.36f, .245f, .125f, 1)) * FLinearColor(K, K, K, 1)); FFBook::Dot(V, E + (f + .5) * C, E + (7.5 - r) * C, 6, FLinearColor(.010f, .006f, .004f, 1)); } for (int32 i = 0; i < 8; i++) for (int32 s : {0, 1}) { FFBook::Print(V, FString::Chr('a' + i), TEXT("Besley-Medium.ttf"), 34, E + (i + .5) * C, s ? Z.Y - 58 : 10, FLinearColor(.42f, .30f, .15f, 1), .5f); FFBook::Print(V, FString::Chr('1' + i), TEXT("Besley-Medium.ttf"), 34, s ? Z.X - 34 : 34, E + (7.5 - i) * C - 24, FLinearColor(.42f, .30f, .15f, 1), .5f); } }); return Fc;
}

// ---------------------------------------------------------------- the two rooms, forty metres apart
void AFFStage::BuildBoard()
{
	Ps = MakeShared<FPost>(); FPost& P = *Ps; AFFHero& M = *Me; Land = [](double, double) { return 0.; }; AFFFigure::Floor = nullptr; M.Ground = [](float, float) { return 0.f; }; M.bSeated = true; M.bOn = false; M.Hands = 0; M.Bob = 0; M.Sway = 0; M.Fov = 56; M.bBlinks = false; M.Lid = M.LidWant = 0; M.PupilBase = 0; M.PupilWant = M.Pupil = 0; M.bLimYaw = false; W->Black = 1; Gloom = [](const FVector&) { return .4f; };
	static const int32 First[] = {4, 2, 3, 5, 6, 3, 2, 4}; for (int32 f = 0; f < 8; f++) { P.B.S[f] = First[f]; P.B.S[8 + f] = 1; P.B.S[48 + f] = -1; P.B.S[56 + f] = -First[f]; }
	auto Stuff = [](const TCHAR* N) { return LoadObject<UMaterialInterface>(nullptr, *FString::Printf(TEXT("/Game/Look/Set/%s.%s"), N, N), nullptr, LOAD_Quiet | LOAD_NoWarn); }; P.Wood[0] = Stuff(TEXT("MI_boxwood")); P.Wood[1] = Stuff(TEXT("MI_ebony")); for (int32 i : {0, 1}) if (!P.Wood[i]) P.Wood[i] = FFBook::Block(this, nullptr, FVector(.1), FVector(0, 0, -900), i ? FLinearColor(.020f, .014f, .011f) : FLinearColor(.46f, .30f, .14f), .38f)->GetMaterial(0);
	UTextureRenderTarget2D* Flat = BoardFace(this); UMaterialInstanceDynamic* SqM = FFBook::Skin(this, Flat, .42f);
	for (int32 i : {0, 1})
	{
		FSideOf& D = P.D[i]; D.X = i ? 20 : -20; D.bWhite = !i; auto In = [&D](double X, double Y, double Z) { return FFSpace::P(D.X + X, Y, Z); }; const TCHAR* Wall = i ? TEXT("MI_brick") : TEXT("MI_canvas"); FFBook::Slab(this, nullptr, i ? TEXT("MI_board") : TEXT("MI_deal"), FVector(i ? 104 : 150, 84, 4), In(0, Top - .02, -.06));
		FFBook::Slab(this, nullptr, Wall, FVector(420, 6, 300), In(0, 1.3, -1.15)); FFBook::Slab(this, nullptr, Wall, FVector(6, 400, 104), In(-1.45, .46, 0)); FFBook::Slab(this, nullptr, Wall, FVector(6, 400, 120), In(-1.45, 2.70, 0)); FFBook::Slab(this, nullptr, Wall, FVector(6, 90, 130), In(-1.45, 1.55, -1.43)); FFBook::Slab(this, nullptr, Wall, FVector(6, 170, 130), In(-1.45, 1.55, 1.25)); // a window in the wall on the left, and its cross
		for (const double Z : {-.98, -.29, .40}) FFBook::Block(this, nullptr, FVector(4, 5, 118), In(-1.45, 1.55, Z), FLinearColor(.05f, .04f, .03f), .7f); for (const double Y : {.98, 1.55, 2.10}) FFBook::Block(this, nullptr, FVector(4, 140, 5), In(-1.45, Y, -.29), FLinearColor(.05f, .04f, .03f), .7f);
		D.Board = FFBook::Joint(this, nullptr, In(0, Top + .016, -.02)); D.Board->SetRelativeRotation(FRotator(0, i ? 180 : 0, 0)); FFBook::Block(this, D.Board, FVector(28.4, 28.4, 1.5), FVector(0, 0, -.82), FLinearColor(.07f, .032f, .016f), .5f); FFBook::Sheet(this, D.Board, FVector2D(28.06, 28.06), SqM);
		D.Men.SetNum(32); SetUp(D); for (FMan& Q : D.Men) { Q.M = NewObject<UProceduralMeshComponent>(this); Q.M->SetMobility(EComponentMobility::Movable); Q.M->SetupAttachment(D.Board); Q.M->SetCollisionEnabled(ECollisionEnabled::NoCollision); Q.M->RegisterComponent(); const FMeshed& K = Man(Q.Kind); Q.M->CreateMeshSection(0, K.V, K.N.Num() ? K.I : K.I, K.N, K.U, TArray<FColor>(), K.T, false); Q.M->SetMaterial(0, P.Wood[Q.bWhite ? 0 : 1]); Keep.Add(Q.M); } AllStand(D);
		D.Came = FFBook::Sheet(this, nullptr, FVector2D(14.8, 10.5), FFBook::Skin(this, Flat)); D.Came->SetWorldLocationAndRotation(In(-.232, Top + .005, .04), FRotator(0, 6, 0)); D.Came->SetVisibility(false); D.Pen = FFBook::Rod(this, nullptr, i ? .72f : .8f, i ? 9 : 15, FVector(0, 0, -900), i ? FLinearColor(.03f, .06f, .26f) : FLinearColor(.02f, .02f, .025f), .4f); D.Pen->SetVisibility(false);
		D.Sun = NewObject<USpotLightComponent>(this); D.Sun->SetupAttachment(RootComponent); D.Sun->SetMobility(EComponentMobility::Movable); D.Sun->SetIntensityUnits(ELightUnits::Candelas); D.Sun->SetIntensity(0); D.Sun->SetInnerConeAngle(16); D.Sun->SetOuterConeAngle(24); D.Sun->SetAttenuationRadius(1200); D.Sun->SetSourceRadius(3); D.Sun->SetCastShadows(true); D.Sun->RegisterComponent(); Keep.Add(D.Sun); D.Cd = 150;
		D.Lamp = NewObject<UPointLightComponent>(this); D.Lamp->SetupAttachment(RootComponent); D.Lamp->SetMobility(EComponentMobility::Movable); D.Lamp->SetIntensityUnits(ELightUnits::Candelas); D.Lamp->SetIntensity(i ? .34f : .62f); D.Lamp->SetLightColor(i ? FLinearColor(1, .56f, .25f) : FLinearColor(1, .68f, .38f)); D.Lamp->SetAttenuationRadius(500); D.Lamp->SetSourceRadius(1.2f); D.Lamp->SetCastShadows(true); D.Lamp->RegisterComponent(); Keep.Add(D.Lamp);
		if (i) // a shelf by half a bed: a candle in a lid, a button that Tariq lost, and later on somebody's drawing
		{
			FFBook::Rod(this, nullptr, 9, .8f, In(-.24, Top + .004, -.24), FLinearColor(.25f, .24f, .22f), .35f, .9f); D.Wax = FFBook::Rod(this, nullptr, 2.2f, 11, In(-.24, Top + .055, -.24), FLinearColor(.62f, .55f, .40f), .5f); D.Lamp->SetWorldLocation(In(-.24, Top + .135, -.24)); Put(TEXT("button"), In(.30, Top + .002, -.20), FRotator(0, 40, 0)); UTextureRenderTarget2D* Ct = FFBook::Blank(this, 512, 512); FFBook::Draw(this, Ct, [](UCanvas* V, FVector2D Z) { FFBook::Fill(V, 0, 0, Z.X, Z.Y, FLinearColor(.42f, .35f, .25f, 1)); const FFBook::FHand C = FFBook::Cat(130, 4); FFBook::Ink(V, C, Z / 2, 0, C.Num(), FFBook::BlueChalk, 11, .5f); }); D.Extra = FFBook::Sheet(this, nullptr, FVector2D(9, 9), FFBook::Skin(this, Ct)); D.Extra->SetWorldLocationAndRotation(In(.27, Top + .004, -.17), FRotator(0, 17, 0)); D.Extra->SetVisibility(false);
			D.Sugar = FFBook::Joint(this, D.Board); for (int32 k : {0, 1}) FFBook::Block(this, D.Sugar, FVector(1.0, 1.0, .9), FVector(k * 1.25, k * .3, .45), FLinearColor(.86f, .85f, .82f), .7f, FRotator(0, 24 * k, 0)); D.Sugar->SetVisibility(false, true);
		}
		else // a table of the Army's: a map under everything, a lamp, his cup
		{
			UTextureRenderTarget2D* Mp = FFBook::Blank(this, 2048, 1200); FFBook::Draw(this, Mp, [](UCanvas* V, FVector2D Z) { FFBook::Fill(V, 0, 0, Z.X, Z.Y, FLinearColor(.46f, .42f, .32f, 1)); for (int32 k = 0; k < 26; k++) for (int32 a = 0; a < 900; a++) { const double A = a * 2 * PI / 900, Rr = 60 + k * 46 + 34 * FMath::Sin(A * 3 + k * .11) + 22 * FMath::Sin(A * 7 - k * .2); FFBook::Fill(V, 1320 + FMath::Cos(A) * Rr * 1.5, 420 + FMath::Sin(A) * Rr, 2, 2, FLinearColor(.24f, .13f, .06f, .8f)); } for (int32 x = 0; x < 2048; x += 2) { const double Y = 860 + 70 * FMath::Sin(x * .004) + 26 * FMath::Sin(x * .013); FFBook::Fill(V, x, Y, 3, 44, FLinearColor(.16f, .24f, .27f, .9f)); } for (int32 g = 0; g < 2048; g += 256) { FFBook::Fill(V, g, 0, 1.5, Z.Y, FLinearColor(.1f, .1f, .1f, .5f)); if (g < 1200) FFBook::Fill(V, 0, g, Z.X, 1.5, FLinearColor(.1f, .1f, .1f, .5f)); } }); UStaticMeshComponent* Sh = FFBook::Sheet(this, nullptr, FVector2D(122, 71.5), FFBook::Skin(this, Mp)); Sh->SetWorldLocationAndRotation(In(.04, Top + .0022, -.07), FRotator(0, 2, 0)); if (Bare0()) Sh->SetVisibility(false);
			if (!Bare0()) Put(TEXT("oillamp"), In(-.36, Top + .003, -.30)); D.Lamp->SetWorldLocation(In(-.33, Top + .26, -.24)); D.Cup = Put(TEXT("teacup"), In(.33, Top + .003, -.20), FRotator(0, 30, 0)); if (Bare0()) D.Cup->SetVisibility(false); FFBook::Draw(this, FFBook::Blank(this, 8, 8), [](UCanvas*, FVector2D) {}); UTextureRenderTarget2D* Ad = FFBook::Blank(this, 700, 496); FFBook::Draw(this, Ad, [](UCanvas* V, FVector2D Z) { const FLinearColor K(.05f, .045f, .045f, 1); FFBook::Fill(V, 0, 0, Z.X, Z.Y, FLinearColor(.50f, .47f, .39f, 1)); FFBook::Print(V, TEXT("CHESS"), TEXT("Besley-Bold.ttf"), 74, Z.X / 2, 48, K, .5f); FFBook::Fill(V, 60, 160, Z.X - 120, 4, K); FFBook::Print(V, TEXT("E. T. will play anybody"), TEXT("Besley-Medium.ttf"), 48, Z.X / 2, 206, K, .5f); FFBook::Print(V, TEXT("by post."), TEXT("Besley-Medium.ttf"), 48, Z.X / 2, 276, K, .5f); FFBook::Fill(V, 60, 380, Z.X - 120, 3, K); FFBook::Print(V, TEXT("The Clarion"), TEXT("Besley-Medium.ttf"), 30, Z.X / 2, 410, K, .5f); }); D.Came->SetMaterial(0, FFBook::Skin(this, Ad));
		}
		const TCHAR* His = i ? (FPackageName::DoesPackageExist(TEXT("/Game/People/enemy_Emil/enemy_Emil")) ? TEXT("enemy_Emil") : TEXT("enemy_Military_Male_05")) : TEXT("official_Pilot_Male_01"); if (Bare0()) His = i ? TEXT("workwoman_Female_Adult_07") : Desk0() ? TEXT("suit_Business_Male_05") : TEXT("soldier_Military_Male_05"); D.Hand = Fig(His, D.X, 40, 0, TEXT("idle"), false, !Bare0() || (!i && Desk0()) ? TEXT("") : i ? TEXT("ShortOdile") : TEXT("ShortAnsel")); /* the same two as in the shots of their faces: her sleeve is near-black wool, his a soldier's */ D.Hand->bHeld = true; for (const TCHAR* B : {TEXT("Head"), TEXT("LThigh"), TEXT("RThigh")}) D.Hand->Hide(B); D.Hand->AttachToComponent(M.Rig, FAttachmentTransformRules::KeepRelativeTransform); D.Hand->Body->SetCastShadow(false); D.Hand->Show(false);
	}
	Arms = P.D[0].Hand; bHid = false; Self = Fig(TEXT("soldier_Military_Male_05"), 0, 44, 0, TEXT("idle")); Self->Show(false); /* OwnBody asks for the rest of him, though nobody sees it */ P.Sits = [this](int32 i) { for (int32 k : {0, 1}) Ps->D[k].Hand->Show(k == i); Arms = Ps->D[i].Hand; };
	{ USkyLightComponent* L = NewObject<USkyLightComponent>(this); L->SetupAttachment(RootComponent); L->SetMobility(EComponentMobility::Movable); L->SourceType = SLS_SpecifiedCubemap; L->Cubemap = LoadObject<UTextureCube>(nullptr, TEXT("/Game/Night/Office.Office"), nullptr, LOAD_Quiet | LOAD_NoWarn); L->bLowerHemisphereIsBlack = false; L->SetIntensity(.10f); L->SetLightColor(FLinearColor(.62f, .76f, 1)); L->RegisterComponent(); L->RecaptureSky(); Keep.Add(L); }
	FPostProcessSettings& Pp = M.Cam->PostProcessSettings; Pp.bOverride_AutoExposureMethod = true; Pp.AutoExposureMethod = AEM_Manual; Pp.bOverride_AutoExposureApplyPhysicalCameraExposure = true; Pp.AutoExposureApplyPhysicalCameraExposure = false; Pp.bOverride_VignetteIntensity = true; Pp.VignetteIntensity = .5f; Pp.bOverride_FilmGrainIntensity = true; Pp.FilmGrainIntensity = .12f; Pp.bOverride_DynamicGlobalIlluminationMethod = true; Pp.DynamicGlobalIlluminationMethod = EDynamicGlobalIlluminationMethod::Lumen; Pp.bOverride_DepthOfFieldFstop = true; Pp.DepthOfFieldFstop = 11; Pp.bOverride_DepthOfFieldFocalDistance = true; Pp.DepthOfFieldFocalDistance = 60;
	if (Bare0()) Dress(this);
	Every([this](float Dt) { FPost& Q = *Ps; if (!Bare0()) for (FSideOf& D : Q.D) if (D.Wax) D.Lamp->SetIntensity(.34f * (1 + .07f * FMath::Sin(T * 9.1f) + .05f * FMath::Sin(T * 23.7f))); Hand(this, Dt); OwnBody(0); });
}

// ---------------------------------------------------------------- a third of the game
FFBeat FFTownShows(AFFStage* S, FString N); // FFTown.cpp: the place of the new story, on this empty stage
FFBeat AFFStage::Midnight()
{
	if (Shot0().StartsWith(TEXT("t_"))) { co_await FFTownShows(this, Shot0()); co_return; }
	if (Shot0().Len()) { co_await Short(this); co_return; }
	const int32 Nt = FMath::Clamp(Round(TEXT("Night")), 0, 2); FPost& P = *Ps; for (int32 k = 0; k < Till[Nt]; k++) P.B = Made(P.B, Meant(k)); for (FSideOf& D : P.D) for (; D.Seen < Till[Nt] - (D.bWhite ? 1 : 2); D.Seen++) Set(D, Meant(D.Seen)); if (Till[Nt]) { P.Last = Paper(this, Till[Nt] - 1); const int32 L = Till[Nt] - 1; FFBook::Draw(this, P.Last, [L](UCanvas* V, FVector2D) { const FFBook::FHand H = FFBook::Write(Wrote(L), 40, 1050, 82, .10f, 41); FFBook::Ink(V, H, FVector2D(62, 118), 0, H.Num(), FLinearColor(.030f, .045f, .16f, 1), 5.2f, .35f); }); }
	Music(nullptr); Loop(TEXT("room"), .5f); co_await C.Wait(.3f); const float T0 = GetWorld()->GetTimeSeconds(); for (int32 k = Till[Nt]; k < Till[Nt + 1]; k++) { co_await Visits(this, k, k == Till[Nt]); UE_LOG(LogTemp, Display, TEXT("541| post: card %d of %s is written, %.0f s"), k / 2 + 1, (k & 1) ? TEXT("E. T.") : TEXT("H. S."), GetWorld()->GetTimeSeconds() - T0); }
	if (Nt == 2) // he kept that card for five weeks. There is a ring on it from a cup
	{
		FSideOf& D = P.D[0]; P.At = 0; P.Sits(0); AFFHero& M = *Me; M.X = D.X; M.Z = .46; M.Eye = 1.24f; M.Fov = 40; M.Sync(); M.Look(FFSpace::P(D.X - .06, Top, .03)); FFStraight(this); if (D.Card) D.Card->SetVisibility(false); for (; D.Seen < 32; D.Seen++) Set(D, Meant(D.Seen)); AllStand(D); D.Came->SetMaterial(0, FFBook::Skin(this, P.Last)); D.Came->SetVisibility(true); UTextureRenderTarget2D* Rg = P.Last; const FVector Cup0 = D.Cup->GetComponentLocation(), On = D.Came->GetComponentLocation() + FVector(3.4, 1.4, .1);
		co_await Days(this, 0, 35, .17f, [this, Rg, On, Cup0](int32 K) { UStaticMeshComponent* Cp = Ps->D[0].Cup; if (K == 9) Cp->SetWorldLocation(On); if (K == 14) { Cp->SetWorldLocation(Cup0); FFBook::Draw(this, Rg, [](UCanvas* V, FVector2D) { for (int32 a = 0; a < 420; a++) { const double A = a * 2 * PI / 420; FFBook::Dot(V, PW * .5 + 272 + FMath::Cos(A) * 236, PH * .5 + 112 + FMath::Sin(A) * 236, 5 + 3 * FMath::Sin(A * 2.3), FLinearColor(.16f, .075f, .025f, .30f)); } }); } }); co_await C.Sleep(1.4f);
	}
	Hush(); co_await Over(1.2f, [this](float Q) { W->Black = Q; }); W->Black = 1; Leave();
}

#include "FFSeven.inl"
