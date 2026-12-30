# the small changes the trench war needs, each asserted (12-28)
import os, sys
D = 'Source/FiveFortyOne/'
def sub(f, *pairs):
    p = D + f; s = open(p, encoding='utf-8').read()
    for a, b in pairs:
        assert s.count(a) == 1, (f, s.count(a), a[:90]); s = s.replace(a, b)
    t = p + '.new'; open(t, 'w', encoding='utf-8').write(s); os.chmod(t, os.stat(p).st_mode); os.replace(t, p); print('changed', f, len(pairs))
sub('FFLand.h',
 ('	// from the tents, over the boards, across, and down into theirs\n	inline double Leap(double Z) { const double K = Clamp((3.15 - Z) / 3.77); return Lerp(.25, .12, K) + FMath::Sin(UE_DOUBLE_PI * K) * .85; }\n', '	// from the tents, down into our own trench (field.py cut0: 2.10 deep, boards on its floor), up and across, and down into theirs\n	static constexpr double Floor0 = -1.97;\n'),
 ('		if (Z > 3.15) return Camp(X, Z) + (Z < 61', '		if (Z > 2.56) return Camp(X, Z) + (Z < 61'),
 ('		if (Z > -.62) return FMath::Abs(X) < 2.1 ? .275 : Leap(Z);\n', '		if (Z > .10) return Floor0;\n'))
sub('FFHero.h', ('bTold = false, bSkips = false;', 'bTold = false, bSkips = false, bDuck = false; /* he gets his head down by himself: standing still in a hole */'))
sub('FFHero.cpp', ('(Key(TEXT("C")) || Key(TEXT("LeftControl"))) ? 1 : 0, 11, Dt);', '(bDuck || Key(TEXT("C")) || Key(TEXT("LeftControl"))) ? 1 : 0, 11, Dt);'))
sub('FFStage.h', ('bTalked = false, bLying = true;', 'bTalked = false, bLying = true; int32 Going = 0; /* 0 the camp, 1 down in our trench, 2 the whistle has gone, 3 over the top */'))
sub('FFHerd.h',
 ('int32 Gait = -1; };', 'int32 Gait = -1; double Tx = 0, Tz = 0; bool bWaits = false; };'),
 ('	void Lay(FMan& M, double X, double Z); // was here already, and dead', '	void Wait(FMan& M); // stands there with it at his side\n	void Lay(FMan& M, double X, double Z); // was here already, and dead'),
 ('TArray<int32> Aims; TArray<float> Veers;', 'TArray<int32> Aims, Idles; TArray<float> Veers;'))
sub('FFHerd.cpp',
 ('	if (M.bStands == bAim || M.bDead || M.bHid) return; M.bStands = bAim;', '	if ((M.bStands == bAim && !M.bWaits) || M.bDead || M.bHid) return; M.bStands = bAim; M.bWaits = false;'),
 ('void AFFHerd::Grasp(FMan& M)\n', 'void AFFHerd::Wait(FMan& M) { if (M.bWaits || M.bDead || M.bHid) return; if (!Idles.IsValidIndex(M.Part) || Idles[M.Part] == INDEX_NONE) { Stand(M, true); return; } M.bWaits = M.bStands = true; Play(M, Idles[M.Part], R.FRandRange(.8f, 1.1f), R.FRandRange(0, 2.f), .25f, true); M.Fit = .09f; }\n\nvoid AFFHerd::Grasp(FMan& M)\n'),
 ('	M.Fit = 0; const bool bUp = M.bStands &&', '	M.Fit = 0; const bool bUp = M.bStands && !M.bWaits &&'),
 ('M.bDead = M.bTaken = M.bStands = M.bMet = M.bSent = false;', 'M.bDead = M.bTaken = M.bStands = M.bWaits = M.bMet = M.bSent = false;'),
 ('int32 At = B.Moves.Num() + (Aim ? 1 : 0);\n', 'int32 At = B.Moves.Num() + (Aim ? 1 : 0); UAnimSequence* Idle = Runs == 2 && Aim ? LoadObject<UAnimSequence>(nullptr, *(Dir / TEXT("MM_Idle.MM_Idle")), nullptr, LOAD_Quiet | LOAD_NoWarn) : nullptr; Idles.Add(Idle ? At : INDEX_NONE); if (Idle) { FAnimSequenceTransformProviderSequence Q; Q.Sequence = Idle; K->AddSequence(Q); Kept.Add(Idle); At++; }\n'),
 ('{ Aims.Add(INDEX_NONE); Veers.Add(0); Gaits.AddDefaulted(); }', '{ Aims.Add(INDEX_NONE); Idles.Add(INDEX_NONE); Veers.Add(0); Gaits.AddDefaulted(); }'),
 ('M.bStands && M.bArmed && Aims.IsValidIndex(M.Part)', 'M.bStands && !M.bWaits && M.bArmed && Aims.IsValidIndex(M.Part)'))
