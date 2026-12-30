#pragma once
// The country as numbers. No Unreal in here, so it runs on its own and can be checked, number for number, against the first game (Tools/land/check.sh)
#include <array>
#include <cstdint>
#include <memory>
#include <string>
#include <vector>

namespace Realm
{
	constexpr int N = 54, GOODS = 17; constexpr double DAY = 90; constexpr int DX[4] = {1, 0, -1, 0}, DY[4] = {0, 1, 0, -1};
	enum EGood { Coal, Ore, Grain, Timber, Oil, Pitch, Steel, Flour, Bread, Paper, News, Shells, Machines, Pills, Beds, Rods, Warhead };
	enum EKind { Belt, Split, Dive, Erase, Pit, Farm, Logger, Derrick, Mill, Bakery, Bedworks, Lab, Tenement, Smelter, Works, Pulp, Press, Power, Reactor, Depot, Dispatch, Harbour, Barracks, Arsenal, Enrich, Quiet, Silo, Ministry, Company, KINDS };
	enum EWay { Plain, Splits, Diving, In, Out }; // what a belt is
	enum EFac { Workers, Owners, Officers, Faithful, Writers, FACS };
	using FLot = std::array<double, GOODS>;

	struct FPart { int G; double N; };
	struct FGood { const char *Key, *Name; double Price; };
	struct FDef { const char *Key, *Name, *Cat, *About, *On; int W, H; double Cost, Steel, Hands, MW, Time; std::vector<FPart> In, Out; }; // size, price, hundreds of hands, megawatts, seconds, recipe
	struct FJob { const char *Key, *Body, *Life; double Lo, Hi; const char *Moves, *Does; };
	struct FKey { const char *Key, *Name; double Most; };
	double Fbm(double X, double Y, int O); struct FDice { uint32_t S; explicit FDice(uint32_t In) : S(In) {} double operator()(); }; // the first game's own noise and dice
	const FGood& Good(int G); const FDef& Def(int K); const FJob* Job(const std::string& K); int GoodBy(const std::string& Key); // -1 when there is no such thing

	struct FKin { int Id; std::string Rel; };
	struct FPerson { int Id = 0; std::string Name, First, Last; bool F = false; int Age = 0; std::string Job, Body, Skin, Hair, Iris; double Awake = 0, Worth = 0; std::vector<FKin> Kin; std::string Want, Secret, Habit; bool Alive = true; int Been = 0, Day = 0; std::string Note, How; std::vector<std::string> Log; double V = 0; };
	struct FItem { int G; double T; int E; }; // what it is, how far along, which side it came in by
	struct FBelt { int I = 0, D = 0, K = Plain; std::vector<FItem> It; int To = -1, A = 0; };
	struct FBld { int Id = 0, T = 0, X = 0, Y = 0, W = 1, H = 1; FLot Inv{}, Out{}, Need{}; bool bNeed = false, R = false, Busy = false; double P = 0, Eff = 0, Halt = 0; int Cfg = -1, Pi = 0, Co = -1; std::vector<int> Ports; std::string Name; };
	struct FNation { int Id = 0; std::string Name, Title, Leader, Persona, Col; double Rel = 0, Army = 0; int Nukes = 0, Want = 0; bool War = false, Embargo = false, Ash = false; double Front = 50; std::vector<std::string> Mem; };
	struct FSeat { std::string Name; bool F = false; int Age = 0, Fac = 0; double Mood = 0, Owed = 0; bool Zz = false; std::string Want, Secret; };
	struct FFx { std::string K; double D = 0; }; // the only door through which words change numbers
	struct FLaw { std::string Name, Text; std::vector<FFx> Daily; int Day = 0; };
	struct FLater { int Day = 0; std::string Title, Text; std::vector<FFx> Fx; };
	struct FCo { std::string Id, Name, Product, Line; double Price = 20, Scandal = 20, Made = 0, Worth = 0; bool Dead = false; std::vector<int> Needs; };
	struct FEvent { std::string T; int Nation = -1, Bld = -1, Num = 0, Co = -1, Person = -1; FLater Later; };
	struct FSaid { std::string Name; double D = 0; std::string Unit; };
	struct FVote { std::vector<int> R; int A = 0, N = 0, Z = 0; bool Pass = false; }; // 1 aye, 0 nay, -1 asleep
	struct FDay { int Pop, Hunger, Belief, Money, Unrest; };

	class FCountry; struct FKeep; // whoever writes it down, so that it is still there tomorrow
	struct FState // everything there is to know about how it stands, but for what has been built
	{
		uint32_t Seed = 1; int World = 0, Night = 0, Day = 1, H = 6, Strike = 0, Coup = 0, Dead = 0, Nid = 1, Dreamer = 0; std::string Name, Motto = "Rest is for later";
		double Money = 1500, Debt = 800, Infl = 100, Tax = .2, Tariff = .1, Wage = 1, Shift = 10, Draft = 5, Press = 60, Pop = 38000, Cap = 42000, Hunger = 22, Sleepless = 38, Unrest = 18, Health = 70, Belief = 55, Tension = 12, Army = 900, Lucid = 20, Killed = 0, Starved = 0, Passed = 0, Unburied = 0, TollSeen = -1, Mort = 0, EatAcc = 0, SoldTot = 0, Moral = 1;
		double Need = 0, Free = 0, Labour = 1, PowerK = 1, MwUse = 0, MwMake = 0; bool bAsh = false, bCalm = false, bNoBuyer = false, bDissolved = false;
		FLot Store{}, Price{}, Orders{}, Oa{}, Sold{}, Made{}; std::array<double, FACS> Fac{10, 10, 0, 5, 5}; std::array<int, 36> Sect{}; std::vector<FPerson> People; std::vector<FNation> Nations; std::vector<FSeat> Seats; std::vector<FCo> Cos; std::vector<FLaw> Laws; std::vector<FLater> Later; std::vector<std::string> Log; std::vector<FDay> Hist;
		std::vector<uint8_t> T, D; int Rev = 0; // the ground: 0 grass, 1 sand, 2 sea, 4 forest, 5 a hole; and what is under it: 1 coal, 2 ore, 3 oil, 4 pitchblende
	};

	class FCountry : public FState
	{
	public:
		std::vector<std::unique_ptr<FBld>> Bs; std::vector<std::unique_ptr<FBelt>> Belts; std::vector<int> Occ; std::vector<FBelt*> At;
		std::shared_ptr<const FCountry> Snap() const; void Thaw(const FCountry& Was); // a night, kept; and gone back to. The dice are never put back

		void Begin(uint32_t InSeed, const std::string& InName, uint32_t Dice);
		static int I(int X, int Y) { return Y * N + X; } static bool Ok(int X, int Y) { return X >= 0 && Y >= 0 && X < N && Y < N; }
		FBld* By(int Id) const; bool Trait(const char* J) const; double Cost(int K) const; std::string CanPlace(int K, int X, int Y) const;
		FBld* Place(int K, int X, int Y, int Dir = 0, bool bFree = false); bool Clear(int X, int Y); void Kill(FBld* B); static std::vector<std::array<int, 3>> Run(int X, int Y, int X1, int Y1);
		void Step(double Dt); std::vector<FEvent> Hour(); double Sell(int G, double Num); FNation* Nat(const std::string& Q); double Toll() const { return Killed + Starved + Passed; } double Sector(double X, double Y) const;
		std::vector<FSaid> Fx(const std::vector<FFx>& List, double K = 1); static std::string Say(const std::vector<FSaid>& L); FVote Vote(const std::array<double, FACS>& Lean, double Bribe = 0); FBld* Found(FCo Co); void Die(FPerson& P, const std::string& How); std::string Digest() const;
		FPerson MakePerson(const std::string& JobKey); FPerson* Ensure(const std::string& JobKey);
		double Roll(); double Rnd(double A, double B) { return A + Roll() * (B - A); } bool Chance(double P) { return Roll() < P; } template <class V> const typename V::value_type& Pick(const V& L) { return L[size_t(Roll() * L.size())]; }

	private:
		friend struct FKeep; uint32_t Dice_ = 1; int PersonId = 1; std::vector<std::string> Said; std::string Fresh(const char* const* A, int Num);
		void MakePeople(); void GenLand(); void Rebuild(); void Ports(FBld& B); void Near(int X, int Y); void Starter(); void Lay(int X, int Y, int X1, int Y1); bool Accepts(const FBld& B, int G) const; void Give(FBld& B, int G); static bool Insert(FBelt& L, int G, int E, double O = 0); void War(FNation& Q, std::vector<FEvent>& Ev);
	};
}
