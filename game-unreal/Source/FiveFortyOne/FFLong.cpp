// Line by line the first game's (sleep-of-nations/public/js/chess.js), and checked against it move by move (Tools/land/long.sh)
#include "FFLong.h"
#include <algorithm>
#include <cmath>
#include <cstdlib>

namespace Realm
{
using FStep = std::array<int, 5>; using FSteps = std::vector<FStep>;
static FSteps Combos(int K) { FSteps O; for (int I = 0; I < 243; I++) { FStep V; int Q = I, Num = 0; for (int J = 0; J < 5; J++) { V[J] = Q % 3 - 1; Q /= 3; Num += V[J] != 0; } if (Num == K) O.push_back(V); } return O; }
static bool FlatV(const FStep& V) { return !V[2] && !V[3] && !V[4]; }
static FSteps Only(const FSteps& A, bool bFlat) { FSteps O; for (const FStep& V : A) if (FlatV(V) == bFlat) O.push_back(V); return O; }
static FSteps Leaps() { FSteps O; for (int A = 0; A < 5; A++) for (int B = 0; B < 5; B++) if (A != B) for (int X : {2, -2}) for (int Y : {1, -1}) { FStep V{}; V[A] = X; V[B] = Y; O.push_back(V); } return O; }
struct FGait { const char *Key, *Says; std::vector<std::pair<FSteps, int>> Go; };
static const std::vector<FGait>& Gaits()
{
	static const FSteps C1 = Combos(1), C2 = Combos(2), C3 = Combos(3); static const std::vector<FGait> G = {
		{"step", "One step in any one direction.", {{C1, 1}}}, {"march", "Two steps on the board, or one step through depth, night or world.", {{Only(C1, true), 2}, {Only(C1, false), 1}}}, {"stroll", "One step in one or two directions at once.", {{C1, 1}, {C2, 1}}}, {"slant", "Any distance, in exactly two directions at once.", {{C2, 9}}}, {"rail", "Any distance in one direction, including straight back through the nights.", {{C1, 9}}},
		{"leap", "Two one way and one another. Jumps over anyone.", {{Leaps(), 1}}}, {"slip", "One step in up to three directions at once.", {{C1, 1}, {C2, 1}, {C3, 1}}}, {"glide", "Up to two steps, straight or slanting.", {{C1, 2}, {C2, 2}}}, {"deep", "Any distance through depth, nights or worlds. One step on the board.", {{Only(C1, false), 9}, {Only(C1, true), 1}}}, {"still", "Does not move. Never has.", {}},
		{"bed", "Does not move. Anyone who takes it falls in and stays there, unless they are a janitor, who fills it in.", {}}, {"dreamer", "One step in one or two directions. If they are taken, this world is over.", {{C1, 1}, {C2, 1}}}}; return G;
}
static const FGait& GaitOf(const FPiece& P) { const std::string K = P.bKing ? "dreamer" : P.Gait; for (const FGait& G : Gaits()) if (K == G.Key) return G; return Gaits()[9]; }
const char* FLong::Gait(const FPiece& P) { return GaitOf(P).Says; }
int RestOf(const FPerson& P) { return std::clamp(int(std::floor(9.4 - P.Awake / 8.5 + .5)), 1, 9); }
int FLong::Living() const { int Num = 0; for (const FWorld& W : Worlds) Num += !W.bDead; return Num; }
int FLong::Make(FPiece P) { P.Id = Np++; Pcs[P.Id] = P; return P.Id; }

void FLong::Begin()
{
	Worlds.clear(); Pcs.clear(); Np = 1; Cur = Moves = 0; Taken.clear(); Lost.clear(); FBoard C{}; std::vector<int> Us;
	for (const char* J : {"soldier", "soldier", "clerk", "columnist", "owner", "baker", "evader", "senator", "janitor"}) { int P = -1; for (int K = 0; K < int(S.People.size()) && P < 0; K++) { if (!S.People[K].Alive || S.People[K].Job != J) continue; bool bIn = false; for (const auto& Q : Pcs) bIn |= Q.second.Person == S.People[K].Id; if (!bIn) P = K; } if (P < 0) { S.People.push_back(S.MakePerson(J)); P = int(S.People.size()) - 1; } const FPerson& X = S.People[P]; FPiece Q; Q.bUs = true; Q.Person = X.Id; Q.Name = X.Name; Q.Job = X.Job; Q.Gait = Job(J)->Moves; Q.Rest = RestOf(X); Q.Body = X.Body; Us.push_back(Make(Q)); }
	const FPerson Dr = *S.Ensure("census taker"); FPiece Kg; Kg.bUs = Kg.bKing = true; Kg.Person = Dr.Id; Kg.Name = "You"; Kg.Job = "whoever that is at the moment"; Kg.Gait = "dreamer"; Kg.Rest = 1; const int King = Make(Kg); FPiece Hole; Hole.bUs = Hole.bBed = true; Hole.Name = "An open grave"; Hole.Job = "hole"; Hole.Gait = "bed"; const int Bed = Make(Hole);
	const int F[] = {Us[0], Us[1], Us[8], Us[5], Us[6], Bed}, K[] = {Us[4], Us[2], Us[3], King, Us[7]}; for (int I = 0; I < 6; I++) C[Ci(I, 4, 0)] = F[I]; for (int I = 0; I < 5; I++) C[Ci(I, 5, 0)] = K[I];
	std::vector<int> En; for (const char* J : {"soldier", "soldier", "soldier", "clerk", "columnist", "owner", "miner", "baker", "evader"}) { const FPerson X = S.MakePerson(J); FPiece Q; Q.Name = X.Name; Q.Job = J; Q.Gait = Job(J)->Moves; Q.Rest = int(1 + S.Roll() * 8); Q.Body = X.Body; En.push_back(Make(Q)); } Hole.bUs = false; En.push_back(Make(Hole)); for (int I = int(En.size()); I--;) { const int J = int(S.Roll() * (I + 1)); std::swap(En[I], En[J]); }
	FPiece Lm; Lm.bKing = true; Lm.Name = "The Last Minute"; Lm.Job = "the one he is keeping back"; Lm.Gait = "dreamer"; Lm.Rest = 1; const int Ek = Make(Lm); En.insert(En.begin() + int(1 + S.Roll() * 4), Ek); for (int I = 0; I < int(En.size()); I++) C[Ci(I % 6, I < 6 ? 0 : 1, 0)] = En[I]; FWorld W; W.Nights.push_back(C); W.Snaps.push_back(S.Snap()); Worlds.push_back(W); Sectors();
}
void FLong::Sectors() { S.Sect.fill(0); if (Cur < int(Worlds.size())) { const FBoard& B = Worlds[Cur].Nights.back(); for (int I = 0; I < 36; I++) if (B[I]) S.Sect[I] = Pcs[B[I]].bUs ? 1 : 2; } }

std::vector<FMove> FLong::Legal(int W, int I) const
{
	std::vector<FMove> O; const FWorld& A = Worlds[W]; const int T = A.Top(), Id = A.Nights.back()[I]; const auto P = Pcs.find(Id); if (!Id || P == Pcs.end()) return O; const int X = I % 36 % 6, Y = I % 36 / 6, D = I / 36; const bool bRoom = Living() < 5;
	for (const auto& G : GaitOf(P->second).Go) for (const FStep& V : G.first) for (int K = 1; K <= G.second; K++) { const int X1 = X + V[0] * K, Y1 = Y + V[1] * K, D1 = D + V[2] * K, T1 = T + V[3] * K, W1 = W + V[4] * K; if (X1 < 0 || Y1 < 0 || X1 > 5 || Y1 > 5 || D1 < 0 || D1 > 1 || W1 < 0 || W1 >= int(Worlds.size())) break; const FWorld& B = Worlds[W1]; if (B.bDead || T1 < B.Start || T1 > B.Top()) break; const bool bPast = T1 < B.Top(); if (bPast && !bRoom) break; const int Q = B.Nights[T1 - B.Start][Ci(X1, Y1, D1)]; if (Q && Pcs.at(Q).bUs == P->second.bUs) break; FMove M; M.W = W; M.T = T; M.I = I; M.W2 = W1; M.T2 = T1; M.I2 = Ci(X1, Y1, D1); M.Id = Id; M.Hit = Q; M.bPast = bPast; O.push_back(M); if (Q) break; } return O;
}
std::string FLong::Say(const FMove& M) const
{
	std::vector<std::string> A; if (M.T2 < M.T) A.push_back("back to night " + std::to_string(M.T2 + 1)); else if (M.T2 > M.T) A.push_back("on to night " + std::to_string(M.T2 + 1)); if (M.W2 != M.W) A.push_back("beside, into world " + std::to_string(M.W2 + 1)); if (M.I2 / 36 != M.I / 36) A.push_back(M.I2 / 36 ? "down, under the board" : "up, into the light"); A.push_back(std::string("to ") + "ABCDEF"[M.I2 % 6] + std::to_string(6 - M.I2 % 36 / 6));
	std::string O; for (size_t K = 0; K < A.size(); K++) O += (K ? ", " : "") + A[K]; O[0] = char(std::toupper(O[0])); O += "."; if (M.Hit) { const FPiece& H = Pcs.at(M.Hit); O += H.bSeen ? " " + H.Name + " is standing there, with " + std::to_string(H.Rest) + " of 9 left in them." : " Someone is standing there under a shroud."; } if (M.bPast) O += " The world splits at night " + std::to_string(M.T2 + 1) + " and the country goes back with it."; return O;
}
int FLong::Duel(const FPiece& A, const FPiece& D) { if (D.bBed) return A.Job == "janitor" ? 0 : 1; if (D.bKing) return 0; if (A.Rest == D.Rest) return 2; return A.Rest > D.Rest ? 0 : 1; }

int FLong::Apply(const FMove& M, int Who)
{
	At(M.W, M.T)[M.I] = 0; int Tw = M.W2, Made = -1, Id = M.Id; if (M.bPast) { FWorld Nw; Nw.Id = int(Worlds.size()); Nw.FromW = M.W2; Nw.FromT = M.T2; Nw.Start = M.T2; Nw.Nights.push_back(At(M.W2, M.T2)); Nw.Snaps.push_back(Worlds[M.W2].Snaps[M.T2 - Worlds[M.W2].Start]); Worlds.push_back(Nw); Made = Tw = int(Worlds.size()) - 1; FPiece P = Pcs[Id]; if (P.Name.find("again") == std::string::npos) P.Name += " (again)"; Id = Make(P); }
	const int J = M.I2, T = M.T2; auto Set = [&](int V) { At(Tw, T)[J] = V; };
	if (M.Hit) { Pcs[M.Hit].bSeen = true; Pcs[Id].bSeen = true; if (Who == 0) { Set(Id); Gone(M.Hit, Worlds[Tw]); } else if (Who == 1) { if (Pcs[M.Hit].bBed) Set(M.Hit); Gone(Id, Worlds[Tw]); } else { Set(0); Gone(M.Hit, Worlds[Tw]); Gone(Id, Worlds[Tw]); } } else Set(Id); Moves++; return Made;
}
void FLong::Gone(int Id, FWorld& W)
{
	const FPiece P = Pcs[Id]; if (P.bUs) { Lost.push_back(P.Name); if (P.bKing) W.bDead = true; else for (FPerson& Q : S.People) if (Q.Id == P.Person) { Q.Awake = 4; Q.Note = "Taken off the board on night " + std::to_string(W.Top() + 1) + ". Has not been the same."; break; } }
	else { Taken.push_back(P.Name); if (P.bKing) { FBoard& B = W.Nights.back(); for (int& V : B) if (V && !Pcs[V].bUs) V = 0; W.Quiet = 3; } }
}

std::vector<FMove> FLong::Theirs()
{
	std::vector<FMove> O; for (int W = 0; W < int(Worlds.size()); W++) { if (Worlds[W].bDead) continue; const FBoard B = Worlds[W].Nights.back(); for (int I = 0; I < 72; I++) { if (!B[I]) continue; const FPiece P = Pcs[B[I]]; if (P.bUs) continue; for (FMove M : Legal(W, I)) { double V = S.Roll() * 1.6; V += (M.I2 % 36 / 6 - I % 36 / 6) * .7; if (M.bPast) V -= 2.2 + Living() * .8; if (P.bKing) V -= 4;
		if (M.Hit) { const FPiece& H = Pcs[M.Hit]; if (H.bSeen) V += H.bBed ? (P.Job == "janitor" ? 5 : -30) : P.Rest > H.Rest ? 6 + H.Rest : P.Rest == H.Rest ? 1 : -7; else V += (P.Rest - 4.6) * 1.5 + 2.2; } else for (int E : {1, -1, 6, -6}) { const int Q = M.I2 + E, By = Q >= 0 && Q < 72 ? Worlds[M.W2].Nights.back()[Q] : 0; if (!M.bPast && By && Pcs[By].bUs) V += P.Rest > 5 ? 1.1 : -1.2; } if (M.W2 == Cur) V += .5; M.Val = V; O.push_back(M); } } } std::stable_sort(O.begin(), O.end(), [](const FMove& A, const FMove& B) { return A.Val > B.Val; }); return O;
}

std::vector<FHap> FLong::Nightfall() // every living world gets one more night; the ones you are not in get on without you
{
	std::vector<FHap> Ev; for (int Wi = 0; Wi < int(Worlds.size()); Wi++)
	{
		FWorld& W = Worlds[Wi]; if (W.bDead) continue; FBoard B = W.Nights.back(); if (W.Quiet > 0 && !--W.Quiet) { static const char* const Js[] = {"soldier", "clerk", "baker", "owner"}; for (int K = 0, I = 0; K < 6 && I < 12; I++) if (!B[I]) { FPiece P; if (K) { const std::string J = Js[int(S.Roll() * 4)]; const FPerson Q = S.MakePerson(J); P.Name = Q.Name; P.Job = J; P.Gait = Job(J)->Moves; P.Body = Q.Body; P.Rest = int(2 + S.Roll() * 7); } else { P.Name = "The Last Minute"; P.Job = "the one he is keeping back"; P.Gait = "dreamer"; P.bKing = true; P.Rest = 1; } B[I] = Make(P); K++; } Ev.push_back({"again", Wi}); } W.Nights.push_back(B); const int T = W.Top();
		if (Wi != Cur) { const auto Keep = S.Snap(); S.Thaw(*W.Snaps.back()); std::string Boom; for (int H = 0; H < 24; H++) for (const FEvent& E : S.Hour()) if (E.T == "incoming" || E.T == "lost" || E.T == "coup") Boom = E.T; S.World = W.Id; S.Night = T; if ((Boom == "incoming" || (S.Tension > 70 && S.Store[Warhead] > 0 && S.Chance(.3))) && !S.bAsh) { S.bAsh = true; S.Pop *= .07; Ev.push_back({"crossfire", Wi}); } W.Snaps.push_back(S.Snap()); S.Thaw(*Keep); } else { S.Night = T; W.Snaps.push_back(S.Snap()); }
	}
	for (auto& P : Pcs) if (P.second.bUs && P.second.Person && !P.second.bKing) for (const FPerson& Q : S.People) if (Q.Id == P.second.Person) { P.second.Rest = RestOf(Q); break; } return Ev;
}
bool FLong::Woken()
{
	if (Living()) { if (Worlds[Cur].bDead) for (int I = 0; I < int(Worlds.size()); I++) if (!Worlds[I].bDead) { Cur = I; break; } return false; } FWorld& W = Worlds[0]; W.bDead = false; FBoard& B = W.Nights.back(); bool bKing = false; for (int V : B) bKing |= V && Pcs[V].bUs && Pcs[V].bKing; if (!bKing) { int I = 35; for (int K = 30; K < 72; K++) if (!B[K]) { I = K; break; } FPiece P; P.bUs = P.bKing = true; P.Name = "You"; P.Job = "whoever that is at the moment"; P.Gait = "dreamer"; P.Rest = 1; B[I] = Make(P); } Cur = 0; return true;
}
void FLong::WakeIn(int I) { Cur = I; const FWorld& W = Worlds[I]; S.Thaw(*W.Snaps.back()); S.World = W.Id; S.Night = W.Top(); Sectors(); }
}
