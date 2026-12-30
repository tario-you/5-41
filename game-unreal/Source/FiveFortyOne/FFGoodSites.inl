// Where he builds, on the land of seed 4242 (-FFSame). Tried without Unreal first (every place, its price and what it earns). X1 -1: a building or one single tile, else a belt drawn from here to there. Give: what a dispatch hands out, chosen before the belt is drawn (it begins with bread, and a belt full of bread goes nowhere)
struct FSite { int K, X, Y, X1 = -1, Y1 = -1, Dir = 0, Give = -1; };
// day one: a second row of bread beside the first, and timber into the store
static const FSite Bread2[] = {{Mill, 32, 33}, {Bakery, 31, 30}, {Belt, 32, 32, -1, -1, 3}, {Farm, 33, 36}, {Belt, 33, 35, -1, -1, 3}, {Farm, 28, 36}, {Belt, 31, 36, 32, 35}, {Belt, 31, 29, 31, 26}, {Belt, 31, 26, 28, 26}};
static const FSite Timber1[] = {{Logger, 20, 41}, {Depot, 24, 41}, {Belt, 22, 41, 23, 41}};
// day two: a harbour, bread to it, and a forest turned into newspapers
static const FSite Port[] = {{Harbour, 46, 29}, {Belt, 34, 30, 45, 30}};
static const FSite Paper1[] = {{Logger, 37, 25}, {Pulp, 37, 28}, {Belt, 38, 27, -1, -1, 1}, {Logger, 41, 26}, {Belt, 40, 27, 39, 27}, {Press, 41, 28}, {Belt, 40, 28, -1, -1, 0}, {Belt, 44, 29, 45, 29}};
// day three: iron and coal into steel, steel and coal into shells, bread and shells into soldiers
static const FSite Steel1[] = {{Pit, 14, 31}, {Smelter, 18, 29}, {Belt, 16, 31, 17, 31}, {Pit, 12, 20}, {Belt, 13, 22, 13, 29}, {Belt, 13, 29, 17, 29}};
static const FSite Shells1[] = {{Arsenal, 22, 29}, {Belt, 21, 30, -1, -1, 0}, {Split, 15, 29, -1, -1, 0}, {Belt, 15, 28, 22, 28}, {Belt, 22, 28, -1, -1, 1}, {Belt, 24, 28, -1, -1, 3}};
static const FSite Army1[] = {{Barracks, 28, 19}, {Dispatch, 24, 21, -1, -1, 0, Bread}, {Belt, 26, 21, 27, 21}, {Dispatch, 24, 18, -1, -1, 0, Shells}, {Belt, 26, 19, 27, 19}};
static const FSite Steel2[] = {{Depot, 19, 33}, {Belt, 19, 32, -1, -1, 1}};
// day four: light, oil, medicine, somewhere to live; and what is left of the medicine goes over the sea
static const FSite Power2[] = {{Pit, 15, 18}, {Power, 18, 17}, {Belt, 17, 18, -1, -1, 0}};
static const FSite Doses[] = {{Derrick, 39, 15}, {Lab, 34, 15}, {Belt, 38, 15, 36, 15}, {Farm, 30, 14}, {Belt, 33, 15, -1, -1, 0}, {Belt, 34, 17, 34, 25}, {Belt, 34, 25, 28, 25}};
static const FSite Homes[] = {{Tenement, 29, 22}};
static const FSite Sells[] = {{Dispatch, 42, 33, -1, -1, 0, Pills}, {Belt, 44, 33, 47, 33}, {Belt, 47, 33, 47, 32}};
// day five: yellow rock into the store; and the hall where rock and machines become light
static const FSite Rock[] = {{Pit, 7, 9}, {Depot, 11, 9}, {Belt, 9, 9, 10, 9}};
static const FSite Hall[] = {{Enrich, 4, 24}, {Dispatch, 9, 23, -1, -1, 0, Machines}, {Belt, 8, 24, -1, -1, 2}, {Dispatch, 9, 26, -1, -1, 0, Pitch}, {Belt, 8, 26, -1, -1, 2}};
static const FSite Light[] = {{Reactor, 7, 28}, {Belt, 7, 27, -1, -1, 1}};
// day three as well: the newspapers go to the big building too, because people who believe in it fight better
static const FSite Belief1[] = {{Depot, 43, 23}, {Belt, 43, 27, 43, 25}};
// the last day, Peace: rods, steel and machines into the quiet works, what it makes into the store, and something to keep it in
static const FSite Peace1[] = {{Quiet, 2, 29}, {Belt, 4, 27, 4, 28}, {Dispatch, 1, 26, -1, -1, 0, Steel}, {Belt, 2, 28, -1, -1, 1}, {Dispatch, 7, 32, -1, -1, 0, Machines}, {Belt, 6, 32, -1, -1, 2}, {Depot, 3, 34}, {Belt, 3, 33, -1, -1, 1}};
static const FSite Silo1[] = {{Silo, 18, 25}};
