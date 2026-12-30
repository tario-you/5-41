// made by Tools/land/words.mjs out of the first game: change it there
static const FGood Goods[] = {{"coal", "Coal", 4}, {"ore", "Iron ore", 5}, {"grain", "Grain", 4}, {"timber", "Timber", 4}, {"oil", "Oil", 10}, {"pitch", "Pitchblende", 24}, {"steel", "Steel", 17}, {"flour", "Flour", 10}, {"bread", "Bread", 21}, {"paper", "Paper", 11}, {"news", "Newspapers", 27}, {"shells", "Shells", 36}, {"machines", "Machines", 62}, {"pills", "Medicine", 52}, {"beds", "Coffins", 46}, {"rods", "Fuel rods", 190}, {"warhead", "Warheads", 5200}};
static const FDef Defs[] = {
	{"belt", "Belt", "Move", "Drag to lay. A belt leading away from a building carries its goods out; a belt leading in feeds it.", "", 1, 1, 1, 0, 0, 0, 0, {}, {}},
	{"split", "Splitter", "Move", "Shares what arrives between up to three belts.", "", 1, 1, 6, 0, 0, 0, 0, {}, {}},
	{"dive", "Culvert", "Move", "Place two in a line, up to five tiles apart. Goods pass underneath.", "", 1, 1, 8, 0, 0, 0, 0, {}, {}},
	{"erase", "Demolish", "Move", "Remove a belt or building. Half the money comes back.", "", 1, 1, 0, 0, 0, 0, 0, {}, {}},
	{"pit", "Pit", "Dig", "Digs coal, iron ore or pitchblende. Place on a dark, rusty or yellow deposit.", "dep", 2, 2, 90, 0, 5, 6, 1.9, {}, {}},
	{"farm", "Farm", "Dig", "Grows grain on open grass.", "grass", 3, 3, 60, 0, 3, 0, 2.8, {}, {{2, 1}}},
	{"logger", "Logging camp", "Dig", "Fells the forest it stands beside.", "forest", 2, 2, 70, 0, 3, 2, 2.6, {}, {{3, 1}}},
	{"derrick", "Derrick", "Dig", "Pumps oil. Place on a black, wet deposit.", "oil", 2, 2, 220, 0, 3, 10, 3.6, {}, {{4, 1}}},
	{"mill", "Mill", "Feed", "2 grain make 1 flour.", "", 2, 2, 120, 0, 4, 8, 2.8, {{2, 2}}, {{7, 1}}},
	{"bakery", "Bakery", "Feed", "1 flour makes 1 bread. The city eats bread every day.", "", 3, 2, 140, 0, 6, 8, 2.8, {{7, 1}}, {{8, 1}}},
	{"bedworks", "Coffin works", "Feed", "2 timber and 1 steel make 1 coffin. Each one buries a hundred people. The rest go in the river, and the river goes in the people.", "", 2, 2, 260, 2, 6, 8, 6, {{3, 2}, {6, 1}}, {{14, 1}}},
	{"lab", "Laboratory", "Feed", "1 oil and 1 grain make 1 crate of medicine. Fewer people die. Abroad pays well for that.", "", 2, 2, 340, 2, 5, 14, 5, {{4, 1}, {2, 1}}, {{13, 1}}},
	{"tenement", "Tenement", "Feed", "Houses 6,000 people in shifts.", "", 2, 2, 180, 0, 0, 4, 0, {}, {}},
	{"smelter", "Smelter", "Make", "2 iron ore and 1 coal make 1 steel.", "", 3, 3, 240, 0, 9, 18, 3.6, {{1, 2}, {0, 1}}, {{6, 1}}},
	{"works", "Machine works", "Make", "2 steel and 1 oil make 1 machine. Everyone abroad wants them.", "", 3, 3, 420, 6, 12, 30, 6, {{6, 2}, {4, 1}}, {{12, 1}}},
	{"pulp", "Pulp mill", "Make", "2 timber make 2 paper.", "", 3, 2, 160, 0, 5, 10, 2.6, {{3, 2}}, {{9, 2}}},
	{"press", "Press", "Make", "2 paper make 1 newspaper bundle. Newspapers make people believe things.", "", 3, 2, 240, 2, 6, 10, 4, {{9, 2}}, {{10, 1}}},
	{"power", "Power house", "Rule", "Burns coal for 110 megawatts.", "", 3, 3, 260, 0, 6, -110, 5.5, {{0, 1}}, {}},
	{"reactor", "Reactor", "Rule", "Burns fuel rods for 520 megawatts. Do not staff it with tired people.", "", 4, 4, 2600, 30, 14, -520, 40, {{15, 1}}, {}},
	{"depot", "Depot", "Rule", "Belts in, national store out. The city, the army and builders live off the store.", "", 2, 2, 50, 0, 2, 1, 0, {}, {}},
	{"dispatch", "Dispatch", "Rule", "Takes one good out of the national store and puts it on belts.", "", 2, 2, 70, 0, 2, 1, 0.8, {}, {}},
	{"harbour", "Harbour", "Rule", "Sells whatever the belts bring. Also lands your imports. Must touch the sea.", "coast", 4, 3, 300, 0, 9, 6, 0, {}, {}},
	{"barracks", "Barracks", "Kill", "1 bread and 1 shell make 100 soldiers.", "", 3, 3, 380, 3, 4, 6, 9, {{8, 1}, {11, 1}}, {}},
	{"arsenal", "Arsenal", "Kill", "1 steel and 1 coal make 1 case of shells.", "", 3, 3, 380, 4, 10, 20, 4.4, {{6, 1}, {0, 1}}, {{11, 1}}},
	{"enrich", "Enrichment hall", "Kill", "3 pitchblende and 1 machine make 1 fuel rod.", "", 4, 3, 1500, 14, 12, 90, 12, {{5, 3}, {12, 1}}, {{15, 1}}},
	{"quiet", "Quiet Works", "Kill", "2 fuel rods, 2 steel and 2 machines make 1 warhead.", "", 4, 4, 4000, 30, 18, 120, 34, {{15, 2}, {6, 2}, {12, 2}}, {{16, 1}}},
	{"silo", "Silo", "Kill", "Holds three warheads from the store, pointed at someone.", "", 2, 2, 900, 12, 2, 8, 0, {}, {}},
	{"ministry", "The Ministry", "-", "Belts may also deliver here. Everything ends up in the national store.", "", 4, 4, 0, 0, 2, 4, 0, {}, {}},
	{"company", "Company", "-", "Someone’s idea.", "", 2, 2, 0, 0, 4, 6, 5, {}, {}}};
static const char* const Nats[][3] = {{"Karst", "Chancellor", "counts everything, trusts nothing, laughs once a year"}, {"the Lower Emirate of Pell", "Regent", "charming, bankrupt, always about to have the money"}, {"Ostermarch", "Marshal", "wants a war the way other people want a holiday"}, {"the Thirteen Islands", "Speaker", "polite, rich, sells to both sides"}, {"Vantry", "Queen", "aged eleven, very well briefed"}, {"the See of Last Things", "Deacon", "believes death belongs to God and you owe back-rent"}, {"Lower Brund", "Chairman", "has not been seen in public since the photograph"}, {"Mirrorland", "Prime Minister", "runs a country exactly like yours and is worried about you"}};
static const char* const Countries[] = {"Vesperland", "Requia", "Marrowmark", "Outer Noon", "Tollen", "Sombra", "Ossia", "Hearthend"};
static const char* const Women[] = {"Odile", "Ilse", "Marta", "Petra", "Vesna", "Hedy", "Nell", "Runa", "Sabine", "Tilda", "Ines", "Maud", "Greta", "Leontine", "Dagny", "Ottoline", "Adeline", "Brigid", "Amina", "Noor", "Ximena", "Zelda", "Pilar", "Wanda", "Esme", "Lucja", "Thandi", "Mirela", "Oona", "Saoirse", "Yelena", "Keiko", "Agnes", "Beatrix", "Clio", "Dora", "Elke", "Frieda", "Gilda", "Hanne", "Iris", "Jutta", "Katya", "Lotte", "Mabel", "Nadia", "Olga", "Perla", "Rosa", "Sigrid", "Tova", "Ursula"};
static const char* const Men[] = {"Tomas", "Anselm", "Lubin", "Casimir", "Dov", "Emeric", "Wendel", "Konrad", "Ivo", "Rafe", "Florian", "Stellan", "Kofi", "Anton", "Barnaby", "Egon", "Lazlo", "Hamid", "Piet", "Ruben", "Silas", "Tariq", "Ulf", "Viktor", "Zeno", "Aldous", "Benno", "Cyril", "Duarte", "Edgar", "Fenwick", "Gus", "Hollis", "Isak", "Jonas", "Kasimir", "Linus", "Magnus", "Nico", "Oskar", "Percy", "Quentin", "Rolf", "Sandor", "Theo"};
static const char* const Lasts[] = {"Marsh", "Vell", "Karr", "Ostrow", "Pike", "Halloran", "Quill", "Brandt", "Sorel", "Tamm", "Wick", "Ferro", "Lund", "Marrow", "Dray", "Penhale", "Rusk", "Sable", "Thorne", "Ullman", "Vane", "Yarrow", "Zoric", "Cobb", "Dunne", "Eck", "Fenn", "Grole", "Hask", "Ibarra", "Jessop", "Kettle", "Lomax", "Mbeki", "Nagel", "Orlo", "Prewitt", "Rook", "Stull", "Tibbet", "Udall", "Voss", "Wren"};
static const char* const Wants[] = {"a window that opens", "to be old, once", "their own cup", "someone to ask how they are and then wait", "to be left out of it", "a second pair of socks", "to finish one conversation", "the good chair", "to be buried somewhere flat", "a door", "forty minutes", "to be right once, in public", "their brother to write back", "a dog, or the memory of one", "to see the sea without working on it", "to stop hearing the belt", "an apology with a date on it", "soup"};
static const char* const Secrets[] = {"died for nine minutes in the spring and told nobody", "voted for the horse", "reads everybody’s post", "does not know what the factory makes", "has two families and is tired in both", "counts the stairs every time in case", "has never once been on the right train", "sold their vote for a lamp", "is owed eleven years of leave", "practises crying", "thinks the war is somewhere else", "is saving up to be somebody else", "keeps a tooth in a tin", "cannot read and signs everything", "invented the thing somebody else is rich from", "has met you before and is being polite"};
static const char* const Habits[] = {"talks to the kettle", "yawns when lied to", "hums the funeral one, but fast", "checks their own pulse", "apologises to doors", "laughs before the joke", "holds their breath under bridges", "folds everything twice", "never finishes a"};
static const char* const Skins[] = {"#c99a7c", "#b5825f", "#8f5f42", "#6b432e", "#d6ab8e", "#a87350", "#4e3122", "#c08c68"};
static const char* const Hairs[] = {"#1d1713", "#3a2a1c", "#5a3d22", "#77736c", "#a39c8d", "#2b1d18", "#6e3b20"};
static const FJob Jobs[] = {
	{"shell filler", "worker", "works", -400, -40, "step", "Everything runs 10% faster and 10% sorrier."},
	{"medic", "surgeon", "ward", 20, 90, "stroll", "Health mends faster."},
	{"magnate", "suit", "topbunk", 30000000000, 50000000000, "rail", "Money finds its own way home."},
	{"janitor", "janitor", "janitor", -900, -40, "step", "Sees what everyone else threw away."},
	{"baker", "baker", "bakery", 300, 1900, "stroll", "Farms, mills and bakeries run 30% faster."},
	{"soldier", "soldier", "front", 0, 60, "march", "The arsenal runs 40% faster."},
	{"colonel", "official", "table", 9000, 40000, "march", "The army fights 15% better."},
	{"clerk", "clerk", "audit", 4000, 12000, "slant", "Taxes bring in 25% more."},
	{"evader", "man", "shred", 0, 0, "slip", "Exports pay 20% more. Nobody asks."},
	{"founder", "man", "pitch", -60000, -20000, "leap", "Building costs 20% less."},
	{"owner", "tycoon", "owner", 2000000, 9000000, "rail", "All industry runs 20% faster. Workers like it less."},
	{"columnist", "lady", "news", 900, 9000, "leap", "People believe things 50% harder."},
	{"senator", "senator", "senate", 4000000, 30000000, "glide", "Six more Senate votes go your way."},
	{"politician", "suit", "rally", 20000000, 90000000, "glide", "Good news counts double. So does bad."},
	{"planner", "clerk", "plan", 2000, 5000, "slant", "Everything runs 10% faster and is 10% worse."},
	{"officer", "official", "silo", 2000, 6000, "step", "World tension falls while they are in charge."},
	{"censor", "clerk", "blot", 3000, 8000, "slant", "Everybody is a little calmer, and could not tell you why."},
	{"next of kin", "granny", "claim", 3, 90, "step", "Everyone fills things in properly."},
	{"percussionist", "suit", "note", 100, 900, "still", "One thing happens, at exactly the right moment."},
	{"winder", "janitor", "reel", -90, 400, "deep", "The clocks are nearly right."},
	{"surgeon", "surgeon", "ward", 20000, 60000, "stroll", "Health mends faster."},
	{"switchboard operator", "lady", "switchboard", 100, 900, "leap", "Foreign leaders warm to you faster."},
	{"train conductor", "official", "train", 400, 2000, "rail", "Belts run 25% faster."},
	{"miner", "worker", "mine", -200, 800, "deep", "Pits dig 30% faster."},
	{"hangman", "hooded", "gallows", 3000, 8000, "step", "Unrest falls. So does belief."},
	{"census taker", "clerk", "count", 1000, 3000, "slant", "Nobody goes missing."},
	{"lift attendant", "janitor", "lift", 50, 600, "deep", "You go down more slowly."},
	{"widow", "granny", "queue", 0, 636, "stroll", "The war is less popular."},
	{"widower", "elder", "", 0, 636, "stroll", "The war is less popular."},
	{"person in a queue", "woman", "queue", -90, 300, "step", "Everyone is a little more patient."},
	{"statue model", "man", "statue", 0, 90, "still", "Belief slowly rises. You cannot move."},
	{"farmer", "man", "", 50, 900, "step", ""},
	{"docker", "worker", "", -50, 700, "march", ""},
	{"stoker", "worker", "", -90, 500, "step", ""},
	{"seamstress", "workwoman", "", 20, 700, "slant", ""},
	{"teacher", "lady", "", 200, 2000, "stroll", ""},
	{"lamplighter", "man", "", 30, 500, "slant", ""},
	{"night priest", "hooded", "", 0, 9000, "slant", ""},
	{"nurse", "workwoman", "", 80, 900, "stroll", ""}};
static const FKey Keys[] = {{"money", "Treasury", 4000}, {"debt", "Debt", 5000}, {"infl", "Prices", 12}, {"pop", "People", 8000}, {"hunger", "Hunger", 25}, {"sleepless", "Exhaustion", 25}, {"unrest", "Unrest", 25}, {"health", "Health", 25}, {"belief", "Belief", 25}, {"tension", "World tension", 30}, {"army", "Soldiers", 4000}, {"wage", "Wages", 0.5}, {"shift", "Shift hours", 4}, {"draft", "Draft", 15}, {"press", "Press freedom", 40}, {"tax", "Income tax", 0.2}, {"tariff", "Tariff", 0.3}, {"workers", "Workers’ mood", 30}, {"owners", "Owners’ mood", 30}, {"officers", "Officers’ mood", 30}, {"faithful", "Faithful’s mood", 30}, {"writers", "Writers’ mood", 30}, {"lucid", "Nerve", 20}};
static const char* const Facs[][2] = {{"workers", "Workers"}, {"owners", "Owners"}, {"officers", "Officers"}, {"faithful", "Faithful"}, {"writers", "Writers"}};
