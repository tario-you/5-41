// firm.cpp good|one|none 1|2 : both turns of Thrale & Co. played without Unreal, by somebody who does what the plate says (good), who supplies one bank only (one), or who does nothing (none). firm.sh builds and runs it
#include "FFFirm.h"
#include <cstdio>
#include <cstring>
#include <functional>
#include <cmath>
using namespace Realm;
static void Map(const FFirm& F) { for (int Y = 12; Y < 40; Y++) { for (int X = 10; X < 44; X++) { const int J = FCountry::I(X, Y); char C = F.S.T[J] == 2 ? '~' : F.S.T[J] == 1 ? '.' : F.S.T[J] == 4 ? '^' : F.S.T[J] == 6 ? '=' : ' '; if (F.S.Occ[J]) C = "SLCRBFQH"[F.S.By(F.S.Occ[J])->T - Shed]; if (const FBelt* L = F.S.At[J]) C = L->K == Splits ? '+' : L->K == In ? 'i' : L->K == Out ? 'o' : ">v<^"[L->D]; putchar(C); } putchar('\n'); } }
static bool Drag(FFirm& F, const FBld* A, const FBld* B) { if (!A || !B) { puts("  no such house"); return false; } const int X = A->X + A->W / 2, Y = A->Y + A->H / 2; const bool b = F.Lay(F.Route(X, Y, B->X + B->W / 2, B->Y + B->H / 2), X, Y); if (!b) printf("  no way from %s to %s\n", Def(A->T).Name, Def(B->T).Name); return b; }
int main(int Ac, char** Av)
{
	const std::string Who = Ac > 1 ? Av[1] : "good"; const int Turn = Ac > 2 ? atoi(Av[2]) : 1; static FCountry S; FFirm F(S); F.Begin(Turn); if (Turn == 2 || Who == "map") Map(F);
	struct FDo { double At; std::function<void()> Go; bool bDid = false; }; std::vector<FDo> L; auto At = [&L](double T, std::function<void()> G) { L.push_back({T, G}); };
	if (Turn == 1 && Who != "none")
	{
		At(14, [&] { Drag(F, F.Of(RagRoom), F.Of(Quay, 0)); }); if (Who != "one") At(34, [&] { Drag(F, F.Of(RagRoom), F.Of(Quay, 1)); });
		At(58, [&] { if (!F.Put(Filling, 29, 20)) puts("  cannot put the filling room"); }); At(66, [&] { Drag(F, F.Of(Chalk), F.Of(Filling)); }); At(74, [&] { Drag(F, F.Of(RagRoom), F.Of(Filling)); }); At(82, [&] { Drag(F, F.Of(Filling), F.Of(Quay, 0)); if (Who != "one") Drag(F, F.Of(Filling), F.Of(Quay, 1)); });
		At(118, [&] { if (!F.Put(Bake, 20, 20)) puts("  cannot put the bakery"); Drag(F, F.Of(Loft), F.Of(Bake)); }); At(126, [&] { Drag(F, F.Of(Bake), F.Of(Quay, 0)); if (Who != "one") Drag(F, F.Of(Bake), F.Of(Quay, 1)); }); if (Who == "good") { At(180, [&] { Drag(F, F.Of(Chalk), F.Of(Bake)); }); At(150, [&] { if (F.Put(Filling, 24, 18)) { Drag(F, F.Of(Chalk), F.Of(Filling, 1)); Drag(F, F.Of(RagRoom), F.Of(Filling, 1)); Drag(F, F.Of(Filling, 1), F.Of(Quay, 1)); } }); }
	}
	double Next = 0; while (!F.bOver)
	{
		F.Step(.05); for (FDo& Q : L) if (!Q.bDid && F.T >= Q.At) { Q.bDid = true; Q.Go(); } static const char* const Nw[] = {"sold", "stage", "edge", "PEACE", "again", "parcel on", "parcel off", "FAR SIX", "ALL SIX", "cloth", "hungry"}; for (const FNews& E : F.News) if (E.Kind != NSold) printf("  %5.1f %s %d %.0f\n", F.T, Nw[E.Kind], E.Bank, E.V); F.News.clear();
		if (F.T >= Next) { Next += 15; printf("%5.0f st%d money %5.0f took %6.0f front %+.2f | N w%2.0f b%2.0f s%2.0f hung %2.0f | F w%2.0f b%2.0f s%2.0f hung %2.0f | rags %2.0f flour %2.0f bales %2.0f %2.0f cart %4.1f\n", F.T, F.Stage, S.Money, F.Took, F.Front, F.B[0].Want[0], F.B[0].Want[1], F.B[0].Want[2], F.B[0].Hunger, F.B[1].Want[0], F.B[1].Want[1], F.B[1].Want[2], F.B[1].Hunger, F.Of(Shed)->Inv[Rags], F.Of(Loft)->Inv[Flour], F.B[0].Bales, F.B[1].Bales, F.Cart.X); }
	}
	for (const FBank& Q : F.B) printf("%s bought %g wipes, %g bread, %g shells\n", Q.Name, Q.Paid[0], Q.Paid[1], Q.Paid[2]); if (Who != "none") Map(F);
}
