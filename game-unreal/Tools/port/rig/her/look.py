# look.py : she has just moved her pawn, looks up over the river, takes the glasses to her eyes with both hands, elbows on the table; under them a smile begins at one corner of the mouth; the glasses go down to the chin and the smile stays
# both elbows stand on the wood, so the glasses only turn about the line between them and both arms fit to the last digit
import sys, pickle, os
from scene import *
import grip as G_
from hold import hold, bar, GAP, LEN, BARREL, LU_, LF_
FPS = 30; N = 240; t = np.arange(N)/FPS; g_ = dict(gaze=.42, up=.98, off=1.18, join=2.42, lift=1.55, at=2.98, one=3.28, two=4.56, wide=5.55, down=5.65, chin=6.95)   # between at and down: one corner of the mouth, a breath, her look goes from his face to his hands and back, then the whole smile
EY = (IX['Bip01 REye'], IX['Bip01 LEye']); hd_ = IX['Bip01 Head']; FAR = np.array([0, 3400., 40.]); PV_ = np.array([0, -11.2, 51.3]); BSQ = np.array([-2.5, 53.5, BT]); HB = 3.93
s5 = lambda x: (lambda u: u*u*u*(10-15*u+6*u*u))(np.clip(x, 0, 1)); way = lambda a, b, k=0.: s5(np.clip((t-a)/(b-a), 0, 1)**(1-k))
idx_ = lambda S: [IX[f'Bip01 {S} Finger{f}{e}'] for f in range(5) for e in ('', '1', '2')]; FR_, FL_ = idx_('R'), idx_('L'); loc = lambda R, idx: np.stack([R[UP[i]].T@R[i] for i in idx]); MXD = lambda D: MX@D@MX
def lay(P, R, idx, L_):
    for k, b_ in enumerate(idx): u = UP[b_]; P[b_] = P[u]+R[u]@LP[b_]; R[b_] = R[u]@L_[k]
def slerp(A, B_, s): d = mq(A.T@B_); d = d if d[3] > 0 else -d; an = 2*np.degrees(np.arccos(np.clip(d[3], -1, 1))); return A@rot(d[:3], an*s) if an > 1e-5 else A.copy()
def trunk(a1, u=1., gaze=0., reach=0., dip=0., br=0.):   # a1: how far the hips tip forward. u: head at the glasses. gaze: head down to the board. reach: right shoulder forward to a piece
    a2, a3, n = 13, 10, 2-9*(1-u)+1.4*dip; hp = 4+11*gaze+3.6*dip; tn = dict(TURN); tn['Bip01 Spine'] = rot(X, -a1); tn['Bip01 Spine1'] = rot(X, -a2)@rot(Z, 2.0*reach); tn['Bip01 Spine2'] = rot(X, -a3)@rot(Z, 2.0*reach); tn['Bip01 Neck'] = rot(X, -n)@rot(Z, -2.0*reach); tn['Bip01 Head'] = rot(X, a1+a2+a3+n-hp)@rot(Z, -2.0*reach)
    for S in 'RL': s = 1 if S == 'R' else -1; tn[f'Bip01 {S} Clavicle'] = rot(X, n-2)@rot(Z, -(10+(9*reach if S == 'R' else 0))*s)@rot(Y, (7+4.6*br)*s); tn[f'Bip01 {S} Thigh'] = rot(X, 83+a1)
    return tn
def eyemid(P): return (P[EY[0]]+P[EY[1]])/2
def headturn(R): return R[hd_]@RF.R[hd_].T
def near(s, w, S, E0):   # the elbow on its circle that lies nearest to where it stands
    ps = np.linspace(0, 180, 181); f = lambda ps: np.linalg.norm(np.array([swing_elbow(s, w, q, S) for q in ps])-E0, axis=1); q = ps[f(ps).argmin()]; ps = np.linspace(q-1.5, q+1.5, 7); c = np.polyfit(ps-q, f(ps)**2, 2); return q-c[1]/(2*c[0])
def eyes(P, R, at):
    for i in EY: u = UP[i]; D = R[u]@RF.R[u].T; f = D@Y; w = nz(at-P[i]); a = np.degrees(np.arccos(np.clip(f@w, -1, 1))); R[i] = (rot(np.cross(f, w), min(a, 24)) if a > .1 else np.eye(3))@D@RF.R[i]
ONE = {'Bip01 LMouthCorner': (0.61, -0.36, 0.69), 'Bip01 LCheek': (0.17, 0.20, 0.38), 'Bip01 LEyeBlinkBottom': (0.00, 0.00, 0.09)}; TWO = {'Bip01 RMouthCorner': (-0.62, -0.36, 0.73), 'Bip01 RCheek': (-0.18, 0.20, 0.41), 'Bip01 MBottomLip': (0.00, -0.08, 0.21), 'Bip01 MUpperLip': (0.00, -0.12, 0.09), 'Bip01 REyeBlinkBottom': (0.00, 0.00, 0.11)}   # where the corners, cheeks and lower lids go, in centimetres: first the one we see, then the rest
def smile(P, R, a, b): D = headturn(R); [P.__setitem__(IX[n], P[IX[n]]+D@np.array(d)*s) for F_, s in ((ONE, a), (TWO, b)) for n, d in F_.items()]
def blink(P, R, k): D = headturn(R); [P.__setitem__(IX[f'Bip01 {S}EyeBlinkTop'], P[IX[f'Bip01 {S}EyeBlinkTop']]+D@np.array([0, .05, -.95])*k) for S in 'RL']
EL = part('R Forearm', 'R UpperArm')
def plan():
    a1 = 26.; H = {}; re_ = 5.0
    for k in range(7):   # tip forward until the sleeve at the elbow just lies on the wood
        P, R = fkb(trunk(a1), PV_); Dh = headturn(R); c1 = eyemid(P)+Dh@np.array([0, 2.35, .1]); s = P[IX['Bip01 R UpperArm']]; p, D, q, psi = hold(Dh.T@(s-c1), (.60, .45, .66), (.55, -.10, -.80), psi0=70., tries=40, say=k == 6, at=(-13, 1, -7), W_={0: (-.20, -1., .22), 1: (.10, 1., .30), 2: (-.10, 1., .52)}); w = c1+Dh@p; E = swing_elbow(s, w, psi, 'R'); P, R, tw = arm(P, R, 'R', w, Dh@D, psi); v = skin(P, R, RF)[EL]; v = v[np.linalg.norm(v-E, axis=1) < 9]; low = v[:, 2].min()-TT; a1 += np.clip(low*1.35, -5, 5)
    H.update(p=p, D=D, q=q, Dh=Dh, c1=c1, w1=w, E=E, a1=a1, s1=s); print('tips forward', round(a1, 1), 'elbow', E.round(1), 'sleeve over the wood', round(float(low), 2), 'eyes', eyemid(P).round(1), 'wrist', w.round(1), 'bent', round(bent(P, R), 1), 'forearm turned', round(tw, 1), 'shoulder', s.round(1))
    # her hand on the pawn
    P, R = shoulders(a1, 0, 1, 1); s = P[IX['Bip01 R UpperArm']]; G_.S0 = s; G_.LU, G_.LF = LU_, LF_; [G_.RAD.__setitem__(f, RADW[f]) for f in G_.RAD]; G_.MID.update({3: (-3, 44, 52, 30), 4: (-9, 38, 46, 26)}); [G_.HI.__setitem__(f, (G_.HI[f][0], 80, *G_.HI[f][2:])) for f in (1, 2)]; G_.MID[0], G_.MID[1], G_.MID[2] = (6, -22, 0, 10, 14), (0, 48, 45, 24), (0, 54, 46, 24); best = None
    for F1, N1 in (((.45, .70, -.50), (.35, -.60, -.72)), ((.30, .85, -.40), (.35, -.45, -.80)), ((.55, .75, -.30), (.30, -.35, -.88)), ((.25, .82, -.50), (.40, -.42, -.81))):
        r = grip(BSQ+[0, 0, HB], table=BT, F1=F1, N1=N1, el=(6, -4, -14), tries=40); best = r if best is None or r[5]['cost'] < best[5]['cost'] else best
    x, pb, Db, qb, Eb, i = best; print('pawn', {k: i[k] for k in ('cost', 'others', 'wrist', 'elbow', 'bent', 'q', 'pads')}); H.update(s0=s, pb=pb, Db=Db, qb=qb, Eb=Eb); pickle.dump(H, open(B+'look.pkl', 'wb')); return H
ARMB = [IX[f'Bip01 {S} {x}'] for S in 'RL' for x in ('Clavicle', 'UpperArm')]
def shoulders(a1, u, gaze, reach, own=None, dip=0., br=0.):   # the shoulders stay where they are while the neck and head move
    P, R = fkb(trunk(a1, u, gaze, reach, dip, br), PV_, own); P1, R1 = fkb(trunk(a1, 1, gaze, reach, 0, br), PV_, own); P[ARMB], R[ARMB] = P1[ARMB], R1[ARMB]; return P, R
def frame(s, e, w): a, b = nz(e-s), nz(w-e); y = nz(b-a*(a@b)); n = np.cross(a, y); return np.stack([b, np.cross(n, b), n], 1)
import hold as HM; RADW = dict(HM.RD)
OPENB = {0: (-10, -40, 8, 6, 4), 1: (6, 40, 32, 10), 2: (-4, 42, 36, 12), 3: (-3, 40, 44, 24), 4: (-9, 36, 40, 23)}; OPENG = {0: (0, -48, 10, 4, 2), 1: (6, 34, 30, 10), 2: (0, 36, 32, 12), 3: (-3, 42, 42, 22), 4: (-7, 44, 44, 24)}
def fingersof(D, q): P, R = fkb(trunk(20), PV_); P, R = hand_on(P, R, 'R', D, q); return loc(R, FR_)
def mirrored(D, q): P, R = fkb(trunk(20), PV_); P, R = hand_on(P, R, 'L', MXD(D), q); return loc(R, FL_)
def breath(k=.8):
    J = json.load(open(B+'idle.json')); A = np.array(J['frames'])[:-1]; o = {}
    for n in ('Bip01 Spine1', 'Bip01 Spine2', 'Bip01 Neck', 'Bip01 Head'):
        q = A[:, J['bones'].index(n.replace(' ', '-'))]; q = q*np.sign((q*q[0]).sum(1))[:, None]; w = np.exp(-.5*(np.arange(-9, 10)/2.2)**2); w /= w.sum(); q = np.stack([np.convolve(np.r_[c[-9:], c, c[:9]], w, 'valid') for c in q.T], 1); m = nz(q.mean(0)); o[n] = []
        for i in range(N): d = mq(qm(m).T@qm(nz(q[(i+100) % len(q)]))); d = d if d[3] > 0 else -d; a = 2*np.degrees(np.arccos(np.clip(d[3], -1, 1))); o[n].append(rot(d[:3], a*k) if a > .01 else np.eye(3))
    return o
def move(H, frames=None):
    g = g_; E = H['E']; EL_ = MX@E; Dh1 = H['Dh']; rR_ = H['w1']-E; lift = way(g['lift'], g['at'], .04); dn = way(g['down'], g['chin'], .04); gz = way(g['gaze'], g['up']); sd_ = way(g['off'], g['join']-.02); jn = way(g['off']+.04, g['join'], .05); hf = way(g['lift']+.30, g['at']+.05)*(1-.55*way(g['down']+.05, g['chin']+.10)); one, two = way(g['one'], g['one']+.95), way(g['two'], g['wide']); dip = way(3.62, 4.02)*(1-way(4.30, 4.78)); br = way(2.95, 4.10)*(1-way(4.25, 5.85)); bl = np.exp(-.5*((t-(g['gaze']+.24))/.050)**2); idle = breath(.45)
    lh, lb, lob, log = fingersof(H['D'], H['q']), fingersof(H['Db'], H['qb']), fingersof(H['Db'], OPENB), fingersof(H['D'], OPENG); ll = mirrored(H['D'], H['q']); PP, RR, CC, GG, EE = [], [], [], [], []
    for i in range(N) if frames is None else frames:
        a, d = lift[i], dn[i]; tilt = -(51*(1-a)+33*d); side = 1-sd_[i]; Q = rot(Y, 20*side)@rot(X, tilt)   # both forearms tip forward about the elbows, the left one a little outward too while it is alone
        Rg = Q@Dh1; wl = EL_+Q@(MX@rR_); c = wl-Rg@(MX@H['p']); id_ = {n: idle[n][i] for n in idle}; rch = 1-jn[i]; P, R = shoulders(H['a1'], hf[i], 1-gz[i], rch, id_, 0, br[i])
        if dip[i] > 1e-6: P0_, R0_ = P, R; P, R = shoulders(H['a1'], hf[i], 1-gz[i], rch, id_, dip[i], br[i]); T_ = R[hd_]@R0_[hd_].T; c = P[hd_]+T_@(c-P0_[hd_]); Rg = T_@Rg; wl = c+Rg@(MX@H['p'])   # the glasses stay at her eyes: head and glasses nod as one
        sl, sr = P[IX['Bip01 L UpperArm']], P[IX['Bip01 R UpperArm']]; j = jn[i]; wr1 = c+Rg@H['p']; Dr1 = Rg@H['D']; s = j; arc = 4*s*(1-s); wr = H['pb']+(wr1-H['pb'])*s+np.array([-5.5, -3.0, 1.5])*arc+np.array([0, 0, 2.2])*way(g['off'], g['off']+.40)[i]*(1-s); Ed = H['Eb']+(E-H['Eb'])*s5(s*1.15); e_ = swing_elbow(sr, wr, near(sr, wr, 'R', Ed+np.array([-1., 0, .75])*dip[i]), 'R'); e1 = swing_elbow(sr, wr1, near(sr, wr1, 'R', E), 'R'); A0 = frame(H['s0'], H['Eb'], H['pb']).T@H['Db']; A1 = frame(sr, e1, wr1).T@Dr1; Dr = frame(sr, e_, wr)@slerp(A0, A1, s) if s > 0 else H['Db']
        P, R, tl = arm(P, R, 'L', wl, Rg@MXD(H['D']), near(sl, wl, 'L', EL_+np.array([1., 0, .75])*dip[i])); P, R, tr = arm(P, R, 'R', wr, Dr, near(sr, wr, 'R', Ed+np.array([-1., 0, .75])*dip[i]))
        o1, k1, k2 = way(g['off']-.10, g['off']+.30)[i], way(g['off']+.35, g['join']-.35)[i], way(g['join']-.34, g['join']+.06)[i]; lay(P, R, FR_, np.stack([slerp(slerp(slerp(lb[k], lob[k], o1), log[k], k1), lh[k], k2) for k in range(15)])); lay(P, R, FL_, ll)
        at0, at1 = BSQ+[0, 0, 3.], FAR; m_ = (P[EY[0]]+P[EY[1]])/2; e_ = nz(nz(at0-m_)*(1-way(g['gaze']-.06, g['up']-.16)[i])+nz(at1-m_)*way(g['gaze']-.06, g['up']-.16)[i]); eyes(P, R, m_+e_*400); smile(P, R, .16+.84*one[i], .13+.87*two[i]); blink(P, R, bl[i]); PP.append(P); RR.append(R); CC.append(c); GG.append(Rg); EE.append([P[IX['Bip01 R Forearm']], P[IX['Bip01 L Forearm']], [tr, tl, 0]])
    return np.stack(PP), np.stack(RR), np.stack(CC), np.stack(GG), np.array(EE), one
if __name__ == '__main__':
    H = plan() if 'keep' not in sys.argv else pickle.load(open(B+'look.pkl', 'rb'))
    P, R, c, Rg, E, sm = move(H); np.savez(B+'look.npz', P=P, R=R, c=c, Rg=Rg, sm=sm)
    d = np.linalg.norm(np.diff(P[:, hR], axis=0), axis=1); print('right hand fastest, cm a picture', d.max().round(2), 'at', d.argmax(), 'change', np.abs(np.diff(d)).max().round(2)); d = np.linalg.norm(np.diff(P[:, hL], axis=0), axis=1); print('left hand fastest', d.max().round(2), 'at', d.argmax(), 'change', np.abs(np.diff(d)).max().round(2))
    b = np.array([[bent(P[k], R[k], S) for S in 'RL'] for k in range(N)]); print('wrists bent most', b.max(0).round(1), 'at', b.argmax(0)); print('forearms turned most', np.abs(E[:, 2, :2]).max(0).round(1)); print('left elbow slides, cm', np.linalg.norm(E[:, 1]-E[-1, 1], axis=1).max().round(2), 'right after it stands', np.linalg.norm(E[int(g_['join']*30):, 0]-E[-1, 0], axis=1).max().round(2), 'right at the start', E[0, 0].round(1))
    n = [round(float(np.linalg.norm(P[k, hR]-(c[k]+Rg[k]@H['p']))*10), 2) for k in range(int(g_['join']*30)+1, N)]; print('right hand off the glasses once it holds them, mm', max(n))
