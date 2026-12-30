// The head of somebody who understands the long game, for the film. No Unreal in it: Tools and the board use the same one.
// Each midnight he shows one thing he has not shown yet, and he never leaves a king of his where the next one can take him
namespace FFHead
{
using namespace Realm;
enum EShow { Forward, Back, Down, Beside, Contest, Finish };
struct FThought { FMove M; bool bAny = false; int Shows = Forward, Left = 99; bool bSafe = true; }; // Left: how many moves from there to the one the Clock keeps back
// what the board would be, without anybody in the country hearing of it
inline FLong After(const FLong& G, const FMove& M, int Who = 0)
{
	FLong H = G; H.At(M.W, M.T)[M.I] = 0; int Tw = M.W2, Id = M.Id; if (M.bPast) { FWorld N; N.Id = int(H.Worlds.size()); N.FromW = M.W2; N.FromT = N.Start = M.T2; N.Nights.push_back(H.At(M.W2, M.T2)); H.Worlds.push_back(N); Tw = int(H.Worlds.size()) - 1; FPiece P = H.Pcs[Id]; P.Id = Id = H.Np++; H.Pcs[Id] = P; }
	int& At = H.At(Tw, M.T2)[M.I2]; if (!M.Hit || Who == 0) At = Id; else if (Who == 2) At = 0; else if (!H.Pcs[M.Hit].bBed) At = M.Hit; if (M.Hit && Who == 0 && H.Pcs[M.Hit].bKing) for (int& V : H.At(Tw, M.T2)) if (V && H.Pcs[V].bUs == H.Pcs[M.Hit].bUs) V = 0; return H;
}
// in how many worlds, and how badly, a king of ours can be taken by the very next one to move
inline double Hangs(const FLong& G)
{
	double Bad = 0; for (int W = 0; W < int(G.Worlds.size()); W++) { if (G.Worlds[W].bDead) continue; const FBoard& B = G.Worlds[W].Nights.back(); for (int I = 0; I < 72; I++) if (B[I] && !G.Pcs.at(B[I]).bUs) for (const FMove& M : G.Legal(W, I)) if (M.Hit && G.Pcs.at(M.Hit).bKing) Bad += M.bPast ? .5 : M.W2 == G.Cur ? 10 : 2; } return Bad;
}
// the fewest moves of this one piece to a king of theirs, if everybody else stood still
inline int Far(FLong& H, int W, int I, int Most = 5)
{
	struct FAt { int W, I, N; }; const int Id = H.Worlds[W].Nights.back()[I]; if (!Id) return 99; H.Worlds[W].Nights.back()[I] = 0; std::vector<char> Been(H.Worlds.size() * 72, 0); std::vector<FAt> Q{{W, I, 0}}; Been[W * 72 + I] = 1; int Best = 99;
	for (size_t K = 0; K < Q.size() && Best == 99; K++) { const FAt A = Q[K]; if (A.N >= Most) break; int& Cell = H.Worlds[A.W].Nights.back()[A.I]; const int Was = Cell; Cell = Id; const std::vector<FMove> L = H.Legal(A.W, A.I); H.Worlds[A.W].Nights.back()[A.I] = Was; for (const FMove& M : L) { if (M.bPast && !(M.Hit && H.Pcs.at(M.Hit).bKing)) continue; if (M.Hit) { if (H.Pcs.at(M.Hit).bKing) { Best = A.N + 1; break; } continue; } char& B = Been[M.W2 * 72 + M.I2]; if (!B) { B = 1; Q.push_back({M.W2, M.I2, A.N + 1}); } } }
	H.Worlds[W].Nights.back()[I] = Id; return Best;
}
// and who could be there in two: a king is not looked after one midnight at a time
inline double Near(FLong& H) { double Bad = 0; for (int W = 0; W < int(H.Worlds.size()); W++) { if (H.Worlds[W].bDead) continue; for (int I = 0; I < 72; I++) { const int Id = H.Worlds[W].Nights.back()[I]; if (Id && !H.Pcs.at(Id).bUs && !H.Pcs.at(Id).bBed && Far(H, W, I, 2) == 2) Bad += W == H.Cur ? 1 : .4; } } return Bad; }
inline int Kind(const FMove& M) { return M.Hit ? Contest : M.bPast ? Back : M.W2 != M.W ? Beside : M.I2 / 36 > M.I / 36 ? Down : Forward; }
// what this midnight is for. One that could not be shown on its night is shown on the next
inline int Wants(const FLong& G, int Night)
{
	if (Night >= Finish) return Finish; if (Night < 1) return Forward; if (G.Worlds.size() < 2) return Back; bool bDown = false; for (const FWorld& W : G.Worlds) for (const FBoard& B : W.Nights) for (int I = 36; I < 72; I++) if (B[I] && G.Pcs.at(B[I]).bUs && !G.Pcs.at(B[I]).bBed) bDown = true; if (Night == 1) return Back; if (!bDown && Night < 4) return Down;
	bool bBeside = false; for (size_t W = 0; W < G.Worlds.size(); W++) for (size_t T = 1; T < G.Worlds[W].Nights.size(); T++) for (int V : G.Worlds[W].Nights[T]) if (V && G.Pcs.at(V).bUs && !G.Pcs.at(V).bKing) { bool bWas = false; for (int U : G.Worlds[W].Nights[T - 1]) bWas |= U == V; bBeside |= !bWas; } // somebody of ours stands in a world he did not stand in the night before: he came over from another
	return !bBeside && (Night < 4 || G.Taken.size() + G.Lost.size() > 0) ? int(Beside) : int(Contest);
}
// before the first midnight: the open grave goes to stand in front of the king. Whoever comes for him falls in
inline std::pair<int, int> Shuffle(const FLong& G) { const FBoard& B = G.Worlds[0].Nights.back(); int King = -1, Hole = -1; for (int I = 0; I < 36; I++) if (B[I]) { const FPiece& P = G.Pcs.at(B[I]); if (P.bUs && P.bKing) King = I; if (P.bUs && P.bBed) Hole = I; } if (King < 6 || Hole < 0 || !B[King - 6] || King - 6 == Hole) return {-1, -1}; return {Hole, King - 6}; }

inline FThought Think(const FLong& G, int Want)
{
	std::vector<FThought> L; std::vector<double> V; FLong Now = G; int Others = 99;
	for (int W = 0; W < int(G.Worlds.size()); W++) { if (G.Worlds[W].bDead) continue; const FBoard B = G.Worlds[W].Nights.back(); for (int I = 0; I < 72; I++) { if (!B[I] || !G.Pcs.at(B[I]).bUs || G.Pcs.at(B[I]).bBed) continue; const FPiece& P = G.Pcs.at(B[I]); if (!P.bKing) Others = std::min(Others, Far(Now, W, I)); for (const FMove& M : G.Legal(W, I)) { if (M.T2 < G.Worlds[M.W2].Top() - 6) continue; // further back than that is not on the table any more
		FThought T; T.M = M; T.bAny = true; T.Shows = Kind(M); const bool bTheirs = M.Hit && G.Pcs.at(M.Hit).bKing; if (bTheirs) T.Shows = Finish; FLong H = After(G, M); double Win = 1; if (M.Hit && !bTheirs) { const FPiece& D = G.Pcs.at(M.Hit); Win = P.bKing ? 0 : D.bSeen ? (D.bBed ? (P.Job == "janitor" ? 1 : 0) : P.Rest > D.Rest ? 1 : P.Rest == D.Rest ? .4 : 0) : (P.Rest - 1) / 9.; } double Bad = bTheirs ? 0 : Hangs(H); if (Win < 1) Bad = Win * Bad + (1 - Win) * Hangs(After(G, M, 1)); /* a contest can be lost, and whoever stood there still stands there */ T.bSafe = Bad == 0; const int Tw = M.bPast ? int(H.Worlds.size()) - 1 : M.W2; T.Left = bTheirs ? 0 : P.bKing ? 99 : Far(H, Tw, M.I2);
		double S = -200 * Bad - (bTheirs ? 0 : 4 * Near(H)); if (T.Shows == Want) S += 60; if (P.bKing) S -= 45; if (bTheirs) S += Want == Finish ? 500 : -80; S -= (Want == Finish ? 25. : 6.) * std::min(T.Left, 6); /* six on the last night too, and he walked up and down two squares from the king for six midnights (film, 44, 12-29): won 112 of 150, with 25 all of them */ if (M.W2 != G.Cur && M.W != G.Cur) S -= Want == Beside ? 60 : 9; // the worlds he has left can look after themselves
		if (M.Hit && !bTheirs) { S += (Win - .5) * 40; if (Want != Contest) S -= 14; } if (M.bPast && Want != Back) S -= 90; if (M.W2 != M.W && Want != Beside) S -= 8;
		if (!M.Hit && !bTheirs) { int By = 0; for (int W1 = 0; W1 < int(H.Worlds.size()); W1++) { if (H.Worlds[W1].bDead) continue; const FBoard& C = H.Worlds[W1].Nights.back(); for (int J = 0; J < 72; J++) if (C[J] && !H.Pcs.at(C[J]).bUs) for (const FMove& E : H.Legal(W1, J)) By += E.W2 == Tw && E.I2 == M.I2 && !E.bPast; } S -= 5. * std::min(By, 3) * (Want == Finish ? 1.6 : 1); } // nobody is sent where three of them are waiting
		L.push_back(T); V.push_back(S); } } }
	if (L.empty()) return FThought(); size_t Best = 0; for (size_t K = 1; K < L.size(); K++) if (V[K] > V[Best]) Best = K; return L[Best];
}
}
