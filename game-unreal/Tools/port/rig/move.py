# move.py : one move of a pawn, by the whole man. First the poses that matter (hand at rest, open, holding), solved once; then thirty pictures a second of the way between them, and Unreal's solver bends the body to every one
from scene import *
import sys, pickle, grip as G_
FPS = 30; N = 150; t = np.arange(N)/FPS; HD = 3.93
A_, B_ = np.array([-7.5, 48.5, BT]), np.array([-7.5, 53.5, BT])   # from square to square
REST = {0: (8, 0, 0, 10, 12), 1: (3, 23, 24, 11), 2: (0, 24, 26, 12), 3: (-3, 26, 29, 14), 4: (-8, 27, 30, 14)}
RESTL = {0: (4, -4, 0, 10, 12), 1: (2, 26, 27, 13), 2: (0, 29, 29, 14), 3: (-3, 32, 32, 16), 4: (-8, 33, 32, 16)}
OPEN = {0: (-10, -40, 8, 6, 4), 1: (10, 50, 36, 10), 2: (-4, 50, 42, 12), 3: (-3, 42, 46, 24), 4: (-9, 37, 42, 23)}
rR = [np.array([-33, 33., TT+4.2]), aim('R', (.20, .97, .10), (.16, .10, -1))]; rL = [np.array([14, 25.5, TT+4.2]), aim('L', (-.95, .30, .10), (-.10, .03, -1))]
s5 = lambda x: (lambda u: u*u*u*(10-15*u+6*u*u))(np.clip(x, 0, 1))
def way(a, b, skew=.0): u = np.clip((t-a)/(b-a), 0, 1); return s5(u**(1-skew) if skew else u)   # one push and a soft end; skew: earlier fastest, longer end
def slerp(R0_, R1_, s): d = mq(R0_.T@R1_); d = d if d[3] > 0 else -d; an = 2*np.arccos(np.clip(d[3], -1, 1)); ax = d[:3]/max(np.linalg.norm(d[:3]), 1e-9); return np.stack([R0_@rot(ax, np.degrees(an)*v) for v in np.atleast_1d(s)]) if an > 1e-6 else np.repeat(R0_[None], np.size(s), 0)
def body(P, R, pr, Dr, pl, Dl, it=80): a, b = ik('Bip01 Pelvis', P, R, [eff('Bip01 R Hand', pr, Dr@RF.R[hR]), eff('Bip01 L Hand', pl, Dl@RF.R[hL])], LB, REST0, it=it); return a[:len(NAMES)], b[:len(NAMES)]
def fingers(P, R, S, goals, it=250): a, b = ik(f'Bip01 {S} Hand', P, R, [eff(f'Pad {S}{f}', g, None, turn=0, pin=0) for f, g in goals.items()], LHR if S == 'R' else LHL, REST0, it=it, ang=8.); return a[:len(NAMES)], b[:len(NAMES)], a[len(NAMES):]
FR_ = [IX[f'Bip01 R Finger{f}{e}'] for f in range(5) for e in ('', '1', '2')]; FL_ = [IX[f'Bip01 L Finger{f}{e}'] for f in range(5) for e in ('', '1', '2')]
loc = lambda R, idx: np.stack([R[UP[i]].T@R[i] for i in idx])
def lay(P, R, idx, L_):
    for k, b_ in enumerate(idx): u = UP[b_]; P[b_] = P[u]+R[u]@LP[b_]; R[b_] = R[u]@L_[k]
def sit(tn, own, pr, Dr, pl, Dl, psi=(36, 25)): P, R = fkb(tn, PELV, own); P, R, _ = arm(P, R, 'R', pr, Dr, psi[0]); P, R, _ = arm(P, R, 'L', pl, Dl, psi[1]); return P, R
def leant(l, look=0.): tn = dict(TURN); tn['Bip01 Spine'] = rot(X, -4-3.4*l); tn['Bip01 Spine1'] = rot(X, -4-3.6*l)@rot(Z, 2.4*l); tn['Bip01 Spine2'] = rot(X, -3-3.0*l)@rot(Z, 2.6*l); tn['Bip01 Neck'] = rot(X, -8+2.5*look+1.5*l)@rot(Z, -1.6*l); tn['Bip01 Head'] = rot(X, -18+9*look+4.5*l)@rot(Z, -1.0*l); return tn
TIPS = {S: [np.isin(JJ[:, 0], FB_) for FB_ in [[IX[f'Bip01 {S} Finger{f}{e}'] for e in ('1', '2')] for f in range(5)]] for S in 'RL'}
def ontable(P, R, S, q, D, rounds=6):   # the fingers lie down: each one's own lowest skin on the wood
    P, R = hand_on(P, R, S, D, q); a = padsat(S, P[IX[f'Bip01 {S} Hand']], D, q); up = np.full(5, .1); P0_, R0_ = P, R
    for k in range(rounds):
        P, R, pads = fingers(P0_, R0_, S, {f: np.r_[a[f][:2], TT+up[f]] for f in range(5)}); v = skin(P, R, RF); low = np.array([v[m][:, 2].min()-TT for m in TIPS[S]]); up -= low+.03
    return P, R, low
PALM = {S: (JJ[:, 0] == IX[f'Bip01 {S} Hand']) for S in 'RL'}
def keys():   # the hands that matter: at rest (its height from its own skin), and holding
    C = A_+[0, 0, HD]; G_.MID.update({3: (-3, 44, 52, 30), 4: (-9, 38, 46, 26)}); [G_.HI.__setitem__(f, (G_.HI[f][0], 80, *G_.HI[f][2:])) for f in (1, 2)]; C0 = np.array([-7.5, 46.5, BT+HD]); x, p, D, q, E_, i = grip(C0, table=BT, F1=(.45, .70, -.50), N1=(.35, -.60, -.72), want=(np.array([-15.5, 42, 89]),), el=(6, -4, -14)); p = p+C-C0; print('grip', i); r, l = [v.copy() for v in rR], [v.copy() for v in rL]
    for k in range(4):
        P, R = sit(leant(0), None, *r, *l); P, R, pa = ontable(P, R, 'R', REST, r[1]); P, R, pb = ontable(P, R, 'L', RESTL, l[1]); v = skin(P, R, RF); dr_, dl_ = [float(v[PALM[h]][:, 2].min()-TT) for h in 'RL']; ov = lambda m: v[m][v[m][:, 1] > 19][:, 2].min()-TT; print('over the table: palms', round(dr_, 2), round(dl_, 2), 'sleeves', round(ov(SK['foreR']), 2), round(ov(SK['foreL']), 2), 'fingers', pa.round(2), pb.round(2))
        if k < 3: r[0][2] -= dr_+.04; l[0][2] -= dl_+.04
    Pg, Rg = sit(leant(1), None, *r, *l); Pg, Rg = body(Pg, Rg, p, D, *l); Pg, Rg = hand_on(Pg, Rg, 'R', D, q); lay(Pg, Rg, FL_, loc(R, FL_))
    print('rest', angles(R)); print('left', angles(R, 'L')); print('hold', angles(Rg)); K = dict(p=p, D=D, q=q, r=r, l=l, rest=loc(R, FR_), left=loc(R, FL_), hold=loc(Rg, FR_)); pickle.dump(K, open(B+'keys.pkl', 'wb')); Po, Ro = hand_on(Pg, Rg, 'R', D, OPEN); see('keys.npz', [P, Pg, Po], [R, Rg, Ro], [A_]*3); return K
def move(K, T=dict(go=.50, there=1.62, up=1.74, down=2.52, off=2.65, back=3.86, look=4.0)):
    p, D, (pr, Dr), (pl, Dl) = K['p'], K['D'], K['r'], K['l']; P0, R0 = fkb(TURN, PELV); _, Ro = hand_on(P0, R0, "R", R0[hR]@RF.R[hR].T, OPEN); op = loc(Ro, FR_); g = T
    # the piece: up, over, down in one bow, leaning a little back from the way it goes
    m = way(g['up'], g['down']); bow = 16*m*m*(1-m)*(1-m); foot = A_ + (B_-A_)*m[:, None]; foot[:, 2] += 1.7*bow**.8; v_ = np.gradient(m); lean = -3.2*bow; TIL = np.stack([rot(X, a) for a in lean]); hc = foot + np.einsum('nij,j->ni', TIL, [0, 0, HD]); foot = hc - np.einsum('nij,j->ni', TIL, [0, 0, HD])
    # the hand: held to the piece while it holds it; before and after, one push each way, over and then down on it
    rel = p-(A_+[0, 0, HD]); hold = hc + np.einsum('nij,j->ni', TIL, rel); a, b = way(g['go'], g['there'], .06), way(g['off'], g['back'], .08); hov = 4.6; arc = lambda s: (s*(1-s)*4)
    lift = way(g['go'], g['go']+.55)*(1-way(g['go']+.42, g['there'], .05)); lift2 = 1.25*way(g['off'], g['off']+.50)*(1-way(g['off']+.46, g['back']+.02)); s = np.where(t < g['up'], a, 1-b); H_ = np.where((t < g['up'])[:, None], hold[0], hold[-1])
    pos = np.where(((t >= g['there']) & (t <= g['off']))[:, None], hold, pr + (H_-pr)*s[:, None]); pos[:, 2] += hov*(lift+lift2) + .2*way(g['back']-.7, g['back']-.35)*(1-way(g['back']-.15, g['back']+.35))
    Dh = np.stack([TIL[i]@D for i in range(N)]); st = np.where(t < g['up'], way(g['go']-.02, g['there']-.14), 1-way(g['off']+.10, g['back'])); dirs = np.where(((t >= g['there']-.14) & (t <= g['off']+.10))[:, None, None], Dh, slerp(Dr, D, st))
    # the fingers: from the table loose, widest at two thirds of the way, then shut on it, first finger and thumb a breath before the others; after it they open and come to lie down one after the other
    lag = [0, .0, .02, .07, .10]; loc_ = np.zeros((N, 15, 3, 3))
    for f in range(5):
        o1 = way(g['go']+lag[f], g['go']+.70+lag[f]); c1 = way(g['there']-.36+lag[f]*.5, g['there']+.10+lag[f]*.5); o2 = way(g['off']-.12+lag[f]*.4, g['off']+.26+lag[f]); r2 = way(g['off']+.30+lag[f]*.8, g['back']+.10+lag[f])
        for j in range(3):
            k = f*3+j; A3, O3, H3 = K['rest'][k], op[k], K['hold'][k]
            for i in range(N): loc_[i, k] = slerp(slerp(slerp(slerp(A3, O3, o1[i])[0], H3, c1[i])[0], O3, o2[i]*(.8 if f < 3 else .5))[0], A3, r2[i])[0]
    # the trunk leans in a little before the hand goes and comes back after it; under it the recorded man breathes. Unreal's solver takes seat, back, shoulder and arm to the hand
    ln = way(g['go']-.12, g['there']+.02)*(1-way(g['off']+.02, g['back']+.18)); look = np.zeros(N); idle = breath(); PP, RR = [], []
    for i in range(N):
        P, R = sit(leant(ln[i], look[i]), {n: idle[n][i] for n in idle}, pr, Dr, pl, Dl); P, R = body(P, R, pos[i], dirs[i], pl, Dl); lay(P, R, FR_, loc_[i]); lay(P, R, FL_, K['left']); eyes(P, R, hc[i]); PP.append(P); RR.append(R)
    pawn = np.concatenate([foot, TIL.reshape(N, 9)], 1); return np.stack(PP), np.stack(RR), pawn, dict(pos=pos, dirs=dirs, s=s, look=look)
def eyes(P, R, at):   # both eyes on the piece
    for S in 'RL':
        i = IX[f'Bip01 {S}Eye']; u = UP[i]; D = R[u]@RF.R[u].T; f = D@Y; w = nz(at-P[i]); a = np.degrees(np.arccos(np.clip(f@w, -1, 1))); ax = np.cross(f, w); R[i] = (rot(ax, min(a, 24)) if a > .1 else np.eye(3))@D@RF.R[i]
def breath(k=.8):   # what the recorded man's back, neck, head and collarbones do round their middle
    J = json.load(open(B+'idle.json')); A = np.array(J['frames'])[:-1]; o = {}
    for n in ('Bip01 Spine1', 'Bip01 Spine2', 'Bip01 Neck', 'Bip01 Head', 'Bip01 R Clavicle', 'Bip01 L Clavicle'):
        q = A[:, J['bones'].index(n.replace(' ', '-'))]; q = q*np.sign((q*q[0]).sum(1))[:, None]; w = np.exp(-.5*(np.arange(-9, 10)/2.2)**2); w /= w.sum(); q = np.stack([np.convolve(np.r_[c[-9:], c, c[:9]], w, 'valid') for c in q.T], 1); m = nz(q.mean(0)); M_ = qm(m); o[n] = np.stack([slerp(np.eye(3), M_.T@qm(nz(q[(i+100) % len(q)])), k)[0] for i in range(N)])
    return o
if __name__ == '__main__':
    K = keys() if 'keys' in sys.argv or not os.path.exists(B+'keys.pkl') else pickle.load(open(B+'keys.pkl', 'rb'))
    if 'only' not in sys.argv: Pp, Rq, pawn, X_ = move(K); np.savez(B+'done.npz', P=Pp, R=Rq, pawn=pawn, look=X_['look'], pos=X_['pos']); see('move.npz', Pp, Rq, list(pawn)); print('hand off its goal, mm', round(float(np.abs(Pp[:, hR]-X_['pos']).max()*10), 2))
