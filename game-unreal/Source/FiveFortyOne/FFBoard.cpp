// Midnight. A board over black water, your own people for pieces, and the Clock across from you. Across, along, down, back, beside and within. The rules are FFLong's; this is the sitting down to it
#include "FFStage.h"
#include "FFBoardKept.h"
#include "FFCountry.h"
#include "FFDesk.h"
#include "FFFigure.h"
#include "FFHero.h"
#include "FFLong.h"
#include "FFTalk.h"
#include "FFTock.h"
#include "AssetRegistry/AssetRegistryModule.h"
#include "Camera/CameraComponent.h"
#include "Components/ExponentialHeightFogComponent.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Components/PointLightComponent.h"
#include "Components/SkeletalMeshComponent.h"
#include "Components/SkyLightComponent.h"
#include "Components/SpotLightComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/Engine.h"
#include "Engine/GameViewportClient.h"
#include "Engine/SkeletalMesh.h"
#include "Engine/StaticMesh.h"
#include "Engine/TextureCube.h"
#include "GameFramework/PlayerController.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Misc/CommandLine.h"
#include "Misc/Parse.h"
#include "FFGoodHand.inl"
#include "FFLongHead.inl"
#include "ContentStreaming.h"

using namespace Realm;
static double Toward(double A, double B, double K, double Dt) { return FMath::Lerp(A, B, 1 - FMath::Exp(-K * Dt)); }

struct FFFBoard
{
	FLong& G; explicit FFFBoard(FLong& In) : G(In) {} static FLong& Kept();
	static constexpr double SX = 440, SZ = 510, SY = 175, CELL = 52; static FVector Pos(int32 W, int32 T, int32 I) { return FVector(T * SX + (I % 6 - 2.5) * CELL, W * SZ + (I % 36 / 6 - 2.5) * CELL, -(I / 36) * SY); }
	struct FStood { int32 W = 0, T = 0, I = 0, Id = 0; USceneComponent* At = nullptr; UStaticMeshComponent* Sheet = nullptr; AFFFigure* F = nullptr; FVector P = FVector::ZeroVector; float Ry = 0; }; TArray<FStood> Stood; TArray<USceneComponent*> Parts; TMap<int32, AFFFigure*> Who; struct FShown { int32 W, T; bool bNow; }; TArray<FShown> Shown;
	UInstancedStaticMeshComponent *Cells = nullptr, *Posts = nullptr, *Thread = nullptr, *Rings = nullptr, *Past[2] = {}; UMaterialInstanceDynamic* Cloth[2] = {}; TArray<USpotLightComponent*> Lights; TArray<UStaticMeshComponent*> Lamps_; USpotLightComponent *Key = nullptr, *Eye = nullptr; TArray<FString> Bodies;
	double X = 0, Z = 0, D = 12.5, Yaw = .16, Pit = .50, CX = 0, CZ = 0, CD = 16, Aside = 0 /* how far the picture is turned aside, in parts of its width */; FVector Tock = FVector::ZeroVector, TockAt = FVector::ZeroVector; bool bAt = true;
	// your hand
	int32 Sel = -1; std::vector<FMove> Ms; bool bSetup = false, bSwap = false, bOpen = false, bDrag = false, bPress = false; FVector2D Mouse{0, 0}, PressAt{0, 0}; int32 Act = 0; FMove Mv; TSharedPtr<FFFNote> Nt; TSharedPtr<SFFNote> Paper; FString Base, Small; float Sat = 0; TSharedPtr<FFGood::FHand> Hd; double Low = 0, CL = 0; bool bBetter = false; int32 Stared = 0; /* the film's player: his hand; how far down the eye has gone; whether his man has more life left; how often he has been him tonight */ int32 Hov = -1, Ended = 0; // one, his last minute is yours; two, there is nobody of you left
	const FPiece& P(int32 Id) const { return G.Pcs.at(Id); }
	// the card: what matters this moment first and large, then the rest of it, and small at the foot which midnight it is
	FString Word, Where; void Tell(const FString& Big, const FString& L = FString(), const FString& S = FString()) { Nt->Head = Big; Nt->Say(L, S.Len() ? S : Where); }
	void Tell(const FMove& M) { const FPiece& Q = P(M.Id); const FString To = FString::Printf(TEXT("%c%d"), TEXT("ABCDEF")[M.I2 % 6], 6 - M.I2 % 36 / 6); Tell(M.bPast ? FString::Printf(TEXT("Back to night %d"), M.T2 + 1) : M.W2 != M.W ? FString::Printf(TEXT("Beside, into world %d"), M.W2 + 1) : M.Hit ? FString(TEXT("A contest")) : M.I2 / 36 > M.I / 36 ? FString(TEXT("Down, under the board")) : M.I2 / 36 < M.I / 36 ? FString(TEXT("Up, into the light")) : TEXT("To ") + To, Tx(Q.Name) + (Q.bKing ? FString(TEXT(".")) : TEXT(", ") + Tx(Q.Job) + TEXT(".")) + TEXT(" ") + Tx(G.Say(M))); }
	struct FOver { bool bCell = false; int32 W = 0, T = 0, I = 0, Piece = -1; }; FOver Over(const FVector& O, const FVector& Dir) const
	{
		FOver R; double Best = 1e9; for (int32 K = 0; K < Stood.Num(); K++) { const FVector Q = Stood[K].P + FVector(0, 0, 38), V = Q - O; const double Along = V | Dir, Off = (V - Dir * Along).Size(); if (Off < 24 && Along > 0 && Along < Best) { Best = Along; R.Piece = K; } } if (Dir.Z > -.002) return R; Best = 1e9;
		for (const FShown& B : Shown) for (int32 F = 0; F < 2; F++) { const double T = (-F * SY + 1 - O.Z) / Dir.Z; if (T < 0 || T > Best) continue; const FVector H = O + Dir * T; const int32 A = FMath::FloorToInt32((H.X - B.T * SX) / CELL + 3), C = FMath::FloorToInt32((H.Y - B.W * SZ) / CELL + 3); if (A < 0 || C < 0 || A > 5 || C > 5) continue; Best = T; R.bCell = true; R.W = B.W; R.T = B.T; R.I = FLong::Ci(A, C, F); } return R;
	}
	int32 Going(const FOver& O) const { if (O.bCell) for (int32 K = 0; K < int32(Ms.size()); K++) if (Ms[K].W2 == O.W && Ms[K].T2 == O.T && Ms[K].I2 == O.I) return K; return -1; }
};
static TUniquePtr<FLong> One; FLong* FFLongKept() { return One && &One->S == &FFFCountry::Kept() ? One.Get() : nullptr; } FLong& FFLongNew() { One = MakeUnique<FLong>(FFFCountry::Kept()); return *One; }
FLong& FFFBoard::Kept() { if (FLong* Q = FFLongKept()) return *Q; FFLongNew().Begin(); return *One; }

// everything on the table, from what is so
static void Draw(AFFStage* On, FFFBoard& K)
{
	FLong& G = K.G; auto Piece = [](const FString& S) { return LoadObject<UStaticMesh>(nullptr, *FString::Printf(TEXT("/Game/Night/%s.%s"), *S, *S), nullptr, LOAD_Quiet | LOAD_NoWarn); };
	for (USceneComponent* C : K.Parts) if (C) C->DestroyComponent(); K.Parts.Reset(); K.Stood.Reset(); K.Shown.Reset(); K.Sel = -1; TSet<int32> Kept; TArray<FTransform> Ce, Po, Th, Pa[2]; TArray<float> Dk;
	for (int32 W = 0; W < int32(G.Worlds.size()); W++) for (int32 T = FMath::Max(G.Worlds[W].Start, G.Worlds[W].Top() - 6); T <= G.Worlds[W].Top(); T++) K.Shown.Add({W, T, T == G.Worlds[W].Top() && !G.Worlds[W].bDead});
	for (const FFFBoard::FShown& B : K.Shown)
	{
		const FBoard& C = G.At(B.W, B.T); for (int32 I = 0; I < 72; I++)
		{
			const FVector P = FFFBoard::Pos(B.W, B.T, I); Ce.Add(FTransform(FQuat::Identity, P - FVector(0, 0, 5), FVector(FFFBoard::CELL * .985 / 100, FFFBoard::CELL * .985 / 100, .10))); Dk.Add((I % 6 + I % 36 / 6) % 2 ? 1 : 0); const int32 Id = C[I]; if (!Id) continue; const FPiece& Q = K.P(Id); if (!B.bNow) { Pa[Q.bUs ? 0 : 1].Add(FTransform(FQuat(FVector::UpVector, Q.bUs ? PI : 0), P, FVector(.40))); continue; }
			FFFBoard::FStood S; S.W = B.W; S.T = B.T; S.I = I; S.Id = Id; S.P = P; S.Ry = Q.bUs ? PI : 0; S.At = NewObject<USceneComponent>(On); S.At->SetupAttachment(On->GetRootComponent()); S.At->SetMobility(EComponentMobility::Movable); S.At->RegisterComponent(); S.At->SetWorldTransform(FTransform(FQuat(FVector::UpVector, -S.Ry), P, FVector(Q.bKing ? .46 : .40))); K.Parts.Add(S.At);
			auto Add = [&](const FString& Nm, UMaterialInterface* M) { UInstancedStaticMeshComponent* O = NewObject<UInstancedStaticMeshComponent>(On); O->SetupAttachment(S.At); O->SetMobility(EComponentMobility::Movable); O->SetCollisionEnabled(ECollisionEnabled::NoCollision); O->SetStaticMesh(Piece(Nm)); O->InstancingRandomSeed = Id * 131 + 7; if (M) O->SetMaterial(0, M); O->RegisterComponent(); O->AddInstance(FTransform::Identity); K.Parts.Add(O); return O; };
			if (Q.bBed && Q.bUs) Add(TEXT("grave"), nullptr);
			else
			{
				FString Body; if (Q.bUs && !Q.bKing && B.W == G.Cur) { TArray<FString> Fit; const FString Kd = Tx(Q.Body) + TEXT("_"); for (const FString& Nm : K.Bodies) if (Nm.StartsWith(Kd)) Fit.Add(Nm); if (Fit.Num()) Body = Fit[Q.Person % Fit.Num()]; }
				if (Body.Len()) { AFFFigure*& F = K.Who.FindOrAdd(Id); if (!F) { F = On->Fig(*Body, 0, 0, 0, TEXT("idle")); F->Size = .40f; F->Tired = FMath::Clamp(1.05f - Q.Rest / 9.f, .1f, 1.f); F->bLook = true; F->LookAt = [On] { return On->Me->EyeAt(); }; } F->At(P.X / 100, P.Z / 100, P.Y / 100, S.Ry); S.F = F; Kept.Add(Id); }
				S.Sheet = Add(FString::Printf(TEXT("%s%d"), S.F ? TEXT("low") : TEXT("sheet"), Id % 6), K.Cloth[Q.bUs ? 0 : 1]); if (Q.bKing && Q.bUs) Add(TEXT("crown"), nullptr)->SetRelativeLocation(FVector(0, 0, 183));
			}
			K.Stood.Add(S);
		}
		if (B.bNow) for (int32 A : {-1, 1}) for (int32 C_ : {-1, 1}) Po.Add(FTransform(FQuat::Identity, FVector(B.T * FFFBoard::SX + A * 150, B.W * FFFBoard::SZ + C_ * 150, -172), FVector(.05, .05, 3.36)));
	}
	for (auto It = K.Who.CreateIterator(); It; ++It) if (!Kept.Contains(It.Key())) { On->Cast.Remove(It.Value()); It.Value()->Destroy(); It.RemoveCurrent(); }
	auto Fill = [](UInstancedStaticMeshComponent* I, const TArray<FTransform>& X, const TArray<float>* C = nullptr, int32 Per = 0) { I->ClearInstances(); I->AddInstances(X, false, true); if (C) for (int32 N_ = 0; N_ < X.Num(); N_++) I->SetCustomData(N_, MakeArrayView(C->GetData() + N_ * Per, Per)); I->MarkRenderStateDirty(); }; Fill(K.Cells, Ce, &Dk, 1); Fill(K.Posts, Po); for (int32 I : {0, 1}) Fill(K.Past[I], Pa[I]);
	// red thread, from each night to the next, and from where a world came away from another
	auto Sag = [&Th](FVector A, FVector B, double Down) { const FVector M = (A + B) * .5 - FVector(0, 0, Down); FVector Was = A; for (int32 I = 1; I <= 24; I++) { const double T = I / 24.; const FVector P = A * FMath::Square(1 - T) + M * 2 * T * (1 - T) + B * T * T; Th.Add(FTransform(FQuat::FindBetweenNormals(FVector::UpVector, (P - Was).GetSafeNormal()), (P + Was) * .5, FVector(.024, .024, (P - Was).Size() / 100 * 1.04))); Was = P; } };
	for (int32 W = 0; W < int32(G.Worlds.size()); W++) { const FWorld& Q = G.Worlds[W]; const double A = FMath::Max(Q.Start, Q.Top() - 6) * FFFBoard::SX, B = Q.Top() * FFFBoard::SX, Y = W * FFFBoard::SZ; if (B > A) Sag(FVector(A, Y + 162, 12), FVector(B, Y + 162, 12), 12); if (Q.FromW >= 0) Sag(FVector(Q.FromT * FFFBoard::SX, Q.FromW * FFFBoard::SZ + 160, 10), FVector(Q.Start * FFFBoard::SX, Y - 160, 10), -50); } Fill(K.Thread, Th);
	// a lamp over each world that is still going
	TArray<int32> Lv; for (int32 W = 0; W < int32(G.Worlds.size()); W++) if (!G.Worlds[W].bDead) Lv.Add(W); Lv.StableSort([&G](int32 A, int32 B) { return (A == G.Cur) > (B == G.Cur); });
	for (int32 I = 0; I < K.Lights.Num(); I++) { const bool bOn = Lv.IsValidIndex(I); K.Lights[I]->SetIntensity(bOn ? (I ? 190 : 250) : 0); K.Lamps_[I]->SetVisibility(bOn, true); if (!bOn) continue; const FVector P(G.Worlds[Lv[I]].Top() * FFFBoard::SX, Lv[I] * FFFBoard::SZ, 0), L = P + FVector(30, 40, 460); K.Lights[I]->SetWorldLocationAndRotation(L, (P - L).Rotation()); K.Lamps_[I]->SetWorldLocation(P + FVector(30, 40, 640)); }
	const FWorld& W = G.Worlds[G.Cur]; K.X = W.Top() * FFFBoard::SX / 100 - .4; K.Z = G.Cur * FFFBoard::SZ / 100; K.Tock = FVector(W.Top() * FFFBoard::SX / 100 + 1.4, -3.6, K.Z - 7.6);
	const FVector C = FFSpace::P(K.Tock.X, 1.2, K.Tock.Z), L = FFSpace::P(K.Tock.X - 3, 7.5, K.Tock.Z + 9); K.Key->SetWorldLocationAndRotation(L, (C - L).Rotation());
}

static void Show(FFFBoard& K) // gold is quiet, red is somebody, violet has already happened
{
	K.Rings->ClearInstances(); for (const FMove& M : K.Ms) { const int32 I = K.Rings->AddInstance(FTransform(FQuat::Identity, FFFBoard::Pos(M.W2, M.T2, M.I2) + FVector(0, 0, 2), FVector(.47)), true); const float C[3][3] = {{1.5f, 1.05f, .42f}, {2.9f, .10f, .025f}, {.62f, .42f, 2.5f}}; const int32 N_ = M.Hit ? 1 : M.bPast ? 2 : 0; K.Rings->SetCustomData(I, MakeArrayView(C[N_], 3)); } K.Rings->MarkRenderStateDirty();
}
static void Choose(AFFStage* On, FFFBoard& K, int32 S)
{
	K.Sel = S; K.Ms.clear(); if (S < 0) { Show(K); K.Tell(K.Word, K.Base, K.Small); return; } const FFFBoard::FStood& Q = K.Stood[S]; const FPiece& P = K.P(Q.Id); if (!K.bSetup) K.Ms = K.G.Legal(Q.W, Q.I); Show(K); On->Sfx(TEXT("tick"), .5f);
	FString T; if (!P.bBed) { T = Tx(P.Job); T[0] = FChar::ToUpper(T[0]); T += TEXT(". "); } if (!P.bBed && !P.bKing) T += FString::Printf(TEXT("Life left: %d of 9. "), P.Rest); K.Tell(Tx(P.Name), T + FString(UTF8_TO_TCHAR(FLong::Gait(P))) + (!K.bSetup && K.Ms.empty() ? TEXT(" Nowhere to go tonight.") : TEXT("")));
}

// one frame of sitting there: turning it, coming closer, pointing at people
static void Sit(AFFStage* On, FFFBoard& K, float Dt)
{
	AFFHero& M = *On->Me; const double Now = On->C.Real; APlayerController* Pc = ::Cast<APlayerController>(M.Controller); const bool bMine = Pc && !M.bRobot && !M.bHands;
	if (K.bAt)
	{
		float Mx = 0, My = 0; const bool bFree = K.bOpen && !(On->Cn && On->Cn->Busy()); if (bMine && Pc->GetMousePosition(Mx, My))
		{
			const FVector2D At(Mx, My), Dm = At - K.Mouse; K.Mouse = At; if (M.Pressed(TEXT("LeftMouseButton"))) { K.bPress = true; K.PressAt = At; } if (K.bPress && FVector2D::Distance(At, K.PressAt) > 7) K.bDrag = true; if (K.bDrag) { K.Yaw -= Dm.X * .005; K.Pit = FMath::Clamp(K.Pit + Dm.Y * .004, .18, 1.4); } if (M.Pressed(TEXT("MouseScrollUp"))) K.D = FMath::Max(4., K.D * .89); if (M.Pressed(TEXT("MouseScrollDown"))) K.D = FMath::Min(34., K.D * 1.12);
			FVector O, Dir; if (bFree && Pc->DeprojectMousePositionToWorld(O, Dir))
			{
				const FFFBoard::FOver Q = K.Over(O, Dir); const int32 Go = K.Going(Q); int32 Pt = Q.Piece; if (Pt < 0 && Q.bCell) for (int32 I = 0; I < K.Stood.Num(); I++) if (K.Stood[I].W == Q.W && K.Stood[I].T == Q.T && K.Stood[I].I == Q.I) Pt = I; const bool bOurs = Pt >= 0 && K.P(K.Stood[Pt].Id).bUs; Pc->CurrentMouseCursor = Go >= 0 || bOurs ? EMouseCursor::Hand : EMouseCursor::Default;
				const int32 Hv = Go >= 0 ? 1000 + Go : Pt; if (Hv != K.Hov && !K.bDrag) { K.Hov = Hv; if (Go >= 0) K.Tell(K.Ms[Go]); else if (Pt >= 0 && !bOurs && K.Sel < 0) { const FPiece& E = K.P(K.Stood[Pt].Id); if (E.bSeen) K.Tell(Tx(E.Name), FString::Printf(TEXT("One of theirs, %s. Life left: %d of 9. %s"), *Tx(E.Job), E.Rest, UTF8_TO_TCHAR(FLong::Gait(E)))); else K.Tell(TEXT("One of the dead"), TEXT("Under a black shroud. Could be anyone. Could be a hole.")); } else if (K.Sel < 0) K.Tell(K.Word, K.Base, K.Small); }
				if (K.bPress && !M.Key(TEXT("LeftMouseButton"))) // let go: a click, unless it was a turn
				{
					const bool bWas = K.bDrag; K.bPress = K.bDrag = false; if (!bWas)
					{
						if (Go >= 0 && !K.bSwap) { K.Mv = K.Ms[Go]; K.Act = 1; }
						else if (bOurs) { if ((K.bSetup || K.bSwap) && K.Sel >= 0 && K.Sel != Pt) { const FFFBoard::FStood A = K.Stood[K.Sel], B = K.Stood[Pt]; const bool bBy = A.W == B.W && FMath::Abs(A.I % 6 - B.I % 6) <= 1 && FMath::Abs(A.I % 36 / 6 - B.I % 36 / 6) <= 1 && A.I / 36 == B.I / 36; if (K.bSetup || bBy) { FBoard& N_ = K.G.Worlds[A.W].Nights.back(); std::swap(N_[A.I], N_[B.I]); On->Sfx(TEXT("sheet")); if (K.bSetup) { Draw(On, K); Choose(On, K, -1); } else K.Act = 2; } else K.Tell(TEXT("Not from there"), TEXT("They have to be standing next to each other.")); } else Choose(On, K, Pt); }
						else if (Pt < 0) Choose(On, K, -1);
					}
				}
			}
			else if (!M.Key(TEXT("LeftMouseButton"))) K.bPress = K.bDrag = false;
		}
		K.CX = Toward(K.CX, K.X, 5, Now); K.CZ = Toward(K.CZ, K.Z, 5, Now); K.CD = Toward(K.CD, K.D, 6, Now); K.CL = Toward(K.CL, K.Low, 4, Now); const FVector E(K.CX + FMath::Sin(K.Yaw) * FMath::Cos(K.Pit) * K.CD, FMath::Sin(K.Pit) * K.CD - .3 - K.CL, K.CZ + FMath::Cos(K.Yaw) * FMath::Cos(K.Pit) * K.CD), A(K.CX + .25, .15 + K.CD * .028 - K.CL, K.CZ - .5), V = A - E; M.X = E.X; M.Y = E.Y; M.Z = E.Z; const double Yw = FMath::Atan2(-V.X, -V.Z), Pt = FMath::Atan2(V.Y, FMath::Sqrt(V.X * V.X + V.Z * V.Z)), Hw = FMath::Tan(FMath::DegreesToRadians(M.Cam->FieldOfView / 2.));
		// the card lies on the top left of the glass: whichever board he is at steps out from under it, as far as it has to (12-28, 11:05 PM: since the card is larger, two rows of people stood under it)
		double Want = 0; if (K.Nt->bOn) { double Best = 1e9; FVector Lf[6]; for (const FWorld& Wd : K.G.Worlds) if (!Wd.bDead) { const int32 T_ = Wd.Top(); const FVector Md = (FFFBoard::Pos(Wd.Id, T_, 14) + FFFBoard::Pos(Wd.Id, T_, 21)) / 200; if (const double Q = FMath::Square(Md.X - K.CX - K.CD * .05) + FMath::Square(Md.Y - K.CZ + .2); Q < Best) { Best = Q; for (int32 I = 0; I < 6; I++) Lf[I] = FFFBoard::Pos(Wd.Id, T_, I * 6) / 100; } }
			if (Best < 1e8) for (const FVector& Q : Lf) { const FVector Dl(Q.X - E.X, Q.Z - E.Y, Q.Y - E.Z); const double Dp = FMath::Max(.5, Dl | V.GetSafeNormal()), Sx = .5 + .5 * (Dl.X * FMath::Cos(Yw) - Dl.Z * FMath::Sin(Yw)) / (Dp * Hw), Sy = .5 - .5 * (Dl.X * FMath::Sin(Yw) * FMath::Sin(Pt) + Dl.Y * FMath::Cos(Pt) + Dl.Z * FMath::Cos(Yw) * FMath::Sin(Pt)) / (Dp * Hw * 9 / 16); if (Sy < .55) Want = FMath::Max(Want, .385 - Sx); } }
		K.Aside = Toward(K.Aside, FMath::Min(.2, Want), 4, Now); M.Yaw = M.WantYaw = Yw + FMath::Atan(2 * K.Aside * Hw) / FMath::Cos(Pt); M.Pitch = M.WantPitch = FMath::Atan2(V.Y, FMath::Sqrt(V.X * V.X + V.Z * V.Z)); M.Cam->PostProcessSettings.DepthOfFieldFocalDistance = float(V.Size() * 100);
	}
	if (K.Hd) K.Hd->Dot->bSeen = K.bAt && On->W->Black < .05f && M.Lid < .35f && (K.bOpen || (On->Cn && On->Cn->Table));
	K.TockAt = FMath::Lerp(K.TockAt, K.Tock, 1 - FMath::Exp(-1.6 * Now)); On->Ticker->Stand(K.TockAt.X, K.TockAt.Y, K.TockAt.Z, .12f, 2.72f);
	if (K.Sel >= 0 && K.Stood.IsValidIndex(K.Sel)) { FFFBoard::FStood& Q = K.Stood[K.Sel]; const double H = 7 + FMath::Sin(On->T * 3) * 2.5; Q.At->SetWorldLocation(Q.P + FVector(0, 0, H)); if (Q.F) Q.F->Y = (Q.P.Z + H) / 100; } for (int32 I = 0; I < K.Lamps_.Num(); I++) K.Lamps_[I]->SetWorldRotation(FRotator(0, 0, FMath::Sin(On->T * .7f + I * 2) * 1.2f));
	for (const FFFBoard::FStood& Q : K.Stood) if (K.Sel < 0 || &Q != &K.Stood[K.Sel]) { if (Q.F && Q.F->Y != Q.P.Z / 100 && K.bOpen) Q.F->Y = Q.P.Z / 100; }
	if (On->Chance(Dt * 5)) { FFFPuff F; F.P = FFSpace::P(K.CX + On->Rnd(-6, 6), On->Rnd(-2, 3), K.CZ + On->Rnd(-5, 5)); F.S = On->Rnd(50, 160); F.Grow = 15; F.Life = 7; F.A = .030f; F.C = FLinearColor(.10f, .11f, .12f); F.V = FVector(6, 0, 1); F.Seed = On->R.FRand(); F.Roll = On->Rnd(0, 6.28f); On->Puff(F); }
}

// ---------------------------------------------------------------- somebody who understands it, for the film
// "make chess a central theme too. but like 5d chess" (12-27): in the film the long game was over after one careless move, and nobody saw that one can go back, down or beside in it. What he thinks is in FFLongHead.inl; this is the hand
bool FFPlaysWell(int32 Day); extern bool FFHandPicks; // FFGood.cpp
static FVector2D OnGlass(AFFStage* S, const FVector& P) { const UCameraComponent* C = S->Me->Cam; const FVector V = P - C->GetComponentLocation(); const double F = FMath::Max(1., V | C->GetForwardVector()), H = FMath::Tan(FMath::DegreesToRadians(C->FieldOfView / 2.)); return FVector2D(.5 + .5 * (V | C->GetRightVector()) / (F * H), .5 - .5 * (V | C->GetUpVector()) / (F * H * 9 / 16)); }
static FFBeat Aims(AFFStage* S, FVector P, const TCHAR* At, float Fast = 1) { FFGood::FHand& H = *S->Lg->Hd; co_await FFGood::Goes(H, OnGlass(S, P), Fast); if (const FVector2D Q = OnGlass(S, P); FVector2D::Distance(Q, H.Dot->Spot) > .004) co_await FFGood::Goes(H, Q, 2.2f); const FVector2D Q = OnGlass(S, P); if (H.Blind() || Q.X < .02 || Q.X > .98 || Q.Y < .02 || Q.Y > .98) UE_LOG(LogTemp, Display, TEXT("541| his hand on %s: %.2f %.2f%s"), At, Q.X, Q.Y, Q.X < .02 || Q.X > .98 || Q.Y < .02 || Q.Y > .98 ? TEXT(", OUT OF THE PICTURE") : TEXT("")); }
// both of them in one picture, to the right of the note
static FFBeat Frames(AFFStage* S, FVector A, FVector B, float Sec) { FFFBoard* K = S->Lg.Get(); const double L = FVector::Dist2D(A, B) / 100, D = FMath::Clamp(7.6 + L * 1.15, 7.8, 19.), X = (A.X + B.X) / 200 - D * .05, Z = (A.Y + B.Y) / 200 + .2, X0 = K->X, Z0 = K->Z, D0 = K->D, P0 = K->Pit; const bool bUnder = FMath::Min(A.Z, B.Z) < -50; K->Low = bUnder ? .9 : 0; co_await S->C.Tween(Sec, [K, X, Z, D, X0, Z0, D0, P0, P1 = bUnder ? .30 : .50](float Q) { K->X = FMath::Lerp(X0, X, double(Q)); K->Z = FMath::Lerp(Z0, Z, double(Q)); K->D = FMath::Lerp(D0, D, double(Q)); K->Pit = FMath::Lerp(P0, P1, double(Q)); }); co_await S->C.Wait(.45f); }
static FFBeat Presses(AFFStage* S, FString T) // a word on the note
{
	FFFBoard& K = *S->Lg; FFGood::FHand& H = *K.Hd; TArray<TSharedRef<SWidget>> L; const TSharedRef<SWidget> Whole = StaticCastSharedPtr<SWidget>(K.Paper).ToSharedRef(); if (H.Blind()) { K.Paper->Tick(FGeometry::MakeRoot(FVector2f(1600, 900), FSlateLayoutTransform()), 0, .03f); K.Paper->SlatePrepass(1.f); } FFGood::FHand::Look(Whole, T, false, L); if (!L.Num()) { UE_LOG(LogTemp, Display, TEXT("541| the good hand: nothing on the note says %s"), *T); co_return; } if (H.Blind()) co_return;
	const FGeometry G = Whole->GetTickSpaceGeometry(), W = L[0]->GetTickSpaceGeometry(); const FVector2D Sz(G.GetLocalSize()); if (Sz.Y < 8) co_return; co_await FFGood::Goes(H, FVector2D(G.AbsoluteToLocal(W.LocalToAbsolute(FVector2f(FVector2D(W.GetLocalSize()) * .5)))) / Sz); co_await S->C.Wait(.2f); co_await FFGood::Clicks(H); co_await S->C.Wait(.3f);
}
static int32 StoodAt(const FFFBoard& K, int32 W, int32 I) { for (int32 Q = 0; Q < K.Stood.Num(); Q++) if (K.Stood[Q].W == W && K.Stood[Q].I == I) return Q; return -1; }
static const FVector Waist(0, 0, 36);
// two of his people change places: the open grave goes to stand in front of the king
static FFBeat Sets(AFFStage* S)
{
	FFFBoard& K = *S->Lg; FFGood::FHand& H = *K.Hd; co_await S->C.Wait(4.2f); const std::pair<int, int> Sw = FFHead::Shuffle(K.G); const int32 A = Sw.first < 0 ? -1 : StoodAt(K, 0, Sw.first), B = Sw.first < 0 ? -1 : StoodAt(K, 0, Sw.second); if (A < 0 || B < 0) co_return;
	co_await Frames(S, K.Stood[A].P, K.Stood[B].P, 1.6f); co_await Aims(S, K.Stood[A].P + FVector(0, 0, 8), TEXT("the open grave")); co_await FFGood::Clicks(H); Choose(S, K, A); co_await S->C.Wait(5.2f); co_await Aims(S, K.Stood[B].P + Waist, TEXT("whoever stands in front of the king")); co_await S->C.Wait(.4f); co_await FFGood::Clicks(H);
	FBoard& N_ = K.G.Worlds[0].Nights.back(); std::swap(N_[Sw.first], N_[Sw.second]); S->Sfx(TEXT("sheet")); Draw(S, K); Choose(S, K, -1); K.X -= .3; co_await S->C.Wait(1.3f); if (const int32 Kg = StoodAt(K, 0, Sw.second + 6); Kg >= 0) { co_await Aims(S, K.Stood[Kg].P + Waist, TEXT("the king")); co_await FFGood::Clicks(H); Choose(S, K, Kg); co_await S->C.Wait(4.6f); Choose(S, K, -1); }
}
// his move: the note first, then whoever it is, then where to, and what that means
static FFBeat Moves(AFFStage* S)
{
	FFFBoard& K = *S->Lg; FFGood::FHand& H = *K.Hd; FLong& G = K.G; const int32 Night = S->Round(TEXT("Night")); static int32 Had = -1; const bool bFirst = Had != Night; Had = Night;
	if (bFirst && Night) { int32 T0 = 999, T1 = 0, W0 = 99, W1 = 0; for (const FFFBoard::FShown& Q : K.Shown) { T0 = FMath::Min(T0, Q.T); T1 = FMath::Max(T1, Q.T); W0 = FMath::Min(W0, Q.W); W1 = FMath::Max(W1, Q.W); } co_await Frames(S, FFFBoard::Pos(W0, T0, 21), FFFBoard::Pos(W1, T1, 21), 2.2f); co_await S->C.Wait(Night >= FFHead::Finish ? 5.f : 2.8f); } // all of it first: every night there has been, and every world
	if (bFirst) co_await FFGood::Goes(H, FVector2D(.50, .62), .8f); /* his hand lay on the red button while he read, as if he meant to press it (12-28, 9:51 PM) */ co_await S->C.Wait(bFirst ? Night < 2 ? 1.2f + K.Base.Len() / 28.f : 2.4f : 1.1f); const int32 Want = FFHead::Wants(G, Night); const FFHead::FThought Th = FFHead::Think(G, Want); if (!Th.bAny) { K.Act = 3; co_return; }
	const FMove Mv = Th.M; const int32 St = StoodAt(K, Mv.W, Mv.I); if (St < 0) { K.Act = 3; co_return; } const FVector A = K.Stood[St].P, B = FFFBoard::Pos(Mv.W2, Mv.T2, Mv.I2); static const TCHAR* const Nm[] = {TEXT("forward"), TEXT("back"), TEXT("down"), TEXT("beside"), TEXT("a contest"), TEXT("the end")};
	UE_LOG(LogTemp, Display, TEXT("541| the long game, midnight %d, he shows %s (wanted %s): %s, %s. %s %d from the end, his king %s, %d worlds, %d taken, %d lost"), G.Worlds[G.Cur].Top() + 1, Nm[Th.Shows], Nm[Want], *Tx(K.P(Mv.Id).Name), *Tx(K.P(Mv.Id).Job), *Tx(G.Say(Mv)), Th.Left, Th.bSafe ? TEXT("safe") : TEXT("NOT SAFE"), G.Living(), int32(G.Taken.size()), int32(G.Lost.size()));
	if (!Night && bFirst) { int32 E = -1; for (int32 I = 0; I < K.Stood.Num(); I++) if (!K.P(K.Stood[I].Id).bUs && (E < 0 || FMath::Abs(K.Stood[I].I % 6 - 3) + K.Stood[I].I / 6 * -2 < FMath::Abs(K.Stood[E].I % 6 - 3) + K.Stood[E].I / 6 * -2)) E = I; if (E >= 0) { co_await Frames(S, K.Stood[E].P, K.Stood[E].P, 1.4f); co_await Aims(S, K.Stood[E].P + Waist, TEXT("one of the dead")); K.Tell(TEXT("One of the dead"), TEXT("Under a black shroud. Could be anyone. Could be a hole.")); co_await S->C.Wait(3.4f); } }
	if (const int32 Ot = Mv.W != G.Cur ? Mv.W : Mv.W2 != G.Cur ? Mv.W2 : -1; Ot >= 0) { co_await Presses(S, FString::Printf(TEXT("Look at world %d"), Ot + 1)); const FVector Q = FFFBoard::Pos(Ot, G.Worlds[Ot].Top(), 21); co_await Frames(S, Q, Q, 1.8f); co_await S->C.Wait(1.6f); }
	co_await Frames(S, A, A, 1.4f); co_await Aims(S, A + Waist, TEXT("one of his")); co_await FFGood::Clicks(H); Choose(S, K, St); co_await S->C.Wait(bFirst ? 3.2f : 2.0f);
	co_await Frames(S, A, B, 1.5f); co_await Aims(S, B + (Mv.Hit ? Waist : FVector(0, 0, 2)), TEXT("the ring"), .85f); const FString Says = Tx(G.Say(Mv)); K.Tell(Mv); co_await S->C.Wait(FMath::Clamp(1.1f + Says.Len() / 27.f, 1.8f, 6.f)); co_await FFGood::Clicks(H); K.Mv = Mv; K.Act = 1;
}
// a card comes up: he reads it, looks at the other answer, and gives his
static FFBeat Cards(AFFStage* S)
{
	int32 Had = -1; while (S->Lg && S->Lg->Hd)
	{
		co_await S->C.Wait(.1f); if (!S->Lg || !S->Lg->Hd) co_return; if (!S->Cn || !S->Cn->Table || S->Cn->TableId == Had) continue; FFFBoard& K = *S->Lg; FFGood::FHand& H = *K.Hd; FFFCountry& Y = *S->Cn; Had = Y.TableId; const int32 Id = Had, Num = Y.Table->Ways.Num(); const FString Title = Y.Table->Title; int32 Pick = 0, Letters = Y.Table->Body.Len(); for (const FFFWayOut& W : Y.Table->Ways) Letters += W.T.Len();
		if (Title.StartsWith(TEXT("Which world"))) { TArray<int32> Lv; for (int32 I = 0; I < int32(K.G.Worlds.size()); I++) if (!K.G.Worlds[I].bDead) Lv.Add(I); if (K.Ended == 1 && S->Round(TEXT("Night")) >= FFHead::Finish) { for (int32 I = 1; I < Lv.Num(); I++) if (K.G.Worlds[Lv[I]].Snaps.back()->Pop > K.G.Worlds[Lv[Pick]].Snaps.back()->Pop) Pick = I; } } // on the last night he goes where the most people are left; until then he stays with the country he has
		else if (Title.Contains(TEXT(" against "))) { static bool bEver = false; Pick = !K.Stared && (!bEver || !K.bBetter) ? 0 : 1; if (!Pick) { bEver = true; K.Stared++; } }
		Pick = FMath::Clamp(Pick, 0, Num - 1); static int32 Met = 0; const float Read = FMath::Clamp(1.2f + Letters / 30.f, 2.4f, 7.f) * (Title.Contains(TEXT(" against ")) && Met++ > 2 ? .55f : 1); /* the fourth of these reads faster than the first */ co_await S->C.Wait(Read * .55f); if (!Y.Table || Y.TableId != Id) continue; if (Num > 1) { FVector2D To; const int32 Ot = Pick ? 0 : 1; if (H.Written(Y.Table->Ways[Ot].T, false, false, To)) co_await FFGood::Goes(H, To, .9f); } co_await S->C.Wait(Read * .45f); if (!Y.Table || Y.TableId != Id) continue;
		co_await FFGood::Rests(H, Y.Table->Ways[Pick].T); if (!Y.Table || Y.TableId != Id) continue; co_await FFGood::Hits(H, Y.Table->Ways[Pick].T); UE_LOG(LogTemp, Display, TEXT("541| the good hand: %s: %s"), *Title, Y.Table && Y.TableId == Id ? *Y.Table->Ways[Pick].T : TEXT("(gone)")); if (Y.Table && Y.TableId == Id) Y.Choose(Pick);
	}
}

// what the place is made of now, and what happens in it: FFPost.cpp (12-29, the book)
#if 0
void AFFStage::BuildBoard()
{
	Lg = MakeShared<FFFBoard>(FFFBoard::Kept()); FFFBoard& K = *Lg; AFFHero& M = *Me; Land = [](double, double) { return 0.; }; M.Ground = [](float, float) { return 0.f; }; M.bSeated = true; M.bOn = false; M.Hands = 0; M.Bob = 0; M.Sway = 0; M.Eye = 0; M.Fov = 32; M.bBlinks = false; M.PupilBase = 0; M.PupilWant = M.Pupil = FMath::Log2(1.35f);
	auto Of = [](const TCHAR* S) { return LoadObject<UMaterialInterface>(nullptr, *FString::Printf(TEXT("/Game/Night/%s.%s"), S, S), nullptr, LOAD_Quiet | LOAD_NoWarn); }; auto Mesh = [](const TCHAR* S) { return LoadObject<UStaticMesh>(nullptr, *FString::Printf(TEXT("/Game/Night/%s.%s"), S, S), nullptr, LOAD_Quiet | LOAD_NoWarn); }; UStaticMesh *Cube = LoadObject<UStaticMesh>(nullptr, TEXT("/Engine/BasicShapes/Cube.Cube")), *Flat = LoadObject<UStaticMesh>(nullptr, TEXT("/Engine/BasicShapes/Plane.Plane")), *Rod = LoadObject<UStaticMesh>(nullptr, TEXT("/Engine/BasicShapes/Cylinder.Cylinder"));
	auto Dyn = [this](UMaterialInterface* B) { UMaterialInstanceDynamic* D = B ? UMaterialInstanceDynamic::Create(B, this) : nullptr; Keep.Add(D); return D; }; auto Many_ = [this](UStaticMesh* S, UMaterialInterface* Mt, bool bShadow, int32 Customs = 0) { UInstancedStaticMeshComponent* I = NewObject<UInstancedStaticMeshComponent>(this); I->SetupAttachment(RootComponent); I->SetMobility(EComponentMobility::Movable); I->SetCollisionEnabled(ECollisionEnabled::NoCollision); I->SetCastShadow(bShadow); I->SetStaticMesh(S); if (Mt) I->SetMaterial(0, Mt); if (Customs) I->SetNumCustomDataFloats(Customs); I->RegisterComponent(); Keep.Add(I); return I; };
	K.Cells = Many_(Cube, Of(TEXT("M_Cell")), true, 1); K.Posts = Many_(Cube, Of(TEXT("M_Iron")), true); UMaterialInstanceDynamic* Rd = Dyn(Look(TEXT("M_Glow"))); if (Rd) { Rd->SetVectorParameterValue(TEXT("Colour"), FLinearColor(.24f, .010f, .006f)); Rd->SetScalarParameterValue(TEXT("Bright"), 1.6f); } K.Thread = Many_(Rod, Rd, false); K.Rings = Many_(Flat, Of(TEXT("M_Ring")), false, 3);
	for (int32 I : {0, 1}) { K.Cloth[I] = Dyn(Of(TEXT("M_Shroud"))); UMaterialInstanceDynamic* Pm = Dyn(Of(TEXT("M_ShroudPast"))); const FLinearColor Hue_ = I ? FLinearColor(.0205f, .0180f, .0250f) : FLinearColor(.70f, .65f, .55f), Q = I ? FLinearColor(.024f, .010f, .012f) : FLinearColor(.27f, .35f, .42f); if (K.Cloth[I]) { K.Cloth[I]->SetVectorParameterValue(TEXT("Colour"), Hue_); K.Cloth[I]->SetScalarParameterValue(TEXT("Stain"), I ? .25f : .85f); } if (Pm) { Pm->SetVectorParameterValue(TEXT("Colour"), Q); Pm->SetScalarParameterValue(TEXT("There"), I ? .42f : .32f); } K.Past[I] = Many_(Mesh(TEXT("sheetfar")), Pm, false); }
	{ UStaticMeshComponent* Q = NewObject<UStaticMeshComponent>(this); Q->SetupAttachment(RootComponent); Q->SetStaticMesh(Flat); Q->SetMobility(EComponentMobility::Movable); Q->SetCollisionEnabled(ECollisionEnabled::NoCollision); Q->SetCastShadow(false); Q->RegisterComponent(); Q->SetMaterial(0, Of(TEXT("M_Still"))); Q->SetWorldLocation(FVector(0, 0, -330)); Q->SetWorldScale3D(FVector(400, 400, 1)); Keep.Add(Q); }
	auto Spot = [this](float I, FLinearColor Col, float In_, float Out_, float Reach, bool bShadow, float Size) { USpotLightComponent* L = NewObject<USpotLightComponent>(this); L->SetupAttachment(RootComponent); L->SetMobility(EComponentMobility::Movable); L->SetIntensityUnits(ELightUnits::Candelas); L->SetIntensity(I); L->SetLightColor(Col); L->SetInnerConeAngle(In_); L->SetOuterConeAngle(Out_); L->SetAttenuationRadius(Reach); L->SetSourceRadius(Size); L->SetCastShadows(bShadow); L->RegisterComponent(); Keep.Add(L); return L; };
	for (int32 I = 0; I < 5; I++) { K.Lights.Add(Spot(0, FLinearColor(1, .80f, .55f), 8, 35.5f, 1400, I < 2, 9)); K.Lamps_.Add(Put(TEXT("hanging_industrial_lamp"), FVector(0, 0, -9000), FRotator::ZeroRotator, 1.5f)); } K.Key = Spot(520, FLinearColor(1, .64f, .35f), 9, 28.6f, 3000, true, 14); K.Eye = Spot(0, FLinearColor(1, .74f, .48f), 14, 38, 900, true, 7);
	{ USkyLightComponent* L = NewObject<USkyLightComponent>(this); L->SetupAttachment(RootComponent); L->SetMobility(EComponentMobility::Movable); L->SourceType = SLS_SpecifiedCubemap; L->Cubemap = LoadObject<UTextureCube>(nullptr, TEXT("/Game/Night/Office.Office"), nullptr, LOAD_Quiet | LOAD_NoWarn); L->bLowerHemisphereIsBlack = false; L->SetIntensity(.30f); L->SetLightColor(FLinearColor(.62f, .76f, 1)); L->RegisterComponent(); L->RecaptureSky(); UExponentialHeightFogComponent* F = NewObject<UExponentialHeightFogComponent>(this); F->SetupAttachment(RootComponent); F->RegisterComponent(); F->SetFogDensity(.030f); F->SetFogHeightFalloff(.02f); F->SetFogInscatteringColor(FLinearColor(.0021f, .0027f, .0037f)); Keep.Append({L, F}); }
	{ TArray<FAssetData> A; FModuleManager::LoadModuleChecked<FAssetRegistryModule>("AssetRegistry").Get().ScanPathsSynchronous({TEXT("/Game/People")}); FModuleManager::LoadModuleChecked<FAssetRegistryModule>("AssetRegistry").Get().GetAssetsByPath(TEXT("/Game/People"), A, true); for (const FAssetData& D : A) if (D.AssetClassPath == USkeletalMesh::StaticClass()->GetClassPathName()) K.Bodies.Add(D.AssetName.ToString()); K.Bodies.Sort(); }
	FPostProcessSettings& Pp = M.Cam->PostProcessSettings; Pp.bOverride_AutoExposureMethod = true; Pp.AutoExposureMethod = AEM_Manual; Pp.bOverride_AutoExposureApplyPhysicalCameraExposure = true; Pp.AutoExposureApplyPhysicalCameraExposure = false; Pp.bOverride_BloomIntensity = true; Pp.BloomIntensity = .5f; Pp.bOverride_VignetteIntensity = true; Pp.VignetteIntensity = .5f; Pp.bOverride_FilmGrainIntensity = true; Pp.FilmGrainIntensity = .16f; Pp.bOverride_ColorSaturation = true; Pp.ColorSaturation = FVector4(.97, .97, .97, 1); Pp.bOverride_ColorContrast = true; Pp.ColorContrast = FVector4(1.07, 1.07, 1.07, 1); Pp.bOverride_DynamicGlobalIlluminationMethod = true; Pp.DynamicGlobalIlluminationMethod = EDynamicGlobalIlluminationMethod::Lumen; Pp.bOverride_ReflectionMethod = true; Pp.ReflectionMethod = EReflectionMethod::Lumen; Pp.bOverride_MotionBlurAmount = true; Pp.MotionBlurAmount = .2f;
	Pp.bOverride_DepthOfFieldFstop = true; Pp.DepthOfFieldFstop = 2.8f; Pp.bOverride_DepthOfFieldSensorWidth = true; Pp.DepthOfFieldSensorWidth = 110; Pp.bOverride_DepthOfFieldFocalDistance = true; Pp.DepthOfFieldFocalDistance = 1250;
	Ticker = GetWorld()->SpawnActor<AFFTock>(); Ticker->Tip = -.42f; Ticker->Lid = .7f; Ticker->LookAt = [this] { return Me->EyeAt(); }; K.Nt = MakeShared<FFFNote>(); K.Paper = SNew(SFFNote).Note(K.Nt); if (GEngine && GEngine->GameViewport) GEngine->GameViewport->AddViewportWidgetContent(K.Paper.ToSharedRef(), 8);
	Draw(this, K); K.CX = K.X; K.CZ = K.Z; K.TockAt = K.Tock; Ticker->Stand(K.TockAt.X, K.TockAt.Y, K.TockAt.Z, .12f, 2.72f); Ticker->Wake(); Sheet(true); Every([this](float Dt) { if (Lg->Hd) { LockT = 0; bSkips = false; } /* the other hands of a test press Space, and everything ran by from there on */ Sit(this, *Lg, Dt); });
}
#endif

// ---------------------------------------------------------------- somebody crosses the board
void FFStraight(AFFStage* S); // FFUp.cpp: a cut, not a blink
bool FFAlone(const TCHAR* Map);
FFBeat AFFStage::Glides(int32 Stood_, bool bOurs)
{
	FFFBoard& K = *Lg; if (!K.Stood.IsValidIndex(Stood_)) co_return; K.Sel = -1; const FFFBoard::FStood Q = K.Stood[Stood_]; const FVector A = Q.P, B = FFFBoard::Pos(K.Mv.W2, K.Mv.T2, K.Mv.I2); const double Far = FVector::Dist(A, B) / 100, H = 50 + Far * 16; const FQuat Q0 = Q.At->GetComponentQuat(); Sfx(TEXT("sheet"));
	co_await C.Tween(FMath::Clamp(.6f + float(Far) * .08f, .6f, 1.8f), [Q, A, B, H, Q0](float T_) { const FVector P = FMath::Lerp(A, B, double(T_)) + FVector(0, 0, FMath::Sin(T_ * PI) * H); if (!IsValid(Q.At)) return; Q.At->SetWorldLocationAndRotation(P, FQuat(FVector::YAxisVector, -FMath::Sin(T_ * 6.28f) * .1f) * Q0); if (Q.F) Q.F->At(P.X / 100, P.Z / 100, P.Y / 100, Q.Ry); }); Sfx(TEXT("thud"), .5f);
}

// "Whoever shuts their eyes first", and she sat there in dark glasses (12-28, 9:58 PM). These were all looked at from the front, in the works, the ward, the bread queue, the paper and the censor’s room, and none of them wears any
namespace Realm { bool IsWoman(const std::string& Name); }
static FString Bare(const FFFBoard& K, const FPiece& Q, int32 Id)
{
	if (FString Asked; FParse::Value(FCommandLine::Get(), TEXT("FFDuel="), Asked) && K.Bodies.Contains(Asked)) return Asked; // who stands in the duel, for a test
	static const TCHAR* const L[] = {TEXT("lady_Business_Female_03"), TEXT("suit_Business_Male_04"), TEXT("official_Pilot_Male_02"), TEXT("surgeon_Medical_Female_01"), TEXT("workwoman_Female_Adult_07"), TEXT("workwoman_Female_Adult_04"), TEXT("worker_Construction_Male_02"), TEXT("worker_Construction_Male_04"), TEXT("worker_Construction_Male_06"), TEXT("man_Male_Adult_05"), TEXT("man_Male_Adult_07"), TEXT("man_Wood_Male_01"), TEXT("woman_Female_Adult_02"), TEXT("woman_Female_Adult_09"), TEXT("woman_Female_Adult_15"), TEXT("granny_Business_Female_02")};
	TArray<FString> Fit, All; const FString Kd = Tx(Q.Body) + TEXT("_"); for (const TCHAR* N_ : L) if (K.Bodies.Contains(N_)) { All.Add(N_); if (FString(N_).StartsWith(Kd)) Fit.Add(N_); } /* a soldier or a clerk has no bare face of his own: Casimir Voss came as a woman with red hair (film, 31, 12-29) */ if (!Fit.Num()) for (const FString& N_ : All) if (N_.Contains(TEXT("_Female_")) == Realm::IsWoman(Q.Name) && !N_.StartsWith(TEXT("granny_"))) Fit.Add(N_); if (!Fit.Num()) Fit = All; if (!Fit.Num()) Fit = K.Bodies; return Fit.Num() ? Fit[Id % Fit.Num()] : FString();
}
// ---------------------------------------------------------------- two of them on one square
FFBeat AFFStage::Meet(int32 Came, int32 Was, bool bOurs, TSharedRef<int32> Who) // nought, whoever came; one, whoever was there; two, neither
{
	FFFBoard& K = *Lg; const FPiece A = K.P(Came), D = K.P(Was); *Who = FLong::Duel(A, D); const int32 Mine = bOurs ? Came : Was, Against = bOurs ? Was : Came; const FPiece &Us = bOurs ? A : D, &Them = bOurs ? D : A;
	for (FFFBoard::FStood& Q : K.Stood) if (Q.Id == Against && Q.Sheet && !Them.bBed) { UStaticMeshComponent* Sh = Q.Sheet; Sfx(TEXT("sheet")); if (!Them.bKing) { if (const FString Fit = Bare(K, Them, Against); Fit.Len()) { AFFFigure*& F = K.Who.FindOrAdd(Against); if (!F) { F = Fig(*Fit, 0, 0, 0, TEXT("idle")); F->Size = .40f; F->Tired = FMath::Clamp(1.05f - Them.Rest / 9.f, .1f, 1.f); } const FVector P = Q.At->GetComponentLocation(); F->At(P.X / 100, P.Z / 100, P.Y / 100, Q.Ry); Q.F = F; } } co_await C.Tween(.55f, [Sh](float T_) { if (IsValid(Sh)) Sh->SetRelativeScale3D(FVector(1 + T_ * .5f, 1 + T_ * .5f, FMath::Max(.03f, 1 - T_))); }); break; }
	if (Us.bBed || Them.bBed || Us.bKing || Them.bKing) { co_await C.Sleep(.7f); co_return; }
	FFFTable T_; T_.Title = FString::Printf(TEXT("%s against %s"), *Tx(Us.Name), *Tx(Them.Name)); T_.From = FString::Printf(TEXT("%s, %s"), bOurs ? TEXT("whoever that turns out to be") : TEXT("who has come for them"), *Tx(Them.Job)); T_.Body = TEXT("It is settled by looking. Whoever shuts their eyes first is dead."); T_.Ways = {{FString::Printf(TEXT("Be %s"), *Tx(Us.Name)), FString::Printf(TEXT("Keep them open yourself. Life left: %d against %d."), Us.Rest, Them.Rest)}, {TEXT("Let them settle it"), Us.Rest > Them.Rest ? TEXT("The one with more life left wins. That is yours.") : Us.Rest == Them.Rest ? TEXT("As tired as each other. Both would go.") : TEXT("The one with more life left wins. That is theirs.")}};
	K.bBetter = Us.Rest > Them.Rest; TSharedRef<int32> Which = MakeShared<int32>(-1); co_await Pick(MoveTemp(T_), Which); if (*Which != 0) co_return; TSharedRef<int32> Shut_ = MakeShared<int32>(0); co_await Stare(Mine, Against, Shut_); *Who = *Shut_ == 2 ? 2 : (*Shut_ == 0) == bOurs ? 0 : 1; // Stare: nought, yours are still open
}

// face to face, standing on the water. Everybody in this country is tired
FFBeat AFFStage::Stare(int32 Mine, int32 Against, TSharedRef<int32> Who)
{
	FFFBoard& K = *Lg; AFFHero& M = *Me; const FPiece Us = K.P(Mine), Them = K.P(Against); const FVector Home = K.Tock; const double X0 = -90, Y0 = -3.28;
	const FString Fit = Bare(K, Them, Against); if (!Fit.Len()) co_return; AFFFigure* F = Fig(*Fit, X0, 0, 0, TEXT("idle")); /* her loose hair is painted less than half as bright as the hair on her head: under this lamp the parting was a pale patch (44, 12-29); only in the duel, in the senate it came out too brown */ if (Fit.Contains(TEXT("lady_Business_Female_03"))) for (int32 i = 0; i < F->Body->GetNumMaterials(); i++) if (UMaterialInterface* H = F->Body->GetMaterial(i); H && H->GetName() == TEXT("MI_lady_Business_Female_03_hair")) if (UMaterialInstanceDynamic* I = F->Body->CreateDynamicMaterialInstance(i, H)) I->SetVectorParameterValue(TEXT("Tint"), FLinearColor(2.3f, 2.3f, 2.3f)); F->At(X0, Y0, 0, 0); F->Tired = .6f; F->bWake = true; F->bLook = true; F->LookAt = [this] { return Me->EyeAt(); }; F->Name = Tx(Them.Name); IStreamingManager::Get().AddViewLocation(FFSpace::P(X0, -1.7, 1), 1, false, 2); co_await C.Sleep(.5f); /* he is dressed and standing before anybody sees him; the board is still there meanwhile */ K.bAt = false; K.Nt->bOn = false;
	K.Tock = K.TockAt = FVector(X0 + 1.6, -3.9, -13); Ticker->Mood = -.6f; const float Tip0 = Ticker->Tip; Ticker->Tip = -.1f; const FVector La = FFSpace::P(X0 - .35, Y0 + (Fit.Contains(TEXT("man_Wood_Male_01")) || Fit.Contains(TEXT("official_Pilot_Male_02")) ? 1.75 : 2.5) /* in under a brim */, 1.35) /* from further in front: under a brow lit from above nobody sees a lid come down */, Lb = FFSpace::P(X0, Y0 + 1.5, 0); K.Eye->SetWorldLocationAndRotation(La, (Lb - La).Rotation()); K.Eye->SetIntensity(17); M.X = X0 + .04; M.Y = Y0; M.Z = 1.02; M.Eye = 1.60f; M.Sway = 1; M.Yaw = M.WantYaw = 0; M.Pitch = M.WantPitch = 0; M.Fov = 44; FPostProcessSettings& Pp = M.Cam->PostProcessSettings; Pp.DepthOfFieldSensorWidth = 42; Pp.DepthOfFieldFstop = 1.8f; Pp.DepthOfFieldFocalDistance = 92; Hush(); Music(nullptr); Loop(TEXT("wind"), .25f); M.Sync(); /* the eye goes there first: Look reckons from where it stands */ M.Look(F->Head()); M.Yaw = M.WantYaw; M.Pitch = M.WantPitch; FFStraight(this); co_await C.Sleep(.9f); C.Run(Tock(TEXT("Whoever shuts their eyes first. That’s all it’s ever been."))); co_await C.Sleep(1.2f);
	struct FLook { float Me_ = .1f, Them_ = .1f, T = 0, Fresh = 1, OutM = 0, OutT = 0, Hb = 0, Jerk = 1.5f; int32 Over = -1; }; TSharedRef<FLook> L = MakeShared<FLook>(); Hint(TEXT("SPACE   wrench them open. Not too often: it works less each time"), 7);
	const int32 Id = Every([this, L, F, Us, Them, &M](float Dt)
	{
		if (L->Over >= 0) return; L->T += Dt; const float Late = 1 + L->T * .045f; L->Me_ = FMath::Clamp(L->Me_ + Dt * (.135f + .030f * (9 - Us.Rest)) * Late * (1 + .4f * FMath::Sin(L->T * 1.7f)), 0.f, 1.f); L->Them_ = FMath::Clamp(L->Them_ + Dt * (.140f + .030f * (9 - Them.Rest)) * Late * (1 + .4f * FMath::Sin(L->T * 1.3f + 2)), 0.f, 1.f); L->Fresh = FMath::Min(1.f, L->Fresh + Dt / (.85f + L->T * .03f + (9 - Us.Rest) * .05f));
		const bool bTry = M.bRobot || M.bHands ? L->Me_ > .58f && L->Fresh > .9f && Chance(Dt * 7) : M.Pressed(TEXT("SpaceBar")) || M.Pressed(TEXT("LeftMouseButton")); if (bTry) { L->Me_ = FMath::Max(0.f, L->Me_ - .82f * L->Fresh * L->Fresh); if (L->Fresh > .6f) Sfx(TEXT("gasp"), .4f); L->Fresh = 0; M.Shake = .25f; }
		if ((L->Jerk -= Dt) < 0) { L->Jerk = Rnd(.5f, 1.3f); if (L->Them_ > Rnd(.45f, .95f)) { const float Left = FMath::Max(.12f, 1 - L->T / (12 + Them.Rest * 2.4f)); L->Them_ = FMath::Max(0.f, L->Them_ - Rnd(.45f, .85f) * Left); } }
		if ((L->Hb -= Dt) < 0) { L->Hb = FMath::Lerp(.95f, .55f, FMath::Min(1.f, L->T / 25)); Sfx(TEXT("heart"), .8f); } M.Lid = M.LidWant = FMath::Pow(L->Me_, 1.25f) * .97f; const float Heavy = FMath::Square(L->Me_); /* only once his eyes are really going */ M.Blur = Heavy * .42f; M.Double = Heavy * .55f; M.Fov = FMath::FInterpTo(M.Fov, 21.f, Dt, Lg->Hd ? .5f : .22f); M.Look(F->Head()); F->LidSet = 1 - FMath::Pow(L->Them_, 1.2f); W->Beat = Lg->Hd ? -1 : L->Fresh; /* no bar across his mouth in a film */
		L->OutM = L->Me_ >= .995f ? L->OutM + Dt : 0; L->OutT = L->Them_ >= .995f ? L->OutT + Dt : 0; if (L->OutM > .55f && L->OutT > .15f) L->Over = 2; else if (L->OutM > .55f) L->Over = 1; else if (L->OutT > .55f) L->Over = 0;
	});
	co_await C.UntilOr([L] { return L->Over >= 0; }, 75); Stop(Id); W->Beat = -1; W->HintT = 0; if (L->Over < 0) L->Over = L->Me_ < L->Them_ ? 0 : 1; *Who = L->Over; M.Blur = M.Double = 0;
	if (L->Over == 0) { M.LidWant = 0; F->LidSet = 0; F->bAlive = false; F->bLook = false; Sfx(TEXT("whoosh"), .5f); C.Run(Tock(TEXT("Still open. Look at you."))); co_await C.Tween(3.2f, [F](float T_) { F->Y = -3.28 - 2.05 * T_ * T_; F->Rx = -.10f * T_; }); } // and down they go
	else { co_await Lids(1, .3f); W->Black = 1; co_await Tock(TEXT("There we are. Shh.")); }
	Cast.Remove(F); F->Destroy(); K.Eye->SetIntensity(0); K.Tock = K.TockAt = Home; Ticker->Tip = Tip0; Ticker->Mood = 0; M.Eye = 0; M.Sway = 0; M.Fov = 32; M.Tilt = 0; Pp.DepthOfFieldSensorWidth = 110; Pp.DepthOfFieldFstop = 2.8f; K.bAt = true; Hush(TEXT("wind")); Loop(TEXT("room"), .8f); Music(TEXT("chess")); K.Nt->bOn = true; FFStraight(this); co_await C.Sleep(.5f);
}

// the king is called You, and "You is gone." stood on the card (12-28, 9:14 PM)
static FString FFDoes(const FString& Whose, const TCHAR* His_, const TCHAR* Yours_) { return Whose == TEXT("You") ? FString(TEXT("You ")) + Yours_ : Whose + TEXT(" ") + His_; }
// ---------------------------------------------------------------- the first time
FFBeat AFFStage::Setting()
{
	FFFBoard& K = *Lg; K.bSetup = true; K.bOpen = true; K.Where = TEXT("The Long Game."); K.Word = TEXT("Your people"); K.Base = TEXT("Covered already, to save time. Click two of them to swap places. The other side cannot see who is who, and you cannot see them."); K.Small = K.Hd ? K.Where : K.Where + TEXT(" Drag to turn. Scroll to come closer."); K.Nt->Ways = {TEXT("Leave them like that")}; K.Nt->Did = -1; K.Nt->bOn = true; K.Tell(K.Word, K.Base, K.Small); bool bSaid = false;
	C.Run([](AFFStage* S, bool* bDone) -> FFBeat { for (const TCHAR* L : {TEXT("Oh, this? It’s just something I do to pass me. Sit down."), TEXT("Those are your people. Those are mine. One move a midnight, and you can move six ways: across, along, down, back, beside and within."), TEXT("Back is back in time. I’d be careful with that one. I live there.")}) co_await S->Tock(L); *bDone = true; }(this, &bSaid));
	if (K.Hd) { co_await Sets(this); co_await C.Until([&bSaid] { return bSaid; }); co_await Presses(this, TEXT("Leave them like that")); K.Nt->Did = 0; }
	else if (Me->bRobot || Me->bHands) { co_await C.Until([&bSaid] { return bSaid; }); K.Nt->Did = 0; } co_await C.Until([&K] { return K.Nt->Did == 0; }); co_await C.Until([&bSaid] { return bSaid; }); K.bSetup = K.bOpen = false; Choose(this, K, -1); K.Nt->Did = -1;
}

// ---------------------------------------------------------------- your move, and then his
// what he says when one of his own falls: one after the other, and then nothing for a while. By chance it was the same line twice in one night (12-28, 11:12 PM)
// counted by those already taken, which is saved: counted from the start of the program, "I liked him" came in three nights of the film (31, 37, 12-29)
static const TCHAR* Mourns(size_t Fell, const std::string& Name) { switch ((Fell + 4) % 5) { case 0: return Realm::IsWoman(Name) ? TEXT("") : TEXT("Oh. I liked him."); /* of a woman he says nothing: nobody recorded "her" */ case 1: return TEXT("You do know they’re the same people as yours. I just do them in black."); default: return TEXT(""); } }
FFBeat AFFStage::Turned()
{
	FFFBoard& K = *Lg; FLong& G = K.G; FCountry& S = G.S; AFFHero& M = *Me; const FWorld& W0 = G.Worlds[G.Cur]; const int32 Alive = G.Living(); K.Word = TEXT("Your move"); K.Where = FString::Printf(TEXT("Midnight %d. World %d%s."), W0.Top() + 1, G.Cur + 1, Alive > 1 ? *FString::Printf(TEXT(" of %d still going"), Alive) : TEXT("")); K.Base = Round(TEXT("Night")) == 1 ? TEXT("Try sending someone back a night. The country goes with them.") : TEXT("One move a night. Click one of your people, then a ring. Gold is quiet. Red is a contest. Violet is a night that has already happened."); K.Small = K.Hd ? K.Where : K.Where + TEXT(" Drag to turn. Scroll to come closer."); K.Nt->Ways = {TEXT("Swap shrouds"), TEXT("Do nothing")}; TArray<int32> Others; if (Alive > 1) for (int32 I = 0; I < int32(G.Worlds.size()); I++) if (!G.Worlds[I].bDead && I != G.Cur) { Others.Add(I); K.Nt->Ways.Add(FString::Printf(TEXT("Look at world %d"), I + 1)); }
	K.Nt->bOn = true; K.Nt->Did = -1; K.Act = 0; K.bSwap = false; K.bOpen = true; Choose(this, K, -1); float Sat = 0; if (K.Hd) { K.D = 9.8; K.Pit = .50; K.Low = 0; co_await Moves(this); }
	while (!K.Act)
	{
		co_await C.Wait(0); Sat += C.Real; const int32 Did = K.Nt->Did; K.Nt->Did = -1; if (Did == 1) K.Act = 3; else if (Did == 0) { if (K.Sel < 0) K.Tell(TEXT("Who?"), TEXT("Click someone first. Then “Swap shrouds”, then the person beside them. Nobody across the table will know.")); else { K.bSwap = true; K.Tell(TEXT("With whom?"), FString::Printf(TEXT("Who trades shrouds with %s?"), *Tx(K.P(K.Stood[K.Sel].Id).Name))); } } else if (Did > 1 && Others.IsValidIndex(Did - 2)) { K.X = G.Worlds[Others[Did - 2]].Top() * FFFBoard::SX / 100; K.Z = Others[Did - 2] * FFFBoard::SZ / 100; }
		if ((M.bRobot || M.bHands) && Sat > 2.4f) { std::vector<FMove> All; int32 St = -1; for (int32 I = 0; I < K.Stood.Num(); I++) if (K.P(K.Stood[I].Id).bUs) for (const FMove& Q : G.Legal(K.Stood[I].W, K.Stood[I].I)) if (Q.W == G.Cur) All.push_back(Q); if (All.empty()) { K.Act = 3; break; } FMove Best = All[size_t(R.RandRange(0, int32(All.size()) - 1))]; for (const FMove& Q : All) if (Q.Hit && !K.P(Q.Id).bKing) { Best = Q; break; } for (int32 I = 0; I < K.Stood.Num(); I++) if (K.Stood[I].Id == Best.Id && K.Stood[I].W == Best.W) St = I; Choose(this, K, St); co_await C.Sleep(1.8f); K.Mv = Best; K.Act = 1; }
	}
	K.bOpen = false; K.bSwap = false; K.Ms.clear(); Show(K); K.Nt->Ways.Reset(); FString Last_ = TEXT("nothing at all"); TArray<const TCHAR*> Said_; auto Find_ = [&K](int32 Id, int32 Wn) { for (int32 I = 0; I < K.Stood.Num(); I++) if (K.Stood[I].Id == Id && K.Stood[I].W == Wn) return I; return -1; }; static int32 Splits = 0; int32 Made = -1;
	const double D0 = K.D; auto Near_ = [this, D0](const FMove* Q_) { FFFBoard& Bd_ = *Lg; if (Q_) { const FVector S_ = FFFBoard::Pos(Q_->W2, Q_->T2, Q_->I2); Bd_.X = (S_.X + Q_->T2 * FFFBoard::SX) / 200; Bd_.Z = (S_.Y + Q_->W2 * FFFBoard::SZ) / 200; } Bd_.Low = Q_ && FMath::Max(Q_->I, Q_->I2) >= 36 ? .9 : 0; /* and lower, for somebody under the board */ Go(1.1f, [this, F_ = Bd_.D, To = Q_ ? FMath::Min(D0, 8.8) : D0](float T_) { if (Lg) Lg->D = FMath::Lerp(F_, To, double(FMath::SmoothStep(0.f, 1.f, T_))); }); }; // nearer while somebody crosses: the whole game was a patch in the middle, and nobody saw how the king went (12-28, 9:14 PM)
	if (K.Act == 1)
	{
		const FMove Mv_ = K.Mv; Near_(&Mv_); const FPiece A = K.P(Mv_.Id); K.Tell(Mv_); co_await Glides(Find_(Mv_.Id, Mv_.W), true); TSharedRef<int32> Who = MakeShared<int32>(0); if (Mv_.Hit) { K.Tell(TEXT("The shroud comes off")); co_await Meet(Mv_.Id, Mv_.Hit, true, Who); } const bool bKing = Mv_.Hit && K.P(Mv_.Hit).bKing, bHole = Mv_.Hit && K.P(Mv_.Hit).bBed; Last_ = Tx(A.Name) + TEXT(" moved ") + Tx(G.Say(Mv_)).ToLower(); Made = G.Apply(Mv_, *Who); if (bKing && *Who == 0) K.Ended = 1; if (Made >= 0) G.WakeIn(Made); /* and the country goes back with them. The card has always said so, and until 12-28 it stayed where it was */ Draw(this, K);
		if (Mv_.Hit) { K.Tell(bKing && *Who == 0 ? FFDoes(Tx(A.Name), TEXT("takes the king."), TEXT("take the king.")) : *Who == 0 ? FFDoes(Tx(A.Name), TEXT("keeps the square."), TEXT("keep the square.")) : *Who == 1 ? FFDoes(Tx(A.Name), TEXT("does not come back."), TEXT("do not come back.")) : FString(TEXT("Neither of them gets up."))); Said_.Add(bKing && *Who == 0 ? TEXT("You’ve got my last minute. Keep it. I’ve got another.") : bHole && *Who == 1 ? TEXT("Down he goes. They will keep putting that there.") : *Who == 2 ? TEXT("Both of them. That’s what I call being on time.") : *Who == 1 ? TEXT("That one was called something. It’ll come to me.") : Mourns(G.Taken.size(), K.P(Mv_.Hit).Name)); if (!*Said_.Last()) Said_.Pop(); } else if (Made >= 0) Said_.Add(Splits++ ? TEXT("That’s another world you’ve left running. Who’s paying for that?") : TEXT("You’ve gone back. Everybody goes back. There’s a second lot of you now, and they’re not even tired yet.")); co_await C.Sleep(1.1f);
	}
	else if (K.Act == 2) { Last_ = TEXT("two of them swapped shrouds"); Draw(this, K); K.Tell(TEXT("Nobody saw that")); Said_.Add(TEXT("I saw that. I didn’t, but I’d like you to think I did.")); co_await C.Sleep(.9f); } else Said_.Add(TEXT("Nothing. Bold. That’s what the ones in the ground do."));
	// the other side
	std::vector<FMove> Em = G.Theirs(); if (Em.size() > 4) Em.resize(4); if (K.Hd && K.Ended == 1) { Em.clear(); co_await C.Sleep(1.2f); } if (Em.empty() && Said_.Num()) { co_await Tock(Said_[0]); co_await C.Sleep(K.Hd ? 3.4f : 1.6f); } /* he has nobody left to move, and says it all the same */ if (!Em.empty()) K.Tell(TEXT("The other side is thinking"), TEXT("You can hear it.")); static const TArray<const TCHAR*> Talk_ = {TEXT("Take your time. I’ve got all of it."), TEXT("I move. You die. It’s a good arrangement for one of us."), TEXT("You know he’s got a mother. The one you just moved."), TEXT("Nobody ever beats me. They just stop looking at me."), TEXT("Bold. Pointless, but the lighting’s nice."), TEXT("You keep going back to that night like it owes you money."), TEXT("In another world you’re winning. I checked. They’re insufferable."), TEXT("I’d tell you what’s under that sheet but you’d only make it weird."), TEXT("Ooh. That was somebody’s Tuesday."), TEXT("One each, so far. I’m not counting. I’m a clock, I’m always counting.")}; static TSet<int32> Used;
	if (!Em.empty())
	{
		TArray<int32> Left; for (int32 I = 0; I < Talk_.Num(); I++) if (!Used.Contains(I) && (I != 5 || Splits) && (I != 6 || G.Living() > 1) && (I != 9 || (G.Taken.size() == G.Lost.size() && !G.Lost.empty()))) Left.Add(I); if (Left.Num() < 2) { Used.Reset(); Left = {0, 3, 4, 7, 8}; } TArray<FString> Mo, Li; for (const FMove& Q : Em) Mo.Add(Tx(G.Say(Q))); for (int32 I : Left) Li.Add(Talk_[I]);
		struct FMind_ { bool bIn = false; int32 Mv = -1, Ln = -1; }; TSharedRef<FMind_> Th = MakeShared<FMind_>(); FFTalk::Across(S, Mo, Li, Last_, FString::Printf(TEXT("%d of their people taken, %d of yours."), int32(G.Taken.size()), int32(G.Lost.size())), [Th](int32 A, int32 B) { Th->Mv = A; Th->Ln = B; Th->bIn = true; }); if (Said_.Num()) co_await Tock(Said_[0]); else for (int32 I = 0; I < 4; I++) { Sfx(TEXT("tick"), .7f); co_await C.Sleep(.42f); } for (int32 I = 0; I < 20 && !Th->bIn; I++) { Sfx(TEXT("tick"), .6f); co_await C.Sleep(.5f); }
		const FMove Q = Em[Th->Mv >= 0 ? size_t(Th->Mv) : S.Chance(.7) ? 0 : size_t(S.Roll() * Em.size())]; if (!Said_.Num()) { const int32 I = Th->Ln >= 0 ? Left[Th->Ln] : Left[R.RandRange(0, Left.Num() - 1)]; Used.Add(I); C.Run(Tock(Talk_[I])); }
		Near_(&Q); co_await C.Sleep(.9f); K.Mv = Q; co_await Glides(Find_(Q.Id, Q.W), false); TSharedRef<int32> Who = MakeShared<int32>(0); FString Hit_; if (Q.Hit) { Hit_ = Tx(K.P(Q.Hit).Name); K.Tell(FString::Printf(TEXT("They have come for %s"), Hit_ == TEXT("You") ? TEXT("you") : *Hit_)); co_await C.Sleep(1); co_await Said(TEXT("Clock"), .1f, 6); co_await Meet(Q.Id, Q.Hit, false, Who); } const bool bKing = Q.Hit && K.P(Q.Hit).bKing, bHole = Q.Hit && K.P(Q.Hit).bBed; co_await C.Sleep(.8f); const int32 Theirs_ = G.Apply(Q, *Who); Draw(this, K); Near_(nullptr);
		if (Q.Hit) { K.Tell(*Who == 1 ? FFDoes(Hit_, TEXT("is still standing."), TEXT("are still standing.")) : *Who == 0 ? FFDoes(Hit_, TEXT("is gone."), TEXT("are gone.")) : FString(TEXT("Both shrouds are empty."))); co_await Said(TEXT("Clock"), .1f, 6); if (const TCHAR* Mn = *Who == 1 && !bHole ? Mourns(G.Taken.size(), K.P(Q.Id).Name) : TEXT("-"); *Mn) co_await Tock(bKing && *Who == 0 ? TEXT("That’s that one over. Don’t get up, you’re still in the others.") : bHole && *Who == 1 ? TEXT("Down he goes. They will keep putting that there.") : *Who == 2 ? TEXT("Both of them. That’s what I call being on time.") : *Who == 0 ? TEXT("That one was called something. It’ll come to me.") : Mn); }
		else if (Theirs_ >= 0) { K.Tell(TEXT("They have gone back"), TEXT("And split a night of their own.")); co_await Said(TEXT("Clock"), .1f, 6); co_await Tock(TEXT("I’ve just popped back to Tuesday. Don’t wait up.")); } co_await C.Sleep(1.4f);
	}
	// and it is another day, everywhere
	const std::vector<FHap> Ev = G.Nightfall(); Draw(this, K); Sfx(TEXT("bell"), .6f); FString After_; for (const FHap& E : Ev) if (E.T == "crossfire") { After_ = FString::Printf(TEXT("World %d burned itself down in the night. Some of it blew through the wall."), G.Worlds[E.World].Id + 1); S.Fx({{"health", -7}, {"tension", 12}}); } const bool bAll = G.Woken(); if (bAll) { K.Ended = 2; co_await Said(TEXT("Clock"), .1f, 6); co_await Tock(TEXT("All of you at once. For a second there was nobody in charge anywhere. It was lovely.")); }
	if (K.Hd && K.Ended != 2 && Round(TEXT("Night")) >= FFHead::Finish) { for (int32 I = 0; I < int32(G.Worlds.size()); I++) if (!G.Worlds[I].bDead) { G.Cur = I; break; } } /* he stays where he always stays: three midnights in one night asked it three times */
	else if (G.Living() > 1)
	{
		Draw(this, K); co_await Said(TEXT("Clock"), .1f, 6); if (Made >= 0 && G.Worlds.size() == 2) { C.Run(Tock(TEXT("Which one do you want to be in? The others carry on without you. They’re quite good at it."))); } /* once: he said it every midnight from the third on, five times in a film, and the card asks it anyway (12-28, 10:22 PM) */ FFFTable Q; Q.Title = TEXT("Which world do you go on in?"); TArray<int32> Lv; for (int32 I = 0; I < int32(G.Worlds.size()); I++) if (!G.Worlds[I].bDead) { Lv.Add(I); const FCountry& Y = *G.Worlds[I].Snaps.back(); Q.Ways.Add({FString::Printf(TEXT("World %d, day %d"), I + 1, Y.Day), FString::Printf(TEXT("%s people%s. %s. Unrest %d.%s"), *Many(Y.Pop), Y.bAsh ? TEXT(", burned") : TEXT(""), *Tolars(Y.Money), int32(Y.Unrest), I == Made ? TEXT(" The one you just made.") : TEXT(""))}); } TSharedRef<int32> Which = MakeShared<int32>(0); co_await Pick(MoveTemp(Q), Which); G.Cur = Lv[FMath::Clamp(*Which, 0, Lv.Num() - 1)];
	}
	G.WakeIn(G.Cur); if (bAll) { After_ = TEXT("They took your king in every world at once. For a second there was nobody in charge anywhere. It was the best second there’s ever been."); S.Fx({{"belief", -20}}); } else if (Made >= 0 && Made == G.Cur) After_ = FString::Printf(TEXT("It is day %d again. You remember how it goes. Nobody else does."), S.Day);
	K.Nt->bOn = false; co_await Said(TEXT("Clock"), .1f, 6); if (!K.Ended && (FFAlone(TEXT("Night")) || (K.Hd && Round(TEXT("Night")) >= FFHead::Finish))) { if (After_.Len()) co_await Say(FString(), After_, 5); co_return; } co_await Lids(1, 1.2f); Hush(); Music(nullptr); W->Black = 1; if (After_.Len()) co_await Say(FString(), After_, 5);
}

bool FFAlone(const TCHAR* Map);
#if 0
FFBeat AFFStage::Midnight()
{
	FFFBoard& K = *Lg; if (FFPlaysWell(0)) { K.Hd = MakeShared<FFGood::FHand>(this); FFHandPicks = true; C.Run(Cards(this)); } const bool bLast = K.Hd && Round(TEXT("Night")) >= FFHead::Finish; Music(TEXT("chess")); Loop(TEXT("room"), .8f); co_await C.Wait(.4f); W->Black = 0; co_await Lids(0, 1.6f); if (K.G.Moves == 0) co_await Setting(); K.G.Worlds[K.G.Cur].Snaps.back() = K.G.S.Snap(); co_await Turned();
	if (FFAlone(TEXT("Night")) || bLast) for (int32 Nt = 0; Nt < (bLast ? 5 : 99) && !K.Ended; Nt++) { Draw(this, K); co_await C.Sleep(.8f); K.G.Worlds[K.G.Cur].Snaps.back() = K.G.S.Snap(); co_await Turned(); } // off the list it is a whole game, midnight after midnight; and in the film the last night goes on until it is decided
	if (bLast && !K.Ended) { co_await Lids(1, 1.2f); Hush(); Music(nullptr); W->Black = 1; }
	if (K.Hd) { UE_LOG(LogTemp, Display, TEXT("541| the long game: night %d is over after %.0f s, %s"), Round(TEXT("Night")) + 1, GetWorld()->GetTimeSeconds(), K.Ended == 1 ? TEXT("his last minute is ours") : K.Ended ? TEXT("nobody of us is left") : TEXT("it goes on")); K.Hd.Reset(); FFHandPicks = false; }
	if (GEngine && GEngine->GameViewport) { GEngine->GameViewport->RemoveViewportWidgetContent(K.Paper.ToSharedRef()); if (Cn && Cn->Desk) GEngine->GameViewport->RemoveViewportWidgetContent(Cn->Desk.ToSharedRef()); } Leave();
}
#endif
