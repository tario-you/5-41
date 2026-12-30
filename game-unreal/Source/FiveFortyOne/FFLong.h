#pragma once
// The Long Game: one move a night, across six directions: across, along, down, back through the nights, beside into other worlds, within. No Unreal in here either
#include "FFRealm.h"
#include <map>

namespace Realm
{
	struct FPiece { int Id = 0; bool bUs = false, bKing = false, bBed = false, bSeen = false; int Person = 0, Rest = 0; std::string Name, Job, Gait, Body; };
	using FBoard = std::array<int, 72>; // two floors of six by six; nought is nobody
	struct FWorld { int Id = 0, FromW = -1, FromT = 0, Start = 0, Quiet = 0; std::vector<FBoard> Nights; std::vector<std::shared_ptr<const FCountry>> Snaps; bool bDead = false; int Top() const { return Start + int(Nights.size()) - 1; } };
	struct FMove { int W = 0, T = 0, I = 0, W2 = 0, T2 = 0, I2 = 0, Id = 0, Hit = 0; bool bPast = false; double Val = 0; };
	struct FHap { std::string T; int World = 0; }; // what happened overnight: again, crossfire

	class FLong
	{
	public:
		explicit FLong(FCountry& In) : S(In) {} FCountry& S; std::vector<FWorld> Worlds; std::map<int, FPiece> Pcs; int Np = 1, Cur = 0, Moves = 0; std::vector<std::string> Taken, Lost;
		void Begin(); FBoard& At(int W, int T) { return Worlds[W].Nights[T - Worlds[W].Start]; } const FBoard& At(int W, int T) const { return Worlds[W].Nights[T - Worlds[W].Start]; } int Living() const; static int Ci(int X, int Y, int D) { return D * 36 + Y * 6 + X; }
		std::vector<FMove> Legal(int W, int I) const; std::string Say(const FMove& M) const; static const char* Gait(const FPiece& P); static int Duel(const FPiece& A, const FPiece& D); // nought: whoever came stays; one: whoever was there does; two: neither
		int Apply(const FMove& M, int Who); std::vector<FMove> Theirs(); std::vector<FHap> Nightfall(); void WakeIn(int W); void Sectors(); bool Woken(); // Apply: which world it made, or minus one. Woken: everybody everywhere is dead, so the first one is not
	private:
		int Make(FPiece P); void Gone(int Id, FWorld& W);
	};
	int RestOf(const FPerson& P);
}
