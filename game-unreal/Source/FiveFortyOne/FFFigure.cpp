#include "FFFigure.h"
#include "Engine/Engine.h"
#include "Engine/GameViewportClient.h"
#include "Camera/CameraComponent.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Animation/MorphTarget.h"
#include "RHI.h"
#include "FFHero.h"
#include "FFHerd.h"
#include "Components/ExponentialHeightFogComponent.h"
#include "Engine/ExponentialHeightFog.h"
#include "EngineUtils.h"
#include "FFLand.h"
#include "Animation/AnimSequence.h"
#include "Animation/AnimationPoseData.h"
#include "AnimationRuntime.h"
#include "BonePose.h"
#include "Camera/PlayerCameraManager.h"
#include "Components/SkeletalMeshComponent.h"
#include "Components/SpotLightComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Dom/JsonObject.h"
#include "Engine/Engine.h"
#include "Engine/SkeletalMesh.h"
#include "Kismet/GameplayStatics.h"
#include "Misc/App.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"
#include "Serialization/JsonReader.h"
#include "Serialization/JsonSerializer.h"

// The first game kept x right, y up, z back; here y is back and z is up. A turn changes hands on the way
static FQuat Turned(double X, double Y, double Z, double W) { return FQuat(-X, -Z, -Y, W); }

const FFFClip* AFFFigure::Clip(FName N)
{
	static TMap<FName, FFFClip> All; static bool bRead = false;
	if (!bRead)
	{
		bRead = true; FString S; TSharedPtr<FJsonObject> J; if (!FFileHelper::LoadFileToString(S, *(FPaths::ProjectContentDir() / TEXT("Data/poses.json"))) || !FJsonSerializer::Deserialize(TJsonReaderFactory<>::Create(S), J)) { UE_LOG(LogTemp, Warning, TEXT("541| no poses")); return nullptr; }
		for (const auto& P : J->GetObjectField(TEXT("poses"))->Values)
		{
			const TSharedPtr<FJsonObject> O = P.Value->AsObject(); FFFClip C; C.Fps = O->GetNumberField(TEXT("fps")); C.Hip = O->GetNumberField(TEXT("hip"));
			for (const auto& Row : O->GetArrayField(TEXT("frames"))) { const auto& V = Row->AsArray(); auto N0 = [&](int32 i) { return V[i]->AsNumber(); }; TArray<FQuat> Q; for (int32 j = 0; j < 17; j++) Q.Add(Turned(N0(j * 4), N0(j * 4 + 1), N0(j * 4 + 2), N0(j * 4 + 3))); C.Turn.Add(Q); C.Root.Add(FVector(N0(68), N0(70), N0(69))); if (V.Num() > 71) C.Gun.Add(FTransform(Turned(N0(74), N0(75), N0(76), N0(77)), FVector(N0(71), N0(73), N0(72)) * 100)); }
			All.Add(FName(*P.Key), MoveTemp(C));
		}
		UE_LOG(LogTemp, Display, TEXT("541| %d poses of our own"), All.Num());
	}
	return All.Find(N);
}

void FFFAnimProxy::PreUpdate(UAnimInstance* I, float Dt)
{
	FAnimInstanceProxy::PreUpdate(I, Dt); const UFFAnim* U = CastChecked<UFFAnim>(I); A = {U->SA, U->CA, U->TA, U->LA}; B = {U->SB, U->CB, U->TB, U->LB}; W = U->W; Neck = U->Neck; Eye = U->Eye; EyeW = U->EyeW; Stoop = U->Stoop; Lift = U->Lift; LiftTo = U->LiftTo; Hip = U->Hip; Joint = U->Joint; for (int32 S : {0, 1}) { Hand[S] = U->Hand[S]; if (Limb[S].Num() != U->Limb[S].Num()) Limb[S] = U->Limb[S]; } Pull = U->Pull; Bear = U->Bear; if (Bear.bOn) { Neck = FQuat::Identity; EyeW = Lift = Stoop = 0; Pull.Eye = Bear.Eye; } if (Made != U->Made) { Made = U->Made; Skin = U->Skin; SkinUp = U->SkinUp; }
}

void FFFAnimProxy::Take(const FSide& Q, FPoseContext& P) const
{
	if (Q.S) { FAnimationPoseData D(P); Q.S->GetAnimationPose(D, FAnimExtractContext(double(FMath::Clamp(Q.T, 0.f, Q.S->GetPlayLength())), false, {}, Q.L)); return; }
	P.ResetToRefPose(); if (!Q.C || !Q.C->Turn.Num() || Joint.Num() < 17) return;
	const int32 N = Q.C->Turn.Num(); const float F = Q.T * Q.C->Fps; int32 I0 = FMath::FloorToInt(F), I1 = I0 + 1; const float K = F - I0; I0 = Q.L ? ((I0 % N) + N) % N : FMath::Clamp(I0, 0, N - 1); I1 = Q.L ? ((I1 % N) + N) % N : FMath::Clamp(I1, 0, N - 1);
	auto Turn = [&](int32 J) { return FQuat::Slerp(Q.C->Turn[I0][J], Q.C->Turn[I1][J], K); };
	const FBoneContainer& C = P.Pose.GetBoneContainer(); FCSPose<FCompactPose> CS; CS.InitPose(P.Pose); const FCompactPose Ref = P.Pose; FCSPose<FCompactPose> RS; RS.InitPose(Ref);
	TArray<FQuat> D; D.Init(FQuat::Identity, P.Pose.GetNumBones()); TArray<int8> Set; Set.Init(-1, P.Pose.GetNumBones());
	for (int32 J = 0; J < 15; J++) { const int32 M = C.GetPoseBoneIndexForBoneName(Joint[J]); if (M != INDEX_NONE) { const FCompactPoseBoneIndex X = C.MakeCompactPoseIndex(FMeshPoseBoneIndex(M)); if (X.IsValid()) Set[X.GetInt()] = J; } }
	// the back bends over three bones, not one
	const FQuat Hips = Turn(0), Chest = Turn(1); FName Low1 = Joint.IsValidIndex(17) ? Joint[17] : NAME_None, Low2 = Joint.IsValidIndex(18) ? Joint[18] : NAME_None; const int32 S1 = C.GetPoseBoneIndexForBoneName(Low1), S2 = C.GetPoseBoneIndexForBoneName(Low2);
	const FCompactPoseBoneIndex C1 = S1 == INDEX_NONE ? FCompactPoseBoneIndex(INDEX_NONE) : C.MakeCompactPoseIndex(FMeshPoseBoneIndex(S1)), C2 = S2 == INDEX_NONE ? FCompactPoseBoneIndex(INDEX_NONE) : C.MakeCompactPoseIndex(FMeshPoseBoneIndex(S2));
	const FVector Move = (FMath::Lerp(Q.C->Root[I0], Q.C->Root[I1], K) - FVector(0, 0, Q.C->Hip)) * Hip / FMath::Max(.1f, Q.C->Hip);
	// the scans were taken with their arms held out, and the poses were made for arms that hang
	FQuat Lay[15]; for (FQuat& L : Lay) L = FQuat::Identity; auto Where = [&](const FName& B, FVector& V) { const int32 M = C.GetPoseBoneIndexForBoneName(B); if (M == INDEX_NONE) return false; const FCompactPoseBoneIndex X = C.MakeCompactPoseIndex(FMeshPoseBoneIndex(M)); if (!X.IsValid()) return false; V = RS.GetComponentSpaceTransform(X).GetLocation(); return true; };
	for (int32 S0 : {0, 1}) { FVector Sh, El, Wr, Fi; if (Limb[S0].Num() < 10 || !Where(Limb[S0][0], Sh) || !Where(Limb[S0][1], El) || !Where(Limb[S0][2], Wr) || !Where(Limb[S0][9], Fi)) continue; const double G = Sh.X > 0 ? 1 : -1; auto To = [](const FVector& From, double X, double Y, double Z) { return FQuat::FindBetweenNormals(From.GetSafeNormal(), FVector(X, Y, Z).GetSafeNormal()); }; const FQuat Qu = To(El - Sh, G * .082, -.004, -.24), Qf = To(Qu.RotateVector(Wr - El), G * .052, .034, -.215) * Qu; Lay[3 + S0 * 2] = Qu; Lay[4 + S0 * 2] = Qf; Lay[11 + S0] = To(Qf.RotateVector(Fi - Wr), G * .012, .13, -1) * Qf; }
	for (FCompactPoseBoneIndex I : P.Pose.ForEachBoneIndex())
	{
		const FCompactPoseBoneIndex Up = P.Pose.GetParentBoneIndex(I); const int32 J = Set[I.GetInt()]; D[I.GetInt()] = J >= 0 ? Turn(J) * Lay[J] : I == C1 ? FQuat::Slerp(Hips, Chest, .33f) : I == C2 ? FQuat::Slerp(Hips, Chest, .66f) : Up.IsValid() ? D[Up.GetInt()] : FQuat::Identity;
		const FTransform R = RS.GetComponentSpaceTransform(I); FTransform X = R; X.SetRotation(D[I.GetInt()] * R.GetRotation());
		if (J == 0) X.SetLocation(R.GetLocation() + Move); else if (Up.IsValid()) { const FTransform RU = RS.GetComponentSpaceTransform(Up), NU = CS.GetComponentSpaceTransform(Up); X.SetLocation(NU.TransformPosition(RU.InverseTransformPosition(R.GetLocation()))); }
		CS.SetComponentSpaceTransform(I, X);
	}
	FCSPose<FCompactPose>::ConvertComponentPosesToLocalPoses(MoveTemp(CS), P.Pose);
}

bool FFFAnimProxy::Evaluate(FPoseContext& Out)
{
	if (!B.S && !B.C) { Out.ResetToRefPose(); return true; }
	if ((A.S || A.C) && W < 1) { FPoseContext PA(Out), PB(Out); Take(A, PA); Take(B, PB); FAnimationPoseData DA(PA), DB(PB), D(Out); FAnimationRuntime::BlendTwoPosesTogether(DA, DB, 1 - W, D); } else Take(B, Out);
	if ((Stoop > .002f || Lift > .002f) && Joint.IsValidIndex(19))
	{
		const FBoneContainer& C = Out.Pose.GetBoneContainer(); FCSPose<FCompactPose> CS; CS.InitPose(Out.Pose); const auto At = [&](int32 J) { const int32 M = C.GetPoseBoneIndexForBoneName(Joint[J]); return M == INDEX_NONE ? FCompactPoseBoneIndex(INDEX_NONE) : C.MakeCompactPoseIndex(FMeshPoseBoneIndex(M)); };
		const auto Bow = [&](int32 J, float By) { const FCompactPoseBoneIndex I = At(J); if (!I.IsValid() || FMath::Abs(By) < .0005f) return; FTransform X = CS.GetComponentSpaceTransform(I); X.SetRotation(FQuat(FVector::XAxisVector, By) * X.GetRotation()); TArray<FBoneTransform> T; T.Add(FBoneTransform(I, X)); CS.LocalBlendCSBoneTransforms(T, 1); };
		if (Stoop > .002f) { for (int32 J : {17, 18, 1}) Bow(J, -.16f * Stoop); Bow(2, .30f * Stoop); }
		// where the pose has his face, and what is still missing to the one he looks up at: half of it in the neck, half in the head
		if (const FCompactPoseBoneIndex I = At(2); Lift > .002f && I.IsValid()) { FCompactPose Ref; Ref.SetBoneContainer(&C); Ref.ResetToRefPose(); FCSPose<FCompactPose> RS; RS.InitPose(Ref); const FVector F0 = (CS.GetComponentSpaceTransform(I).GetRotation() * RS.GetComponentSpaceTransform(I).GetRotation().Inverse()).RotateVector(FVector::YAxisVector); const float Miss = FMath::Clamp(LiftTo - float(FMath::Atan2(F0.Z, FMath::Max(.05, FVector2D(F0.X, F0.Y).Size()))) - .08f, 0.f, 1.1f) * Lift; Bow(19, Miss * .5f); Bow(2, Miss * .5f); }
		FCSPose<FCompactPose>::ConvertComponentPosesToLocalPoses(MoveTemp(CS), Out.Pose);
	}
	if (Bear.bOn && Joint.IsValidIndex(21)) // the whole of him: from the seat upward, so that whatever sits on it goes along; the head last, and as it stands in the room, so a breath lifts it and does not nod it
	{
		const FBoneContainer& C = Out.Pose.GetBoneContainer(); FCompactPose Ref; Ref.SetBoneContainer(&C); Ref.ResetToRefPose(); FCSPose<FCompactPose> CS, RS; CS.InitPose(Out.Pose); RS.InitPose(Ref); static const int32 Which[] = {0, 17, 18, 1, 19, 20, 21, 2}, Of[] = {-1, 0, 1, 2, 3, 5, 6, 4};
		for (int32 i = 0; i < 8; i++) { const int32 M = C.GetPoseBoneIndexForBoneName(Joint[Which[i]]); if (M == INDEX_NONE) continue; const FCompactPoseBoneIndex I = C.MakeCompactPoseIndex(FMeshPoseBoneIndex(M)); if (!I.IsValid()) continue; FTransform X = CS.GetComponentSpaceTransform(I); if (Of[i] < 0) X.AddToTranslation(Bear.Sway); else X.SetRotation(Bear.Turn[Of[i]] * (Of[i] == 4 ? RS.GetComponentSpaceTransform(I).GetRotation() : X.GetRotation())); TArray<FBoneTransform> T; T.Add(FBoneTransform(I, X)); CS.LocalBlendCSBoneTransforms(T, 1); }
		FCSPose<FCompactPose>::ConvertComponentPosesToLocalPoses(MoveTemp(CS), Out.Pose);
	}
	if ((EyeW > .002f || !Neck.IsIdentity(.002f)) && Joint.Num() > 2)
	{
		const FBoneContainer& C = Out.Pose.GetBoneContainer(); const int32 M = C.GetPoseBoneIndexForBoneName(Joint[2]); if (M != INDEX_NONE) { const FCompactPoseBoneIndex I = C.MakeCompactPoseIndex(FMeshPoseBoneIndex(M)); FCSPose<FCompactPose> CS; CS.InitPose(Out.Pose); FTransform X = CS.GetComponentSpaceTransform(I);
		// somebody lying down has no up to turn round: the face itself goes to what it looks at, as far as a neck goes
		if (EyeW > .002f) { FCompactPose Ref; Ref.SetBoneContainer(&C); Ref.ResetToRefPose(); FCSPose<FCompactPose> RS; RS.InitPose(Ref); const FVector F0 = (X.GetRotation() * RS.GetComponentSpaceTransform(I).GetRotation().Inverse()).RotateVector(FVector::YAxisVector); FVector Ax; float An; FQuat::FindBetweenNormals(F0, (Eye - X.GetLocation()).GetSafeNormal()).ToAxisAndAngle(Ax, An); X.SetRotation(FQuat(Ax, FMath::Min(An, 1.15f) * EyeW) * X.GetRotation()); }
		X.SetRotation(Neck * X.GetRotation()); TArray<FBoneTransform> T; T.Add(FBoneTransform(I, X)); CS.LocalBlendCSBoneTransforms(T, 1); FCSPose<FCompactPose>::ConvertComponentPosesToLocalPoses(MoveTemp(CS), Out.Pose); }
	}
	Stretch(Out, 0); Stretch(Out, 1); Features(Out); return true;
}

// a face is pulled about by its own small bones, whichever way the head they sit in is turned
void FFFAnimProxy::Features(FPoseContext& Out) const
{
	if (!Pull.bOn || Skin.Num() < FFFPull::BoneN + 2) return; const FBoneContainer& C = Out.Pose.GetBoneContainer();
	for (int32 K = 0; K < Skin.Num(); K++)
	{
		const bool bEye = K >= FFFPull::BoneN; if (!bEye && Pull.Move[K].IsNearlyZero(.004f)) continue; const int32 M = C.GetPoseBoneIndexForBoneName(Skin[K]); if (M == INDEX_NONE) continue; const FCompactPoseBoneIndex I = C.MakeCompactPoseIndex(FMeshPoseBoneIndex(M)); if (!I.IsValid()) continue;
		const FQuat P(SkinUp[K]); if (bEye) Out.Pose[I].SetRotation((P.Inverse() * FQuat(Pull.Eye) * P * Out.Pose[I].GetRotation()).GetNormalized()); else Out.Pose[I].AddToTranslation(P.UnrotateVector(FVector(Pull.Move[K])));
	}
}

// shoulder, elbow, wrist, fingers: the arm goes where the hand is wanted
void FFFAnimProxy::Stretch(FPoseContext& Out, int32 Side) const
{
	const FFFReach& H = Hand[Side]; const TArray<FName>& L = Limb[Side]; if (H.W < .001f || L.Num() < 18) return; const FBoneContainer& Required = Out.Pose.GetBoneContainer(); TArray<FCompactPoseBoneIndex, TInlineAllocator<18>> Bn; for (const FName& N : L) { const int32 M = Required.GetPoseBoneIndexForBoneName(N); if (M == INDEX_NONE) return; const FCompactPoseBoneIndex I = Required.MakeCompactPoseIndex(FMeshPoseBoneIndex(M)); if (!I.IsValid()) return; Bn.Add(I); }
	FCompactPose Ref; Ref.SetBoneContainer(&Required); Ref.ResetToRefPose(); FCSPose<FCompactPose> RS, CS; RS.InitPose(Ref); CS.InitPose(Out.Pose); auto R0 = [&](int32 i) { return RS.GetComponentSpaceTransform(Bn[i]); };
	// the hand as it was made: which way its fingers point and which way its palm faces
	const FTransform RU = R0(0), RF = R0(1), RH = R0(2); const FVector K1 = R0(6).GetLocation(), K4 = R0(15).GetLocation(), Mid = (K1 + K4 + R0(9).GetLocation() + R0(12).GetLocation()) / 4, F0 = (Mid - RH.GetLocation()).GetSafeNormal(), N0 = FVector::CrossProduct(F0, K4 - K1).GetSafeNormal() * (Side ? -1 : 1), A0 = FVector::CrossProduct(F0, N0); const double Palm = (Mid - RH.GetLocation()).Size();
	const FQuat D = FRotationMatrix::MakeFromXY(H.F, H.N).ToQuat() * FRotationMatrix::MakeFromXY(F0, N0).ToQuat().Inverse(); FVector Wr = H.At - D.RotateVector(F0 * Palm * .72 + N0 * 2.2);
	// thumb against first and middle finger: first how the fingers bend, then the thumb goes and looks for them, and the wrist stands where that brings the point between the pads to where it is wanted
	FQuat Gq[5][3]; if (H.bPinch)
	{
		FVector J[5][4]; for (int32 f = 0; f < 5; f++) { for (int32 j = 0; j < 3; j++) { J[f][j] = R0(3 + f * 3 + j).GetLocation(); Gq[f][j] = FQuat::Identity; } J[f][3] = J[f][2] + (J[f][2] - J[f][1]) * (f ? .82 : .9); }
		auto Chain = [&](int32 f, FVector* O) { O[0] = J[f][0]; for (int32 j = 0; j < 3; j++) O[j + 1] = O[j] + Gq[f][j].RotateVector(J[f][j + 1] - J[f][j]); };
		auto Toward = [&](int32 f, const FVector& To, int32 N, double Most) { FVector O[4]; for (int32 n = 0; n < N; n++) for (int32 j = 2; j >= 0; j--) { Chain(f, O); const FVector a = (O[3] - O[j]).GetSafeNormal(), b = (To - O[j]).GetSafeNormal(); FVector Ax; double An; FQuat::FindBetweenNormals(a, b).ToAxisAndAngle(Ax, An); const FQuat q(Ax, FMath::Clamp(An, -Most, Most)); for (int32 k = j; k < 3; k++) Gq[f][k] = (q * Gq[f][k]).GetNormalized(); } };
		static const float Shut[5][3] = {{0, 0, 0}, {44, 42, 22}, {52, 50, 26}, {70, 74, 40}, {80, 80, 44}}, Wide[5][3] = {{0, 0, 0}, {14, 32, 12}, {22, 38, 16}, {48, 58, 30}, {60, 66, 36}}; const float a = FMath::Clamp(H.Gap / 6, 0.f, 1.f);
		for (int32 f = 1; f < 5; f++) { double Q = 0; for (int32 j = 0; j < 3; j++) { Q += FMath::DegreesToRadians(FMath::Lerp(Shut[f][j], Wide[f][j], a)); Gq[f][j] = FQuat(A0, Q); } }
		FVector P1[4], P2[4]; Chain(1, P1); Chain(2, P2); const FVector Pf = P1[3] * .55 + P2[3] * .45, Dd = (P1[3] - P1[2]).GetSafeNormal(); FVector g = J[0][0] - Pf; g = (g - Dd * (g | Dd)).GetSafeNormal(); const double Apart = H.Gap + 1.5; const FVector Ofl = D.UnrotateVector(H.Off);
		if (!Ofl.IsNearlyZero(.02)) { Toward(1, P1[3] + Ofl, 3, .15); Toward(2, P2[3] + Ofl, 3, .15); }
		for (int32 j = 0; j < 3; j++) Gq[0][j] = FQuat(F0 * (Side ? 1 : -1), .45); Toward(0, Pf + Ofl + g * Apart, 10, .2); Wr = H.At - D.RotateVector(Pf + g * Apart * .5 - RH.GetLocation());
	}
	const FTransform U = CS.GetComponentSpaceTransform(Bn[0]), Fo = CS.GetComponentSpaceTransform(Bn[1]), Ha = CS.GetComponentSpaceTransform(Bn[2]); double La = FVector::Dist(RU.GetLocation(), RF.GetLocation()), Lb = FVector::Dist(RF.GetLocation(), RH.GetLocation()); const bool bOwn = H.Pole.SizeSquared() > 2; FVector S = U.GetLocation(); if (H.bPinch) S = Wr + H.From * (La + Lb) * .93; FVector Dir = Wr - S; 
	// his own arm: nobody sees the shoulder, so it goes after the hand, and the hand is always on what it holds; and it comes up from below, or the sleeve is all there is to see
	// It knows the lens (12-29): with 40 cm of shoulder the pen wrote by itself, with 75 the sleeve lay on the paper. Now it stays 12 cm outside the lower edge of the picture, and only where a whole arm does not span that does the arm grow, by a fifth at most
	if (const double Most = (La + Lb) * .95, Over = Dir.Size() - Most; bOwn && Over > 0)
	{
		S.Z -= FMath::Min(Over * 1.6, 24.0); Dir = Wr - S; const double Far = FMath::Max(Dir.Size() - Most, 0.0);
		if (H.Rim.IsNearlyZero()) S += Dir.GetSafeNormal() * FMath::Min(Far, 40.0);
		else
		{
			double Whole = (La + Lb) * (.95 + .03 * FMath::SmoothStep(0.0, 12.0, Far)); const double Need = 12 - ((Wr - H.Eye) | H.Rim); if (Need > Whole) { const double Grow = FMath::Min(Need / Whole, 1.2); La *= Grow; Lb *= Grow; Whole *= Grow; }
			const FVector Back = -Dir.GetSafeNormal(); const double A0_ = Back | H.Rim, A_ = FMath::Clamp(FMath::Max3(Need / Whole, A0_, H.bAside ? .85 : -1.0), -1.0, 1.0); FVector Side_ = Back - H.Rim * A0_; if (!Side_.Normalize(1e-6)) Side_ = FVector::CrossProduct(H.Rim, FVector::XAxisVector).GetSafeNormal();
			S = Wr + (H.Rim * A_ + Side_ * FMath::Sqrt(FMath::Max(0.0, 1 - A_ * A_))) * Whole;
		}
		Dir = Wr - S;
	}
	// anybody else's: the shoulder blade gives up to 7 cm towards what he reaches for, or the arm goes out like a rail (main, 12-28, 6:38 PM)
	if (const double Easy_ = (La + Lb) * .84, Far_ = Dir.Size() - Easy_; !bOwn && Far_ > 0) { S += Dir.GetSafeNormal() * FMath::Min(Far_, 7.0) * H.W; Dir = Wr - S; }
	const double Len = FMath::Clamp(Dir.Size(), FMath::Abs(La - Lb) + .5, La + Lb - .15); Dir = Dir.GetSafeNormal(); Wr = S + Dir * Len;
	const FVector Po = (H.Pole - Dir * (H.Pole | Dir)).GetSafeNormal(); const double Co = FMath::Clamp((La * La + Len * Len - Lb * Lb) / (2 * La * Len), -1.0, 1.0); FVector E = S + Dir * La * Co + Po * La * FMath::Sqrt(1 - Co * Co), Down = (Wr - E).GetSafeNormal();
	// A wrist does not fold (Tario, 12-29, 8:00 PM: "the wrist bending down like that, that's not natural at all"). It goes 28 degrees at most from where the forearm points; what is asked for beyond that the elbow gives: it comes to stand behind the hand
	if (const FVector Hf = D.RotateVector(F0); H.bPinch || bOwn) { static const double Most = FMath::DegreesToRadians(28.0); const double An = FMath::Acos(FMath::Clamp(Down | Hf, -1.0, 1.0)); if (An > Most) { const FVector Ax = FVector::CrossProduct(Hf, Down).GetSafeNormal(); if (!Ax.IsNearlyZero()) { const FVector Up_ = (E - S).GetSafeNormal(), Dn = FQuat(Ax, Most).RotateVector(Hf); E = Wr - Dn * Lb; S = E - Up_ * La; Down = Dn; } } }
	FQuat QU = FQuat::FindBetweenNormals((Fo.GetLocation() - U.GetLocation()).GetSafeNormal(), (E - S).GetSafeNormal()) * U.GetRotation(); /* from where the shoulder was, not from where it has gone: the sleeve ended open, a hand beside the elbow (08, 09 and 13, 12-29) */ const FQuat Un = QU * U.GetRotation().Inverse(); FQuat QF = FQuat::FindBetweenNormals(Un.RotateVector((Ha.GetLocation() - Fo.GetLocation()).GetSafeNormal()), Down) * Un * Fo.GetRotation();
	// Anybody else's arm hangs on his shoulder, so there the hand gives and not the elbow: it comes round to where the forearm points, to 28 degrees from it (12-29, 8:20 PM; the officer at the board reached up with his hand hanging down). Not a hand on a rifle (Rate 40): that one lies as the wood lies
	FQuat Dh = D; if (!H.bPinch && !bOwn && H.Rate < 39) { static const double Most = FMath::DegreesToRadians(28.0); const FVector Hf = D.RotateVector(F0), Ax = FVector::CrossProduct(Hf, Down).GetSafeNormal(); const double An = FMath::Acos(FMath::Clamp(Down | Hf, -1.0, 1.0)); if (An > Most && !Ax.IsNearlyZero()) Dh = FQuat(Ax, An - Most) * D; }
	// a wrist only turns so far: the forearm does the rest
	const FQuat QH = Dh * RH.GetRotation(), Easy = QF * RF.GetRotation().Inverse() * RH.GetRotation(); FQuat Sw, Tw; (QH * Easy.Inverse()).ToSwingTwist(Down, Sw, Tw); Tw.EnforceShortestArcWith(FQuat::Identity); const FQuat Tn = FQuat::Slerp(FQuat::Identity, Tw, bOwn ? .85 : .6); QF = Tn * QF; if (bOwn) { const FQuat To_ = FQuat::FindBetweenNormals(Down, (E - S).GetSafeNormal()); QU = To_ * Tn * To_.Inverse() * QU; } /* his own: on into the upper arm, up to the shoulder nobody sees, or the sleeve is wrung at the elbow */
	TArray<FBoneTransform> T; T.Add(FBoneTransform(Bn[0], FTransform(QU, S, U.GetScale3D() * (H.bPinch ? FVector(1, H.Thin, H.Thin) : FVector::OneVector)))); T.Add(FBoneTransform(Bn[1], FTransform(QF, E, Fo.GetScale3D() * (H.bPinch ? FVector(1, H.Thin, H.Thin) : FVector::OneVector)))); T.Add(FBoneTransform(Bn[2], FTransform(QH, Wr, Ha.GetScale3D()))); CS.LocalBlendCSBoneTransforms(T, H.W); FCSPose<FCompactPose>::ConvertComponentPosesToLocalPoses(MoveTemp(CS), Out.Pose);
	static const float Bend[3] = {1.05f, 1.45f, .85f}; for (int32 f = 0; f < 5; f++) for (int32 j = 0; j < 3; j++)
	{
		const FCompactPoseBoneIndex I = Bn[3 + f * 3 + j], Up = Out.Pose.GetParentBoneIndex(I); const FQuat P = RS.GetComponentSpaceTransform(Up).GetRotation(), Q = H.bPinch ? (j ? Gq[f][j - 1].Inverse() * Gq[f][j] : Gq[f][0]) : f ? FQuat(A0, H.Curl * Bend[j]) : j ? FQuat(A0, H.Curl * FMath::Lerp(.55f, j == 1 ? -.3f : -.9f, H.Thumb)) : FQuat(A0, H.Curl * .4f * H.Thumb) * FQuat(F0 * (Side ? 1 : -1), H.Curl * FMath::Lerp(.75f, .4f, H.Thumb)); /* a thumb bends the other way than the fingers, or it stands open beside the stick (40, 12-29) */ Out.Pose[I].SetRotation(FQuat::Slerp(Out.Pose[I].GetRotation(), (P.Inverse() * Q * P * Ref[I].GetRotation()).GetNormalized(), H.W));
	}
}

void UFFAnim::Play(UAnimSequence* S, const FFFClip* C, float Blend, float Rate, bool bLoop, float From)
{
	if ((!S && !C) || (S == SB && C == CB && bLoop)) { RB = Rate; return; } SA = SB; CA = CB; TA = TB; RA = RB; LA = LB; SB = S; CB = S ? nullptr : C; TB = From; RB = Rate; LB = bLoop; BlendTime = Blend; W = (SA || CA) && Blend > 0 ? 0 : 1;
}

void UFFAnim::NativeUpdateAnimation(float Dt)
{
	auto Step = [Dt](UAnimSequence* S, const FFFClip* C, float& T, float R, bool L) { const float N = S ? S->GetPlayLength() : C ? C->Len() : 0; if (N <= 0) return; T += Dt * R; T = L ? FMath::Fmod(T, N) : FMath::Min(T, N); }; Step(SA, CA, TA, RA, LA); Step(SB, CB, TB, Pace > 0 ? Pace : RB, LB); if (W < 1) W = FMath::Min(1.f, W + Dt / FMath::Max(.01f, BlendTime));
}

AFFFigure::AFFFigure()
{
	PrimaryActorTick.bCanEverTick = true; RootComponent = CreateDefaultSubobject<USceneComponent>(TEXT("Root"));
	Body = CreateDefaultSubobject<USkeletalMeshComponent>(TEXT("Body")); Body->SetupAttachment(RootComponent); Body->SetCollisionEnabled(ECollisionEnabled::NoCollision); Body->VisibilityBasedAnimTickOption = EVisibilityBasedAnimTickOption::AlwaysTickPoseAndRefreshBones; Body->BoundsScale = 1.6f;
	Gun = CreateDefaultSubobject<UStaticMeshComponent>(TEXT("Gun")); Gun->SetupAttachment(RootComponent); Gun->SetCollisionEnabled(ECollisionEnabled::NoCollision); Gun->SetVisibility(false);
}

// our people are named the way their skeleton names them: Bip01-R-Hand and so on; the script says RHand
FName AFFFigure::Bone(const TCHAR* N) const { const FName* F = Bones.Find(N); return F ? *F : NAME_None; }

// how long somebody's rifle has been up, and how it lies in his right hand since
struct FFFUp { float T = 0; FTransform InRight; }; static TMap<TWeakObjectPtr<AFFFigure>, FFFUp> Ups;
void AFFFigure::Wear(USkeletalMesh* M, const FString& Path)
{
	Dir = Path; Body->SetSkeletalMeshAsset(M); Bones.Reset();
	{ static int32 Nth = 0; const bool bFights = Path.Contains(TEXT("/soldier_")) || (Path.Contains(TEXT("/enemy_")) && !Path.Contains(TEXT("/enemy_Emil/"))) /* he is somebody: the same height one life later */; Man = bFights ? FMath::Frac(++Nth * .61803f) : FMath::Frac(float(GetTypeHash(Path) % 9973) * .00137f); Body->SetCustomPrimitiveDataFloat(0, Man); Tall = bFights ? FMath::Lerp(.935f, 1.055f, FMath::Frac(Man * 5.7f)) : 1; Wide = bFights ? FMath::Lerp(.96f, 1.07f, FMath::Frac(Man * 11.3f)) : 1;
		// the seven beside you are the same seven every morning: coat, mud, sacking on the helmet, height. By chance they came out alike and were others the next time (12-28, 5:03 PM). His number is picked so that they lie far apart (the surfaces make shade, warmth, mud and helmet of it); a second one of the same body at the same time stays a stranger
		struct FLooks { const TCHAR* Body; float Man, Tall, Wide; }; static const FLooks Seven[] = {{TEXT("Male_04"), .63435f, 1.f, 1.f}, {TEXT("Male_01"), .87915f, .975f, 1.07f}, {TEXT("Male_02"), .7965f, 1.035f, .965f}, {TEXT("Male_06"), .2999f, 1.06f, 1.02f}, {TEXT("Male_05"), .51465f, .95f, .98f}, {TEXT("Male_24"), .9646f, 1.01f, 1.03f}, {TEXT("Female_01"), .4665f, .93f, .97f}};
		static TMap<FString, TWeakObjectPtr<AFFFigure>> Is; if (Path.Contains(TEXT("/soldier_"))) for (const FLooks& L : Seven) if (Path.Contains(FString(TEXT("/soldier_Military_")) + L.Body + TEXT("/"))) { TWeakObjectPtr<AFFFigure>& W0 = Is.FindOrAdd(L.Body); if (!W0.IsValid() || W0 == this) { W0 = this; Man = L.Man; Body->SetCustomPrimitiveDataFloat(0, Man); Tall = L.Tall; Wide = L.Wide; } } }
	for (int32 i = 0; i < Body->GetNumBones(); i++) { const FName B = Body->GetBoneName(i); FString K = B.ToString(); K.ReplaceInline(TEXT("Bip01"), TEXT("")); FString C; for (TCHAR c : K) if (FChar::IsAlnum(c)) C.AppendChar(c); Bones.Add(*C, B); }
	Body->SetAnimInstanceClass(UFFAnim::StaticClass()); Anim = Cast<UFFAnim>(Body->GetAnimInstance()); if (!Anim) return;
	Anim->Joint.Reset(); for (const TCHAR* N : {TEXT("Pelvis"), TEXT("Spine2"), TEXT("Head"), TEXT("LUpperArm"), TEXT("LForearm"), TEXT("RUpperArm"), TEXT("RForearm"), TEXT("LThigh"), TEXT("LCalf"), TEXT("RThigh"), TEXT("RCalf"), TEXT("LHand"), TEXT("RHand"), TEXT("LFoot"), TEXT("RFoot"), TEXT("LEye"), TEXT("REye"), TEXT("Spine"), TEXT("Spine1"), TEXT("Neck"), TEXT("LClavicle"), TEXT("RClavicle")}) Anim->Joint.Add(Bone(N)); for (int32 S : {0, 1}) { Anim->Limb[S].Reset(); for (const TCHAR* N : {TEXT("UpperArm"), TEXT("Forearm"), TEXT("Hand"), TEXT("Finger0"), TEXT("Finger01"), TEXT("Finger02"), TEXT("Finger1"), TEXT("Finger11"), TEXT("Finger12"), TEXT("Finger2"), TEXT("Finger21"), TEXT("Finger22"), TEXT("Finger3"), TEXT("Finger31"), TEXT("Finger32"), TEXT("Finger4"), TEXT("Finger41"), TEXT("Finger42")}) Anim->Limb[S].Add(Bone(*(FString(S ? TEXT("R") : TEXT("L")) + N))); }
	if (M) { const FReferenceSkeleton& R = M->GetRefSkeleton(); const int32 P = R.FindBoneIndex(Bone(TEXT("Pelvis"))); if (P != INDEX_NONE) Anim->Hip = FAnimationRuntime::GetComponentSpaceTransformRefPose(R, P).GetLocation().Z; }
	Anim->Skin.Reset(); Anim->SkinUp.Reset(); if (M) { const FReferenceSkeleton& R = M->GetRefSkeleton(); const auto Add = [&](const TCHAR* N) { const FName B = Bone(N); const int32 I = R.FindBoneIndex(B), P = I == INDEX_NONE ? INDEX_NONE : R.GetParentIndex(I); Anim->Skin.Add(B); Anim->SkinUp.Add(P == INDEX_NONE ? FQuat4f::Identity : FQuat4f(FAnimationRuntime::GetComponentSpaceTransformRefPose(R, P).GetRotation())); }; for (const TCHAR* N : FFFPull::Names) Add(N); Add(TEXT("LEye")); Add(TEXT("REye")); static int32 Count_ = 0; Anim->Made = ++Count_; } Set(TEXT("idle"), 99);
	// a helmet that comes off lies in the measure of his own body (Tools/soldiers.py, helmet), so it hangs on the head as it lies
	if (Hat) { Hat->DestroyComponent(); Hat = nullptr; } bHatOff = bHatLies = false; const FString Me_ = FPaths::GetBaseFilename(FPaths::GetPath(Path)), Cap = FString::Printf(TEXT("/Game/People/%s/%s_helmet"), *Me_, *Me_);
	if (M && FPackageName::DoesPackageExist(Cap)) if (UStaticMesh* H = LoadObject<UStaticMesh>(nullptr, *(Cap + TEXT(".") + Me_ + TEXT("_helmet"))))
	{
		const FReferenceSkeleton& R = M->GetRefSkeleton(); const FName B = Bone(TEXT("Head")); const int32 I = R.FindBoneIndex(B); if (I != INDEX_NONE) { Hat = NewObject<UStaticMeshComponent>(this); Hat->SetMobility(EComponentMobility::Movable); Hat->SetStaticMesh(H); Hat->SetCollisionEnabled(ECollisionEnabled::NoCollision); Hat->SetupAttachment(Body, B); Hat->SetRelativeTransform(FAnimationRuntime::GetComponentSpaceTransformRefPose(R, I).Inverse()); Hat->RegisterComponent(); }
	}
}

void AFFFigure::HatOff(FVector Push)
{
	if (!Hat || bHatOff) return; bHatOff = true; HatLow = GetActorLocation().Z; Hat->DetachFromComponent(FDetachmentTransformRules::KeepWorldTransform); HatC = Hat->GetComponentTransform().TransformPosition(Hat->GetStaticMesh()->GetBounds().Origin);
	HatV = Push.IsNearlyZero() ? GetActorRotation().RotateVector(FVector(FMath::FRandRange(-70.f, 70.f), -FMath::FRandRange(60.f, 120.f), 130)) : Push; HatW = FVector(FMath::FRandRange(-5.f, 5.f), FMath::FRandRange(-5.f, 5.f), FMath::FRandRange(-3.f, 3.f));
}

// it flies, knocks twice and lies there, crown up
void AFFFigure::HatFalls(float Dt)
{
	if (!Hat || !bHatOff || bHatLies) return; Dt = FMath::Min(Dt, .05f); const FBoxSphereBounds B = Hat->GetStaticMesh()->GetBounds(); const FVector K = Hat->GetComponentScale(); FQuat Q = Hat->GetComponentQuat(); HatV.Z -= 981 * Dt; HatC += HatV * Dt; if (const double A = HatW.Size() * Dt; A > 1e-5) Q = FQuat(HatW.GetSafeNormal(), A) * Q;
	const double Rest = HatLow + B.BoxExtent.Z * K.Z; if (HatC.Z < Rest + 3) { const FQuat Flat(FVector::UpVector, Q.GetTwistAngle(FVector::UpVector)); Q = FQuat::Slerp(Q, Flat, 1 - FMath::Exp(-9 * Dt)); } if (HatC.Z < Rest) { HatC.Z = Rest; HatV = FVector(HatV.X * .45, HatV.Y * .45, HatV.Z < -90 ? -HatV.Z * .30 : 0); HatW *= .4; bHatLies = HatV.Size() < 6 && Q.GetUpVector().Z > .995; }
	Hat->SetWorldLocationAndRotation(HatC - Q.RotateVector(B.Origin * K), Q);
}

UAnimSequence* AFFFigure::Move(const TCHAR* N) const { return LoadObject<UAnimSequence>(nullptr, *FString::Printf(TEXT("%s/%s.%s"), *Dir, N, N), nullptr, LOAD_Quiet | LOAD_NoWarn); }

// how far each man's own run carries him in a second at its own pace (port/gait.py measured them); nought for one it does not know
float Covers(const FString& Dir, const TCHAR* N)
{
	static TMap<FString, float> All; static bool bRead = false; if (!bRead) { bRead = true; FString S; TSharedPtr<FJsonObject> J; if (FFileHelper::LoadFileToString(S, *(FPaths::ProjectContentDir() / TEXT("Data/gaits.json"))) && FJsonSerializer::Deserialize(TJsonReaderFactory<>::Create(S), J)) for (const auto& B : J->Values) for (const auto& G : B.Value->AsObject()->Values) All.Add(FString(*B.Key) / FString(*G.Key), G.Value->AsNumber()); }
	const float* V = All.Find(FPaths::GetBaseFilename(FPaths::GetPath(Dir)) / N); return V ? *V : 0;
}

void AFFFigure::Set(FName P, float K, float Rate)
{
	if (!Anim || Pose == P) return; Pose = P; const bool G = Gun->IsVisible(); const float Blend = FMath::Clamp(2.2f / K, .05f, .8f), From = FMath::FRand() * .5f;
	// moving is recorded from real people, and so is aiming, with both hands round the wood (in our own pose the left one lay open under it, 12-28); standing about, pointing, pleading and hanging on wire is ours
	const TCHAR* N = P == "ads" || (P == "aim" && G) ? TEXT("MF_Rifle_Idle_ADS") : P == "pistol" ? TEXT("MF_Pistol_Idle_ADS") : P == "run" ? TEXT("MF_Unarmed_Jog_Fwd") : P == "charge" ? (G ? TEXT("MF_Rifle_Jog_Fwd") : TEXT("MF_Unarmed_Jog_Fwd")) : P == "walk" && !G ? TEXT("MF_Unarmed_Walk_Fwd") : P == "walk" ? TEXT("MF_Rifle_Walk_Fwd") : P == "hit" ? TEXT("MM_HitReact_Front_Hvy_01") : P == "climb" ? TEXT("MM_Climb") : nullptr; /* level: our own aim, chest to you and the wood at his cheek; seen from the front the recorded one is a man side-on with a rifle at his belly (12-28, 6:09 PM) */ /* climb (port/climb.py): 70 cm of height a round of .56 s, and whoever sends him up lifts him by that */
	Own = 0; if (P == "run" || P == "charge") { static const TCHAR* Armed[] = {TEXT("MM_Run_01"), TEXT("MM_Run_02"), TEXT("MM_Run_04"), TEXT("MM_Run_05"), TEXT("MM_Run_06"), TEXT("MM_Run_03"), TEXT("MM_Run_07")}; static const TCHAR* Bare[] = {TEXT("MM_Bare_01"), TEXT("MM_Bare_02")}; const TCHAR* Q = P == "charge" && G ? Armed[int32(Man * 7 * 7919) % 7] : Bare[int32(Man * 7919) % 2]; if (const float C = Covers(Dir, Q); C > 0 && Move(Q)) { N = Q; Own = C; } }
	// whoever has no name and nothing in his hands: some stand with their arms down, the rest with their hands before them, everyone at his own time. All sixteen in the bread queue held their hands alike (12-28, the pictures of 10:21 AM)
	if (P == "idle" && !G && !bHeld && (Name.IsEmpty() || Name == TEXT("Man") || Name == TEXT("Woman")))
	{
		static int32 Nth = 0; if (Stands < 0) Stands = FMath::Frac(++Nth * .61803f);
		if (Stands < .55f) if (UAnimSequence* S = Move(TEXT("MM_Idle"))) { Anim->Play(S, nullptr, Blend, Rate * (.8f + .7f * Stands), true, Stands * 1.8f * S->GetPlayLength()); return; }
	}
	if (UAnimSequence* S = N ? Move(N) : nullptr) { Anim->Play(S, nullptr, Blend, Rate, true, From); return; }
	const FFFClip* C = G ? Clip(P == "hold" ? FName(TEXT("idle")) : P == "level" ? FName(TEXT("aim")) : P) /* hands folded before him with a rifle lying across them: whoever has one holds it (the six between their volleys, 12-28) */ : Clip(FName(*(P.ToString() + TEXT("0")))); if (!C) C = Clip(P); if (!C) { C = Clip(TEXT("idle0")); static TSet<FName> Told; if (!Told.Contains(P)) { Told.Add(P); UE_LOG(LogTemp, Warning, TEXT("541| no pose called %s: stands about instead"), *P.ToString()); } } Anim->Play(nullptr, C, Blend, Rate, true, From);
}

static TMap<TWeakObjectPtr<const AFFFigure>, float> Kicked; // whoever fires out of our own stance: when. The rifle jumps in his hands and he stays where he is
void AFFFigure::Once(const TCHAR* N, float Rate) { if (Pose == "level" && FCString::Stricmp(N, TEXT("MM_Rifle_Fire")) == 0) { Kicked.Add(this, T); return; } UAnimSequence* S = Move(N); if (!S || !Anim) return; if (OnceT <= 0) After = Pose; Pose = FName(N); Anim->Play(S, nullptr, .05f, Rate, false, 0); OnceT = S->GetPlayLength() / FMath::Max(.1f, Rate); }
void AFFFigure::Hide(const TCHAR* B, bool bHide) { const FName N = Bone(B); if (N.IsNone()) return; if (FCString::Stricmp(B, TEXT("Head")) == 0) { bFaceless = bHide; if (Hat && !bHatOff) Hat->SetVisibility(!bHide); for (USceneComponent* C : Body->GetAttachChildren()) if (C && C != Hat && C->GetAttachSocketName() == N) C->SetHiddenInGame(bHide); /* spectacles and kerchiefs go with the head they are on: his own hung before the lens (Rally, 12-29) */ } if (bHide) Body->HideBoneByName(N, PBO_None); else Body->UnHideBoneByName(N); }

void AFFFigure::Reach(int32 S, FVector To, FVector F, FVector N, float Curl, bool bLens, float Rate, bool bAside) { if (!Anim) return; FFFReach& H = Anim->Hand[S]; H.bPinch = false; H.bAside = bAside; H.Thumb = 0; H.To = To; H.ToF = F.GetSafeNormal(); H.ToN = N.GetSafeNormal(); H.CurlWant = Curl; H.bLens = bLens; H.Rate = Rate; H.Want = 1; }
// between thumb and fingers, exactly there: the arm comes from From, the pads are Gap apart, Off is how far the fingers are ahead of the hand when they write
void AFFFigure::Pinch(int32 S, FVector To, FVector F, FVector N, float Gap, FVector From, float Thin, FVector Off) { if (!Anim) return; FFFReach& H = Anim->Hand[S]; H.bPinch = true; H.bAside = false; H.bLens = false; H.To = To; H.ToF = F; H.ToN = N; H.Gap = Gap; H.FromTo = From; H.Thin = Thin; H.OffTo = Off; H.Want = 1; if (H.W <= 0) H.W = 1; }
void AFFFigure::Let(int32 S) { if (Anim) for (int32 i : {0, 1}) if (S < 0 || S == i) Anim->Hand[i].Want = 0; }
bool AFFFigure::Reaching() const { return Anim && (Anim->Hand[0].W > .01f || Anim->Hand[1].W > .01f || Anim->Hand[0].Want > 0 || Anim->Hand[1].Want > 0); }

// whoever is hit lets go of the rifle: it falls beside him and lies on its side. (It went out like a lamp while he still stood there with both hands round it: 12-28, 6:47 PM.) It is a thing of its own, so that everybody who asks whether he holds one is still told no
struct FFFLost { TWeakObjectPtr<UStaticMeshComponent> It; FVector C, V, W; bool bLies = false, bRoom = false; }; static TMap<TWeakObjectPtr<AFFFigure>, FFFLost> GunsLost;
static void GunFound(AFFFigure* F) { FFFLost L; if (GunsLost.RemoveAndCopyValue(F, L) && L.It.IsValid()) L.It->DestroyComponent(); }
static void GunLost(AFFFigure* F)
{
	UStaticMeshComponent* G = F->Gun; if (!G || !G->IsVisible() || !G->GetStaticMesh()) return; GunFound(F); for (auto I = GunsLost.CreateIterator(); I; ++I) if (!I.Key().IsValid()) I.RemoveCurrent();
	UStaticMeshComponent* N = NewObject<UStaticMeshComponent>(F); N->SetMobility(EComponentMobility::Movable); N->SetStaticMesh(G->GetStaticMesh()); for (int32 I = 0; I < G->GetNumMaterials(); I++) N->SetMaterial(I, G->GetMaterial(I)); N->SetCollisionEnabled(ECollisionEnabled::NoCollision); N->SetCastShadow(G->CastShadow); N->SetupAttachment(F->GetRootComponent()); N->SetUsingAbsoluteLocation(true); N->SetUsingAbsoluteRotation(true); N->SetUsingAbsoluteScale(true); N->RegisterComponent(); const FTransform T = G->GetComponentTransform(); N->SetWorldTransform(T);
	FFFLost L; L.It = N; L.C = T.TransformPosition(G->GetStaticMesh()->GetBounds().Origin); L.V = F->GetActorRotation().RotateVector(FVector(FMath::FRandRange(-35.f, 35.f), FMath::FRandRange(25.f, 70.f), 25)); L.W = FVector(FMath::FRandRange(-1.6f, 1.6f), FMath::FRandRange(-1.6f, 1.6f), FMath::FRandRange(-1.2f, 1.2f)); if (AFFFigure::Floor) { const double Land = AFFFigure::Floor(F->X, F->Z); L.bRoom = Land > F->Y + .6 || Land < F->Y - 2.5; } /* is he in a room above the land? Asked while he stands: falling into their trench he is level with nothing, and it took that for upstairs */ GunsLost.Add(F, L);
}
// the field as it is seen, out of place's own numbers (see FFLand::Seen)
struct FFFSeen
{
	float X0 = 0, Z0 = 0, DX = 1, DZ = 1; int32 NX = 0, NZ = 0; TArray<int16> H;
	FFFSeen() { TArray<uint8> B; if (!FFileHelper::LoadFileToArray(B, *(FPaths::ProjectContentDir() / TEXT("Data/ground.bin"))) || B.Num() < 24) { UE_LOG(LogTemp, Warning, TEXT("541| no ground.bin: the field is walked on by its sums")); return; } FMemory::Memcpy(&X0, B.GetData(), 16); FMemory::Memcpy(&NX, B.GetData() + 16, 8); if (NX < 2 || NZ < 2 || B.Num() != 24 + NX * NZ * 2) { UE_LOG(LogTemp, Warning, TEXT("541| ground.bin is not whole")); NX = 0; return; } H.SetNumUninitialized(NX * NZ); FMemory::Memcpy(H.GetData(), B.GetData() + 24, NX * NZ * 2); UE_LOG(LogTemp, Display, TEXT("541| the field as it is seen: %d by %d"), NX, NZ); }
	static const FFFSeen& Get() { static const FFFSeen S; return S; }
	bool In(double X, double Z, double& U, double& V) const { if (NX < 2) return false; U = (X - X0) / DX; V = FMath::Clamp((Z - Z0) / DZ, 0., NZ - 1.001); return U >= 0 && U < NX - 1; }
	static double At(double X, double Z) { const FFFSeen& S = Get(); double U, V; if (!S.In(X, Z, U, V)) return FFLand::Field(X, Z); const int32 I = int32(U), J = int32(V); const double A = U - I, B = V - J; const int16* P = &S.H[J * S.NX + I]; return FFLand::Lerp(FFLand::Lerp(P[0], P[1], A), FFLand::Lerp(P[S.NX], P[S.NX + 1], A), B) * .001; }
};
static const bool bSeenSet = (FFLand::Seen = &FFFSeen::At, true);
bool FFWet(double X, double Z) { const FFFSeen& S = FFFSeen::Get(); double U, V; return Z < -.1 && Z > -97.7 && S.In(X, Z, U, V) && (S.H[FMath::RoundToInt(V) * S.NX + FMath::RoundToInt(U)] & 1); } // does water stand there
// the ground under a rifle, in centimetres: as the bodies have it, but the way up out of their trench is a slope and no floor. A room above the land has a floor of its own
static double Bed(double X, double Y, double Feet) { if (!AFFFigure::Floor) return Feet; X /= 100; Y /= 100; double L = AFFFigure::Floor(X, Y); if (Y < -98.7 && Y > -100.5 && L < -1.5) if (L = FFLand::Run(X, Y); L > -1.79) L += .04; /* and on its lumps, not between them */ if (L < -1.79 && L > -1.81 && Y < -98.81 && Y > -99.49) L = -1.69; /* the boards along it */ return L * 100; }
// and it lies there as a stick does: on the highest things under it, one before the middle and one behind it. Level, at the height of its middle, one end hung over the hole and the other was in the mud (main, 12-28, 6:59 PM). Gives the height of its middle, how it slopes along and how across, all in centimetres; Push: how far it has to go along itself to be clear of a wall. (The crowd's lie by it too: FFHerd::Hold)
FVector FFStick(const FVector& C, const FVector& Along, double Half, TFunctionRef<double(double, double)> Of, double& Push)
{
	constexpr int32 MID = 6; double G[MID * 2 + 1], At[MID * 2 + 1]; for (int32 i = 0; i <= MID * 2; i++) { At[i] = Half * (i - MID) / MID; G[i] = Of(C.X + Along.X * At[i], C.Y + Along.Y * At[i]); } const double Mid = G[MID]; Push = 0;
	for (int32 i = MID + 1; i <= MID * 2; i++) if (G[i] > G[i - 1] + 45) { Push -= At[MID * 2] - At[i - 1]; for (int32 j = i; j <= MID * 2; j++) G[j] = G[i - 1]; break; }
	for (int32 i = MID - 1; i >= 0; i--) if (G[i] > G[i + 1] + 45) { Push += At[i + 1] - At[0]; for (int32 j = i; j >= 0; j--) G[j] = G[i + 1]; break; }
	double Top = Mid, Lo = -1, Hi = 1; for (int32 i = 0; i < MID; i++) for (int32 j = MID + 1; j <= MID * 2; j++) if (const double S = (G[j] - G[i]) / (At[j] - At[i]), H = G[i] - S * At[i]; H > Top + .01) { Top = H; Lo = Hi = S; }
	if (Lo != Hi) for (int32 i = 0; i <= MID * 2; i++) if (i != MID) { const double S = (G[i] - Mid) / At[i]; if (i > MID) Lo = FMath::Max(Lo, S); else Hi = FMath::Min(Hi, S); }
	return FVector(Top, FMath::Clamp(FMath::Abs(Lo) < FMath::Abs(Hi) ? Lo : Hi, -1., 1.), FMath::Clamp((Of(C.X - Along.Y * 9, C.Y + Along.X * 9) - Of(C.X + Along.Y * 9, C.Y - Along.X * 9)) / 18, -.8, .8));
}
FQuat FFOnSide(const FVector& Along, const FVector& Lies, bool bOver) { const FVector X = Along + FVector(0, 0, Lies.Y), Up = FVector::CrossProduct(X, FVector(-Along.Y, Along.X, Lies.Z)).GetSafeNormal(); return FRotationMatrix::MakeFromXY(X, bOver ? -Up : Up).ToQuat(); }
static void GunFalls(AFFFigure* F, float Dt)
{
	FFFLost* L = GunsLost.Find(F); if (!L || L->bLies) return; UStaticMeshComponent* N = L->It.Get(); if (!N) { GunsLost.Remove(F); return; } Dt = FMath::Min(Dt, .05f); const FBoxSphereBounds B = N->GetStaticMesh()->GetBounds(); const FVector K = N->GetComponentScale(); FQuat Q = N->GetComponentQuat(); L->V.Z -= 981 * Dt; L->C += L->V * Dt;
	FVector Along = Q.GetAxisX(); Along.Z = 0; if (!Along.Normalize()) Along = FVector::XAxisVector; const FVector Man = F->GetActorLocation(); const double Feet = Man.Z; const bool bRoom = L->bRoom; double Push = 0;
	if (!bRoom && Bed(L->C.X, L->C.Y, Feet) > L->C.Z + 45) for (int32 i = 1; i <= 12; i++) { const FVector P = FMath::Lerp(L->C, FVector(Man.X, Man.Y, L->C.Z), i / 12.); if (Bed(P.X, P.Y, Feet) > P.Z + 45 && i < 12) continue; L->C = P; L->V.X = L->V.Y = 0; break; } // into a wall it does not go: back towards him
	const FVector Lies = FFStick(L->C, Along, B.BoxExtent.X * K.X, [bRoom, Feet](double X, double Y) { return bRoom ? Feet : Bed(X, Y, Feet); }, Push);
	if (FMath::Abs(Push) > 1) L->C += Along * Push * (1 - FMath::Exp(-9 * Dt)); const double Rest = Lies.X + FMath::Min(B.BoxExtent.Y, B.BoxExtent.Z) * K.Y; if (const double A = L->W.Size() * Dt; A > 1e-5) Q = FQuat(L->W.GetSafeNormal(), A) * Q;
	if (L->C.Z < Rest + 70) { const FQuat Flat = FFOnSide(Along, Lies, Q.GetAxisY().Z < 0); Q = FQuat::Slerp(Q, Flat, 1 - FMath::Exp((L->C.Z < Rest + 8 ? -16 : -5) * Dt)); if (L->C.Z <= Rest) { L->C.Z = Rest; L->V = FVector(L->V.X * .4, L->V.Y * .4, L->V.Z < -140 ? -L->V.Z * .18 : 0); L->W *= .4; L->bLies = L->V.Size() < 5 && FMath::Abs(Push) < 1 && Q.AngularDistance(Flat) < .01; } }
	N->SetWorldLocationAndRotation(L->C - Q.RotateVector(B.Origin * K), Q);
}
void AFFFigure::Die(int32 Way)
{
	if (!bAlive) return; bAlive = false; bLook = false; Pose = "dead"; static const TCHAR* W[] = {TEXT("MM_Fall_01"), TEXT("MM_Fall_02"), TEXT("MM_Fall_03"), TEXT("MM_Fall_04"), TEXT("MM_Fall_05"), TEXT("MM_Fall_06"), TEXT("MM_Fall_07"), TEXT("MM_Fall_08")}; UAnimSequence* S = Move(W[Way < 0 ? FMath::RandRange(0, 7) : FMath::Clamp(Way, 0, 7)]); Down = 0; Lain = RestOf(S); if (!S) UE_LOG(LogTemp, Warning, TEXT("541| no fall for %s: run Tools/falls.py for it"), *Dir); if (Anim && S) Anim->Play(S, nullptr, .12f, 1.05f, false, 0); else if (Anim) Anim->RA = Anim->RB = 0; /* he stops as he is, and Sync lays him down */ GunLost(this); Drop();
}

void AFFFigure::Give(UStaticMesh* M, FVector G, FRotator H) { GunFound(this); Gun->SetStaticMesh(M); Grip = FTransform(H, G); Gun->SetVisibility(true); const FName P = Pose; Pose = NAME_None; Set(P.IsNone() ? FName("idle") : P, 99); }
void AFFFigure::Drop() { Gun->SetVisibility(false); }
void AFFFigure::Face(double PX, double PZ, float Dt) { const float A = FMath::Atan2(PX - X, PZ - Z); Ry = Dt <= 0 ? A : Ry + FMath::FindDeltaAngleRadians(Ry, A) * (1 - FMath::Exp(-6 * Dt)); }
TFunction<double(double, double)> AFFFigure::Floor;
void AFFFigure::Sync()
{
	FTransform A(FQuat(FVector::UpVector, -Ry - FMath::DegreesToRadians(Veer)) * FQuat(FVector::XAxisVector, -Rx) * FQuat(FVector::YAxisVector, -Rz), FFSpace::P(X, Y, Z));
	if (Pose == "dead" && Lain.IsZero()) // a body nobody has made a fall for goes over stiff as a board, but nobody stands on dead (12-28, 8:50 PM: forty in plain clothes did)
	{ const float K = FMath::Square(FMath::Clamp(Down / .75f, 0.f, 1.f)); const FQuat Over(FVector::XAxisVector, (GetUniqueID() & 1 ? 1 : -1) * K * HALF_PI); const FVector Mid = Over.RotateVector(FVector(0, 0, 85 * Size * Tall)); if (Floor) A = FFLand::Lie(A.GetLocation(), A.GetRotation(), Mid, K, Floor); A = FTransform(A.GetRotation() * Over, A.GetLocation() + FVector(0, 0, 12 * K * Size * Tall)); }
	else if (Pose == "dead" && Floor) A = FFLand::Lie(A.GetLocation(), A.GetRotation(), Lain, FMath::SmoothStep(.25f, 1.f, Down), Floor);
	A.SetScale3D(FVector(Size * Tall * Wide, Size * Tall * Wide, Size * Tall)); SetActorTransform(A);
}
FTransform AFFFigure::Joint(const TCHAR* Child, const TCHAR* Parent) const
{
	const USkeletalMesh* M = Body->GetSkeletalMeshAsset(); if (!M) return FTransform::Identity; const FReferenceSkeleton& Q = M->GetRefSkeleton(); const int32 A = Q.FindBoneIndex(Bone(Child)), B = Q.FindBoneIndex(Bone(Parent)); return A == INDEX_NONE || B == INDEX_NONE ? FTransform::Identity : FAnimationRuntime::GetComponentSpaceTransformRefPose(Q, A).GetRelativeTransform(FAnimationRuntime::GetComponentSpaceTransformRefPose(Q, B));
}
FTransform AFFFigure::Palm() const
{
	const USkeletalMesh* M = Body->GetSkeletalMeshAsset(); if (!M) return FTransform::Identity; const FReferenceSkeleton& Q = M->GetRefSkeleton(); auto At0 = [&](const TCHAR* N) { const int32 I = Q.FindBoneIndex(Bone(N)); return I == INDEX_NONE ? FTransform::Identity : FAnimationRuntime::GetComponentSpaceTransformRefPose(Q, I); };
	const FTransform H = At0(TEXT("LHand")); const FVector A = At0(TEXT("LFinger1")).GetLocation(), D = At0(TEXT("LFinger4")).GetLocation(), Mid = (A + D + At0(TEXT("LFinger2")).GetLocation() + At0(TEXT("LFinger3")).GetLocation()) / 4, F = (Mid - H.GetLocation()).GetSafeNormal(), N = FVector::CrossProduct(F, D - A).GetSafeNormal();
	return FTransform(FRotationMatrix::MakeFromXZ(F, N).ToQuat(), H.GetLocation(), FVector((Mid - H.GetLocation()).Size() / 10)).GetRelativeTransform(H);
}
FVector AFFFigure::Head() const { return Body->GetSocketLocation(Bone(TEXT("Head"))) + FVector(0, 0, 9); }

// where the rifle is: in one of our own poses the pose says; in a recorded run, from the right hand to the left
FTransform AFFFigure::HoldAt() const
{
	const FFFClip* C = Anim ? Anim->CB : nullptr; if (C && C->Gun.Num()) { const float F = Anim->TB * C->Fps; const int32 N = C->Gun.Num(), I = FMath::FloorToInt(F) % N; FTransform O; O.Blend(C->Gun[I], C->Gun[(I + 1) % N], F - FMath::FloorToInt(F)); O.SetLocation(O.GetLocation() * (Anim->Hip / 100) / C->Hip); if (Pose == "level") { const float* At = Kicked.Find(this); const float D = At ? T - *At : 9, K = D < 0 || D > .5f ? 0 : D < .04f ? D / .04f : FMath::Square(1 - (D - .04f) / .46f); const FVector Butt = O.TransformPosition(FVector(-50, 0, 0)); O.SetRotation(FQuat(FVector::UpVector, -.19f) * FQuat(FVector::XAxisVector, .10f * K + .02f) /* at your chest: with -.09 it sloped 12 degrees down and at five metres pointed at your feet (12-28, 6:48 PM) */ * O.GetRotation()); O.SetLocation(Butt + O.GetRotation().RotateVector(FVector(50, 0, 0)) + FVector(2, -6 * K, 5 + 2.5f * K)); /* not dead at your eye: a barrel seen from its end is no barrel, and he stood there pointing a finger (12-28, 6:29 PM) */ } /* up at his cheek, and his face over it */ return O; }
	// a pistol has both hands in one place, so the line between them says nothing: it points where he does
	const FTransform W = GetActorTransform(); if (Pose == "pistol") return FTransform(FRotationMatrix::MakeFromXZ(FVector(0, 1, 0), FVector::UpVector).ToQuat(), W.InverseTransformPosition(Body->GetSocketLocation(Bone(TEXT("RFinger1")))));
	const FVector R = W.InverseTransformPosition(Body->GetSocketLocation(Bone(TEXT("RFinger1")))), L = W.InverseTransformPosition(Body->GetSocketLocation(Bone(TEXT("LFinger1")))); const FVector F = (L - R).GetSafeNormal(); const FQuat Q = FRotationMatrix::MakeFromXZ(F, FVector::UpVector).ToQuat(); return FTransform(Q, R + Q.RotateVector(FVector(1.5f, 0, Pose == "aim" ? 7.2f : 5.5f))); // (aiming: up at his cheek, as the crowd has it)
}

void AFFFigure::Speak(const FString& V) { Says = V; Act.Speak(FFFTrack::Find(V)); }

struct FFFForced { float M[5]; int32 Feel, Do; }; extern TMap<const FFFFace*, FFFForced>& FFForced();

// a small soft light beside the lens for whoever is speaking near it, on them and on nothing else: enough to find their eyes in the dark, never enough to see by
void AFFFigure::Lit(float Real, const FVector& Eye, double Far, bool bWant)
{
	static const float Most = [] { float V = .42f; FParse::Value(FCommandLine::Get(), TEXT("FFGlint="), V); return V; }(); bWant &= Far < 620; Shine = FMath::FInterpTo(Shine, bWant ? 1.f : 0.f, Real, bWant ? 3.f : 1.1f); if (Shine < .012f) { if (Glint) Glint->SetVisibility(false); return; }
	if (!Glint)
	{
		Glint = NewObject<USpotLightComponent>(this); Glint->SetMobility(EComponentMobility::Movable); Glint->SetIntensityUnits(ELightUnits::Candelas); Glint->SetCastShadows(false); Glint->SetSourceRadius(3); Glint->SetLightColor(FLinearColor(1, .90f, .80f)); Glint->SetVolumetricScatteringIntensity(0); Glint->SetAffectGlobalIllumination(false); Glint->SetLightingChannels(false, true, false); Glint->RegisterComponent(); Body->SetLightingChannels(true, true, false);
	}
	const APlayerCameraManager* Pc = UGameplayStatics::GetPlayerCameraManager(this, 0); if (!Pc) return; const FMinimalViewInfo& V = Pc->GetCameraCacheView(); const FRotationMatrix Q(V.Rotation); const FVector H = Head(), P = Eye + Q.GetUnitAxis(EAxis::Y) * 20 + Q.GetUnitAxis(EAxis::Z) * 15; const double D = FMath::Max(35.0, FVector::Dist(P, H)); const float Bias = V.PostProcessSettings.bOverride_AutoExposureBias ? V.PostProcessSettings.AutoExposureBias : 0;
	Glint->SetVisibility(true); Glint->SetWorldLocationAndRotation(P, (H - P).Rotation()); const float A = FMath::Clamp(FMath::RadiansToDegrees(FMath::Atan(34 / D)), 3.f, 44.f); Glint->SetOuterConeAngle(A); Glint->SetInnerConeAngle(A * .3f); Glint->SetAttenuationRadius(D + 200); Glint->SetIntensity(Most * Glow * Shine * FMath::Pow(2.f, -Bias) * FMath::Square(D / 100) * FMath::Clamp(float(620 - Far) / 200, 0.f, 1.f));
}

// Nanite leaves out every shape a face has, so a face that is looked at is drawn the old way, and that costs its whole body once more in every shadow. At most four at once: whoever speaks, then the nearest. -FFFour=99: as it was before 12-28
static bool OneOfFour(const AFFFigure* F, double Score)
{
	static const int32 Most = [] { int32 V = FParse::Param(FCommandLine::Get(), TEXT("FFFaces")) ? 99 : 4; FParse::Value(FCommandLine::Get(), TEXT("FFFour="), V); return V; }(); static TArray<TPair<double, const AFFFigure*>> Ask; static TSet<const AFFFigure*> Has; static uint64 Seen = 0;
	if (Seen != GFrameCounter) { Seen = GFrameCounter; Ask.Sort([](const auto& A, const auto& B) { return A.Key < B.Key; }); Has.Reset(); for (int32 i = 0; i < FMath::Min(Most, Ask.Num()); i++) Has.Add(Ask[i].Value); Ask.Reset(); }
	if (Score < 0) return false; const bool bHas = Has.Contains(F); Ask.Emplace(bHas ? Score * .8 : Score, F); return bHas;
}

void AFFFigure::Tick(float Dt)
{
	Super::Tick(Dt); T += Dt; if (!Body->GetSkeletalMeshAsset()) return;
	{ const float V = float(FMath::Sqrt(FMath::Square(X - WasX) + FMath::Square(Z - WasZ))) / FMath::Max(Dt, .001f); WasX = X; WasZ = Z; Going = V > 12 ? Going : FMath::FInterpTo(Going, V, Dt, 9); if (Anim) Anim->Pace = Own > 0 && !bHeld && Going > .8f ? FMath::Clamp(Going / (Own * Size * Tall), .5f, 1.6f) : -1; } // a foot on the ground stays where it was put
	// in the recorded stance the rifle runs about 35 degrees past the way he faces, and whoever aimed at you aimed past you (found by the crowd's own measure, 12-28, 12:51 PM): the whole of him turns back by what it is, as the arms go up
	if (Pose == "aim" && !bHeld && !bGunAt && Gun->IsVisible() && Anim && !Anim->CB) { const FFFUp* Up = Ups.Find(this); const FVector F = (Up && Up->T >= .4f ? Gun->GetRelativeTransform() : HoldAt()).GetRotation().GetAxisX(); if (F.Size2D() > .5f) Veer = FMath::FInterpTo(Veer, FMath::Clamp(FRotator::NormalizeAxis(FMath::RadiansToDegrees(FMath::Atan2(F.Y, F.X)) - 90), -60.f, 60.f), Dt, 9); } else if (Veer != 0 && !(OnceT > 0 && After == "aim")) /* a shot out of the aim keeps him turned: he swung 35 degrees past you at every one (town, 12-28, 5:32 PM) */ Veer = FMath::Abs(Veer) < .05f ? 0.f : FMath::FInterpTo(Veer, 0.f, Dt, 9);
	if (Pose == "dead" && Down > .34f) HatOff(); HatFalls(Dt); GunFalls(this, Dt);
	if (Pose == "dead") { Down += Dt; if (Down < .9f && Z < -97.4 && Z > -100.7 && Floor && Floor(X, -99.15) < -1.5) { if (Lain.Size2D() > 15) { const float A = float(FMath::Atan2(Lain.Y, Lain.X)) - Ry; Ry -= (FMath::RoundToFloat(A / PI) * PI - A) * (1 - FMath::Exp(-7 * Dt)); } Z += (-99.15 - Z) * (1 - FMath::Exp(-6 * Dt)); Y += (-1.8 - Y) * (1 - FMath::Exp(-8 * Dt)); } } /* along the trench and onto its boards: FFHerd's Tick says why */ if (!bHeld) Sync(); if (OnceT > 0 && (OnceT -= Dt) <= 0 && bAlive) { Pose = NAME_None; Set(After, 12); }
	// lids: tired people blink slowly, and not always all the way back up
	float Want = bWake ? 0 : bAlive ? Tired * (.42f + .16f * FMath::Sin(T * .37f)) : .62f; if (bAlive && !bWake) { if (BlinkT < 0 && (NextBlink -= Dt) < 0) { BlinkT = 0; NextBlink = FMath::FRandRange(1.6f, 4.8f); } if (BlinkT >= 0) { BlinkT += Dt / FMath::Lerp(.16f, .55f, Tired); Want = FMath::Max(Want, FMath::Sin(FMath::Min(1.f, BlinkT) * PI)); if (BlinkT >= 1) BlinkT = -1; } } if (LidSet >= 0) Want = 1 - FMath::Clamp(LidSet, 0.f, 1.f);
	Lid = FMath::FInterpTo(Lid, Want, Dt, 26); const float Real = FMath::Min(float(FApp::GetDeltaTime()), .1f); Mouth -= Dt; // the words come at their own speed, however slowly he falls
	const APlayerCameraManager* Pc = UGameplayStatics::GetPlayerCameraManager(this, 0); const FVector Seer = Pc ? Pc->GetCameraLocation() : FVector::ZeroVector; const double Far = FVector::Dist(Seer, GetActorLocation() + FVector(0, 0, 150)); const bool bSpeaks = Act.Speaking() || Mouth > 0; /* with a track or without one: a line nobody had listened to was said with a shut mouth from 5.5 m on (film, 47, 12-29) */ const bool bNear = Shown() && Far < (bSpeaks ? 1900 : 800);
	static const bool bSkin = FParse::Param(FCommandLine::Get(), TEXT("FFSkin")), bHalf = bSkin || FParse::Param(FCommandLine::Get(), TEXT("FFHalf")); static bool bPlain = true, bFresh = true; /* -FFSkin: the skin of before 12-28 and the new one in turns; it needs Content/People/MatOld, which the game does not carry (faces.md) */ // -FFHalf: this on and off again in turns, and what the graphics chip needed for each (a test)
	if (static uint64 Seen = 0; bHalf && Seen != GFrameCounter)
	{
		// turns of 24 frames, the first eight of each left out; every turn is set against the mean of its two neighbours, so what the way itself costs falls away; and the margin comes with the number
		static double Sum = 0; static int32 Num = 0, At = 0; static TArray<double> Turn; Seen = GFrameCounter; const int32 Long = bSkin ? 14 : 24, F = At++ % Long, Ph = (At - 1) / Long % 2; if (F >= (bSkin ? 6 : 8)) { Sum += FPlatformTime::ToMilliseconds(RHIGetGPUFrameCycles()); Num++; } (bSkin ? bFresh : bPlain) = Ph == 0;
		if (F == Long - 1)
		{
			Turn.Add(Sum / FMath::Max(Num, 1)); Sum = 0; Num = 0; double M = 0, V = 0, On = 0, Off = 0; TArray<double> D; for (int32 i = 1; i + 1 < Turn.Num(); i++) D.Add((Turn[i] - (Turn[i - 1] + Turn[i + 1]) / 2) * (i % 2 ? -1 : 1)); for (int32 i = 0; i < Turn.Num(); i++) (i % 2 ? Off : On) += Turn[i]; for (double d : D) M += d; M /= FMath::Max(1, D.Num()); for (double d : D) V += FMath::Square(d - M);
			if (D.Num() > 3 && Turn.Num() % 4 == 0) { const float Give = FMath::Sqrt(V / (D.Num() - 1) / D.Num()); D.Sort(); UE_LOG(LogTemp, Display, TEXT("541| halves: on, card %.1f ms; off, %.1f ms; on costs %+.2f ms in the middle, %+.2f on average, give or take %.2f, %d turns"), On / ((Turn.Num() + 1) / 2), Off / (Turn.Num() / 2), D[D.Num() / 2], M, Give, Turn.Num()); }
		}
	}
	if (bSkin && Body->GetSkeletalMeshAsset() && Skin2.Num() == 0) { for (int32 i = 0; i < Body->GetNumMaterials(); i++) { UMaterialInterface* C = Body->GetMaterial(i); UMaterialInstanceDynamic* O = nullptr; UMaterialInstance* P = Cast<UMaterialInstance>(C); if (UMaterialInstanceDynamic* Dy = Cast<UMaterialInstanceDynamic>(C)) P = Cast<UMaterialInstance>(Dy->Parent); if (P && P->GetName().EndsWith(TEXT("_body"))) if (UMaterialInterface* Q = LoadObject<UMaterialInterface>(nullptr, *FString::Printf(TEXT("/Game/People/MatOld/%s.%s"), *P->GetName(), *P->GetName()))) { O = UMaterialInstanceDynamic::Create(Q, this); O->CopyParameterOverrides(P); if (UMaterialInstance* M2 = Cast<UMaterialInstance>(C)) O->K2_CopyMaterialInstanceParameters(M2, true); } Skin1.Add(C); Skin2.Add(O); } static int32 Got = 0; if (Skin2.ContainsByPredicate([](const TObjectPtr<UMaterialInterface>& X2) { return X2 != nullptr; })) UE_LOG(LogTemp, Display, TEXT("541| old skin at hand for %d"), ++Got); }
	if (bSkin && bIsFresh != bFresh) { bIsFresh = bFresh; for (int32 i = 0; i < Skin2.Num(); i++) if (Skin2[i]) Body->SetMaterial(i, bFresh ? Skin1[i] : Skin2[i]); }
	// -FFLists=240,300,360: the card's own list of passes at those frames. With -FFSame and a fixed step two runs meet the same moments
	{ static TArray<int32> Lists; static bool bAsked = false; static uint64 Mine = 0; static int32 Nr = 0, Near_ = 0; if (!bAsked) { bAsked = true; FString Q; if (FParse::Value(FCommandLine::Get(), TEXT("FFLists="), Q, false)) { TArray<FString> P; Q.ParseIntoArray(P, TEXT(",")); for (const FString& X1 : P) Lists.Add(FCString::Atoi(*X1)); } }
	if (Lists.Num()) { if (Mine != GFrameCounter) { Mine = GFrameCounter; if (Lists.Contains(++Nr)) { UE_LOG(LogTemp, Display, TEXT("541| list at frame %d: %d shaped"), Nr, Near_); GEngine->Exec(GetWorld(), TEXT("r.ProfileGPU.ShowUI 0")); GEngine->Exec(GetWorld(), TEXT("ProfileGPU")); } Near_ = 0; } Near_ += bShaped; } }
	const bool bGlass = Body->bVisibleInSceneCaptureOnly, bGone = Pose == "dead" && Down > 2; InSight -= Real;
	if (Pc && Shown() && !bFaceless && !bGlass && Far < 1900) // is his face there to be seen? Kept for a second and a half: changing over is not free either
	{
		const FVector To = Head() - Seer; const float Off = FMath::Acos(FMath::Clamp(float(FVector::DotProduct(To.GetSafeNormal(), Pc->GetCameraRotation().Vector())), -1.f, 1.f)); const FVector L = GetActorTransform().InverseTransformVectorNoScale(-To); const float Turned_ = FMath::Abs(FMath::FindDeltaAngleRadians(GazeY, float(FMath::Atan2(-L.X, L.Y))));
		if (Off < FMath::DegreesToRadians(Pc->GetFOVAngle()) * .6f + FMath::Atan2(40., FMath::Max(40., To.Size())) && (Turned_ < 1.9f || Pose == "dead" || Pose == "lie")) InSight = 1.5f;
	}
	const bool bWants = bPlain && Shown() && !bFaceless && Far < (bSpeaks ? 1900 : bShaped ? 700 : 550) && (bGlass || InSight > 0), bWas = bShaped; bShaped = bGlass ? bWants : OneOfFour(this, bWants ? Far * (bSpeaks ? .1 : 1) + (bGone ? 1000 : 0) : -1);
	Body->SetForceDisableNanite(bShaped || (bHeld && RootComponent->GetAttachParent())); /* and your own arms: with the same bones and weights Nanite drew the sleeve pinched to a point above the elbow, like a crab's (the film's bakery and kitchen, 12-28, 9:20 PM); worked out on the processor it is whole */ // Nanite leaves out every shape a face has (SkeletalRenderNanite.cpp takes the weights and drops them): no jaw, no lid, no smile. So whoever is near is drawn the old way, and only the far ones are not
	const bool bFlat = Pose == "lie", bSees = bLook && bAlive && LookAt; if (Anim) { Anim->EyeW = FMath::FInterpTo(Anim->EyeW, bFlat && bSees ? 1.f : 0.f, Dt, 3); if (bFlat && bSees) Anim->Eye = Body->GetComponentTransform().InverseTransformPosition(LookAt()); }
	float GY = 0, GP = 0, High = 0; if (bSees && !bFlat) { const FVector D = GetActorTransform().InverseTransformVectorNoScale(LookAt() - Head()); GY = FMath::Clamp(FMath::Atan2(-D.X, D.Y), -1.35f, 1.35f); High = FMath::Atan2(D.Z, FVector2D(D.X, D.Y).Size()); GP = FMath::Clamp(High, -.7f, .6f); }
	// whoever takes aim at you looks at you, along the barrel. The recorded head hangs over the stock and looks somewhere else, and under his helmet there was a man studying his fingers (12-28, 6:03 PM): so the head goes on turning until its face is there, measured on the head itself
	const bool bSights = bSees && !bFlat && !bHeld && Gun->IsVisible() && (Pose == "aim" || (OnceT > 0 && After == "aim")); FVector Nods = FVector::XAxisVector;
	if (bSights) { const FReferenceSkeleton& Rs = Body->GetSkeletalMeshAsset()->GetRefSkeleton(); const int32 Hb = Rs.FindBoneIndex(Bone(TEXT("Head"))); if (Hb != INDEX_NONE) { const FQuat Own_ = Body->GetSocketQuaternion(Bone(TEXT("Head"))) * FAnimationRuntime::GetComponentSpaceTransformRefPose(Rs, Hb).GetRotation().Inverse(); const FVector F0 = GetActorTransform().InverseTransformVectorNoScale(Own_.RotateVector(FVector::YAxisVector)), D = GetActorTransform().InverseTransformVectorNoScale(LookAt() - Head()); const float Is = FMath::Atan2(F0.Y, F0.X), K = 1 - FMath::Exp(-7 * Dt); Nods = FQuat(FVector::UpVector, Is - HALF_PI - GazeY).RotateVector(FVector::XAxisVector); GazeY = FMath::Clamp(GazeY + FMath::FindDeltaAngleRadians(Is, float(FMath::Atan2(D.Y, D.X))) * K, -1.45f, 1.45f); GazeP = FMath::Clamp(GazeP + (float(FMath::Atan2(D.Z, D.Size2D()) - FMath::Atan2(F0.Z, F0.Size2D())) - .06f) * K, -.6f, 1.f); GY = GazeY; GP = GazeP; High = 0; } }
	else { GazeY = FMath::FInterpTo(GazeY, FMath::Clamp(GY * .84f, -1.1f, 1.1f), Dt, 6); GazeP = FMath::FInterpTo(GazeP, FMath::Clamp(GP * .84f, -.5f, .5f), Dt, 6); } // the head goes most of the way; the eyes were there before it
	if (Anim) { Anim->Stoop = FMath::Max(Stoop, Cold * (.55f + .05f * FMath::Sin(T * 39))); const bool bBent = Pose == "cower" || Pose == "sitsleep" || Pose == "hang" || Pose == "aim", bFinds = bSees && !bFlat; Anim->Lift = FMath::FInterpTo(Anim->Lift, bFinds && !bBent && Far < 700 ? 1.f : FMath::SmoothStep(.10f, .30f, High), Dt, 5); if (bFinds) Anim->LiftTo = FMath::Clamp(High, -.5f, .95f) - GazeP; } // whoever looks at you shows you his face, however his pose hangs his head; the frightened, the hanged and the aiming only for somebody above them
	FFFFace::FIn In; In.Real = Real; In.Dt = Dt; In.Mouth = Mouth; In.Tired = Tired; In.LidWant = Lid; In.bLidHeld = LidSet >= 0 || !bAlive; In.bAlive = bAlive; In.bSees = bSees; In.bCharge = Pose == "charge"; In.LookY = bFlat ? 0 : GY - GazeY; In.LookP = bFlat ? 0 : (GP - GazeP) * (1 - (Anim ? Anim->Lift : 0.f)); FFFFace::FOut O; Act.Step(In, O);
	const bool bMoves = bShaped && !(bGone && bWas); const auto Morph = [this](const TCHAR* N, float V) { Body->SetMorphTarget(N, V < .004f ? 0.f : V); }; if (bMoves) { Morph(TEXT("EyeBlinkLeft"), O.Lid); Morph(TEXT("EyeBlinkRight"), O.Lid); Morph(TEXT("JawOpen"), O.Jaw); Morph(TEXT("BrowInnerUp"), O.BrowUp); }
	if (bMoves && (bNear || bFine)) { Morph(TEXT("MouthSmileLeft"), O.SmileL); Morph(TEXT("MouthSmileRight"), O.SmileR); Morph(TEXT("MouthFrownLeft"), O.Frown); Morph(TEXT("MouthFrownRight"), O.Frown); Morph(TEXT("MouthFunnel"), O.Funnel); Morph(TEXT("BrowDownLeft"), O.BrowDownL); Morph(TEXT("BrowDownRight"), O.BrowDownR); Morph(TEXT("EyeWideLeft"), O.Wide); Morph(TEXT("EyeWideRight"), O.Wide); } bFine = bNear;
	static const bool bTell = FParse::Param(FCommandLine::Get(), TEXT("FFSay")); // -FFSay: what every speaker's face is really given, line by line, also with nothing drawn
	if (bTell && Act.Speaking() && Far < 1900) { const USkeletalMesh* Sk = Body->GetSkeletalMeshAsset(); const UMorphTarget* Mt = Sk ? Sk->FindMorphTarget(TEXT("JawOpen")) : nullptr; UE_LOG(LogTemp, Display, TEXT("541| face %s %s jaw %.2f set %.2f lid %.2f smile %.2f frown %.2f far %.1f plain %d shape %d"), *Says, *Name.Replace(TEXT(" "), TEXT("_")), O.Jaw, Body->GetMorphTarget(TEXT("JawOpen")), O.Lid, O.SmileL, O.Frown, Far / 100, int32(Body->IsForceDisableNanite()), int32(Mt && Mt->HasDataForLOD(0))); }
	if (Anim) { Anim->Pull = O.Pull; Anim->Pull.bOn = bNear && !bFaceless; Anim->Neck = FQuat(FVector::UpVector, GazeY + O.NodY) * FQuat(Nods, GazeP + O.NodP) * FQuat(FVector::YAxisVector, O.NodR + Cold * .007f * FMath::Sin(T * 53)); } Lit(Real, Seer, Far, bNear && !bFaceless && bAlive && (Act.Speaking() || Mouth > 0));
	// between two poses the rifle travels with his hands: it leapt to his waist while they were still up at his cheek (12-28, 7:06 PM)
	struct FFFCarry { FName Pose; FTransform From; float T = 9; }; static TMap<TWeakObjectPtr<AFFFigure>, FFFCarry> Carries;
	if (!Gun->IsVisible()) Carries.Remove(this); else
	{
		FTransform Hold_ = bGunAt ? GunAt : Grip * HoldAt(); FFFCarry* Cy = Carries.Find(this); if (!Cy) { for (auto I = Carries.CreateIterator(); I; ++I) if (!I.Key().IsValid()) I.RemoveCurrent(); Cy = &Carries.Add(this); Cy->Pose = Pose; }
		if (Cy->Pose != Pose) { Cy->Pose = Pose; Cy->From = Gun->GetRelativeTransform(); Cy->T = 0; }
		const bool bLeads = Anim && Anim->CB && Anim->CB->Gun.Num(); const float Way_ = bLeads ? .5f : .16f; /* where the hands go to the rifle, they are on it after .28 and take it along; where the rifle goes by the hands, it must not trail behind them */ if (Cy->T < Way_ && !bGunAt && !(bHeld && RootComponent->GetAttachParent())) { Cy->T += Dt; FTransform Mid; Mid.Blend(Cy->From, Hold_, FMath::SmoothStep(0.f, Way_, Cy->T)); Hold_ = Mid; }
		Gun->SetRelativeTransform(Hold_);
	}
	// whoever stands about with a rifle has both hands on it. Our own poses put the rifle where it belongs and left the hands a few inches off it, one of them open to the sky (the border guard, a metre away, 12-28, 2:08 PM). A scene that wants a hand of his for something else has it first
	if (Anim && !bGunAt && !(bHeld && RootComponent->GetAttachParent()))
	{
		// and in the recorded stance the left hand lay open under the barrel (the six, 12-28, 4:52 PM): once the rifle is up it stays in his right hand as it lies there, also while he fires, and the left one closes round the wood
		const bool bUp = Gun->IsVisible() && bAlive && Far < 2500 && !Anim->CB && (Pose == "aim" || (OnceT > 0 && After == "aim")); if (!bUp) Ups.Remove(this); else
		{
			if (!Ups.Contains(this)) for (auto It = Ups.CreateIterator(); It; ++It) if (!It.Key().IsValid()) It.RemoveCurrent(); FFFUp& Up = Ups.FindOrAdd(this); FTransform R = Body->GetSocketTransform(Bone(TEXT("RHand"))).GetRelativeTransform(GetActorTransform()); R.SetScale3D(FVector::OneVector); if (Up.T < .4f) { if (OnceT <= 0) Up.T += Dt; Up.InRight = Gun->GetRelativeTransform().GetRelativeTransform(R); } else Gun->SetRelativeTransform(Up.InRight * R);
		}
		const FFFUp* Up1 = Ups.Find(this); const bool bFirm = Up1 && Up1->T >= .4f; const bool bBoth = Gun->IsVisible() && bAlive && Far < 1500 && Pose != "point" && Anim->CB && Anim->CB->Gun.Num(); const FTransform G = Gun->GetComponentTransform(); static const FVector At_[2] = {FVector(15, -.6, 3.9), FVector(-34, 0, -.3)}, F_[2] = {FVector(.62, .77, .10), FVector(.78, -.05, -.62)}, N_[2] = {FVector(0, .12, 1), FVector(0, -1, 0)}; // (FFOpening has the same two places for yours)
		for (int32 I : {0, 1}) { const FFFReach& H = Anim->Hand[I]; const bool bMine = H.Want > 0 && H.To.Equals(OnGun[I], .01), bOn_ = bBoth || (bFirm && I == 0); if (bOn_ && (H.Want <= 0 || bMine)) { OnGun[I] = G.TransformPosition(!I && Pose == "level" ? FVector(1, -.6, 3.9) /* 14 cm further back: his elbow comes down, and 59 cm of the rifle stand free before the hand */ : At_[I]); Reach(I, OnGun[I], G.TransformVectorNoScale(F_[I]), G.TransformVectorNoScale(N_[I]), I ? .85f : .8f, false, 40); } else if (!bOn_ && bMine) Let(I); }
	}
	if (static TWeakObjectPtr<AFFFigure> Whose; bHeld && Anim && (Gun->IsVisible() || Whose == this)) // your own rifle: the recorded hands were made round a fatter gun, and the left one lay open beside this barrel (12-28). Once it is up it lies in his right hand as it lay then, and the left goes round the wood
	{
		static float Firm = 0; static bool bMine = false; static FTransform InHand; FFFReach& H = Anim->Hand[0]; const bool bRifle = bGunAt ? false : Pose == "ads" || (OnceT > 0 && After == "ads"); if (Whose != this) { Whose = this; Firm = 0; bMine = false; }
		if (!bRifle || !Gun->IsVisible() || (!bMine && H.Want > 0)) { Firm = 0; if (bMine) { bMine = false; H.Want = 0; } }
		else if (const USceneComponent* Eye = RootComponent->GetAttachParent())
		{
			FTransform R = Body->GetSocketTransform(Bone(TEXT("RHand"))).GetRelativeTransform(GetActorTransform()); R.SetScale3D(FVector::OneVector);
			if (Firm < .4f) { if (OnceT <= 0) Firm += Dt; InHand = Gun->GetRelativeTransform().GetRelativeTransform(R); }
			else { bMine = true; Gun->SetRelativeTransform(InHand * R); const FTransform G = Gun->GetComponentTransform().GetRelativeTransform(Eye->GetComponentTransform()); Reach(0, G.TransformPosition(FVector(15, -.6, 3.9)), G.TransformVectorNoScale(FVector(.62, .77, .10)), G.TransformVectorNoScale(FVector(0, .12, 1)), .8f, true, 60); }
		}
	}
	// -FFRank=NAME,NAME,...: those men in a row five metres before the lens, seven at a time, the next seven every four seconds: does anybody take two of them for one man? -FFRankAt=, -FFRankGap= (centimetres) and -FFRankIn= (how many at once) for another row; NAME* without his helmet; -FFRankPose=aim,charge,...: with a rifle each, a pose every four seconds; -FFRankTurn= degrees, to see them from the side
	static const TArray<FString> RankPose = [] { TArray<FString> A; FString Q; if (FParse::Value(FCommandLine::Get(), TEXT("FFRankPose="), Q, false)) Q.ParseIntoArray(A, TEXT(",")); return A; }(); static const float RankTurn = [] { float V = 0; FParse::Value(FCommandLine::Get(), TEXT("FFRankTurn="), V); return V; }();
	static const FVector RankAt = [] { FVector A(500, 78, 7); float V; if (FParse::Value(FCommandLine::Get(), TEXT("FFRankAt="), V)) A.X = V; if (FParse::Value(FCommandLine::Get(), TEXT("FFRankGap="), V)) A.Y = V; if (FParse::Value(FCommandLine::Get(), TEXT("FFRankIn="), V)) A.Z = V; return A; }();
	static const TArray<FString> Rank = [] { TArray<FString> A; FString Q; if (FParse::Value(FCommandLine::Get(), TEXT("FFRank="), Q, false)) Q.ParseIntoArray(A, TEXT(",")); return A; }();
	if (Rank.Num() && Pc)
	{
		static TArray<AFFFigure*> Men; static float Rt = 0; static bool bBusy = false; if (!Men.Num() && !bBusy && T > 2) { bBusy = true; { float Hz = 1; if (FParse::Value(FCommandLine::Get(), TEXT("FFRankHaze="), Hz)) for (TActorIterator<AExponentialHeightFog> It(GetWorld()); It; ++It) if (UExponentialHeightFogComponent* A = It->GetComponent()) { UE_LOG(LogTemp, Display, TEXT("541| haze here: %.4f, falls off %.4f, starts %.0f, most %.2f, second %.4f, thick %.2f to %.0f; now times %.2f"), A->FogDensity, A->FogHeightFalloff, A->StartDistance, A->FogMaxOpacity, A->SecondFogData.FogDensity, A->VolumetricFogExtinctionScale, A->VolumetricFogDistance, Hz); A->SetFogDensity(A->FogDensity * Hz); } } { float Lw = 1; if (FParse::Value(FCommandLine::Get(), TEXT("FFRankLow="), Lw)) for (TActorIterator<AExponentialHeightFog> It(GetWorld()); It; ++It) if (UExponentialHeightFogComponent* A = It->GetComponent()) { UE_LOG(LogTemp, Display, TEXT("541| low haze here: %.4f, falls off %.4f, at %.0f; now times %.2f"), A->SecondFogData.FogDensity, A->SecondFogData.FogHeightFalloff, A->SecondFogData.FogHeightOffset, Lw); A->SetSecondFogDensity(A->SecondFogData.FogDensity * Lw); } } /* -FFRankLow=.5: and in half of the layer on the ground */ /* -FFRankHaze=.5: the same row in half the haze */ for (const FString& N0 : Rank) { const FString N = N0.Replace(TEXT("*"), TEXT("")); if (USkeletalMesh* M = LoadObject<USkeletalMesh>(nullptr, *FString::Printf(TEXT("/Game/People/%s/%s.%s"), *N, *N, *N))) { AFFFigure* F = GetWorld()->SpawnActor<AFFFigure>(); F->Wear(M, TEXT("/Game/People/") + N + TEXT("/Moves")); F->bHeld = true; F->Tired = .2f; Men.Add(F); if (F->Hat && N0 != N) F->Hat->SetVisibility(false); if (N.StartsWith(TEXT("enemy_"))) { static const TArray<FString> Wools = [] { TArray<FString> A; FString Q; if (FParse::Value(FCommandLine::Get(), TEXT("FFRankWool="), Q, false)) Q.ParseIntoArray(A, TEXT(",")); return A; }(); static int32 Nth = 0; TArray<FString> C; if (Wools.Num()) Wools[Nth++ % Wools.Num()].ParseIntoArray(C, TEXT("/")); AFFHerd::Dye(F->Body, C.Num() == 3 ? FLinearColor(FCString::Atof(*C[0]), FCString::Atof(*C[1]), FCString::Atof(*C[2])) : FLinearColor(.084f, .109f, .174f)); } /* as FFFight dyes them; -FFRankWool=r/g/b,r/g/b,...: other coats, one after the other */ if (RankPose.Num()) if (UStaticMesh* R = LoadObject<UStaticMesh>(nullptr, TEXT("/Game/Props/rifle/rifle.rifle"))) F->Give(R, FVector(28, 0, -5), FRotator::ZeroRotator); } else UE_LOG(LogTemp, Warning, TEXT("541| rank: no %s"), *N); } }
		if (const int32 K = Men.Find(this); K != INDEX_NONE)
		{
			if (!K) Rt += Real; if (RankPose.Num()) { const FString& Do = RankPose[int32(Rt / 4) % RankPose.Num()]; if (Do == TEXT("die")) Die(1); else if (bAlive && Do == TEXT("fire")) { if (OnceT <= 0) Set(TEXT("aim")); if (OnceT <= 0 && FMath::Fmod(Rt, 2.f) > 1) Once(TEXT("MM_Rifle_Fire")); } else if (bAlive) Set(FName(*Do)); } const int32 Wide_ = FMath::Max(1, int32(RankAt.Z)), Sets = (Men.Num() + Wide_ - 1) / Wide_, Here = FMath::Min(Wide_, Men.Num() - K / Wide_ * Wide_); const bool bOn = int32(Rt / 4) % Sets == K / Wide_; if (Shown() != bOn) Show(bOn); static const float Up_ = [] { float Q = 0; FParse::Value(FCommandLine::Get(), TEXT("FFRankUp="), Q); return Q; }(); /* -FFRankUp=90: their boots before your eyes */ const FMinimalViewInfo& V = Pc->GetCameraCacheView(); const FVector Fw = V.Rotation.Vector().GetSafeNormal2D(), Rg(-Fw.Y, Fw.X, 0), At_ = V.Location + Fw * RankAt.X + Rg * ((K % Wide_ - (Here - 1) * .5) * RankAt.Y); SetActorTransform(FTransform(FQuat(FVector::UpVector, FMath::DegreesToRadians(RankTurn)) * FRotationMatrix::MakeFromYZ(-Fw, FVector::UpVector).ToQuat(), FVector(At_.X, At_.Y, V.Location.Z - 160 + Up_)));
		}
	}
	static const TArray<FString> Heads_ = [] { TArray<FString> A; FString Q; if (FParse::Value(FCommandLine::Get(), TEXT("FFFaces="), Q, false)) Q.ParseIntoArray(A, TEXT(",")); else if (FParse::Param(FCommandLine::Get(), TEXT("FFFaces"))) A = {TEXT("worker_Construction_Male_03"), TEXT("surgeon_Medical_Female_01"), TEXT("soldier_Military_Male_02"), TEXT("granny_Business_Female_02"), TEXT("worker_Construction_Male_04"), TEXT("lady_Business_Female_01"), TEXT("man_Male_Adult_14"), TEXT("suit_Business_Male_02")}; return A; }(); /* -FFFaces=A,B,...: these eight instead */ const bool bRow = Heads_.Num() > 0; if (bRow) // eight heads before the lens, a sound or a feeling each, changing every four seconds: to look at them, not to play
	{
		static TArray<AFFFigure*> Row; static float Rt = 0; static bool bBusy = false; if (!Row.Num() && !bBusy && T > 3) { bBusy = true; for (const FString& N : Heads_) if (USkeletalMesh* M = LoadObject<USkeletalMesh>(nullptr, *FString::Printf(TEXT("/Game/People/%s/%s.%s"), *N, *N, *N))) { AFFFigure* F = GetWorld()->SpawnActor<AFFFigure>(); F->Wear(M, FString::Printf(TEXT("/Game/People/%s/Moves"), *N)); F->bHeld = true; F->Tired = .1f; Row.Add(F); } }
		if (const int32 K = Row.Find(this); K != INDEX_NONE && Pc)
		{
			static const FFFForced Say_[] = {{{.05f, .5f, 0, 0, 0}, -1, -1}, {{.85f, .52f, 0, 0, 0}, -1, -1}, {{.24f, .92f, 0, 0, 0}, -1, -1}, {{.24f, .03f, 0, 0, 0}, -1, -1}, {{.68f, .22f, 0, 0, 0}, -1, -1}, {{.04f, .5f, 1, 0, 0}, -1, -1}, {{.12f, .55f, 0, 1, 0}, -1, -1}, {{.58f, .7f, 0, 0, 0}, -1, -1}};
			if (!K) Rt += Real; static const TArray<FString> Lines_ = [] { TArray<FString> A; FString Q_; if (FParse::Value(FCommandLine::Get(), TEXT("FFLines="), Q_, false)) Q_.ParseIntoArray(A, TEXT(",")); return A; }(); /* -FFLines=V_x,V_y: no single sounds, but these recordings, a head each, looking at you */ if (Lines_.Num()) { bLook = true; if (!LookAt) LookAt = [this] { const APlayerController* Q_ = GetWorld()->GetFirstPlayerController(); return Q_ && Q_->PlayerCameraManager ? Q_->PlayerCameraManager->GetCameraLocation() : GetActorLocation(); }; if (!Act.Speaking() && Rt > 2) Speak(Lines_[(K + int32(Rt / 7)) % Lines_.Num()]); } const int32 Set_ = int32(Rt / 4) % 4; FFFForced Q = Say_[Set_ == 0 ? K : 0]; if (Set_ == 1) Q.Feel = K; if (Set_ == 2) { Q.Feel = K < 2 ? 8 + K : -1; Q.Do = K < 2 ? -1 : K - 2; } if (Set_ == 3) { Q = Say_[1]; Q.Feel = K; } if (!Lines_.Num()) { FFForced().Add(&Act, Q); Mouth = 1; }
			const FMinimalViewInfo& V = Pc->GetCameraCacheView(); const FRotationMatrix X_(V.Rotation); const FVector Fw = X_.GetUnitAxis(EAxis::X), Rg = X_.GetUnitAxis(EAxis::Y), Up_ = X_.GetUnitAxis(EAxis::Z), At_ = Row.Num() < 5 ? V.Location + Fw * 72 + Rg * ((K - (Row.Num() - 1) * .5) * 40) : V.Location + Fw * (K < 4 ? 62 : 74) + Rg * ((K % 4 - 1.5) * (K < 4 ? 26 : 31)) + Up_ * (K < 4 ? -14 : 14); const FQuat Tn = FRotationMatrix::MakeFromYZ(-Fw, Up_).ToQuat(); const FVector Hd = GetActorTransform().InverseTransformPosition(Head()); SetActorTransform(FTransform(Tn, At_ - Tn.RotateVector(Hd)));
		}
	}
	if (Anim) for (FFFReach& H : Anim->Hand)
	{
		if (H.W <= 0 && H.Want <= 0) continue; const FTransform B = Body->GetComponentTransform(), L = H.bLens && RootComponent->GetAttachParent() ? RootComponent->GetAttachParent()->GetComponentTransform() : FTransform::Identity; const bool bNew = H.W <= 0; if (H.bPinch) { H.From = B.InverseTransformVectorNoScale(H.FromTo).GetSafeNormal(); H.Off = B.InverseTransformVectorNoScale(H.OffTo); } const float K = bNew || H.bPinch ? 1 : 1 - FMath::Exp(-H.Rate * Dt);
		static const bool bRow_ = FCString::Strifind(FCommandLine::Get(), TEXT("-FFRank=")) != nullptr; if (bHeld && !(bRow_ && !RootComponent->GetAttachParent())) { H.Pole = FVector(0, -.7, -2); H.Rim = FVector::ZeroVector; const USceneComponent* Rig_ = RootComponent->GetAttachParent(); if (const UCameraComponent* Lens = Rig_ ? ::Cast<UCameraComponent>(Rig_->GetAttachParent()) : nullptr) { FVector2D Pic(16, 9); if (GEngine && GEngine->GameViewport) GEngine->GameViewport->GetViewportSize(Pic); const double Half = FMath::Atan(FMath::Tan(FMath::DegreesToRadians(Lens->FieldOfView * .5)) * FMath::Max(9. / 16, Pic.X > 1 ? Pic.Y / Pic.X : 0.)); H.Eye = B.InverseTransformPosition(Lens->GetComponentLocation()); H.Rim = B.InverseTransformVectorNoScale(-Lens->GetForwardVector() * FMath::Sin(Half) - Lens->GetUpVector() * FMath::Cos(Half)).GetSafeNormal(); if (H.bAside) { const double Wide_ = FMath::DegreesToRadians(Lens->FieldOfView * .5); H.Rim = B.InverseTransformVectorNoScale(-Lens->GetForwardVector() * FMath::Sin(Wide_) + Lens->GetRightVector() * (&H == &Anim->Hand[1] ? 1 : -1) * FMath::Cos(Wide_)).GetSafeNormal(); } /* under a long lens a sleeve from below hides what the hand does: the clerk's stamps, 12-29 */ } } /* (this long says: his own, see Stretch; the men of the test row are held too, and showed kinder arms than the fight has: 12-28, 6:42 PM) */ H.At = FMath::Lerp(H.At, B.InverseTransformPosition(L.TransformPosition(H.To)), K); H.F = FMath::Lerp(H.F, B.InverseTransformVectorNoScale(L.TransformVectorNoScale(H.ToF)), K).GetSafeNormal(); H.N = FMath::Lerp(H.N, B.InverseTransformVectorNoScale(L.TransformVectorNoScale(H.ToN)), K).GetSafeNormal(); H.Curl = FMath::Lerp(H.Curl, H.CurlWant, K); if (H.bPinch) { const float Rt_ = &H == &Anim->Hand[1] ? 1 : -1; H.Pole = B.InverseTransformVectorNoScale(FVector(Rt_ * .55, .35, -1)) * 2; } H.W = FMath::FInterpConstantTo(H.W, H.Want, Dt, 3.6f);
	}
}
