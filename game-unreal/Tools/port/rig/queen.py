# queen.py : after her pawn lies beside the board: his queen goes from b3 over c4 to d5, one push, and stands. 156 pictures -> queen.npz (pawn = the queen's track, lying = the pawn beside the board)
import sys, pickle
from move import *; import grip as G_, move as MV_, lay as L_; from pieces import QUEEN
N4 = 156; tt = np.arange(N4)/30.; MV_.N = N4; MV_.t = tt; W_ = lambda a, b, k=0.: s5(np.clip((tt-a)/(b-a), 0, 1)**(1-k)); B3, D5 = np.array([12.5, 48.5, BT]), np.array([2.5, 58.5, BT]); HQ = 6.85; g = dict(go=.42, at=1.62, up=1.76, down=2.86, off=3.02, back=4.35)
def grip4():
    PR0 = G_.PRO; G_.PRO = np.array(QUEEN, float); G_.MID.update({3: (-3, 44, 52, 30), 4: (-9, 38, 46, 26)}); [G_.HI.__setitem__(f, (G_.HI[f][0], 80, *G_.HI[f][2:])) for f in (1, 2)]; P, R = sit(leant(2.1), None, rR[0], rR[1], rL[0], rL[1]); G_.S0 = P[IX['Bip01 R UpperArm']]; b = None
    for F1, N1 in (((.45, .70, -.50), (.35, -.60, -.72)), ((.60, .70, -.35), (.30, -.45, -.84)), ((.30, .80, -.50), (.40, -.50, -.76))): q = grip(D5+[0, 0, HQ], table=BT, F1=F1, N1=N1, el=(2, 0, -6), tries=40); b = q if b is None or q[5]['cost'] < b[5]['cost'] else b
    G_.PRO = PR0; i = b[5]; print('queen', {k: i[k] for k in ('cost', 'others', 'wrist', 'elbow', 'bent', 'q', 'pads')}); pickle.dump(b[1:4], open(B+'queen.pkl', 'wb')); return b[1:4]
def go(q_, K, PH=0., only=None):   # PH: how far the hand is turned about the upright queen when it takes her; it turns back on the way, and she with it
    p1, D1, q1 = q_; (pr, Dr), (pl, Dl) = K['r'], K['l']; pr = pr+np.array([-1.5, -8.5, 0]); P0, R0 = fkb(TURN, PELV); on = lambda q: loc(hand_on(P0, R0, 'R', R0[hR]@RF.R[hR].T, q)[1], FR_); op, h1 = on(OPEN), on(q1)
    m = W_(g['up'], g['down']); bow = 16*m*m*(1-m)*(1-m); foot = B3+(D5-B3)*m[:, None]; foot[:, 2] += 2.0*bow**.8; ax = np.cross([0, 0, 1.], nz(D5-B3)); TIL = np.stack([rot(ax, -2.6*x)@rot([0, 0, 1.], PH*(1-y)) for x, y in zip(bow, m)]); hc = foot+np.einsum('nij,j->ni', TIL, [0, 0, HQ]); foot = hc-np.einsum('nij,j->ni', TIL, [0, 0, HQ])
    rel = p1-D5-[0, 0, HQ]; hold = hc+np.einsum('nij,j->ni', TIL, rel); a, b = W_(g['go'], g['at'], .06), W_(g['off']+.06, g['back']+.05, .05); before = tt < g['up']; inn = (tt >= g['at']) & (tt <= g['off']); s = np.where(before, a, 1-b); H_ = np.where(before[:, None], hold[0], hold[-1]); lift = W_(g['go'], g['go']+.60)*(1-W_(g['go']+.46, g['at'], .05)); l2 = W_(g['off']+.05, g['off']+.60)*(1-W_(g['off']+.62, g['back']+.08))
    pos = np.where(inn[:, None], hold, pr+(H_-pr)*s[:, None]); pos[:, 2] += 9.0*lift+6.0*l2; Dh = TIL@D1; st = np.where(before, W_(g['go']-.05, g['go']+.78), 1-W_(g['off']+.14, g['back'])); dirs = np.where(((tt >= g['at']-.14) & (tt <= g['off']+.14))[:, None, None], Dh, np.where(before[:, None, None], slerp(Dr, TIL[0]@D1, st), slerp(Dr, D1, st)))
    lag = [0, .0, .02, .07, .10]; F_ = np.zeros((N4, 15, 3, 3))
    for f in range(5):
        l = lag[f]; o1, c1, o2, r2 = W_(g['go']+l, g['go']+.70+l), W_(g['at']-.36+l*.5, g['at']+.10+l*.5), W_(g['off']-.08+l*.4, g['off']+.30+l), W_(g['off']+.36+l*.8, g['back']+.10+l)
        for j in range(3):
            k = f*3+j
            for i in range(N4): F_[i, k] = slerp(slerp(slerp(slerp(K['rest'][k], op[k], o1[i])[0], h1[k], c1[i])[0], op[k], o2[i]*(.8 if f < 3 else .5))[0], K['rest'][k], r2[i])[0]
    ln = 2.1*W_(g['go']-.15, g['at']+.02)*(1-W_(g['off']+.02, g['back']+.2)); idle = MV_.breath(); PP, RR = [], []
    if only is not None: i = only; return min(bent(*sit(leant(ln[i], 0), {n: idle[n][i] for n in idle}, pos[i], dirs[i], pl, Dl, (q, 25))) for q in (30, 45, 60))
    def best(i):
        o = []
        for q in np.arange(15, 81, 2.5): P, R = sit(leant(ln[i], 0), {n: idle[n][i] for n in idle}, pos[i], dirs[i], pl, Dl, (q, 25)); o.append((bent(P, R)+.30*abs(q-45), q))
        return min(o)[1]
    qa, qb = best(int(g['at']*30)), best(int(g['off']*30)); print('elbow', qa, qb); psi = 36+(qa-36)*W_(g['go'], g['at'])+(qb-qa)*m+(36-qb)*W_(g['off'], g['back'])
    for i in range(N4):
        g_ = pos[i].copy()
        for _ in range(3): P, R = sit(leant(ln[i], 0), {n: idle[n][i] for n in idle}, g_, dirs[i], pl, Dl, (psi[i], 25)); g_ = g_+pos[i]-P[hR]
        lay(P, R, FR_, F_[i]); lay(P, R, FL_, K['left']); eyes(P, R, hc[i]); PP.append(P); RR.append(R)
    return np.stack(PP), np.stack(RR), np.concatenate([foot, TIL.reshape(N4, 9)], 1), pos
if __name__ == '__main__':
    q_ = grip4() if 'keep' not in sys.argv else pickle.load(open(B+'queen.pkl', 'rb')); K = pickle.load(open(B+'keys.pkl', 'rb')); ph = min((go(q_, K, a, 50), a) for a in range(-50, 51, 10)); print('turned by, wrist', ph[::-1]); P, R, tr_, pos = go(q_, K, float(ph[1])); f, Rl = L_.fallen(L_.TH_); np.savez(B+'queen.npz', P=P, R=R, pawn=tr_, pos=pos, lying=np.r_[f, Rl.reshape(-1)]); print('hand off its goal, mm', round(float(np.abs(P[:, hR]-pos).max()*10), 2))
