// The country as numbers: what digs, what makes, who eats, who votes, who is owed. Line by line the first game's (sleep-of-nations/public/js/sim.js, people.js)
#include "FFRealm.h"
#include <algorithm>
#include <cmath>
#include <cstdlib>

namespace Realm
{
#include "FFRealmWords.inl"
template <class T, size_t K> static constexpr int Len(const T (&)[K]) { return int(K); }
static double Clamp(double X, double A = 0, double B = 1) { return X < A ? A : X > B ? B : X; }
static double Lerp(double A, double B, double K) { return A + (B - A) * K; }
static double Drift(double V, double To, double K) { return V + (To - V) * K; }
static double Round(double X) { return std::floor(X + .5); }
static double Noise(double X, double Y) { auto H = [](double A, double B) { const double S = std::sin(A * 127.1 + B * 311.7) * 43758.5453; return S - std::floor(S); }; const double I = std::floor(X), J = std::floor(Y), U = X - I, V = Y - J, A = U * U * (3 - 2 * U), B = V * V * (3 - 2 * V); return Lerp(Lerp(H(I, J), H(I + 1, J), A), Lerp(H(I, J + 1), H(I + 1, J + 1), A), B); }
double Fbm(double X, double Y, int O) { double S = 0, A = .5; for (int K = 0; K < O; K++) { S += A * Noise(X, Y); X = X * 2.03 + 17.1; Y = Y * 2.03 + 9.7; A *= .5; } return S; }
static double Mulberry(uint32_t& S) { S += 0x6D2B79F5u; uint32_t Q = (S ^ (S >> 15)) * (1u | S); Q = (Q + (Q ^ (Q >> 7)) * (61u | Q)) ^ Q; return double(Q ^ (Q >> 14)) / 4294967296.0; }
double FDice::operator()() { return Mulberry(S); }
const FGood& Good(int G) { return Goods[G]; } const FDef& Def(int K) { return Defs[K]; } const FJob* Job(const std::string& K) { for (const FJob& J : Jobs) if (K == J.Key) return &J; return nullptr; } int GoodBy(const std::string& K) { for (int G = 0; G < GOODS; G++) if (K == Goods[G].Key) return G; return -1; }
static bool IsBelt(int K) { return K == Belt || K == Split || K == Dive; }
static const char* const DEP_[] = {"", "coal", "ore", "oil", "pitch"};

double FCountry::Roll() { return Mulberry(Dice_); }
static void Build(FCountry& To, const FCountry& Of) { static_cast<FState&>(To) = Of; To.Bs.clear(); To.Belts.clear(); To.At.clear(); To.Occ.clear(); for (const auto& B : Of.Bs) To.Bs.push_back(std::make_unique<FBld>(*B)); for (const auto& L : Of.Belts) To.Belts.push_back(std::make_unique<FBelt>(*L)); }
std::shared_ptr<const FCountry> FCountry::Snap() const { auto C = std::make_shared<FCountry>(); Build(*C, *this); return C; }
void FCountry::Thaw(const FCountry& Was) { const int R = Rev; Build(*this, Was); Rebuild(); Rev = std::max(R, Rev) + 1; }
FBld* FCountry::By(int Id) const { for (const auto& B : Bs) if (B->Id == Id) return B.get(); return nullptr; }
bool FCountry::Trait(const char* J) const { if (Dreamer) for (const FPerson& P : People) if (P.Id == Dreamer) return P.Job == J; return false; }
double FCountry::Cost(int K) const { return Round(Defs[K].Cost * Infl / 100 * (Trait("founder") ? .8 : 1)); }
FNation* FCountry::Nat(const std::string& Q) { auto Low = [](std::string S) { for (char& C : S) C = char(std::tolower(C)); return S; }; for (FNation& X : Nations) if (X.Name == Q || Low(X.Name).find(Low(Q)) != std::string::npos) return &X; return nullptr; }

// ---- who lives there ----
std::string FCountry::Fresh(const char* const* A, int Num)
{
	auto Was = [this](const char* S) { return std::find(Said.begin(), Said.end(), S) != Said.end(); }; std::vector<const char*> F; for (int K = 0; K < Num; K++) if (!Was(A[K])) F.push_back(A[K]);
	if (F.empty()) for (int K = 0; K < Num; K++) { Said.erase(std::remove(Said.begin(), Said.end(), std::string(A[K])), Said.end()); F.push_back(A[K]); } const std::string R = Pick(F); Said.push_back(R); return R;
}

// a name in full, "Ursula Prewitt (again)": whether it is a woman’s. FFBoard asks, for the faces
bool IsWoman(const std::string& Name) { const std::string Fore = Name.substr(0, Name.find(' ')); for (const char* Her : Women) if (Fore == Her) return true; return false; }
FPerson FCountry::MakePerson(const std::string& InJob)
{
	std::string J0 = InJob; const FJob& J = Job(J0) ? *Job(J0) : *Job("farmer"); const std::string K0 = J.Body; FPerson P; P.F = J0 == "widower" ? false : K0 == "lady" || K0 == "woman" || K0 == "granny" || K0 == "workwoman" ? true : K0 == "tycoon" ? false : Chance(.5); P.First = P.F ? Fresh(Women, Len(Women)) : Fresh(Men, Len(Men)); P.Last = Fresh(Lasts, Len(Lasts)); P.Body = K0;
	static const char* const ToF[][2] = {{"clerk", "lady"}, {"man", "woman"}, {"senator", "senatrix"}, {"worker", "workwoman"}, {"suit", "lady"}}; static const char* const ToM[][2] = {{"lady", "clerk"}, {"woman", "man"}, {"granny", "elder"}, {"workwoman", "worker"}}; if (P.F) { for (auto& Q : ToF) if (K0 == Q[0]) P.Body = Q[1]; } else for (auto& Q : ToM) if (K0 == Q[0]) P.Body = Q[1];
	P.Age = int(Round(J0 == "senator" || J0 == "widow" || J0 == "politician" || J0 == "owner" ? Rnd(48, 78) : J0 == "soldier" ? Rnd(18, 34) : Rnd(21, 66))); if (J0 == "widow" && !P.F) J0 = "widower"; P.Id = PersonId++; P.Name = P.First + " " + P.Last; P.Job = J0; auto Any = [this](const char* const* A, int Num) { return std::string(A[int(Roll() * Num)]); };
	static const char* const Greys[] = {"#a39c8d", "#77736c", "#c9c3b6"}; static const char* const Irises[] = {"#3c5a66", "#4d6f86", "#5a7a4a", "#6b5a2c", "#5a3a1c", "#3a2412", "#6f7a80", "#7a5a34", "#2c4a3c", "#4a3520"};
	P.Skin = Any(Skins, Len(Skins)); P.Hair = P.Age > 55 ? Any(Greys, 3) : Any(Hairs, Len(Hairs)); P.Iris = Any(Irises, 10); P.Awake = Round(Rnd(14, 58)); P.Worth = Round(Rnd(J.Lo, J.Hi)); P.Want = Any(Wants, Len(Wants)); P.Secret = Any(Secrets, Len(Secrets)); P.Habit = Any(Habits, Len(Habits)); P.V = Roll(); return P;
}

void FCountry::MakePeople()
{
	People.clear(); for (const FJob& J : Jobs) People.push_back(MakePerson(J.Key)); for (int K = 0; K < 9; K++) People.push_back(MakePerson("soldier")); for (const char* J : {"farmer", "docker", "stoker", "seamstress", "miner", "baker", "clerk", "janitor", "senator", "senator", "widow", "nurse", "teacher"}) People.push_back(MakePerson(J));
	std::vector<int> S; for (int K = 0; K < int(People.size()); K++) S.push_back(K); for (int K = int(S.size()); K--;) { const int J = int(Roll() * (K + 1)); std::swap(S[K], S[J]); }
	for (int K = 0; K + 2 < int(S.size()); K += 3)
	{
		if (Chance(.2)) continue; std::vector<int> Q(S.begin() + K, S.begin() + K + 3); std::stable_sort(Q.begin(), Q.end(), [this](int X, int Y) { return People[X].Age > People[Y].Age; }); FPerson &A = People[Q[0]], &B = People[Q[1]], &C = People[Q[2]]; B.Last = C.Last = A.Last; for (FPerson* P : {&B, &C}) P->Name = P->First + " " + P->Last;
		auto Tie = [](FPerson& X, FPerson& Y, const char* Xy, const char* Yx) { X.Kin.push_back({Y.Id, Xy}); Y.Kin.push_back({X.Id, Yx}); }; const bool bPar = A.Age - C.Age > 19, bSib = std::abs(A.Age - B.Age) < 14; if (bPar) Tie(A, C, C.F ? "daughter" : "son", A.F ? "mother" : "father"); else Tie(A, C, C.F ? "sister" : "brother", A.F ? "sister" : "brother");
		if (bSib && bPar) Tie(A, B, B.F != A.F ? (B.F ? "wife" : "husband") : (B.F ? "sister" : "brother"), B.F != A.F ? (A.F ? "wife" : "husband") : (A.F ? "sister" : "brother")); else if (A.Age - B.Age > 19) Tie(A, B, B.F ? "daughter" : "son", A.F ? "mother" : "father");
	}
}

FPerson* FCountry::Ensure(const std::string& J) { FPerson* Q = nullptr; for (FPerson& P : People) if (P.Alive && P.Job == J && (!Q || P.Been < Q->Been)) Q = &P; if (Q) return Q; People.push_back(MakePerson(J)); return &People.back(); }

void FCountry::Die(FPerson& P, const std::string& How)
{
	if (!P.Alive) return; P.Alive = false; P.How = How; P.Day = Day; P.Log.push_back(How); Dead++;
	for (const FKin& Q : P.Kin) for (FPerson& K : People) if (K.Id == Q.Id) { std::string Back = "someone"; for (const FKin& X : K.Kin) if (X.Id == P.Id) { Back = X.Rel; break; } K.Note = "Lost a " + Back + ": " + P.First + ", " + How + "."; K.Awake += 24; K.Want = P.First + " back"; break; }
	Unrest = Clamp(Unrest + .6, 0, 100);
}

// ---- the ground ----
void FCountry::Begin(uint32_t InSeed, const std::string& InName, uint32_t Dice)
{
	Dice_ = Dice; Seed = InSeed; Name = InName; MakePeople(); std::vector<int> Nn; for (int K = 0; K < Len(Nats); K++) Nn.push_back(K); for (int K = int(Nn.size()); K--;) { const int J = int(Roll() * (K + 1)); std::swap(Nn[K], Nn[J]); } if (Name.empty()) Name = Countries[int(Roll() * Len(Countries))];
	Store[Bread] = 26; Store[Steel] = 12; Store[Coal] = 30; Store[Timber] = 10; for (int G = 0; G < GOODS; G++) Price[G] = Goods[G].Price; static const char* const Cols[] = {"#7a4a3a", "#3d5a6e", "#6c6a35", "#5a3f66"};
	std::vector<std::string> Names; for (const FPerson& P : People) Names.push_back(P.Last); Names.push_back("Aurelio"); Names.push_back("Bosk");
	for (int K = 0; K < 4; K++) { const auto& Q = Nats[Nn[K]]; FNation X; X.Id = K; X.Name = Q[0]; X.Title = Q[1]; X.Leader = Pick(Names); if (X.Title == "Queen") X.Leader += " the Brief"; X.Persona = Q[2]; X.Col = Cols[K]; X.Rel = int(Rnd(-22, 24)); X.Army = int(Rnd(700, 2600)); X.Nukes = K == 0 ? 3 : Chance(.45) ? int(Rnd(1, 5)) : 0; X.Want = int(Roll() * 14); Nations.push_back(X); }
	for (int K = 0; K < 48; K++) { const FPerson P = MakePerson("senator"); FSeat X; X.Name = P.Name; X.F = P.F; X.Age = P.Age; X.Fac = K % 5; X.Mood = int(Rnd(-20, 25)); X.Zz = Chance(.18); X.Want = P.Want; X.Secret = P.Secret; Seats.push_back(X); }
	GenLand(); Rebuild(); Starter();
}

void FCountry::GenLand()
{
	T.assign(N * N, 0); D.assign(N * N, 0); uint32_t S = Seed; auto R = [&S] { return Mulberry(S); }; const double Ox = R() * 90, Oy = R() * 90;
	for (int Y = 0; Y < N; Y++) for (int X = 0; X < N; X++) { const double Coast = 45.5 + 4.5 * Fbm(Y / 9. + Ox, 3, 3) - 1.5 * std::sin(Y / 11.); int Q = X > Coast + 1.4 ? 2 : X > Coast ? 1 : 0; const double C = std::hypot(X - 26, Y - 26); if (!Q && C > 9 && Fbm(X / 7. + Ox, Y / 7. + Oy, 4) > .52 + (C < 13 ? .1 : 0)) Q = 4; T[I(X, Y)] = uint8_t(Q); }
	auto Blob = [this](int Cx, int Cy, int Rd, int K) { for (int Y = Cy - Rd; Y <= Cy + Rd; Y++) for (int X = Cx - Rd; X <= Cx + Rd; X++) if (Ok(X, Y) && std::hypot(X - Cx, Y - Cy) < Rd * (.62 + .5 * Fbm(X / 2.5 + K * 9, Y / 2.5, 2)) && T[I(X, Y)] != 2) { T[I(X, Y)] = 0; D[I(X, Y)] = uint8_t(K); } }; auto J = [&R] { return int(R() * 5) - 2; };
	static const int Spots[][4] = {{12, 20, 4, 1}, {33, 43, 4, 1}, {14, 33, 4, 2}, {24, 9, 4, 2}, {38, 14, 3, 3}, {8, 45, 3, 3}}; for (const auto& Q : Spots) { const int Cx = Q[0] + J(), Cy = Q[1] + J(); Blob(Cx, Cy, Q[2], Q[3]); } const int Cx = 6 + int(R() * 4), Cy = 7 + int(R() * 4); Blob(Cx, Cy, 3, 4);
}

void FCountry::Rebuild() { Occ.assign(N * N, 0); At.assign(N * N, nullptr); for (const auto& B : Bs) for (int Y = 0; Y < B->H; Y++) for (int X = 0; X < B->W; X++) Occ[I(B->X + X, B->Y + Y)] = B->Id; for (const auto& L : Belts) At[L->I] = L.get(); for (const auto& B : Bs) Ports(*B); Rev++; }
void FCountry::Ports(FBld& B) { B.Ports.clear(); auto P = [&](int X, int Y, int Way) { if (!Ok(X, Y)) return; const FBelt* L = At[I(X, Y)]; if (L && L->D == Way && L->K != Out) B.Ports.push_back(L->I); }; for (int X = 0; X < B.W; X++) { P(B.X + X, B.Y - 1, 3); P(B.X + X, B.Y + B.H, 1); } for (int Y = 0; Y < B.H; Y++) { P(B.X - 1, B.Y + Y, 2); P(B.X + B.W, B.Y + Y, 0); } }
void FCountry::Near(int X, int Y) { for (const auto& B : Bs) if (X >= B->X - 1 && X <= B->X + B->W && Y >= B->Y - 1 && Y <= B->Y + B->H) Ports(*B); }

std::string FCountry::CanPlace(int K, int X, int Y) const
{
	const FDef& Q = Defs[K]; if (IsBelt(K)) { if (!Ok(X, Y)) return "Off the map"; const int J = I(X, Y); if (Occ[J]) return "Something is standing there"; if (T[J] == 2) return "That is the sea"; if (T[J] == 5) return "There is a hole there now"; return Money < Cost(K) ? "Not enough money" : ""; }
	const std::string On = Q.On; int G = 0, F = 0, Dep[5] = {}, Sea = 0; for (int B = 0; B < Q.H; B++) for (int A = 0; A < Q.W; A++) { if (!Ok(X + A, Y + B)) return "Off the map"; const int J = I(X + A, Y + B); if (Occ[J] || At[J]) return "Something is standing there"; if (T[J] == 2 && K != Harbour) return "That is the sea"; if (T[J] == 5) return "There is a hole there now"; if (T[J] == 0 && !D[J]) G++; if (D[J]) Dep[D[J]]++; if (T[J] == 2) Sea++; }
	if (On == "dep" && !(Dep[1] || Dep[2] || Dep[4])) return "Needs coal, iron ore or pitchblende under it"; if (On == "oil" && !Dep[3]) return "Needs an oil deposit under it"; if (On == "grass" && G < Q.W * Q.H - 2) return "Needs open grass"; if (On == "forest") { for (int B = -2; B < Q.H + 2; B++) for (int A = -2; A < Q.W + 2; A++) if (Ok(X + A, Y + B) && T[I(X + A, Y + B)] == 4) F++; if (F < 5) return "Needs forest around it"; }
	if (On == "coast" && (Sea < 2 || Q.W * Q.H - Sea < 3)) return "Must stand half in the sea"; if (Money < Cost(K)) return "Not enough money"; if (Store[Steel] < Q.Steel) return "Needs " + std::to_string(int(Q.Steel)) + " steel in the national store"; return "";
}

FBld* FCountry::Place(int K, int X, int Y, int Dir, bool bFree)
{
	const FDef& Q = Defs[K]; if (!bFree && !CanPlace(K, X, Y).empty()) return nullptr; if (!bFree) { Money -= Cost(K); Store[Steel] -= Q.Steel; }
	if (IsBelt(K))
	{
		const int J = I(X, Y), Way = K == Belt ? Plain : K == Split ? Splits : Diving; FBelt* L = At[J]; if (L) { if (L->K == Way && L->D == Dir && !bFree) Money += Cost(K); L->D = Dir; L->K = Way; L->To = -1; } else { Belts.push_back(std::make_unique<FBelt>()); L = Belts.back().get(); L->I = J; L->D = Dir; L->K = Way; At[J] = L; }
		if (K == Dive) { L->K = In; for (int S = 1; S <= 6; S++) { const int Px = X - DX[Dir] * S, Py = Y - DY[Dir] * S; if (!Ok(Px, Py)) break; FBelt* M = At[I(Px, Py)]; if (M && M->D == Dir && M->K == In && M->To < 0) { M->To = J; L->K = Out; break; } if (M && M->D == Dir && M->K == Out) break; } } Near(X, Y); Rev++; return nullptr;
	}
	Bs.push_back(std::make_unique<FBld>()); FBld* B = Bs.back().get(); B->Id = Nid++; B->T = K; B->X = X; B->Y = Y; B->W = Q.W; B->H = Q.H; if (K == Pit) { int C[5] = {}; for (int V = 0; V < Q.H; V++) for (int A = 0; A < Q.W; A++) { const int Z = D[I(X + A, Y + V)]; if (Z && Z != 3) C[Z]++; } int Z = 0; for (int V : {1, 2, 4}) if (C[V] > (Z ? C[Z] : 0)) Z = V; B->Cfg = GoodBy(DEP_[Z ? Z : 1]); } if (K == Dispatch) B->Cfg = Bread;
	for (int V = 0; V < Q.H; V++) for (int A = 0; A < Q.W; A++) { Occ[I(X + A, Y + V)] = B->Id; if (T[I(X + A, Y + V)] == 4) T[I(X + A, Y + V)] = 0; } Ports(*B); Rev++; if (K == Tenement) Cap += 6000; return B;
}

bool FCountry::Clear(int X, int Y) { const int J = I(X, Y); if (At[J]) { FBelt* L = At[J]; At[J] = nullptr; Belts.erase(std::remove_if(Belts.begin(), Belts.end(), [L](const auto& Q) { return Q.get() == L; }), Belts.end()); for (const auto& Q : Belts) if (Q->To == J) Q->To = -1; Near(X, Y); Rev++; Money += Cost(Belt) / 2; return true; } if (!Occ[J]) return false; FBld* B = By(Occ[J]); if (!B || B->T == Ministry) return false; const int K = B->T; Kill(B); Money += Cost(K) / 2; return true; }
void FCountry::Kill(FBld* B) { for (int Y = 0; Y < B->H; Y++) for (int X = 0; X < B->W; X++) Occ[I(B->X + X, B->Y + Y)] = 0; if (B->T == Tenement) Cap -= 6000; Bs.erase(std::remove_if(Bs.begin(), Bs.end(), [B](const auto& Q) { return Q.get() == B; }), Bs.end()); Rev++; }
std::vector<std::array<int, 3>> FCountry::Run(int X, int Y, int X1, int Y1) { std::vector<std::array<int, 3>> O; int W = X1 > X ? 0 : 2; while (X != X1) { O.push_back({X, Y, W}); X += DX[W]; } W = Y1 > Y ? 1 : 3; while (Y != Y1) { O.push_back({X, Y, W}); Y += DY[W]; } O.push_back({X, Y, O.empty() ? 0 : O.back()[2]}); return O; }
void FCountry::Lay(int X, int Y, int X1, int Y1) { for (const auto& Q : Run(X, Y, X1, Y1)) { const int J = I(Q[0], Q[1]); if (Occ[J]) continue; if (T[J] == 4) T[J] = 0; Place(Belt, Q[0], Q[1], Q[2], true); } }

void FCountry::Starter() // a small working chain, so something is already moving when you arrive
{
	auto Clr = [this](int X, int Y, int W, int Hh) { for (int B = Y; B < Y + Hh; B++) for (int A = X; A < X + W; A++) if (Ok(A, B) && T[I(A, B)] == 4) T[I(A, B)] = 0; }; auto Way = [this](int X, int Y, int W) { At[I(X, Y)]->D = W; };
	Place(Ministry, 24, 24, 0, true); Clr(20, 28, 13, 14); Place(Farm, 21, 37, 0, true); Place(Farm, 25, 37, 0, true); Place(Mill, 24, 33, 0, true); Place(Bakery, 27, 30, 0, true); Lay(22, 36, 22, 34); Lay(22, 34, 23, 34); Way(22, 34, 0); Lay(26, 36, 25, 36); Way(25, 36, 3); Way(26, 36, 2); Lay(25, 35, 25, 35); Way(25, 35, 3); Lay(26, 33, 28, 33); Way(28, 33, 3); Lay(28, 32, 28, 32); Way(28, 32, 3); Lay(27, 29, 27, 28); Way(27, 29, 3); Way(27, 28, 3); for (const auto& L : Belts) L->K = Plain;
	// coal to power, on whichever coalfield the land gave us
	int Bx = -1, By_ = -1; double Best = 0; for (int Y = 2; Y < N - 6; Y++) for (int X = 2; X < 26; X++) { int C = 0; for (int B = 0; B < 2; B++) for (int A = 0; A < 2; A++) if (D[I(X + A, Y + B)] == 1) C++; const double Q = std::hypot(X - 20, Y - 24); if (C == 4 && (Bx < 0 || Q < Best) && !Occ[I(X + 6, Y + 1)]) { Bx = X; By_ = Y; Best = Q; } } if (Bx >= 0) { Clr(Bx, By_ - 1, 9, 5); Place(Pit, Bx, By_, 0, true); Lay(Bx + 2, By_, Bx + 4, By_); Place(Power, Bx + 5, By_ - 1, 0, true); } Rebuild();
}

// ---- belts and machines ----
bool FCountry::Accepts(const FBld& B, int G) const { if (B.T == Depot || B.T == Ministry || B.T == Harbour) return true; if (B.T == Company) return B.Need[G] > 0 && B.Inv[G] < B.Need[G] * 3; for (const FPart& P : Defs[B.T].In) if (P.G == G) return B.Inv[G] < P.N * 4; return false; }
void FCountry::Give(FBld& B, int G) { if (B.T == Depot || B.T == Ministry) { Store[G]++; return; } if (B.T == Harbour) { Sell(G, 1); B.R = true; return; } B.Inv[G]++; }
double FCountry::Sell(int G, double Num)
{
	std::vector<int> Buy; for (int K = 0; K < int(Nations.size()); K++) if (!Nations[K].War && !Nations[K].Embargo && !Nations[K].Ash) Buy.push_back(K); if (Buy.empty()) { bNoBuyer = true; return 0; } FNation& V = Nations[Pick(Buy)]; const double P = Price[G] * Infl / 100 * (1 + V.Rel / 400) * (V.Want == G ? 1.3 : 1) * (Trait("evader") ? 1.2 : 1) * (1 - Tariff * .12);
	Money += P * Num; SoldTot += P * Num; Sold[G] += Num; V.Rel = Clamp(V.Rel + .02 * Num, -100, 100); Price[G] = std::max(Goods[G].Price * .35, Price[G] * (1 - .0045 * Num)); return P * Num;
}
double FCountry::Sector(double X, double Y) const { const int S = Sect[int(Y / 9) * 6 + int(X / 9)]; return S == 1 ? 1.25 : S == 2 ? .55 : 1; }
bool FCountry::Insert(FBelt& L, int G, int E, double O) { if (L.It.size() >= 4 || (!L.It.empty() && L.It.back().T < .24)) return false; L.It.push_back({G, std::min(O, L.It.empty() ? O : L.It.back().T - .24), E}); return true; }

void FCountry::Step(double Dt)
{
	while (Dt > .09) { Step(.09); Dt -= .09; } const double V = 1.5 * Dt * (Trait("train conductor") ? 1.25 : 1);
	for (const auto& Lp : Belts)
	{
		FBelt& L = *Lp; double Lim = 1.0001; for (FItem& Q : L.It) { Q.T = std::min(Q.T + V, Lim); Lim = Q.T - .24; } if (L.It.empty() || L.It[0].T < 1) continue; const int G = L.It[0].G, X = L.I % N, Y = L.I / N; auto Shift1 = [&L] { L.It.erase(L.It.begin()); };
		if (L.K == In && L.To >= 0) { FBelt* M = At[L.To]; if (M && Insert(*M, G, (L.D + 2) % 4, .3)) Shift1(); continue; }
		const int Ds[3] = {L.D, (L.D + 1) % 4, (L.D + 3) % 4}, Num = L.K == Splits ? 3 : 1; for (int K = 0; K < Num; K++) { const int W = Ds[Num == 3 ? (L.A + K) % 3 : 0], Px = X + DX[W], Py = Y + DY[W]; if (!Ok(Px, Py)) continue; const int J = I(Px, Py); FBelt* M = At[J]; if (M && M->D != (W + 2) % 4 && M->K != Out && Insert(*M, G, (W + 2) % 4, 0)) { Shift1(); L.A++; break; } FBld* B = !M && Occ[J] ? By(Occ[J]) : nullptr; if (B && Accepts(*B, G)) { Give(*B, G); Shift1(); L.A++; break; } }
	}
	const double Sh = Lerp(.55, 1.45, Clamp((Shift - 4) / 14)) * (1 - Clamp((Sleepless - 55) / 160)), St = Strike > 0 ? .12 : 1; const bool bBaker = Trait("baker"), bSoldier = Trait("soldier"), bOwner = Trait("owner"), bPlanner = Trait("planner"), bMiner = Trait("miner");
	for (const auto& Bp : Bs)
	{
		FBld& B = *Bp; const FDef& Q = Defs[B.T]; if (B.Halt > 0) { B.Halt -= Dt; B.Eff = 0; continue; } double E = Labour * Sh * St * Sector(B.X + B.W / 2., B.Y + B.H / 2.); if (Q.MW > 0) E *= PowerK; if (bBaker && (B.T == Farm || B.T == Mill || B.T == Bakery)) E *= 1.3; if (bSoldier && B.T == Arsenal) E *= 1.4; if (bOwner) E *= 1.2; if (bPlanner) E *= 1.1; if (bMiner && (B.T == Pit || B.T == Derrick || B.T == Logger)) E *= 1.3; B.Eff = E; if (!Q.Time) continue;
		if (B.T == Dispatch) { B.P += Dt; if (B.P > Q.Time && Store[B.Cfg] >= 1 && B.Out[B.Cfg] < 3) { B.P = 0; Store[B.Cfg]--; B.Out[B.Cfg]++; B.R = true; } }
		else
		{
			std::vector<FPart> Mine, Wants_; const std::vector<FPart>*Op = &Q.Out, *Ip = &Q.In; if (B.T == Pit) { Mine = {{B.Cfg, 1}}; Op = &Mine; } if (B.bNeed) { for (int G = 0; G < GOODS; G++) if (B.Need[G] > 0) Wants_.push_back({G, B.Need[G]}); Ip = &Wants_; } bool bFull = false, bHave = true; for (const FPart& P : *Op) if (B.Out[P.G] >= 6) bFull = true; if (!B.Busy) for (const FPart& P : *Ip) if (B.Inv[P.G] < P.N) bHave = false; if (!B.Busy && bHave && !bFull && E > .02) { for (const FPart& P : *Ip) B.Inv[P.G] -= P.N; B.Busy = true; B.P = 0; }
			if (B.Busy) { B.P += Dt * E; B.R = true; if (B.P >= Q.Time) { B.Busy = false; for (const FPart& P : *Op) { B.Out[P.G] += P.N; Made[P.G] += P.N; } if (B.T == Barracks) { Army += 100; Pop -= 100; } if (B.T == Company && B.Co >= 0 && B.Co < int(Cos.size())) { FCo& C = Cos[B.Co]; C.Made++; Money += C.Price * .35; C.Worth += C.Price; } } } else B.R = false;
		}
		for (int G = 0; G < GOODS; G++) if (B.Out[G] > 0 && !B.Ports.empty()) { B.Pi = (B.Pi + 1) % int(B.Ports.size()); FBelt* L = At[B.Ports[B.Pi]]; if (L && Insert(*L, G, (L->D + 2) % 4, .05)) B.Out[G]--; }
	}
}

// ---- one hour of consequences; returns things worth saying ----
std::vector<FEvent> FCountry::Hour()
{
	Hist.push_back({int(Pop), int(Hunger), int(Belief), int(Money), int(Unrest)}); if (Hist.size() > 260) Hist.erase(Hist.begin()); std::vector<FEvent> Ev; auto Tell = [&Ev](const char* K) -> FEvent& { Ev.push_back({}); Ev.back().T = K; return Ev.back(); }; H++; if (H >= 24) { H = 0; Day++; Tell("day"); }
	double Use = 0, Make = 0; Need = 0; for (const auto& B : Bs) { const FDef& Q = Defs[B->T]; Need += Q.Hands; if (Q.MW > 0) Use += Q.MW; else if (Q.MW < 0 && (B->Busy || B->R)) Make -= Q.MW; } Free = Pop / 100 * .5 * (1 - Draft / 100); Labour = Need ? Clamp(Free / Need) : 1; MwUse = Use; MwMake = Make + 40; PowerK = Use ? Clamp((Make + 40) / Use, .15, 1) : 1; const double Hh = 1. / 24;
	EatAcc += Pop / 1000 * .52 * Hh; const double Want = std::floor(EatAcc); if (Want) { const double Got = std::min(Want, Store[Bread]); Store[Bread] -= Got; EatAcc -= Want; Hunger = Clamp(Hunger + (Want - Got) * 1.5 - Got * .55, 0, 100); }
	bool bHarbour = false; for (const auto& B : Bs) if (B->T == Harbour) bHarbour = true;
	if (bHarbour) for (int G = 0; G < GOODS; G++) { if (!(Orders[G] > 0)) continue; Oa[G] += Orders[G] * Hh; const double K = std::floor(Oa[G]); if (!K) continue; Oa[G] -= K; FNation* V = nullptr; for (FNation& X : Nations) if (!X.War && !X.Embargo && !X.Ash && (!V || X.Rel > V->Rel)) V = &X; if (!V) continue; const double P = Price[G] * 1.3 * Infl / 100 * (1 - V->Rel / 400); if (Money + 2000 > P * K) { Money -= P * K * (1 - Tariff * .5); Store[G] += K; V->Rel = Clamp(V->Rel + .04 * K, -100, 100); Price[G] *= 1 + .003 * K; } }
	const double Pl = std::min(Store[Pills], Hh * 8); if (Pl) { Store[Pills] -= Pl; Health += Pl * .8; } Mort += Pop * .000022 * std::max(.25, 1 + (64 - Health) / 22 + Hunger / 90); const double Gone = std::floor(Mort); Mort -= Gone; Pop -= Gone; Passed += Gone; const double All = Toll(); Unburied = std::max(0., Unburied + (All - (TollSeen < 0 ? All : TollSeen)) / 100); TollSeen = All;
	const double Box = std::min({Store[Beds], Unburied, Hh * 12}); if (Box > 0) { Store[Beds] -= Box; Unburied -= Box; Belief = Clamp(Belief + Box * .7, 0, 100); } if (Unburied > .5) { Health -= std::min(.35, Unburied * .012); Belief -= std::min(.12, Unburied * .004); Unburied *= .992; } if (Store[News] > 0 && Chance(.5)) { Store[News]--; Belief = Clamp(Belief + (1.3 - Press / 160) * (Trait("columnist") ? 1.5 : 1), 0, 100); }
	Sleepless = Clamp(Sleepless + (Shift - 8) * .16 - Sleepless * .0052, 0, 100); Health = Clamp(Health + (62 - Hunger * .5 - Sleepless * .25 - Health) * .012 + (Trait("surgeon") ? .25 : 0), 0, 100); bool bLosing = false, bWar = false; for (const FNation& X : Nations) { if (X.War && X.Front < 40) bLosing = true; if (X.War) bWar = true; }
	Fac[Workers] = Clamp(Drift(Fac[Workers], 40 * (Wage - 1) * 2 - (Shift - 9) * 9 - Hunger * .5 - Tax * 60 + 24, .02), -100, 100); Fac[Owners] = Clamp(Drift(Fac[Owners], 30 - Tax * 40 - Tariff * 50 + (Shift - 9) * 5 - (Wage - 1) * 60 - Strike * 10, .02), -100, 100); Fac[Officers] = Clamp(Drift(Fac[Officers], std::min(40., Store[Shells]) + Army / 200 - 18 - (bLosing ? 30 : 0), .02), -100, 100); Fac[Faithful] = Clamp(Drift(Fac[Faithful], 34 - (Shift - 8) * 8 - std::min(60., Unburied) * 1.4 + std::min(20., Store[Beds]) * .5, .02), -100, 100); Fac[Writers] = Clamp(Drift(Fac[Writers], Press - 48, .02), -100, 100);
	Unrest = Clamp(Unrest + (Hunger * .5 + Sleepless * .28 + Tax * 60 + Draft * .8 + (Infl - 100) * .15 - Belief * .42 - Fac[Workers] * .12 - 6 - Unrest * .55) * .022 + (Trait("hangman") ? -.3 : 0), 0, 100); Belief = Clamp(Belief + (48 - Belief) * .004 - std::max(0., Unrest - 55) * .01 + (Trait("statue model") ? .2 : 0) - (Trait("hangman") ? .12 : 0), 0, 100);
	Money += Free * Wage * Tax * .085 * (Trait("clerk") ? 1.25 : 1) - Need * Wage * .017 - Army / 100 * .07 - Debt * .0004; if (Money < 0) { Debt += -Money * 1.1; Money = 0; Infl += .1; } Infl = Clamp(Infl + (100 + Debt / 260 - Infl) * .003, 60, 900); if (Hunger < 45 && Pop < Cap) Pop += Pop * .0009; if (Hunger > 70) { const double Q = Round(Pop * .0006 * (Hunger - 65) / 10); Pop -= Q; Starved += Q; } if (Pop > Cap) Sleepless = Clamp(Sleepless + .08, 0, 100);
	for (int G = 0; G < GOODS; G++) { const double B = Goods[G].Price; const double Q = Drift(Price[G], B * (1 + .25 * std::sin(Day * .7 + B)), .012); Price[G] = Clamp(Q * (1 + Rnd(-.012, .012)), B * .3, B * 4); } Tension = Clamp(Tension + (bWar ? .22 : -.12) + (Store[Warhead] > 0 ? .06 : 0) - (Trait("officer") ? .3 : 0), 0, 100);
	if (Unrest > 66 && Fac[Workers] < -30 && !Strike && Chance(.05)) { Strike = 30; Tell("strike"); } if (Strike > 0) { Strike--; if (!Strike) Tell("strikeend"); } if (Fac[Officers] < -62 && Unrest > 60 && !Coup && Chance(.03)) { Coup = Day; Shift = 15; Press = 5; Draft = 28; Tell("coup"); }
	if (Sleepless > 52 && Chance((Sleepless - 50) * .00095)) { std::vector<FBld*> C; for (const auto& B : Bs) if (Defs[B->T].Hands > 2 && Defs[B->T].Time) C.push_back(B.get()); if (!C.empty()) { FBld* B = Pick(C); const double A1 = Roll(), A2 = Roll(); const int Num = 2 + int(A1 * A2 * 60); B->Halt = 26; Pop -= Num; Killed += Num; FEvent& E = Tell("accident"); E.Bld = B->Id; E.Num = Num; } }
	for (FNation& X : Nations) { if (X.Ash) continue; if (Chance(.02)) X.Rel = Clamp(X.Rel + Rnd(-4, 3.6) - Tariff * 3, -100, 100); if (Chance(.012)) X.Army += int(Rnd(20, 120)); if (X.War) War(X, Ev); else if (X.Rel < -58 && !bCalm && Chance(.012 + Tension * .0002)) { X.War = true; X.Front = 50; Tell("war").Nation = X.Id; } else if (X.Rel < -34 && !X.Embargo && Chance(.02)) { X.Embargo = true; Tell("embargo").Nation = X.Id; } else if (X.Embargo && X.Rel > -12) { X.Embargo = false; Tell("unembargo").Nation = X.Id; } }
	if (!Cos.empty() && Chance(.006)) { const int C = int(Roll() * Cos.size()); if (!Cos[C].Dead && Chance((Cos[C].Scandal ? Cos[C].Scandal : 20) / 100)) Tell("scandal").Co = C; } for (size_t K = 0; K < Later.size();) if (Later[K].Day <= Day && H > 8) { FEvent& E = Tell("later"); E.Later = Later[K]; Later.erase(Later.begin() + K); } else K++; if (H == 12) for (const FLaw& L : Laws) if (!L.Daily.empty()) Fx(L.Daily);
	for (FPerson& P : People) if (P.Alive) { const bool bNap = Chance(.055 * (1.3 - Sleepless / 130)); P.Awake = std::max(3., P.Awake + (bNap ? -Rnd(9, 34) : 1)); } return Ev;
}

void FCountry::War(FNation& Q, std::vector<FEvent>& Ev)
{
	auto Tell = [&Ev, &Q](const char* K) -> FEvent& { Ev.push_back({}); Ev.back().T = K; Ev.back().Nation = Q.Id; return Ev.back(); }; const double Use = Army / 5200, Got = std::min(Store[Shells], Use); Store[Shells] -= Got; const double Us = Army * (.35 + .65 * (Use ? Got / Use : 1)) * (.6 + Belief / 160) * (Trait("colonel") ? 1.15 : 1) * Moral, Them = Q.Army * Rnd(.8, 1.2); Q.Front = Clamp(Q.Front + (Us - Them) / (Us + Them + 1) * 1.25, 0, 100);
	const double L = std::min(Army, Round(Them * .0055 * Rnd(.5, 1.5))), K = Round(Us * .0055 * Rnd(.5, 1.5)); Army -= L; Pop -= L; Killed += L; Q.Army = std::max(60., Q.Army - K); if (L > 3 && Chance(.05 + L / 700)) { std::vector<int> S; for (int J = 0; J < int(People.size()); J++) if (People[J].Alive && People[J].Job == "soldier") S.push_back(J); if (S.size() > 1) { const int J = Pick(S); Die(People[J], "at the " + (Q.Name.rfind("the ", 0) == 0 ? Q.Name.substr(4) : Q.Name) + " front"); Tell("fallen").Person = People[J].Id; } }
	if (Q.Front <= 4) { Q.War = false; Q.Front = 50; Q.Rel = -30; Belief = Clamp(Belief - 22, 0, 100); Debt += 2500; Tell("lost"); } else if (Q.Front >= 96) { if (Q.Nukes > 0 && Chance(.45)) { Tell("incoming"); Q.Front = 90; } else { Q.War = false; Q.Front = 50; Q.Rel = -15; Money += 2600; Belief = Clamp(Belief + 18, 0, 100); Tell("won"); } } if (Tension > 84 && Q.Nukes > 0 && (Q.War || !bCalm) && Chance(.01)) Tell("incoming");
}

// ---- effects: the only door through which words change numbers ----
std::vector<FSaid> FCountry::Fx(const std::vector<FFx>& List, double Kk)
{
	std::vector<FSaid> S; for (const FFx& E : List)
	{
		double Q = E.D * Kk; if (!std::isfinite(Q)) continue; const size_t C = E.K.find(':'); const std::string A = E.K.substr(0, C), Z = C == std::string::npos ? "" : E.K.substr(C + 1);
		if (A == "rel") { if (FNation* X = Nat(Z)) { Q = Clamp(Q, -60, 60); X->Rel = Clamp(X->Rel + Q, -100, 100); S.push_back({X->Name + "’s opinion of you", Q, ""}); } continue; } if (A == "store") { const int G = GoodBy(Z); if (G >= 0) { Q = Round(Clamp(Q, -80, G == Warhead ? 2 : 80)); Store[G] = std::max(0., Store[G] + Q); S.push_back({Goods[G].Name, Q, ""}); } continue; } if (A == "price") { const int G = GoodBy(Z); if (G >= 0) { Q = Clamp(Q, -60, 120); Price[G] *= 1 + Q / 100; S.push_back({std::string(Goods[G].Name) + " price", Q, "%"}); } continue; }
		const FKey* K = nullptr; for (const FKey& X : Keys) if (A == X.Key) K = &X; if (!K) continue; Q = Clamp(Q, -K->Most, K->Most); int F = -1; for (int J = 0; J < FACS; J++) if (A == Facs[J][0]) F = J;
		if (F >= 0) Fac[F] = Clamp(Fac[F] + Q, -100, 100); else if (A == "tax") Tax = Clamp(Tax + Q, 0, .9); else if (A == "tariff") Tariff = Clamp(Tariff + Q, 0, .9); else if (A == "wage") Wage = Clamp(Wage + Q, .2, 3); else if (A == "shift") Shift = Clamp(Shift + Q, 0, 20); else if (A == "money" || A == "debt" || A == "army" || A == "pop") { Q = Round(Q); double& V = A == "money" ? Money : A == "debt" ? Debt : A == "army" ? Army : Pop; V = std::max(A == "pop" ? 800. : 0., V + Q); } else if (A == "infl") Infl = Clamp(Infl + Q, 40, 900);
		else { double& V = A == "hunger" ? Hunger : A == "sleepless" ? Sleepless : A == "unrest" ? Unrest : A == "health" ? Health : A == "belief" ? Belief : A == "tension" ? Tension : A == "draft" ? Draft : A == "press" ? Press : Lucid; V = Clamp(V + Q, 0, 100); } if (std::fabs(Q) > .001) S.push_back({K->Name, Q, ""});
	} return S;
}
static std::string Commas(double V) { std::string S = std::to_string((long long)Round(std::fabs(V))); for (int K = int(S.size()) - 3; K > 0; K -= 3) S.insert(size_t(K), ","); return S; }
std::string FCountry::Say(const std::vector<FSaid>& L) { std::string O; for (const FSaid& S : L) { const bool P = std::fabs(S.D) < 2 && S.D != std::trunc(S.D); if (!O.empty()) O += ". "; O += S.Name + " " + (S.D > 0 ? "+" : "−") + (P ? std::to_string(int(Round(std::fabs(S.D) * 100))) + "%" : Commas(S.D) + S.Unit); } return O.empty() ? "Nothing measurable happened." : O + "."; }

FVote FCountry::Vote(const std::array<double, FACS>& Lean, double Bribe)
{
	FVote V; for (FSeat& S : Seats) { if (S.Zz) { V.R.push_back(-1); continue; } const double Q = Lean[S.Fac] * .8 + S.Mood * .5 + Fac[S.Fac] * .25 + S.Owed * 45 + Bribe + Rnd(-28, 28) + (Trait("senator") ? 14 : 0) + (Belief - 50) * .3; V.R.push_back(Q > 0 ? 1 : 0); if (S.Owed > 0) S.Owed = std::max(0., S.Owed - .5); } for (FSeat& S : Seats) S.Zz = Chance(.1 + Sleepless / 260); for (int Q : V.R) (Q > 0 ? V.A : Q < 0 ? V.Z : V.N)++; V.Pass = V.A > V.N; return V;
}

FBld* FCountry::Found(FCo C) // somebody's idea, somewhere it fits
{
	const int Id = int(Cos.size()); C.Id = "co" + std::to_string(Id); C.Price = Clamp(C.Price ? C.Price : 20, 2, 900); C.Scandal = Clamp(C.Scandal ? C.Scandal : 20, 0, 95); if (C.Needs.size() > 2) C.Needs.resize(2); if (C.Needs.empty()) C.Needs.push_back(Grain); Cos.push_back(C);
	for (int R0 = 5; R0 < 20; R0++) for (int Q = 0; Q < 40; Q++) { const double A = Rnd(0, 6.28); const int X = int(26 + std::cos(A) * R0), Y = int(26 + std::sin(A) * R0); const std::string W = CanPlace(Company, X, Y); if (W == "Something is standing there" || W == "That is the sea" || W == "Off the map") continue; FBld* B = Place(Company, X, Y, 0, true); for (int G : C.Needs) B->Need[G] = 1; B->bNeed = true; B->Co = Id; B->Name = C.Name; return B; } return nullptr;
}

std::string FCountry::Digest() const // how it stands, in words, for whoever has to have an opinion about it
{
	auto R0 = [](double V) { return std::to_string((long long)Round(V)); }; auto T0 = [](double V) { return std::to_string((long long)V); }; std::string O = "COUNTRY " + Name + " (motto: " + Motto + "). Day " + std::to_string(Day) + ". " + Commas(Pop) + " people, " + Commas(Toll()) + " dead so far, " + R0(Unburied * 100) + " of them unburied. Treasury ₥" + R0(Money) + ", debt ₥" + R0(Debt) + ", prices " + R0(Infl) + "% of normal. Hunger " + T0(Hunger) + "/100, exhaustion " + T0(Sleepless) + "/100, unrest " + T0(Unrest) + "/100, belief " + T0(Belief) + "/100, health " + T0(Health) + "/100, world tension " + T0(Tension) + "/100. Shift " + T0(Shift) + "h, income tax " + R0(Tax * 100) + "%, tariff " + R0(Tariff * 100) + "%, draft " + T0(Draft) + "%, press freedom " + T0(Press) + "%. Army " + T0(Army) + ", warheads " + T0(Store[Warhead]) + ".";
	if (Strike) O += " General strike."; if (Coup) O += " The officers have taken over."; if (bAsh) O += " The country has been burned by warheads."; O += "\nMOODS "; for (int K = 0; K < FACS; K++) O += std::string(K ? ", " : "") + Facs[K][0] + " " + T0(Fac[K]); O += ".\nNATIONS "; for (size_t K = 0; K < Nations.size(); K++) { const FNation& X = Nations[K]; O += std::string(K ? " | " : "") + X.Name + ": " + X.Title + " " + X.Leader + " (" + X.Persona + "); opinion " + T0(X.Rel) + ", army " + T0(X.Army) + ", warheads " + std::to_string(X.Nukes) + ", wants " + Goods[X.Want].Name + (X.War ? ", AT WAR, front at " + T0(X.Front) + "% ours" : "") + (X.Embargo ? ", embargo" : "") + (X.Ash ? ", destroyed" : ""); }
	O += ".\nLAWS "; const size_t L0 = Laws.size() > 6 ? Laws.size() - 6 : 0; for (size_t K = L0; K < Laws.size(); K++) O += (K > L0 ? "; " : "") + Laws[K].Name; if (Laws.empty()) O += "none"; O += ". RECENT "; const size_t G0 = Log.size() > 6 ? Log.size() - 6 : 0; for (size_t K = G0; K < Log.size(); K++) O += (K > G0 ? " " : "") + Log[K]; if (Log.empty()) O += "nothing yet."; return O;
}
}
