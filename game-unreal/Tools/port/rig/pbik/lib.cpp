#include "shim.h"
#include "Core/PBIKBody.h"
#include "Core/PBIKSolver.h"
extern "C" int pbik(int n, const int* up, int root, const double* init, const double* in, int ne, const int* eb, const double* e, int ns, const int* sb, const double* s, int iters, int sub, double maxang, double over, double mass, double* out)
{
	FPBIKSolver S; auto Q = [](const double* a) { return FQuat(a[3], a[4], a[5], a[6]); }; auto V = [](const double* a) { return FVector(a[0], a[1], a[2]); };
	for (int i = 0; i < n; i++) S.AddBone(i, up[i], V(init+7*i), Q(init+7*i), i == root);
	std::vector<int> ix; for (int k = 0; k < ne; k++) ix.push_back(S.AddEffector(eb[k])); if (!S.Initialize()) return 1;
	for (int i = 0; i < n; i++) { FTransform t; t.SetLocation(V(in+7*i)); t.SetRotation(Q(in+7*i)); S.SetBoneTransform(i, t); }
	for (int k = 0; k < ns; k++) if (auto* b = S.GetBoneSettings(sb[k])) { const double* a = s+15*k; b->RotationStiffness = a[0]; b->PositionStiffness = a[1]; b->X = PBIK::ELimitType(int(a[2])); b->MinX = a[3]; b->MaxX = a[4]; b->Y = PBIK::ELimitType(int(a[5])); b->MinY = a[6]; b->MaxY = a[7]; b->Z = PBIK::ELimitType(int(a[8])); b->MinZ = a[9]; b->MaxZ = a[10]; b->bUsePreferredAngles = a[11] > 0; b->PreferredAngles = FRotator(a[13], a[14], a[12]); }
	for (int k = 0; k < ne; k++) { const double* a = e+13*k; PBIK::FEffectorSettings x; x.PositionAlpha = a[7]; x.RotationAlpha = a[8]; x.StrengthAlpha = a[9]; x.ChainDepth = int(a[10]); x.PullChainAlpha = a[11]; x.PinRotation = a[12]; S.SetEffectorGoal(ix[k], V(a), Q(a), x); }
	FPBIKSolverSettings st; st.Iterations = iters; st.SubIterations = sub; st.MaxAngle = maxang; st.OverRelaxation = over; st.MassMultiplier = mass; st.RootBehavior = EPBIKRootBehavior::PinToInput; S.Solve(st);
	for (int i = 0; i < n; i++) { FTransform t; S.GetBoneGlobalTransform(i, t); FVector p = t.GetLocation(); FQuat q = t.GetRotation(); q.Normalize(); double* o = out+7*i; o[0] = p.X; o[1] = p.Y; o[2] = p.Z; o[3] = q.X; o[4] = q.Y; o[5] = q.Z; o[6] = q.W; }
	return 0;
}
