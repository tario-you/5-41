# scene.py : the man at the table: where things stand, his seat, what his joints may do, his hands
from solve import *
from grip import solve as grip, pose as rpose, bx, fk, sdf, elbow as _elb
PELV = np.array([0, -1., 55.5]); TT = 75.5; BT = 76.9; hR, hL = IX['Bip01 R Hand'], IX['Bip01 L Hand']; REST0 = full(RF.p, RF.R)
TURN = {'Bip01 Spine': rot(X, -4), 'Bip01 Spine1': rot(X, -4), 'Bip01 Spine2': rot(X, -3), 'Bip01 Neck': rot(X, -8), 'Bip01 Head': rot(X, -18), 'Bip01 L Thigh': rot(X, 83), 'Bip01 R Thigh': rot(X, 83), 'Bip01 L Calf': rot(X, -86), 'Bip01 R Calf': rot(X, -86)}
def body_limits():   # what a person's joints do, in degrees from how he was made; stiff: how unwilling
    o = [lim('Bip01 Spine', (-4, 4), (-5, 5), (-14, 14), .85), lim('Bip01 Spine1', (-5, 5), (-6, 6), (-16, 16), .7), lim('Bip01 Spine2', (-6, 6), (-6, 6), (-16, 16), .7), lim('Bip01 Neck', 0, 0, 0, 1)]
    for S in 'RL': o += [lim(f'Bip01 {S} Clavicle', (-4, 4), (-14, 14), (-14, 14), .75), lim(f'Bip01 {S} Forearm', (-85, 85), 0, (-16, 125), 0), lim(f'Bip01 {S} Hand', (-30, 30), (-14, 14), (-40, 40), .1)]
    return o
def hand_limits(S):
    o = []
    for f in (1, 2, 3, 4): m = MADE[f]; o += [lim(f'Bip01 {S} Finger{f}', (-5, 5), (-14, 14), (m[0]-88, m[0]+5), 0), lim(f'Bip01 {S} Finger{f}1', 0, 0, (m[1]-100, m[1]-5), 0), lim(f'Bip01 {S} Finger{f}2', 0, 0, (m[2]-55, m[2]-5), 0)]
    return o + [lim(f'Bip01 {S} Finger0', (-25, 25), (-45, 45), (-40, 40), 0), lim(f'Bip01 {S} Finger01', 0, 0, (-45, 8), 0), lim(f'Bip01 {S} Finger02', 0, 0, (-45, 8), 0)]
def aim(S, F, N):   # the hand's turn in the world so that it points along F with the palm to N (as turned from how he was made)
    s = np.array([1., 1, 1]) if S == 'R' else np.array([-1., 1, 1]); f0, n0 = F0*s, N0*s; F = nz(np.array(F, float)); N = np.array(N, float); N = nz(N-F*(N@F)); return np.stack([F, N, np.cross(F, N)], 1) @ np.stack([f0, n0, np.cross(f0, n0)], 1).T
def hand_on(P, R, S, D, q):   # turns the hand by D where the arm has it and bends the fingers by q degrees (as doctors measure)
    P, R = P.copy(), R.copy(); h = IX[f'Bip01 {S} Hand']; p = P[h]; a = rpose(p, D, q) if S == 'R' else rpose(MX@p, MX@D@MX, q)
    for n, (v, m) in a.items(): i = IX[n.replace(' R ', f' {S} ')]; P[i], R[i] = (v, m@RF.R[i]) if S == 'R' else (MX@v, MX@m@MX@RF.R[i])
    return P, R
def padsat(S, p, D, q): o = fk(q); d = D if S == 'R' else MX@D@MX; w = p if S == 'R' else MX@p; r = np.array([w + d@o[f][2][0] for f in range(5)]); return r if S == 'R' else r@MX
def swing_elbow(s, w, psi, S):   # the elbow on its circle: psi 0 straight out to the side, 90 straight down
    a, L1, L2 = w-s, np.linalg.norm(LP[IX[f'Bip01 {S} Forearm']]), np.linalg.norm(LP[IX[f'Bip01 {S} Hand']]); L = min(np.linalg.norm(a), L1+L2-.05); d = nz(a); k = (L1*L1-L2*L2+L*L)/(2*L); h = np.sqrt(max(L1*L1-k*k, 0)); dn = nz(np.array([0, 0, -1.])-d*-d[2]); out = nz(np.cross(d, dn)); out = out*(1 if (out[0] < 0) == (S == 'R') else -1); r = np.radians(psi); return s + d*k + h*(out*np.cos(r)+dn*np.sin(r))
def arm(P, R, S, w, D, psi, share=.5):   # lays an arm on: shoulder where it is, elbow on its circle, wrist at w, hand turned by D. share: how much of the forearm's own turning the forearm takes (the cuff hides the rest)
    P, R = P.copy(), R.copy(); u, f, h = [IX[f'Bip01 {S} {x}'] for x in ('UpperArm', 'Forearm', 'Hand')]; s = P[u]; e = swing_elbow(s, w, psi, S); a, b = nz(e-s), nz(w-e); y = nz(b-a*(a@b)); R[u] = np.stack([a, y, np.cross(a, y)], 1); P[f] = s+R[u]@LP[f]; th = np.degrees(np.arctan2(b@y, b@a)); F_ = R[u]@rot(Z, th); H_ = D@RF.R[h]; m = mq(F_.T@H_@LR[h].T); tw = np.degrees(2*np.arctan2(m[0], m[3])); tw = (tw+180) % 360-180; R[f] = F_@rot(X, tw*share); P[h] = P[f]+R[f]@LP[h]; R[h] = H_
    for i in range(len(NAMES)):
        if UP[i] == h or (UP[i] >= 0 and UP[UP[i]] == h) or (UP[i] >= 0 and UP[UP[i]] >= 0 and UP[UP[UP[i]]] == h): P[i] = P[UP[i]]+R[UP[i]]@LP[i]; R[i] = R[UP[i]]@LR[i]
    return P, R, tw
def local(R, i): return R[UP[i]].T@R[i]
def off(R, n): q = mq(LR[IX[n]].T@local(R, IX[n])); q = q if q[3] > 0 else -q; a = 2*np.degrees(np.arccos(np.clip(q[3], -1, 1))); return (q[:3]/max(np.linalg.norm(q[:3]), 1e-9)*a).round(1).tolist()   # a joint's turning from how he was made, about its own axes
def angles(R, S='R'):   # what the joints of a hand have come to, in degrees between the bones
    s = np.array([1., 1, 1]) if S == 'R' else np.array([-1., 1, 1]); D = R[IX[f'Bip01 {S} Hand']]@RF.R[IX[f'Bip01 {S} Hand']].T; out = {}
    for f in range(5):
        pr = D; o = []
        for k, e in enumerate(('', '1', '2')): i = IX[f'Bip01 {S} Finger{f}{e}']; d = R[i]@RF.R[i].T; l = pr.T@d; ax = AX[f]*s*(1 if S == 'R' else -1); v = np.array([l[2, 1]-l[1, 2], l[0, 2]-l[2, 0], l[1, 0]-l[0, 1]])/2; an = np.degrees(np.arctan2(v@ax, (np.trace(l)-1)/2)); o.append(round(float(an + (MADE[f][k] if f else 0)))); pr = d
        out[f] = o
    return out
def bent(P, R, S='R'): e, w = P[IX[f'Bip01 {S} Forearm']], P[IX[f'Bip01 {S} Hand']]; s = np.array([1., 1, 1]) if S == 'R' else np.array([-1., 1, 1]); h = IX[f'Bip01 {S} Hand']; return float(np.degrees(np.arccos(np.clip(nz(w-e)@(R[h]@RF.R[h].T@(F0*s)), -1, 1))))
part = lambda *w: np.isin(JJ[:, 0], [IX[n] for n in NAMES if any(x in n for x in w)])
SK = dict(handR=part('R Hand', 'R Finger'), handL=part('L Hand', 'L Finger'), foreR=part('R Forearm'), foreL=part('L Forearm'), upR=part('R UpperArm'), upL=part('L UpperArm'), trunk=part('Pelvis', 'Spine', 'Thigh'))
BY = 34; PV, PF = lathe(PAWN); I9 = np.eye(3).reshape(-1)
def see(name, Pp, Rr, pawn): V = np.stack([skin(a, b, RF) for a, b in zip(Pp, Rr)]); tv, tf = bx((-62, 19, 72), (62, 98, TT)); bv, bf = bx((-22, BY, TT), (22, BY+44, BT)); np.savez(B+name, V=V.astype(np.float32), pawn=np.array([np.r_[a, I9] if len(a) == 3 else a for a in pawn]), pawnv=PV, pawnf=PF, v_table=tv, f_table=tf, v_light=bv, f_light=bf); return V
from pieces import *
LB, LHR, LHL = body_limits(), hand_limits('R'), hand_limits('L')
