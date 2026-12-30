// FFSeven.inl : the first life and the last of the seven (FFLives.h, movie/short/story.md). Part of FFPost.cpp. They are the movie's own scenes: what his hands do is played (Asks in FFShort.inl), what he sees is filmed (FFFilm.h).

// one scene is over: nothing of it stays on the tables
static TMap<TWeakObjectPtr<UMeshComponent>, bool> Kept0; // what belongs to the table itself, and whether it is seen
static void Keeps(AFFStage* S) { Kept0.Reset(); TInlineComponentArray<UMeshComponent*> All; S->GetComponents(All); for (UMeshComponent* L : All) Kept0.Add(L, L->GetVisibleFlag()); }
static void Clears(AFFStage* S)
{
	TInlineComponentArray<UMeshComponent*> All; S->GetComponents(All); for (UMeshComponent* L : All) { const bool* b = Kept0.Find(L); L->SetVisibility(b && *b, false); } /* whatever a scene has made. Before, only what was in Keep: the wool went, the cards stayed, and those of the days before lay over f2, e4 and a4 (12-29, 9:24 PM) */ FPost& P = *Ps; P.bHand = false; P.bPen = false; P.bHolds = false; P.Carry = -1; P.bAsks = true; S->Ungrip();
	for (FSideOf& D : P.D) { SetUp(D); /* (the board not with all that hangs on it: two lumps of sugar out of an older story came up with it, 12-29, 9:33 PM) */ AllStand(D); D.Came->SetVisibility(false); D.Pen->SetVisibility(false); D.Sun->SetIntensity(0); } P.D[0].Lamp->SetIntensity(Desk0() ? 1.9f : .62f); S->W->Black = 0; S->W->White = 0;
}
static FFBeat Scene(AFFStage* S, const TCHAR* N) { Clears(S); UE_LOG(LogTemp, Display, TEXT("541| scene %s"), N); if (FCString::Strcmp(N, TEXT("s22"))) S->Loop(TEXT("room"), .3f); /* s22: after the shell there is nothing at all to be heard */ const FFFHears Mu(S, FString(N) + TEXT("-music")); co_await ShotDo(S, N); S->Hush(); }
static void BuildNight0(AFFStage* S) { Life0 = TEXT("Night"); S->BuildBoard(); Keeps(S); }
static void BuildDesk0(AFFStage* S) { Life0 = TEXT("Desk"); S->BuildBoard(); Keeps(S); }

// 1. The dugout. He reads, plays, loves, counts, burns, and writes the square himself
static FFBeat LiveNight0(AFFStage* S)
{
	co_await FFWakes(S, .6f); co_await FFFilm(S, TEXT("s01+s02+s03+s04")); co_await Scene(S, TEXT("s05")); co_await FFFilm(S, TEXT("s06")); co_await Scene(S, TEXT("s07")); co_await FFFilm(S, TEXT("s08")); co_await Scene(S, TEXT("s09")); co_await FFFilm(S, TEXT("s10")); co_await Scene(S, TEXT("s11")); co_await Scene(S, TEXT("s12"));
	co_await FFFilm(S, TEXT("s13")); co_await Scene(S, TEXT("s14")); co_await FFFilm(S, TEXT("s15")); co_await Scene(S, TEXT("s16")); co_await FFFilm(S, TEXT("s17+s18+s19+s20+s21")); co_await Scene(S, TEXT("s22")); co_await FFFilm(S, TEXT("s23+a1+a2+a3")); co_await FFDies(S);
}

// 7. The last game. He may play whatever he likes. A move over the river takes the telephone off its hook: somewhere a window goes dark, and it is the first evening again. Every quiet move makes the bell ring longer: it wants a square. One move has none
static bool Castles(const FPos& B, int32 Side, bool bStill) { const int32 R = Side > 0 ? 0 : 56; return bStill && B.S[R + 4] == Side * 6 && B.S[R + 7] == Side * 4 && !B.S[R + 5] && !B.S[R + 6] && !InCheck(B, Side) && !Hit(B, R + 5, -Side) && !Hit(B, R + 6, -Side); }
static FMv Quiet(const FPos& B, bool bStill) // what she answers: always on her own side of the river
{
	if (Castles(B, -1, bStill)) return {60, 62}; FMvs L; Legal(B, -1, L); for (const FMv& W : {FMv{52, 36}, FMv{62, 45}, FMv{61, 52}, FMv{52, 44}, FMv{54, 46}, FMv{61, 54}, FMv{51, 43}, FMv{57, 42}, FMv{58, 51}, FMv{55, 47}, FMv{48, 40}, FMv{49, 41}}) for (const FMv& V : L) if (V.F == W.F && V.T == W.T && !Hit(Made(B, V), V.T, 1)) return V;
	for (const FMv& V : L) if (V.T >= 32 && !B.S[V.T]) return V; return L.Num() ? L[0] : FMv();
}
static FFBeat LastGame(AFFStage* S)
{
	FPost& P = *Ps; FSideOf& D = P.D[0]; const FEye E0{-.04, 1.16, .42, .02, .77, .01, 33}; int32 Dark = 0; const FFFHears Mu(S, TEXT("d4-music"));
	for (;;)
	{
		Clears(S); S->Loop(TEXT("room"), .3f); S->Loop(TEXT("kettle"), .4f); Cuts(S, 0, E0); P.bAsks = false; FPos B; static const int32 Row[] = {4, 2, 3, 5, 6, 3, 2, 4}; for (int32 f = 0; f < 8; f++) { B.S[f] = Row[f]; B.S[8 + f] = 1; B.S[48 + f] = -1; B.S[56 + f] = -Row[f]; } bool bHis = true, bHers = true, bOver = false; int32 Still = 0; const float Cd = D.Lamp->Intensity;
		while (!bOver)
		{
			FMvs L; Legal(B, 1, L); const bool bO = Castles(B, 1, bHis); if (bO) L.Add({4, 6}); int32 F = -1, To = -1;
			for (;;) // takes one up, and may put it back
			{
				TArray<int32> Fr; for (const FMv& V : L) Fr.AddUnique(V.F); TArray<FVector> At; for (int32 q : Fr) At.Add(Neck(0, q)); if (S->Me->bRobot) { static const int32 Way[] = {12, 6, 5, 4}; const int32 w = Way[FMath::Min(Still, 3)]; if (Fr.Contains(w)) { Fr = {w}; At = {Neck(0, w)}; } } int32 k = 0; co_await Asks(S, 0, At, {}, 2.6, &k); F = Fr[k]; const int32 I = D.On(F); co_await Takes(S, 0, I, .75f); const double Up = D.Men[I].Kind == 1 ? 1.7 : 2.6; co_await S->C.Sleep(Goto(World(0, F, Up + 3), .9f, 0) * .7f);
				TArray<int32> Go; for (const FMv& V : L) if (V.F == F) Go.Add(V.T); if (S->Me->bRobot) { static const int32 Way[] = {28, 21, 12, 6}; const int32 w = Way[FMath::Min(Still, 3)]; if (Go.Contains(w)) Go = {w}; } else Go.Add(F); TArray<FVector> On; for (int32 q : Go) On.Add(World(0, q, .3)); co_await Asks(S, 0, On, {}, Up + 2.6, &k); To = Go[k]; if (To != F) break;
				co_await S->C.Sleep(Goto(World(0, F, Up), .9f, 0) + .05f); P.Carry = -1; P.H.Drop(); Stand(D.Men[I]); S->Sfx(TEXT("l1_desk_peg"), .4f); co_await S->C.Sleep(.15f);
			}
			const int32 I = D.On(F); const double Up = D.Men[I].Kind == 1 ? 1.7 : 2.6; if (const int32 G = D.On(To); G >= 0) { Aside(D, D.Men[G]); S->C.Run(Goes(S, 0, G, .5f)); } co_await S->C.Sleep(Goto(World(0, To, Up), .9f, .6f) + .04f); S->Sfx(TEXT("l1_desk_peg"), .7f); co_await S->C.Sleep(.08f); P.Carry = -1; P.H.Drop(); D.Men[I].Sq = To; D.Men[I].At = Field(To); Stand(D.Men[I]); if (F == 4 || F == 7) bHis = false; const bool bRings = bO && F == 4 && To == 6; B = Made(B, {int8(F), int8(To)}); UE_LOG(LogTemp, Display, TEXT("541| the last game: %c%d to %c%d"), 'a' + (F & 7), (F >> 3) + 1, 'a' + (To & 7), (To >> 3) + 1);
			if (bRings) { co_await S->C.Sleep(.12f); co_await Moves(S, 0, {7, 5}, .8f); bOver = true; S->Hush(TEXT("ring")); co_await S->C.Sleep(.8f); co_return; }
			if (To >= 32) // over the river
			{
				S->Hush(TEXT("ring")); S->Sfx(TEXT("l7_lifted_by_itself"), .6f); S->C.Run(Goes0(S)); co_await S->C.Sleep(1.4f); S->Sfx(TEXT("l1_gun_far"), .5f); S->Me->Shake = .25f; S->Go(1.6f, [&D, Cd](float Q) { D.Lamp->SetIntensity(Cd * (1 - .75f * FMath::Sin(Q * PI))); }); co_await S->C.Sleep(1.5f); if (!Dark++) co_await FFFilm(S, TEXT("s21")); S->Go(.8f, [S](float Q) { S->W->Black = Q; }); co_await S->C.Sleep(1.1f); S->W->Black = 0; bOver = true; break;
			}
			Still++; S->Sfx(*FString::Printf(TEXT("bell_l7_%d"), FMath::Min(Still, 8)), FMath::Min(.95f, .28f * FMath::Pow(1.5f, Still - 1.f))); co_await S->C.Sleep(.35f); const FMv A = Quiet(B, bHers); if (A.F < 0) { bOver = true; break; } const bool bShe = A.F == 60 && A.T == 62 && FMath::Abs(B.S[60]) == 6; if (A.F == 60 || A.F == 63) bHers = false; B = Made(B, A); co_await Moves(S, 0, A, .62f); if (bShe) { B = Made(B, {63, 61}); co_await Moves(S, 0, {63, 61}, .62f); }
		}
	}
}
static FFBeat LiveDesk0(AFFStage* S)
{
	co_await FFWakes(S, 1.2f); co_await FFFilm(S, TEXT("p2+d1+d2")); co_await Scene(S, TEXT("d3")); co_await LastGame(S); co_await Scene(S, TEXT("d5")); co_await FFFilm(S, TEXT("x4+d6+o1+o2+e1+e2"), false); S->W->Black = 1; UE_LOG(LogTemp, Display, TEXT("541| 5:42")); co_await S->C.Sleep(3); S->Leave();
}
static const FFLifeIs Night0_(TEXT("Night"), TEXT("Night"), nullptr, &BuildNight0, &LiveNight0), Desk0_(TEXT("Desk"), TEXT("Night"), nullptr, &BuildDesk0, &LiveDesk0);
