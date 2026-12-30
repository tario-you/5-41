// long.cpp SEED DICE NIGHTS : the same game by the same dice, in the chess as Unreal has it
#include "../../Source/FiveFortyOne/FFLong.h"
#include <cstdio>
#include <cstdlib>
using namespace Realm;
int main(int, char** A)
{
	FCountry S; S.Begin(uint32_t(atoll(A[1])), "Testland", uint32_t(atoll(A[2]))); FLong G(S); std::vector<std::string> Say; auto L = [](const std::vector<std::string>& V) { std::string O = "["; for (size_t K = 0; K < V.size(); K++) O += (K ? ",\"" : "\"") + V[K] + "\""; return O + "]"; };
	auto Put = [&] { std::string O = "["; for (size_t K = 0; K < G.Worlds.size(); K++) { const FWorld& W = G.Worlds[K]; O += (K ? ",[" : "[") + std::to_string(W.Id) + "," + std::to_string(W.FromW) + "," + std::to_string(W.Start) + "," + (W.bDead ? "1" : "0") + "," + std::to_string(W.Quiet) + "," + std::to_string(W.Nights.size()) + ",\""; for (int I = 0; I < 72; I++) O += (I ? " " : "") + std::to_string(W.Nights.back()[I]); O += "\"]"; } printf("[%d,%d,%d,%s,%s,%s],%.6f,%.6f,%d,%d,%s]\n", G.Cur, G.Np, G.Moves, L(G.Taken).c_str(), L(G.Lost).c_str(), O.c_str(), S.Pop, S.Money, S.Day, int(S.Bs.size()), L(Say).c_str()); Say.clear(); };
	G.Begin(); Put(); auto Play = [&](const FMove& M) { Say.push_back(G.Say(M)); G.Apply(M, M.Hit ? FLong::Duel(G.Pcs[M.Id], G.Pcs[M.Hit]) : 0); };
	for (int N = 0; N < atoi(A[3]); N++)
	{
		std::vector<FMove> Mine, Past; for (int I = 0; I < 72; I++) { const int Q = G.Worlds[G.Cur].Nights.back()[I]; if (Q && G.Pcs[Q].bUs) for (const FMove& M : G.Legal(G.Cur, I)) { Mine.push_back(M); if (M.bPast) Past.push_back(M); } } const auto& From = !Past.empty() && S.Roll() < .2 ? Past : Mine; if (!From.empty()) Play(From[size_t(S.Roll() * From.size())]); const auto Em = G.Theirs(); if (!Em.empty()) Play(Em[0]);
		std::string E; for (const FHap& H : G.Nightfall()) E += (E.empty() ? "" : " ") + H.T + std::to_string(H.World); Say.push_back(E); if (G.Woken()) Say.push_back("woken"); std::vector<int> Lv; for (int W = 0; W < int(G.Worlds.size()); W++) if (!G.Worlds[W].bDead) Lv.push_back(W); G.WakeIn(Lv[size_t(S.Roll() * Lv.size())]); for (int H = 0; H < 5; H++) S.Hour(); Put();
	}
}
