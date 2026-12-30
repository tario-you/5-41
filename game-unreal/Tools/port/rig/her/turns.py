# turns.py : her second shot: she makes his move on her own board (his pawn, f3 to f4), then hers (bishop e7 to d6). Lean, reach and shoulders by Unreal's solver as with the man -> turns.npz
import sys
from move import *; import grip as G_, hold as HM; from pieces import BISHOP; from body import PAWN
PV2 = np.array([0, -7.5, 51.3]); PV2 = np.array(PV2, float)+[0, 0, 8.]; N2 = 210; tt = np.arange(N2)/30; s5 = lambda x: (lambda u: u*u*u*(10-15*u+6*u*u))(np.clip(x, 0, 1)); W_ = lambda a, b, k=0.: s5(np.clip((tt-a)/(b-a), 0, 1)**(1-k))
F3, F4, E7, D6 = [np.array([x, y, BT]) for x, y in ((7.5, 63.5), (7.5, 58.5), (-17.5, 43.5), (-17.5, 53.5))]; HP_, HB_ = 3.93, 3.93
g = dict(go=.45, at=1.62, up=1.76, down=2.44, off=2.58, at2=3.62, up2=3.76, down2=4.44, off2=4.58, back=5.75)
def tr(a, hp, yaw=0.): tn = dict(TURN); b, c, n = .42*a, .32*a, -2.; tn['Bip01 Spine'] = rot(X, -a); tn['Bip01 Spine1'] = rot(X, -b)@rot(Z, yaw*.5); tn['Bip01 Spine2'] = rot(X, -c)@rot(Z, yaw*.5); tn['Bip01 Neck'] = rot(X, -n)@rot(Z, -yaw*.5); tn['Bip01 Head'] = rot(X, a+b+c+n-hp)@rot(Z, -yaw*.5); [tn.__setitem__(f'Bip01 {S} Clavicle', rot(Z, -(4+(5*yaw/8 if S == 'R' else 0))*(1 if S == 'R' else -1))@rot(Y, 5*(1 if S == 'R' else -1))) for S in 'RL']; [tn.__setitem__(f'Bip01 {S} Thigh', rot(X, 83+a)) for S in 'RL']; return tn
SIT, FAR_, NEAR_ = (15., 20., 0.), (35.5, 24., 9.), (19., 27., -2.)
def frame(s, e, w): a, b = nz(e-s), nz(w-e); y = nz(b-a*(a@b)); n = np.cross(a, y); return np.stack([b, np.cross(n, b), n], 1)
def near(s, w, S, E0): ps = np.linspace(0, 180, 361); E = np.array([swing_elbow(s, w, q, S) for q in ps]); return ps[np.linalg.norm(E-E0, axis=1).argmin()]
def pose2(par, pr, Dr, pl, Dl, psi=(38, 25), own=None): P, R = fkb(tr(*par), PV2, own); P, R, _ = arm(P, R, 'R', pr, Dr, psi[0]); P, R, _ = arm(P, R, 'L', pl, Dl, psi[1]); return P, R
def grips():
    [G_.RAD.__setitem__(f, HM.RD[f]) for f in G_.RAD]; G_.LU, G_.LF = HM.LU_, HM.LF_; [G_.HI.__setitem__(f, (G_.HI[f][0], 80, *G_.HI[f][2:])) for f in (1, 2)]; G_.MID.update({0: (6, -22, 0, 10, 14), 1: (0, 48, 45, 24), 2: (0, 54, 46, 24), 3: (-3, 44, 52, 30), 4: (-9, 38, 46, 26)}); K = {}
    for nm, sq, h, pro, par, r in (('pawn', F3, HP_, PAWN, FAR_, .88), ('bishop', E7, HB_, PAWN, NEAR_, .88)):
        G_.PRO = np.array(pro, float); P, R = fkb(tr(*par), PV2); G_.S0 = P[IX['Bip01 R UpperArm']]; best = None
        for F1, N1 in (((.45, .70, -.50), (.35, -.60, -.72)), ((.30, .80, -.50), (.40, -.50, -.76)), ((.55, .75, -.30), (.30, -.35, -.88)), ((.20, .80, -.55), (.35, -.60, -.72))): q = grip(sq+[0, 0, h], r=r, table=BT, F1=F1, N1=N1, el=(6, -4, -14) if nm == 'pawn' else (-6, -4, -10), tries=36); best = q if best is None or q[5]['cost'] < best[5]['cost'] else best
        x, p, D, q, E_, i = best; K[nm] = dict(p=p, D=D, q=q, E=E_, A=frame(G_.S0, E_, p).T@D); print(nm, 'shoulder', G_.S0.round(1), {k: i[k] for k in ('cost', 'others', 'wrist', 'elbow', 'bent', 'q', 'pads')})
    r = [np.array([-29, 32., TT+4.2]), aim('R', (.24, .96, .10), (.16, .10, -1))]; l = [np.array([14, 27., TT+4.2]), aim('L', (-.95, .30, .10), (-.10, .03, -1))]
    for k in range(4):
        P, R = pose2(SIT, *r, *l); P, R, pa = ontable(P, R, 'R', REST, r[1]); P, R, pb = ontable(P, R, 'L', RESTL, l[1]); v = skin(P, R, RF); d = [float(v[PALM[h]][:, 2].min()-TT) for h in 'RL']
        if k < 3: r[0][2] -= d[0]+.04; l[0][2] -= d[1]+.04
    print('palms over the wood', np.round(d, 2)); sr, er = P[IX['Bip01 R UpperArm']], P[IX['Bip01 R Forearm']]; K.update(Er=er, El=P[IX['Bip01 L Forearm']], Ar=frame(sr, er, r[0]).T@r[1], r=r, l=l, rest=loc(R, FR_), left=loc(R, FL_)); pickle.dump(K, open(B+'turns.pkl', 'wb')); return K
def track(A, C, h, a, b, lift, lean): m = W_(a, b); bow = 16*m*m*(1-m)*(1-m); f = A+(C-A)*m[:, None]; f[:, 2] += lift*bow**.8; ax = np.cross([0, 0, 1.], nz(C-A)); T_ = np.stack([rot(ax, -lean*x) for x in bow]); hc = f+np.einsum('nij,j->ni', T_, [0, 0, h]); return hc-np.einsum('nij,j->ni', T_, [0, 0, h]), T_, hc
def fing(D, q): P, R = fkb(tr(*SIT), PV2); P, R = hand_on(P, R, 'R', D, q); return loc(R, FR_)
def round_(K, nm, sq, par, deg):   # the same hold from another side: the piece is round, so hand and piece fit as before
    if not deg: return K
    c = np.array([*sq[:2], 0.]); Z_ = rot(np.array([0, 0, 1.]), deg); k = dict(K[nm]); k['p'] = c+Z_@(k['p']-c); k['D'] = Z_@k['D']; P, R = fkb(tr(*par), PV2); k['A'] = frame(P[IX['Bip01 R UpperArm']], k['E'], k['p']).T@k['D']; K = dict(K); K[nm] = k; return K
def move2(K):
    K = round_(K, 'bishop', E7, NEAR_, float(__import__('os').environ.get('BISH', 0))); K = round_(K, 'pawn', F3, FAR_, float(__import__('os').environ.get('PAWNA', 0)))
    kp, kb = K['pawn'], K['bishop']; (pr, Dr), (pl, Dl) = K['r'], K['l']; f1, T1, h1 = track(F3, F4, HP_, g['up'], g['down'], 1.7, 3.2); f2, T2, h2 = track(E7, D6, HB_, g['up2'], g['down2'], 1.8, 3.2)
    H1 = h1+np.einsum('nij,j->ni', T1, kp['p']-(F3+[0, 0, HP_])); D1 = T1@kp['D']; H2 = h2+np.einsum('nij,j->ni', T2, kb['p']-(E7+[0, 0, HB_])); D2 = T2@kb['D']
    a, b, c = W_(g['go'], g['at'], .06), W_(g['off'], g['at2'], .04), W_(g['off2'], g['back'], .08); pos = pr+(H1-pr)*a[:, None]; pos = pos+(H2-pos)*b[:, None]; pos = pos+(pr-pos)*c[:, None]
    up = lambda t0, t1, h, u=.5, d=.42: h*W_(t0, t0+u)*(1-W_(t1-d, t1, .05)); pos[:, 2] += up(g['go'], g['at'], 6.6)+up(g['off'], g['at2'], 8.2, .45, .42)+up(g['off2'], g['back'], 6.2, .42, .62)
    lr, lo1, lh1, lo2, lh2 = K['rest'], fing(kp['D'], OPEN), fing(kp['D'], kp['q']), fing(kb['D'], OPEN), fing(kb['D'], kb['q']); lag = [0, 0, .02, .07, .10]; an = W_(g['go']-.15, g['at']-.05)*(1-W_(g['off']-.02, g['at2']-.10)); nr = W_(g['off'], g['at2']-.05)*(1-W_(g['off2']+.02, g['back']+.15)); par = np.array(SIT)+np.outer(an, np.array(FAR_)-SIT)+np.outer(nr, np.array(NEAR_)-SIT); idle = breath(.5); PP, RR, far, lefts = [], [], [], []
    for i in range(N2):
        di = slerp(Dr, D1[i], W_(g['go'], g['at']-.12)[i])[0]; di = slerp(di, D2[i], W_(g['off']+.06, g['at2']-.12)[i])[0]; di = slerp(di, Dr, W_(g['off2']+.10, g['back'])[i])[0]; fl = np.zeros((15, 3, 3))
        for f in range(5):
            w = [W_(g['go']+lag[f], g['go']+.7+lag[f])[i], W_(g['at']-.36+lag[f]*.5, g['at']+.10+lag[f]*.5)[i], W_(g['off']-.12+lag[f]*.4, g['off']+.26+lag[f])[i], W_(g['at2']-.36+lag[f]*.5, g['at2']+.10+lag[f]*.5)[i], W_(g['off2']-.12+lag[f]*.4, g['off2']+.26+lag[f])[i], W_(g['off2']+.30+lag[f]*.8, g['back']+.10+lag[f])[i]]
            for j in range(3):
                k = f*3+j; x = lr[k]
                for y, s in zip((lo1, lh1, lo2, lh2, lo2, lr), w): x = slerp(x, y[k], s*(.8 if y is lo2 and s is w[4] else 1))[0]
                fl[k] = x
        P, R = fkb(tr(*par[i]), PV2, {n: idle[n][min(i, 299-i) % 150] for n in idle if 'Clav' not in n}); sr, sl = P[IX['Bip01 R UpperArm']], P[IX['Bip01 L UpperArm']]; far.append(np.linalg.norm(pos[i]-sr)); w_ = [a[i]*(1-b[i]), b[i]*(1-c[i]), 1-a[i]*(1-b[i])-b[i]*(1-c[i])]; Eg = kp['E']*w_[0]+kb['E']*w_[1]+K['Er']*w_[2]; ang = near(sr, pos[i], 'R', Eg); er = swing_elbow(sr, pos[i], ang, 'R'); L_ = [kp['A'], kb['A'], K['Ar']]; A_0 = L_[2] if i < 60 or i > 125 else L_[0]; ln_ = slerp(slerp(slerp(L_[2], L_[0], a[i])[0], L_[1], b[i])[0], L_[2], c[i])[0]; fr__ = frame(sr, er, pos[i]); hold_1 = (tt[i] >= g['at']) and (tt[i] <= g['off']); hold_2 = (tt[i] >= g['at2']) and (tt[i] <= g['off2']); free = fr__@ln_; k1 = W_(g['at']-.35, g['at'])[i]*(1-W_(g['off'], g['off']+.35)[i]); k2 = W_(g['at2']-.35, g['at2'])[i]*(1-W_(g['off2'], g['off2']+.35)[i]); k0 = 1-W_(g['go'], g['go']+.35)[i]+W_(g['back']-.35, g['back'])[i]; di = slerp(slerp(slerp(free, D1[i], k1)[0], D2[i], k2)[0], Dr, k0)[0]; P, R, _ = arm(P, R, 'R', pos[i], di, ang); ps_ = np.linspace(0, 100, 201); cand = np.array([swing_elbow(sl, pl, q, 'L') for q in ps_]); ok_ = cand[:, 2] > TT+4.4; j_ = np.where(ok_, np.linalg.norm(cand-K['El'], axis=1), 50+TT-cand[:, 2]).argmin(); lefts.append(cand[j_]); P, R, _ = arm(P, R, 'L', pl, Dl, ps_[j_]); lay(P, R, FR_, fl); lay(P, R, FL_, K['left']); at = h1[i]*(1-W_(g['off']+.1, g['off']+.5)[i])+h2[i]*W_(g['off']+.1, g['off']+.5)[i]; eyes(P, R, at); PP.append(P); RR.append(R)
    print('left elbow lowest', np.array(lefts)[:, 2].min().round(1), 'moves', np.linalg.norm(np.diff(lefts, axis=0), axis=1).max().round(2), 'cm a picture'); print('arm stretched most', round(max(far), 1), 'of', round(HM.LU_+HM.LF_, 1), 'at', int(np.argmax(far)))
    np.savez(B+'turns.npz', P=np.stack(PP), R=np.stack(RR), pawn=np.concatenate([f1, T1.reshape(N2, 9)], 1), bishop=np.concatenate([f2, T2.reshape(N2, 9)], 1)); return np.stack(PP), np.stack(RR), pos
if __name__ == '__main__':
    K = grips() if 'keep' not in sys.argv else pickle.load(open(B+'turns.pkl', 'rb')); P, R, pos = move2(K); d = np.linalg.norm(np.diff(P[:, hR], axis=0), axis=1); b = np.array([[bent(P[k], R[k], S) for S in 'RL'] for k in range(N2)]); print('hand off its goal, mm', round(float(np.linalg.norm(P[:, hR]-pos, axis=1).max()*10), 2), 'fastest', d.max().round(2), 'at', int(d.argmax()), 'change', np.abs(np.diff(d)).max().round(2), 'wrists bent', b.max(0).round(1), 'at', b.argmax(0))
