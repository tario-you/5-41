# lay.py : he takes her pawn off d5 and lays it on its side beside the board. Finger and thumb hold the round head at two sides; the pawn's foot comes down on the wood and over it goes between them, and he lets go. 180 pictures, 6 s -> lay.npz
import sys, pickle
from move import *; import grip as G_
N3 = 180; tt = np.arange(N3)/30.; W_ = lambda a, b, k=0.: s5(np.clip((tt-a)/(b-a), 0, 1)**(1-k)); D5 = np.array([2.5, 58.5, BT]); H = HD; g = dict(go=.45, at=1.60, up=1.74, over=3.05, set=3.12, tip=4.10, off=4.20, back=5.30)
pv_, pf_ = lathe(PAWN); DR = nz(np.array([-.985, .17, 0])); AX_ = np.cross([0, 0, 1.], DR); SPOT = np.array([-26.4, 52.0, TT])   # which way it falls: out to his right; SPOT: middle of its foot while it still stands
def fallen(th):   # the pawn turned by th about the edge of its foot, resting on the wood
    R = rot(AX_, th); f = SPOT+DR*1.5-R@(DR*1.5); f[2] += TT-(pv_@R.T+f)[:, 2].min(); return f, R
ths = np.arange(80, 115, .1); low = [min((pv_[pv_[:, 2] > 3]@rot(AX_, a).T)[:, 2])-min((pv_[pv_[:, 2] < 1]@rot(AX_, a).T)[:, 2]) for a in ths]; TH_ = float(ths[np.abs(low).argmin()])   # lying: on its head and the edge of its foot at once
head = lambda f, R: f+R@np.array([0, 0, H]); sdf0 = G_.sdf
def surf(u, R, press=.04):   # where a pad pressing on the pawn from direction u (world) lies, seen from the middle of its head
    v = R.T@u; r = .8
    for _ in range(8): r -= float(sdf0((np.array([0, 0, H])+v*r)[None], np.zeros(3))[0][0])+press
    return u*r
import inspect
src = inspect.getsource(G_.solve); a_ = "A(*((hz(U[0])+m)*3).T);"; assert src.count(a_) == 1; exec(src.replace(a_, a_+" [A(np.maximum(0, U[f]@FOOT_-.25)*14, np.maximum(0, -U[f]@FOOT_-.75)*8) for f in (0, 1, 2)];").replace('def solve(', 'def solve_low('), G_.__dict__)   # lying: no finger on the side where its neck is
def grips3():
    G_.MID.update({3: (-3, 44, 52, 30), 4: (-9, 38, 46, 26)}); [G_.HI.__setitem__(f, (G_.HI[f][0], 80, *G_.HI[f][2:])) for f in (1, 2)]; K = {}
    P, R = sit(leant(1.7), None, rR[0], rR[1], rL[0], rL[1]); G_.S0 = P[IX['Bip01 R UpperArm']]; K['up'] = grip(D5+[0, 0, H], table=BT, F1=(.45, .70, -.50), N1=(.35, -.60, -.72), el=(4, 0, -4), tries=40)[1:4]
    fl, Rl = fallen(TH_); hl = head(fl, Rl); G_.sdf = lambda Q, C0, tilt=None: (lambda s, n: (s, n@Rl.T))(*sdf0((Q-fl)@Rl, np.zeros(3)))
    P, R = sit(leant(1.7), None, rR[0], rR[1], rL[0], rL[1]); G_.S0 = P[IX['Bip01 R UpperArm']]; G_.MID.update({3: (-3, 58, 66, 36), 4: (-9, 54, 62, 34)})
    G_.FOOT_ = nz(fl-hl); q = G_.solve_low(hl, table=TT+.5, F1=(.45, .62, -.64), N1=(.40, -.60, -.69), el=(14, 18, 12), tries=120); G_.sdf = sdf0; K['low'] = q[1:4]; print('low', {k: q[5][k] for k in ('cost', 'others', 'wrist', 'elbow', 'bent', 'q')})
    for n, c, R_, f_ in (('up', D5+[0, 0, H], np.eye(3), D5), ('low', hl, Rl, fl)): p, D, q = K[n]; a = padsat('R', p, D, q)[:3]; K[n+'u'] = np.stack([nz(x-c) for x in a]); print(n, 'from the head to thumb, first, middle', K[n+'u'].round(2).tolist(), 'pads off the wood of it, mm', (sdf0((a-f_)@R_, np.zeros(3))[0]*10).round(1))
    pickle.dump(K, open(B+'lay.pkl', 'wb')); return K
import move as MV_; MV_.N = N3; MV_.t = tt
def lay_down(G, K):
    G['lowu'][2] = nz([-.44, .86, -.10]); G['lowu'][1] = nz([.60, .55, .58])   # first and middle finger a little higher on the head: their ends stay off the wood
    (p1, D1, q1), (p2, D2, q2) = G['up'], G['low']; (pr, Dr), (pl, Dl) = K['r'], K['l']; pr = pr+np.array([-1.5, -8.5, 0]); P0, R0 = fkb(TURN, PELV); on = lambda q: loc(hand_on(P0, R0, 'R', R0[hR]@RF.R[hR].T, q)[1], FR_); op, h1, h2 = on(OPEN), on(q1), on(q2)
    m = W_(g['up'], g['over']); w = W_(g['over']-.75, g['tip']); th = 9*W_(g['over']-.8, g['set'])+(TH_-9)*W_(g['set']-.06, g['tip']); foot, TIL = np.zeros((N3, 3)), np.zeros((N3, 3, 3)); bow = (4*m*(1-m))**.62
    for i in range(N3): f, R = fallen(th[i]); foot[i] = D5+(f-D5)*m[i]+[0, 0, 6.2*bow[i]]; TIL[i] = R
    hc = np.array([head(f, R) for f, R in zip(foot, TIL)]); rel = (p1-D5-[0, 0, H])*(1-w)[:, None]+(p2-head(*fallen(TH_)))*w[:, None]; hold = hc+rel; Dh = np.concatenate([slerp(D1, D2, x) for x in w])
    a, b = W_(g['go'], g['at'], .06), W_(g['off']+.28, g['back']+.10, .04); before = tt < g['up']; s = np.where(before, a, 1-b); H_ = np.where(before[:, None], hold[0], hold[-1]); lift = W_(g['go'], g['go']+.55)*(1-W_(g['go']+.42, g['at'], .05)); l2 = W_(g['off']+.24, g['off']+.72)*(1-W_(g['off']+.62, g['back']+.12)); inn = (tt >= g['at']) & (tt <= g['off'])
    pos = np.where(inn[:, None], hold, pr+(H_-pr)*s[:, None]); pos[:, 2] += 7.2*lift+5.2*l2+.2*W_(g['back']-.7, g['back']-.35)*(1-W_(g['back']-.15, g['back']+.35)); st = np.where(before, W_(g['go']-.02, g['at']-.14), 1-W_(g['off']+.18, g['back'])); dirs = np.where((((tt >= g['at']-.14) & (tt <= g['off']+.18)))[:, None, None], Dh, np.where(before[:, None, None], slerp(Dr, D1, st), slerp(Dr, D2, st)))
    lag = [0, .0, .02, .07, .10]; L_ = np.zeros((N3, 15, 3, 3)); A_o = [W_(g['go']+l, g['go']+.70+l) for l in lag]; A_c = [W_(g['at']-.36+l*.5, g['at']+.08+l*.5) for l in lag]; B_o = [W_(g['off']-.04+l*.4+(.30 if l > .05 else 0), g['off']+.34+l+(.36 if l > .05 else 0)) for l in lag]; B_r = [W_(g['off']+.36+l*.8, g['back']+.10+l) for l in lag]
    for f in range(5):
        for j in range(3):
            k = f*3+j
            for i in range(N3):
                x = slerp(slerp(K['rest'][k], op[k], A_o[f][i])[0], slerp(h1[k], h2[k], w[i])[0], A_c[f][i])[0]; L_[i, k] = slerp(slerp(x, op[k], B_o[f][i]*(.62 if f < 3 else .4))[0], K['rest'][k], B_r[f][i])[0]
    ln = 2.15*W_(g['go']-.15, g['at']+.02)*(1-W_(g['off']+.02, g['back']+.2)); idle = MV_.breath(); PP, RR, miss = [], [], []
    def best(i, last=None):   # where the elbow has to be for the straightest wrist, near a person's: 20 to 75 degrees below straight out
        o = []
        for q in np.arange(15, 81, 2.5): P, R = sit(leant(ln[i], 0), {n: idle[n][i] for n in idle}, pos[i], dirs[i], pl, Dl, (q, 25)); o.append((bent(P, R)+.30*abs(q-45), q))
        return min(o)[1]
    ia, ib, ic = [int(round(g[x]*30)) for x in ('at', 'over', 'tip')]; q0, qa, qb, qc = 36., best(ia), best(ib), best(ic); print('elbow, degrees below straight out: rest', q0, 'takes', qa, 'sets', qb, 'lays', qc); psi = q0+(qa-q0)*W_(g['go'], g['at'])+(qb-qa)*W_(g['up'], g['over'])+(qc-qb)*W_(g['set']-.1, g['tip'])+(q0-qc)*W_(g['off'], g['back']) 
    for i in range(N3):
        g_ = pos[i].copy()
        for _ in range(3): P, R = sit(leant(ln[i], 0), {n: idle[n][i] for n in idle}, g_, dirs[i], pl, Dl, (psi[i], 25)); g_ = g_+pos[i]-P[hR]
        lay(P, R, FR_, L_[i]); lay(P, R, FL_, K['left'])
        if inn[i] or (g['off'] < tt[i] < g['off']+.8):
            away = 1.7*W_(g['off']-.02, g['off']+.42)[i]; mix = W_(g['off']+.40, g['off']+.8)[i]; L0 = loc(R, FR_)
            go = {f: hc[i]+pos[i]-hold[i]+surf(nz(G['upu'][f]*(1-w[i])+G['lowu'][f]*w[i]), TIL[i])*(1+away/.85)+[0, 0, .75*away] for f in range(3)}; P, R, pads = fingers(P, R, 'R', go, it=80); L1 = loc(R, FR_); lay(P, R, FR_, [slerp(L1[k], L0[k], mix)[0] for k in range(15)]) if mix > 0 else None; miss.append(max(np.linalg.norm(pads[f]-go[f]) for f in range(3)) if len(pads) >= 3 else 0)
        eyes(P, R, hc[i]); PP.append(P); RR.append(R)
    print('pads off their places, mm', round(10*max(miss), 2), 'at', int(np.argmax(miss))+int(np.argmax(inn)), [round(10*x, 1) for x in miss[::12]]); return np.stack(PP), np.stack(RR), np.concatenate([foot, TIL.reshape(N3, 9)], 1), pos
if __name__ == '__main__':
    print('lies at', TH_, 'head', head(*fallen(TH_)).round(1)); G = grips3() if 'keep' not in sys.argv else pickle.load(open(B+'lay.pkl', 'rb')); K = pickle.load(open(B+'keys.pkl', 'rb')); P, R, pawn, pos = lay_down(G, K); np.savez(B+'lay.npz', P=P, R=R, pawn=pawn, pos=pos); print('hand off its goal, mm', round(float(np.abs(P[:, hR]-pos).max()*10), 2), 'at', int(np.abs(P[:, hR]-pos).max(1).argmax()), (np.abs(P[:, hR]-pos).max(1)[::12]*10).round(1).tolist())
