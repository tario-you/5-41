# the soldiers of the crowds go down on one knee in a hole (MM_Kneel, Tools/run/kneel.sh). Without that move they stand lower in the mud, as before
import os
D = 'Source/FiveFortyOne/'
def sub(f, *pairs):
    p = D + f; s = open(p, encoding='utf-8').read()
    for a, b in pairs:
        assert s.count(a) == 1, (f, s.count(a), a[:90]); s = s.replace(a, b)
    t = p + '.new'; open(t, 'w', encoding='utf-8').write(s); os.chmod(t, os.stat(p).st_mode); os.replace(t, p); print('changed', f, len(pairs))
sub('FFHerd.h',
 ('bool bWaits = false; };', 'bool bWaits = false, bKneels = false; };'),
 ('	void Wait(FMan& M);', '	bool Kneel(FMan& M); // down on one knee, his rifle up; false: this body has never learned it\n	void Wait(FMan& M);'),
 ('TArray<int32> Aims, Idles;', 'TArray<int32> Aims, Idles, Kneels;'))
sub('FFHerd.cpp',
 ('	if ((M.bStands == bAim && !M.bWaits) || M.bDead || M.bHid) return; M.bStands = bAim; M.bWaits = false;', '	if ((M.bStands == bAim && !M.bWaits && !M.bKneels) || M.bDead || M.bHid) return; M.bStands = bAim; M.bWaits = M.bKneels = false;'),
 ('void AFFHerd::Wait(FMan& M) {', 'bool AFFHerd::Kneel(FMan& M) { if (M.bKneels) return true; if (M.bDead || M.bHid || !Kneels.IsValidIndex(M.Part) || Kneels[M.Part] == INDEX_NONE) return false; M.bKneels = M.bStands = true; M.bWaits = false; Play(M, Kneels[M.Part], 1, R.FRandRange(0, .8f), .28f, true); M.Fit = .12f; return true; }\n\nvoid AFFHerd::Wait(FMan& M) {'),
 ('M.bWaits = M.bStands = true;', 'M.bWaits = M.bStands = true; M.bKneels = false;'),
 ('M.bStands = M.bWaits = M.bMet', 'M.bStands = M.bWaits = M.bKneels = M.bMet'),
 ('Kept.Add(Idle); At++; }\n', 'Kept.Add(Idle); At++; }\n				UAnimSequence* Low = Runs == 2 && Aim ? LoadObject<UAnimSequence>(nullptr, *(Dir / TEXT("MM_Kneel.MM_Kneel")), nullptr, LOAD_Quiet | LOAD_NoWarn) : nullptr; Kneels.Add(Low ? At : INDEX_NONE); if (Low) { FAnimSequenceTransformProviderSequence Q; Q.Sequence = Low; K->AddSequence(Q); Kept.Add(Low); At++; }\n'),
 ('Idles.Add(INDEX_NONE); Veers.Add(0);', 'Idles.Add(INDEX_NONE); Kneels.Add(INDEX_NONE); Veers.Add(0);'))
sub('FFFight.cpp',
 ('M.St = LIES; M.StT = S.Rnd(2.2f, 6); M.Swing = S.Rnd(.7f, 2.2f); H.Stand(M, true); continue;', 'M.St = LIES; M.StT = S.Rnd(2.2f, 6); M.Swing = S.Rnd(.7f, 2.2f); if (!H.Kneel(M)) H.Stand(M, true); continue;'),
 ('(M.Tg < 0 ? .25 : Far(M.X, M.Z) > 4.5 ? .50 : .16) - (bFiring ? .16 : 0)', '(M.bKneels ? 0 : (M.Tg < 0 ? .25 : Far(M.X, M.Z) > 4.5 ? .50 : .16) + (bFiring ? .16 : 0))'),
 ('Shoot(M.X, M.Y + .3, M.Z, Q.X, .45, Q.Z, .022f, false, 0);', 'Shoot(M.X, M.Y + (M.bKneels ? -.42 : .3), M.Z, Q.X, .45, Q.Z, .022f, false, 0);'))
