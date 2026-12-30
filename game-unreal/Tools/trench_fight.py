import os
p = 'Source/FiveFortyOne/FFFight.cpp'; s = open(p, encoding='utf-8').read(); W = '/tmp/541/541u/trench/'
def cut(a, b, new):
    global s
    assert s.count(a) == 1 and s.count(b) == 1, (s.count(a), s.count(b), a[:60], b[:60]); i, j = s.index(a), s.index(b); assert i < j; s = s[:i] + new + s[j:]
def sub(a, b, n=1):
    global s
    assert s.count(a) == n, (s.count(a), a[:100]); s = s.replace(a, b)
cut('	// nobody walks back to the tents. Whoever has turned round goes slower, and is told which way it is\n', '	// theirs is a paler coat than yours', open(W + 'new_fight.txt', encoding='utf-8').read() + '\n')
cut('	// the ones you know keep up with you, or you with them;', '	// ================================================================ what is in your hands\n', open(W + 'new_seven.txt', encoding='utf-8').read() + '\n')
sub('struct FSev { float T = 2, Aim = 0; int32 Tg = -1; };', 'struct FSev { float T = 2, Aim = 0, C = 0, Vy = 0, Rest = 1; int32 Tg = -1, H = -1; double X = 0, Z = 0; bool bAt = false; };')
# your own side's bullets go past you, and past each other
sub('		Land(B, D, bTheirs ? 0 : 1, X, Z, Cost);\n', '		if (!bTheirs && (B.What == FFFHit::YOU ? Cost <= 0 : B.What == FFFHit::KNOWN || (B.What == FFFHit::MAN && B.H == S.Ours))) return; Land(B, D, bTheirs ? 0 : 1, X, Z, Cost);\n')
# at sixty metres there is a head over a bag to hit: a round that would have gone into the bag in front of it counts
sub('if (K < 45 || K > B.K + 20) return false; if (bHelp) Rad += 6 + S.WideAim * 40 + K * .0035;', 'if (K < 45 || K > B.K + (bHelp ? 260 : 20)) return false; if (bHelp) Rad += 6 + S.WideAim * 40 + K * .0035;')
sub('More = bHelp ? 14 : 2;', 'More = bHelp ? 14 + K * .003 : 2;')
# going down: you are on your own, and you get up on your own
a = '		AFFFigure* Q = B->Up(BRAM) && !S->Sq[BRAM]->bHold'; b = '		co_await S->C.Tween(.45f, [Y0, Y1, P0, S, Lie](float K)'
cut(a, b, '')
sub('if (Q && bFirst) S->After(.3f, [S, Q] { if (Q->bAlive) S->Call(TEXT("Bram"), TEXT("Not here. They haven’t even started yet."), 1.9f, Q); });', 'if (bFirst && B->Up(BRAM) && B->Far(S->Sq[BRAM]->X, S->Sq[BRAM]->Z) < 26) S->After(.3f, [S] { if (S->Sq[BRAM]->bAlive) S->Call(TEXT("Bram"), TEXT("Not here. They haven’t even started yet."), 1.9f, S->Sq[BRAM]); }); /* from his own hole */')
sub(' if (Q) { S->Stop(Comes); Q->bLook = false; Q->bHold = false; }\n', '\n')
sub('B->bDown = false; B->Safe = 2.2f; for', 'B->bDown = false; B->Safe = 3.2f; for')
# taking a rifle
sub('S.Goal(TEXT("Get across."), TEXT("Grey is theirs. Brown is yours."));', 'S.Goal(TEXT("Get across."), TEXT("Run when their gun stops. When it starts again, be in a hole."));')
# whom a person would aim at
sub('if (L > .5 && L < 45 &&', 'if (L > .5 && L < 80 &&')
sub('for (const AFFHerd::FMan& M : S.Theirs->Men) if (!M.bHid && !M.bDead) See(M.X, M.Y, M.Z);\n', 'for (const AFFHerd::FMan& M : S.Theirs->Men) if (!M.bHid && !M.bDead && (M.St == RISES || M.St < CAMP)) See(M.X, M.Y, M.Z); for (const AFFFigure* F : S.Gunners) if (F->bAlive) See(F->X, F->Y, F->Z);\n')
sub('if (S.Me->Z < -86) for (const auto& F : S.Foes)', 'for (const auto& F : S.Foes)')
sub('B.What == FFFHit::FOE) { At = L_[i].Value; return true; }', 'B.What == FFFHit::FOE || (B.What == FFFHit::KNOWN && S.Gunners.Contains(B.F))) { At = L_[i].Value; return true; }')
sub('B = Bullet(E, (L_[i].Value - E).GetSafeNormal(), 5000, true);', 'B = Bullet(E, (L_[i].Value - E).GetSafeNormal(), 9000, true);')
# in the works you may still shoot back, until the man comes at you
sub('S.Every([this](float Dt) { if (S.Me->Z < OZ - .5) bOver = true;', 'S.Every([this](float Dt) { if (S.Me->Z < OZ - 14) bOver = true;')
# the man with your face goes by; he does not keep you company
sub('const double TX = *K == 2 ? F->X + 1 : S->Me->X + (*K ? Fw.X * 1.7 - Fw.Y * .55 : .4), TZz = *K == 2 ? F->Z + 4 : S->Me->Z + (*K ? Fw.Y * 1.7 + Fw.X * .55 : -1), DX', 'const double TX = LX, TZz = *K == 1 ? F->Z : F->Z + 4, DX')
sub('V = FMath::Min(*K == 1 ? 5.4 : 3.9, L * 4);', 'V = *K == 1 ? 0. : B->Far(F->X, F->Z) > 20 || *K == 2 ? 3.4 : 1.7;')
sub('if (*K == 1 && V < 2) F->Face(S->Me->X, S->Me->Z, Dt * 2);', 'if (*K == 1) F->Face(S->Me->X, S->Me->Z, Dt * 2);')
sub('if (F->bAlive) { const FVector Fw = S->Me->Fwd().GetSafeNormal2D(); ', 'if (F->bAlive) { ')
sub('S->Every([S, F, K, Cig](float Dt)\n', 'const double LX = FMath::Clamp(F->X, M.X - 2.2, M.X + 2.2); S->Every([S, B, F, K, Cig, LX](float Dt)\n')
sub('co_await S->C.UntilOr([F, Near] { return !F->bAlive || Near(6); }, 6); B->bCalm = true; co_await S->C.UntilOr([F, Near, B] { return !F->bAlive || (Near(1.8) && !B->bDown); }, 7);', 'B->bCalm = true; co_await S->C.UntilOr([F, Near, B] { return !F->bAlive || (Near(3.2) && !B->bDown); }, 11);')
t = p + '.new'; open(t, 'w', encoding='utf-8').write(s); os.chmod(t, os.stat(p).st_mode); os.replace(t, p); print('fight written', s.count('\n'))
