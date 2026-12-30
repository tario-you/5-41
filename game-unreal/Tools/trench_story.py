import os
D = 'Source/FiveFortyOne/'
class F:
    def __init__(s, f): s.p = D + f; s.s = open(s.p, encoding='utf-8').read()
    def sub(s, a, b, n=1):
        assert s.s.count(a) == n, (s.p, s.s.count(a), a[:110]); s.s = s.s.replace(a, b)
    def cut(s, a, b, new):
        assert s.s.count(a) == 1, (s.s.count(a), a[:90]); i = s.s.index(a); j = s.s.index(b, i + 1); s.s = s.s[:i] + new + s.s[j:]
    def out(s): t = s.p + '.new'; open(t, 'w', encoding='utf-8').write(s.s); os.chmod(t, os.stat(s.p).st_mode); os.replace(t, s.p); print('written', s.p)

# ================================================================ the crossing
f = F('FFFight.cpp')
f.sub('// Everything that happens to somebody happens when you get there', '''// one of yours, from where he is to there, on his own feet
static FFBeat Goes(AFFStage* S, AFFFigure* F, double X, double Z, double V, const TCHAR* Then)
{
	const double AX = F->X, AZ = F->Z; F->bHold = true; F->Set(TEXT("charge"), 9); co_await S->C.Tween(FMath::Max(.2f, float(FVector2D(X - AX, Z - AZ).Size() / V)), [S, F, AX, AZ, X, Z](float K) { if (!F->bAlive) return; F->X = FMath::Lerp(AX, X, double(K)); F->Z = FMath::Lerp(AZ, Z, double(K)); F->Y = S->Ground(F->X, F->Z); if (K < .97f) F->Face(X, Z); }, false); if (F->bAlive) F->Set(Then, 8);
}

// somebody in the works is still at it: two shots at you as you come in out of the light, and then he is gone, out of the back. So you have your rifle up when the next one comes out of the smoke (his words, 12-28, 1:06 PM: "why do i shoot the construction worker")
FFBeat FFStillThere(AFFStage* S, TSharedRef<bool> bGone)
{
	FFFBrawl* B = S->Br.Get(); AFFHero& M = *S->Me; if (!B || S->Again) { *bGone = true; co_return; } AFFFigure* F = S->Fig(TEXT("enemy_Military_Male_05"), -6.1, OZ - 13.8, 0, TEXT("aim"), true); F->Y = 0; AFFHerd::Dye(F->Body, FLinearColor(.29f, .345f, .42f)); { TUniquePtr<FFFoe> E = MakeUnique<FFFoe>(); E->F = F; S->Foes.Add(MoveTemp(E)); } FFFoe* Q = S->Foes.Last().Get();
	co_await S->C.Until([S] { return S->Me->Z < OZ - .8; }); const int32 Smokes = S->Every([S](float Dt) { if (S->Chance(Dt * 9)) S->Smoke(FFSpace::P(-7.4 + S->Rnd(-1.4f, .8f), S->Rnd(.3f, 1.5f), OZ - 10.6 + S->Rnd(-1.3f, .8f)), 42, .30f, FLinearColor(.10f, .088f, .074f), 4.5f); });
	co_await S->C.Sleep(.45f); for (int32 n = 0; n < 2 && !Q->bDead; n++)
	{
		F->Face(M.X, M.Z); F->Once(TEXT("MM_Rifle_Fire"), 1); S->Flash(FFSpace::P(F->X, 1.5, F->Z + .9), FLinearColor(1, .62f, .24f), 900, 1400, .07f); S->Sfx(TEXT("shot"), 1, B->Pan(F->X, F->Z)); S->Sfx(TEXT("snap"), .9f, B->Pan(F->X, F->Z)); B->Shoot(F->X, 0, F->Z, M.X + (n ? .34 : -.62), M.Y + M.Eye - .05, M.Z, .002f, true, 0); M.Shake = FMath::Max(M.Shake, .5f); S->Bits(FFSpace::P(M.X + (n ? .9 : -1.1), 1.7, M.Z + .7), 9, 2, 2, false); if (!n) S->Goal(TEXT("Somebody in here is shooting at you.")); co_await S->C.UntilOr([Q] { return Q->bDead; }, n ? .9f : 1.5f);
	}
	if (!Q->bDead) { Q->bDead = true; C_Steps(S, F); co_await Goes(S, F, 3.4, OZ - 17.5, 5.2, TEXT("charge")); F->Show(false); } S->After(9, [S, Smokes] { S->Stop(Smokes); }); *bGone = true;
}
void FFEnough(AFFStage* S) { if (S->Br) S->Br->bOver = true; } // from here on it is not a fight

// Everything that happens to somebody happens when you get there''')
f.sub('C_Steps(S, F); ', 'for (int32 i = 0; i < 7; i++) S->Sfx(TEXT("step_hard"), .8f - i * .1f, .4f, i * .21f); ')
f.cut('{ static const FVector2D Flank[] =', 'const double Z0 = M.Z; auto Skip', '')
f.sub('B->Begin(); if (FParse::Param', 'B->Begin(); if (M.bRobot || M.bHands) for (const FVector2D& Q : {FVector2D(-2.6, -8.2), FVector2D(-3.4, -17), FVector2D(-3.6, -29.6), FVector2D(-2.9, -40.6), FVector2D(1.8, -46.5), FVector2D(2.6, -51.6), FVector2D(-4.6, -58.7), FVector2D(-5.2, -72.6), FVector2D(-1, -80), FVector2D(-2.4, -88), FVector2D(-3.0, -93)}) if (Q.Y < M.Z - 1) Route.Add(Q); if (FParse::Param')
f.sub('Goal(TEXT("Find a gun."), TEXT("Everyone else was given one.")); After(1.6f, [this] { if (Me->Z > -91) bGuns = true; });', 'Goal(TEXT("Find a gun."), TEXT("When theirs starts, be in a hole. When it stops, run.")); if (Me->Z > -91) bGuns = true;')
f.sub('co_await There(-3.4, 3); if (B->Up(CORIN))', 'co_await There(-1.2, 1.2f); if (B->Up(CORIN))')
f.cut('		C.Run([](AFFStage* S, FFFBrawl* B) -> FFBeat { co_await S->C.Sleep(1.6f); if (B->Up(MILO))', '	}\n	if (!Skip(-29.5))', '')
f.sub('Sq[PAVO]->Ox = 2.2f; Sq[PAVO]->Oz = -2.6f; ', '')
f.sub('Want = 0; Sq[MILO]->Ox = -2.1f; Sq[MILO]->Oz = -2.2f;', 'Want = 0;')
f.sub('AFFFigure* Br_ = Sq[BRAM]; co_await C.Until([this] { return Me->Z < -80; });', 'AFFFigure* Br_ = Sq[BRAM]; C.Run(Goes(this, Br_, .4, -86.8, 4.6, TEXT("stagger"))); co_await C.Until([this] { return Me->Z < -80; });')
f.cut('		K->bCalm = true; B->bHold = true; const auto Gap =', '	}\n	else if (!bBram)', '''		// he got there before you, and has stopped on top of the bags to tell you so
		K->bCalm = true; if (B->Z < -78) co_await Goes(this, B, -1.3, -95.2, 4.8, TEXT("stagger")); else { B->bHold = true; B->At(-1.3, Ground(-1.3, -95.2), -95.2, 0); B->Set(TEXT("stagger"), 9); } B->LookAt = [this] { return Me->EyeAt(); }; B->bLook = true; const int32 By = Every([this, B](float Dt) { if (B->bAlive) B->Face(Me->X, Me->Z, Dt); }); co_await C.UntilOr([K, B] { return !B->bAlive || K->Far(B->X, B->Z) < 5.5 || S_Past(K); }, 14);
		if (B->bAlive) { const double X = B->X, Z = B->Z; B->Drop(); Blood(FFSpace::P(X, B->Y + 1.2, Z), FVector(0, .6, .2), 30); Sfx(TEXT("shot_far")); if (M.bRobot) M.Look(FFSpace::P(X, B->Y + 1.45, Z)); C.Run(Say(TEXT("Bram"), TEXT("We made it. We actually— have you got something on your…"), 3, B)); co_await C.UntilOr([K, B] { return !B->bAlive || K->Far(B->X, B->Z) > 8; }, 8.2f); Shut(TEXT("Bram")); /* leave him behind and he does not get to finish */ if (B->bAlive) Kill(B, TEXT("shot")); Hush(TEXT("murmur")); co_await C.Sleep(.6f); } Stop(By);
''')
f.sub('S_Past(K)', 'K->S.Me->Z < -97.9')
f.sub('for (AFFFigure* F : Gunners) if (F->bAlive) { F->Die(); F->Y = -1.8; }', 'for (AFFFigure* F : Gunners) if (F->bAlive) { Boom(F->X, -97.3, .7f, false); F->Die(); F->Y = -1.8; } /* somebody got a bomb that far */')
f.sub('Goal(Again ? TEXT("You know where he is.") : TEXT("Get into their trench."));', 'Goal(Again ? TEXT("You know where he is.") : TEXT("Get into their trench."), Again ? FString() : FString(TEXT("Some of them are still in it.")));')
f.sub('co_await C.Until([K] { return !K->bDown; }); if (!K->Works_())', 'if (!Again) { Goal(TEXT("Clear the trench.")); co_await C.UntilOr([this, K] { if (Me->Z < -100.9) return true; for (int32 I : K->Stay) if (I >= 0 && !Theirs->Men[I].bDead) return false; return true; }, 26); } co_await C.Until([K] { return !K->bDown; }); if (!K->Works_())')
f.sub('TEXT("The way up is on your left, by the lamp. You are the only one left to do it.")', 'TEXT("That is where the shells come from. The way up is on your left, by the lamp.")')
f.out()

# ================================================================ the camp, our trench, the ladder
g = F('FFOpening.cpp')
g.sub('void AFFStage::BuildCamp()\n{\n', '''// the planks that lay across our trench are gone: nobody runs over it, everybody goes down into it (12-28)
static void Unbridge(UWorld* World)
{
	int32 N = 0; const FBox Over(FFSpace::P(-2.6, .02, -.7), FFSpace::P(2.6, .5, 3.3)); for (TActorIterator<AActor> A(World); A; ++A)
	{
		TInlineComponentArray<UStaticMeshComponent*> L(*A); for (UStaticMeshComponent* Q : L)
		{
			if (!Q->GetStaticMesh()) continue; const FString Nm = Q->GetStaticMesh()->GetName(); if (!Nm.StartsWith(TEXT("plank")) && !Nm.StartsWith(TEXT("beam"))) continue; const FBox B = Q->GetStaticMesh()->GetBoundingBox(); UInstancedStaticMeshComponent* I = ::Cast<UInstancedStaticMeshComponent>(Q); if (!I) { if (Over.IsInside(B.TransformBy(Q->GetComponentTransform()).GetCenter())) { Q->SetVisibility(false); N++; } continue; }
			TArray<int32> Out; for (int32 K = 0; K < I->GetInstanceCount(); K++) { FTransform X; if (I->GetInstanceTransform(K, X, true)) { const FBox W = B.TransformBy(X); if (Over.IsInside(W.GetCenter()) && W.GetExtent().Z < 30) Out.Add(K); } } if (Out.Num()) { N += Out.Num(); I->RemoveInstances(Out); }
		}
	}
	UE_LOG(LogTemp, Display, TEXT("541| %d planks taken off our trench"), N);
}

void AFFStage::BuildCamp()
{
	Unbridge(GetWorld()); Me->Walls.Add(FVector4f(-46, 46, -.05f, .25f)); Me->WallTop.Add(0); Me->Walls.Add(FVector4f(-46, 46, 2.4f, 2.8f)); Me->WallTop.Add(0); // its two sides, once you are down there
	{ const FVector A = FFSpace::P(-2.44, .24, -.42); Put(TEXT("oillamp"), A, FRotator(0, 70, 0), .5f); UPointLightComponent* L = NewObject<UPointLightComponent>(this); L->SetupAttachment(RootComponent); L->SetMobility(EComponentMobility::Movable); L->SetIntensityUnits(ELightUnits::Candelas); L->SetLightColor(FLinearColor(1, .50f, .17f)); L->SetIntensity(16); L->SetAttenuationRadius(520); L->SetSourceRadius(2); L->RegisterComponent(); L->SetWorldLocation(A + FVector(0, 30, 26)); } // at the head of the ladder
''')
g.sub('const int32 K = Q.I % 50; Q.X = K < 31 ? Q.Lx * 4.1 : Q.Lx * 14;', 'const int32 K = Q.I % 50; if (Q.Z < 3) { Q.bHid = true; continue; } Q.X = K < 31 ? Q.Lx * 4.1 : Q.Lx * 14;')
g.sub('if (Q.I < 260 && From > -88)', 'if (Q.I < 64 && From > -88)')
# the run
g.cut('	Every([this](float Dt) { AFFHero& M = *Me; if (M.Z < -91.5 || !bCharge)', '	// the washing\n', '''	Going = Skip(2.5) ? 3 : 0; if (Going) bMeet = true; Every([this](float Dt) { AFFHero& M = *Me; if (M.Z < -91.5 || !bCharge) { M.Carry = 0; if (M.Z < -91.5 && M.Z > -96) { M.X0 = -26; M.X1 = 26; M.Z0 = OZ - 8.9; M.Z1 = 2.3f; } return; } const double Z = M.Z; const float B = Going >= 3 ? 26 : Z > 3 ? 4.5f : 8.6f; M.bBounds = true; M.X0 = -B; M.X1 = B; M.Z0 = -400; M.Z1 = Going >= 3 ? -.42f : 400; const float V = FMath::Sqrt(M.VX * M.VX + M.VZ * M.VZ); M.Fov = Damp(M.Fov, V > 5 ? 77 : 72, 3, Dt); if (V > 5 && (Pant -= Dt) < 0) { Pant = .74f; Sfx(TEXT("pant"), .35f); }
		// the crowd takes you along as far as the edge of our trench, and in. After that it is up to you
		M.Carry = (Want < 50 || Going ? 0 : Z > 44 ? 3.0f : Z > 12 ? 2.5f : Z > 2.5 ? 2.7f : 0) * Push; });
	// shoved
	static const double Way[] = {2.6, -1.9, -3.4, 3.6, -2.7, 1.9, 3.1}; for (int32 i = 0; i < 7; i++) { AFFFigure* F = Sq[i]; const bool bLong = i == CORIN || i == JORY || i == PAVO || i == MILO; const double X = M.X * (Going ? 1 : 0) + Way[i] * (Going ? 2 : 1), Z = M.Z - (Going ? 6 + i : bLong ? 10 + i : 4.5 + i * .5); F->Show(true); F->bHold = false; F->At(X, Ground(X, Z), Z, PI); F->Set(TEXT("charge"), 20); } bCharge = true; Sfx(TEXT("shove"), 1.2f, .5f); Sfx(TEXT("gasp"), .6f); M.bRun = false; M.bSeated = false; M.bOn = true; M.VX = -2.6f; M.VZ = -2; M.Shake = .5f; if (M.bRobot || M.bHands) { Route.Reset(); for (const FVector2D& Q : {FVector2D(0, 52), FVector2D(.4, 38), FVector2D(-.6, 24), FVector2D(0, 10), FVector2D(-.8, 1.4)}) if (Q.Y < M.Z - 1) Route.Add(Q); } if (!Again) Goal(TEXT("Run with the others.")); if (Again) Goal(TEXT("Bram."), TEXT("He gets as far as the wire. He turns round to say something.")); else { Call(TEXT("Somebody"), TEXT("Mind out!"), 1); } if (!Again) After(1.1f, [this] { C.Run(Card(TEXT("Somewhere, some morning or other"), Name, TEXT("22. Soldier. ₥900 behind on a rifle."), 3.6f)); });
	if (!Skip(TZ - 7.5)) C.Run([](AFFStage* S) -> FFBeat { co_await S->C.Until([S] { return S->Me->Z < TZ - 3; }); co_await S->Say(TEXT("You"), TEXT("Which way is it?")); co_await S->Say(TEXT("Bram"), TEXT("Everyone’s going!"), 0, S->Sq[BRAM]); }(this)); // beside the running: the washing does not wait for anybody to finish. He says it once (12-28: "repeatedly says this way this way")
''')
g.cut('	// over the top\n	co_await C.Until([this] { return Me->Z < 5; });', '}\n', '''	co_await C.Until([this] { return Me->Z < 5; }); Sfx(TEXT("roar")); Loop(TEXT("guns"), .8f); Loop(TEXT("wind"), .35f); bShelling = true; if (Skip(2.5)) co_return;
	// ---- down in our own trench, with everybody else, waiting to be told ----
	co_await C.Until([this] { return Me->Z < 2.5; }); Going = 1; Hush(TEXT("feet")); Goal(FString()); Route.Reset(); co_await C.UntilOr([this] { return Me->Y < -1.8; }, 2); Sfx(TEXT("thud"), .8f); Sfx(TEXT("gasp"), .5f); M.Shake = .5f; M.Speed = 3.0f; if (M.bRobot || M.bHands) Route = {FVector2D(-1.9, 1.55)}; Goal(TEXT("Wait for the whistle."), TEXT("This trench is ours. Theirs is a hundred metres that way."));
	auto Near = [this](double Off) { const double X = Me->X + Off; Boom(X, -4.6, .75f, false); for (int32 i = 0; i < 5; i++) Bits(FFSpace::P(Me->X + Rnd(-1.6f, 1.6f), .35, Rnd(0, .4f)), 5, .6f, .7f, false); Me->Shake = FMath::Max(Me->Shake, .6f); }; // and some of it comes down on you
	co_await C.Sleep(1.5f); Near(3.5); co_await C.Sleep(.5f); co_await Say(TEXT("Milo"), TEXT("They’re coming at us!"), 1.3f, Sq[MILO]); co_await Say(TEXT("Teodor"), TEXT("They’re not coming. They’re going!"), 1.7f, Sq[TEODOR]); co_await C.Sleep(.6f); Near(-5.5); co_await C.Sleep(1.1f);
	// ---- the whistle ----
	Sfx(TEXT("whistle"), 1.1f); Sfx(TEXT("whistle"), .5f, -.7f, .25f); Sfx(TEXT("roar"), .8f, 0, .5f); Going = 2; bMeet = bGuns = true; Goal(TEXT("Up the ladder."), TEXT("It is by the lamp.")); After(.4f, [this] { Call(TEXT("Corin"), TEXT("That’s us!"), 1.2f, Sq[CORIN]); });
	C.Run([](AFFStage* S, AFFFigure* F) -> FFBeat { F->bHold = true; co_await S->C.Sleep(.7f); const double AX = F->X, AZ = F->Z; F->Set(TEXT("charge"), 9); F->Face(-2.98, -6); co_await S->C.Tween(1.6f, [S, F, AX, AZ](float K) { F->X = FMath::Lerp(AX, -2.98, double(Cl(K * 4))); F->Z = K < .55f ? FMath::Lerp(AZ, .56, double(Cl(K * 4))) : FMath::Lerp(.56, -1.0, double((K - .55f) / .45f)); F->Y = FMath::Lerp(FFLand::Floor0, S->Ground(-2.98, -1), double(Cl(K * 1.45f))); }, false); co_await S->C.Tween(.9f, [S, F](float K) { F->X = FMath::Lerp(-2.98, -1.5, double(K)); F->Z = FMath::Lerp(-1.0, -4.3, double(K)); F->Y = S->Ground(F->X, F->Z); }, false); F->Set(TEXT("orate"), 7); F->LookAt = [S] { return S->Me->EyeAt(); }; F->bLook = true; for (; F->bAlive && S->Me->Z > -9;) { F->Face(-2.98, -.8, .02f); co_await S->C.Sleep(.02f); } }(this, Sq[CORIN]));
	TSharedRef<bool> bUp = MakeShared<bool>(false); const int32 It = M.Item([] { return FFSpace::P(-2.98, -.55, .5); }, [] { return FString(TEXT("Climb")); }, [bUp] { *bUp = true; }, 2.3f, .22f), At_ = Every([this, bUp](float) { if (Me->bOn && FMath::Abs(Me->X + 2.98) < .6 && Me->Z < 1.3 && (Me->Key(TEXT("W")) || Me->Key(TEXT("Up")) || Me->bRobot) && FMath::Cos(Me->Yaw) > .4) *bUp = true; }); if (M.bRobot || M.bHands) After(1.8f, [this] { Route = {FVector2D(-2.98, 1.5), FVector2D(-2.98, .8)}; });
	co_await C.Until([bUp] { return *bUp; }); M.Forget(It); Stop(At_); Route.Reset(); M.bOn = false; M.bSeated = true; M.VX = M.VZ = 0; Goal(FString()); Turn(FFSpace::P(-2.98, .9, -4), .35f); { const double AX = M.X, AY = M.Y, AZ = M.Z; co_await C.Tween(.3f, [this, AX, AY, AZ](float K) { Me->X = FMath::Lerp(AX, -2.98, double(K)); Me->Y = FMath::Lerp(AY, FFLand::Floor0, double(K)); Me->Z = FMath::Lerp(AZ, 1.02, double(K)); }); }
	for (int32 i = 0; i < 4; i++) { const int32 H = i % 2; const float Sd = H ? 1 : -1; const double AY = M.Y, AZ = M.Z; Sfx(TEXT("step_hard"), .5f); if (i % 2) Sfx(TEXT("pant"), .3f); co_await C.Tween(.31f, [this, H, Sd, AY, AZ](float K) { Grip(H, FVector(41, 15 * Sd, 13 - 34 * K), FVector(.8, 0, .6), FVector(.5, 0, -.8), .85f, true, 22); Me->Y = AY + .49 * K; Me->Z = AZ - .10 * K; Me->Tilt = Sd * .035f * FMath::Sin(K * PI); }); }
	{ const double AY = M.Y, AZ = M.Z, BY = Ground(-2.98, -.8); Sfx(TEXT("gasp"), .5f); co_await C.Tween(.5f, [this, AY, AZ, BY](float K) { Me->Y = FMath::Lerp(AY, BY, double(Cl(K * 1.4f))); Me->Z = FMath::Lerp(AZ, -.8, double(K)); Me->WantPitch = -.03f * K; }); } Ungrip(); M.Hands = 0; M.Tilt = 0; M.bSeated = false; M.bOn = true; M.Speed = 4.0f; Going = 3;
''')
# ---- the works
g.sub('co_await C.Until([this] { return Me->Z < OZ - 3.4 && FVector2D(Me->X + 11.7, Me->Z - OZ + 9).Size() < 5.4; }); V->Show(true); V->Y = 0; V->Ry = -HALF_PI;', 'TSharedRef<bool> bGone = MakeShared<bool>(false); C.Run(FFStillThere(this, bGone)); co_await C.Until([this, bGone] { return *bGone && Me->Z < OZ - 3.4 && FVector2D(Me->X + 11.7, Me->Z - OZ + 9).Size() < 5.4; }); FFEnough(this); if (!Again) { Goal(FString()); V->Set(TEXT("run"), 20); V->X = -6.4; } V->Show(true); V->Y = 0; V->Ry = -HALF_PI;')
g.sub('const int32 Walks = Every([this, V, St](float Dt) { if (V->X > -11.6) { V->X -= 1.9 * Dt; if ((*St += Dt) > .5f)', 'const double Vv = Again ? 1.9 : 4.7; const float Pc = Again ? .5f : .24f; const int32 Walks = Every([this, V, St, Vv, Pc](float Dt) { if (V->X > -11.6) { V->X -= Vv * Dt; if ((*St += Dt) > Pc)')
g.sub('if (!*bShot) { M.Shake = .5f; Sfx(TEXT("shove"), .8f); } } /* it is your finger. If you will not, somebody runs into the back of you */', 'if (!*bShot) { M.Shake = .4f; Sfx(TEXT("gasp"), .8f); } } /* it is your finger. If you will not, it does it without you */')
g.sub('	if (Again) { Stop(Tick0); co_await Regardless(V, Ck); co_return; }\n', '	if (Again) { Stop(Tick0); co_await Regardless(V, Ck); co_return; }\n	After(1.2f, [this] { C.Run(Say(TEXT(""), TEXT("He hasn’t got a rifle."), 2.2f)); });\n')
g.sub('// ---- the man with something in his hand ----\n', '// ---- the man with something in his hand ----\nFFBeat FFStillThere(AFFStage* S, TSharedRef<bool> bGone); void FFEnough(AFFStage* S); // FFFight.cpp\n')
g.out()
