# fall.py IN.json OUT.json [PICTURE.png] : the recorded falls stop halfway, because they were made to be handed over to physics. This is the physics: joints, bones that keep their length, knees that only bend one way, weight, and mud
import json, sys, math, zlib, numpy as np
IN, OUT = sys.argv[1:3]; PIC = sys.argv[3] if len(sys.argv) > 3 else None; D = json.load(open(IN)); FPS = 30; SUB = 8; H = 1 / (FPS * SUB); nrm = lambda v: v / max(1e-9, np.linalg.norm(v))
# quaternions as x, y, z, w
def mul(a, b): ax, ay, az, aw = a; bx, by, bz, bw = b; return np.array([aw * bx + ax * bw + ay * bz - az * by, aw * by - ax * bz + ay * bw + az * bx, aw * bz + ax * by - ay * bx + az * bw, aw * bw - ax * bx - ay * by - az * bz])
def inv(q): return np.array([-q[0], -q[1], -q[2], q[3]])
def rot(q, v): u = q[:3]; return v + 2 * np.cross(u, np.cross(u, v) + q[3] * v)
def swing(a, b):
    a, b = nrm(a), nrm(b); d = float(a @ b)
    if d < -.9999: x = nrm(np.cross(a, [1, 0, 0]) if abs(a[0]) < .9 else np.cross(a, [0, 1, 0])); return np.array([*x, 0.])
    q = np.array([*np.cross(a, b), 1 + d]); return q / np.linalg.norm(q)
def frame(x, up): x = nrm(x); z = nrm(up - x * (up @ x)); return np.stack([x, np.cross(z, x), z], 1)
def quat(m):
    t = np.trace(m)
    if t > 0: s = math.sqrt(t + 1) * 2; q = [(m[2, 1] - m[1, 2]) / s, (m[0, 2] - m[2, 0]) / s, (m[1, 0] - m[0, 1]) / s, s / 4]
    else:
        i = int(np.argmax(np.diag(m))); j, k = (i + 1) % 3, (i + 2) % 3; s = math.sqrt(max(1e-9, 1 + m[i, i] - m[j, j] - m[k, k])) * 2; q = [0] * 4; q[i] = s / 4; q[3] = (m[k, j] - m[j, k]) / s; q[j] = (m[j, i] + m[i, j]) / s; q[k] = (m[k, i] + m[i, k]) / s
    q = np.array(q); return q / np.linalg.norm(q)
def slerp(a, b, t):
    d = float(a @ b); b = -b if d < 0 else b; d = abs(d)
    if d > .9995: q = a + (b - a) * t
    else: th = math.acos(d); q = (math.sin((1 - t) * th) * a + math.sin(t * th) * b) / math.sin(th)
    return q / np.linalg.norm(q)
J = ['Pelvis', 'L Thigh', 'R Thigh', 'Neck', 'L UpperArm', 'R UpperArm', 'Head', 'L Forearm', 'R Forearm', 'L Hand', 'R Hand', 'L Calf', 'R Calf', 'L Foot', 'R Foot', 'L Toe0', 'R Toe0', 'back']; I = {k: i for i, k in enumerate(J)}
PE, LH, RH, NE, LS, RS, HD, LE, RE, LW, RW, LK, RK, LA, RA, LT, RT, BK = range(18)
RAD = np.array([11, 10, 10, 10, 8, 8, 10, 5, 5, 4, 4, 7, 7, 6, 6, 4, 4, 10.]); MASS = np.array([12, 8, 8, 8, 6, 6, 5, 2.5, 2.5, 1.2, 1.2, 5, 5, 2, 2, 1, 1, 7.]); IM = 1 / MASS
RODS = [(PE, LH, 1), (PE, RH, 1), (LH, RH, 1), (LS, RS, 1), (NE, LS, 1), (NE, RS, 1), (NE, BK, 1), (LS, BK, 1), (RS, BK, 1), (PE, NE, .8), (LH, LS, .25), (RH, RS, .25), (LH, RS, .25), (RH, LS, .25), (PE, BK, .35), (HD, NE, 1), (HD, LS, .10), (HD, RS, .10), (HD, BK, .06), (LS, LE, 1), (LE, LW, 1), (RS, RE, 1), (RE, RW, 1), (LH, LK, 1), (LK, LA, 1), (RH, RK, 1), (RK, RA, 1), (LA, LT, 1), (RA, RT, 1), (LK, LT, .35), (RK, RT, .35)]
NEAR = [(LH, LA, 34), (RH, RA, 34), (LK, RK, 13), (LA, RA, 12), (LK, RA, 11), (RK, LA, 11), (LS, LW, 20), (RS, RW, 20), (LE, PE, 20), (RE, PE, 20), (LW, PE, 17), (RW, PE, 17), (LE, NE, 21), (RE, NE, 21), (LW, NE, 17), (RW, NE, 17), (HD, PE, 50), (LK, NE, 34), (RK, NE, 34), (LW, HD, 15), (RW, HD, 15), (LW, BK, 20), (RW, BK, 20), (LE, BK, 18), (RE, BK, 18)]
from numba import njit
RA_, RB_, RS_ = (np.array([r[k] for r in RODS], dtype=t) for k, t in ((0, np.int64), (1, np.int64), (2, np.float64))); NA_, NB_, NL_ = (np.array([r[k] for r in NEAR], dtype=t) for k, t in ((0, np.int64), (1, np.int64), (2, np.float64)))
@njit(cache=True)
def step(p, q, t, rl, IM, RAD, A, B, St, NA, NB, NL, SGN, H):
    dot = lambda a, b: a[0] * b[0] + a[1] * b[1] + a[2] * b[2]; leg = max(0., 1 - t / .22)   # he has not been told yet: the legs go on holding him for a fifth of a second
    for i in range(18):
        for j in range(3): v = (p[i, j] - q[i, j]) * .9985; q[i, j] = p[i, j]; p[i, j] += v
        p[i, 2] -= 981 * H * H
    for k in range(14):
        for r in range(len(A)):
            a, b = A[r], B[r]; d = p[b] - p[a]; l = math.sqrt(dot(d, d)) + 1e-9; c = d * ((l - rl[r]) / l * St[r] / (IM[a] + IM[b])); p[a] += c * IM[a]; p[b] -= c * IM[b]
        for r in range(len(NA)):
            a, b = NA[r], NB[r]; d = p[b] - p[a]; l = math.sqrt(dot(d, d)) + 1e-9
            if l < NL[r]: c = d * ((l - NL[r]) / l * .7 / (IM[a] + IM[b])); p[a] += c * IM[a]; p[b] -= c * IM[b]
        x = p[2] - p[1]; up = p[3] - p[0]; fw = np.array([up[1] * x[2] - up[2] * x[1], up[2] * x[0] - up[0] * x[2], up[0] * x[1] - up[1] * x[0]]); fw = fw * (SGN / (math.sqrt(dot(fw, fw)) + 1e-9)); un = up / (math.sqrt(dot(up, up)) + 1e-9)   # which way he faces
        for h, kn, an in ((1, 11, 13), (2, 12, 14)):
            m = (p[h] + p[an]) * .5; o = dot(p[kn] - m, fw); e = p[an] - p[h]; ln = math.sqrt(dot(e, e)) + 1e-9
            if o < 1.5: g = fw * ((1.5 - o) * .35); p[kn] += g; p[h] -= g * .4; p[an] -= g * .9
            if leg > 0 and ln < 70: c = e * ((70 - ln) / ln * .05 * leg); p[h] -= c * .25; p[an] += c
            w = dot(p[kn] - p[h], fw)
            if w < -14: g = fw * ((-14 - w) * .3); p[kn] += g; p[0] -= g * .4167   # a thigh only goes back so far
        for h, e_, w_ in ((4, 7, 9), (5, 8, 10)):
            m = (p[h] + p[w_]) * .5; o = dot(p[e_] - m, fw)
            if o > 1: g = fw * ((1 - o) * .25); p[e_] += g; p[w_] -= g * .8; p[h] -= g * .2567   # and an elbow the other way
        z = dot(p[6] - p[3], un)
        if z < 4: g = un * ((4 - z) * .3); p[6] += g; p[3] -= g * .625   # a neck does not fold
        for i in range(18):
            if p[i, 2] < RAD[i]: p[i, 2] = RAD[i]
    mx = 900 * H
    for i in range(18):
        if p[i, 2] < RAD[i] + .05: q[i, 0] = p[i, 0] - (p[i, 0] - q[i, 0]) * .72; q[i, 1] = p[i, 1] - (p[i, 1] - q[i, 1]) * .72; q[i, 2] = p[i, 2]
        m = p[i] - q[i]; l = math.sqrt(dot(m, m)); f = (mx / l if l > mx else 1.) * (.965 if t > .9 else 1.); q[i] = p[i] - m * f   # and settles
def solve(P0, V0, secs, seed):
    p = P0.copy(); q = p - V0 * H; rl = np.linalg.norm(P0[RA_] - P0[RB_], axis=1); out = [p.copy()]
    for f in range(int(secs * FPS)):
        for s in range(SUB): step(p, q, (f * SUB + s) * H, rl, IM, RAD, RA_, RB_, RS_, NA_, NB_, NL_, SGN, H)
        out.append(p.copy())
    return out
FALLS = [('MM_Death_Back_01', .42, 0), ('MM_Death_Front_01', .36, 1), ('MM_Death_Front_02', .55, 2), ('MM_Death_Front_03', .50, 3), ('MM_Death_Left_01', .52, 4), ('MM_Death_Right_01', .48, 5), ('MM_Death_Back_01', .16, 6), ('MM_Death_Front_01', .72, 7)]
res = {}; shots = []
for n, d in D.items():
    B = d['bones']; up = d['up']; key = lambda b: b.replace('-', ' ').replace('_', ' ').replace('Bip01 ', ''); at = {key(b): i for i, b in enumerate(B)}; res[n] = {}
    for fi, (src, cut, sd) in enumerate(FALLS):
        F = np.array(d['falls'][src]); c = int(round(cut * (len(F) - 1))); X = F[:, :, :3]; Q = F[:, :, 3:]; ix = [at[j] for j in J[:-1]]
        def pts(f):
            P = np.zeros((18, 3)); P[:17] = X[f][ix]; hd = nrm(P[HD] - P[NE]); P[HD] = P[HD] + hd * 7; u = nrm(P[NE] - P[PE]); s = nrm(P[RS] - P[LS]); b = np.cross(u, s); P[BK] = P[NE] - u * 22; return P, b
        P, b = pts(0); toes = (P[LT] - P[LA] + P[RT] - P[RA]) / 2; SGN = 1. if np.cross(P[NE] - P[PE], P[RH] - P[LH]) @ toes > 0 else -1.; P, b = pts(c); P1, _ = pts(max(0, c - 1)); fwd = nrm(np.cross(P[NE] - P[PE], P[RH] - P[LH])) * SGN; P[BK] -= fwd * 13; r = np.random.default_rng(zlib.crc32(f'{sd}'.encode()))
        V = (P - P1) * FPS; V[BK] = V[NE]; V *= .85; push = {0: 90, 1: -120, 2: -60, 3: -60, 4: 0, 5: 0, 6: 130, 7: -60}[sd]; V[[NE, LS, RS, HD, BK]] += fwd * push; V[[LS, LW, LE]] += r.normal(0, 38, 3); V[[RS, RW, RE]] -= r.normal(0, 38, 3)
        S = solve(P, V, 1.75, sd); C0 = X[c]; R0 = Q[c]; comp = [np.array(Q[f]) for f in range(c + 1)]; loc = [np.array(X[f]) for f in range(c + 1)]; ref = S[0]
        FP0, FC0 = frame(ref[RH] - ref[LH], ref[NE] - ref[PE]), frame(ref[RS] - ref[LS], ref[NE] - ref[BK] + (ref[NE] - ref[PE]) * .4)
        for s in S[1:]:
            Dp = quat(frame(s[RH] - s[LH], s[NE] - s[PE]) @ FP0.T); Dc = quat(frame(s[RS] - s[LS], s[NE] - s[BK] + (s[NE] - s[PE]) * .4) @ FC0.T); de = lambda par, a, z: mul(swing(rot(par, ref[z] - ref[a]), s[z] - s[a]), par); Dh = de(Dc, NE, HD); dl = {'Pelvis': Dp, 'Spine': slerp(Dp, Dc, .33), 'Spine1': slerp(Dp, Dc, .66), 'Spine2': Dc, 'Neck': slerp(Dc, Dh, .5), 'Head': Dh}
            for sd_, S_, E_, W_, H_, K_, A_, T_ in (('L', LS, LE, LW, LH, LK, LA, LT), ('R', RS, RE, RW, RH, RK, RA, RT)): ua = de(Dc, S_, E_); fa = de(ua, E_, W_); th = de(Dp, H_, K_); ca = de(th, K_, A_); ft = de(ca, A_, T_); dl.update({sd_ + ' UpperArm': ua, sd_ + ' Forearm': fa, sd_ + ' Hand': fa, sd_ + ' Thigh': th, sd_ + ' Calf': ca, sd_ + ' Foot': ft})
            DD = [None] * len(B); NQ = np.zeros_like(R0); NX = np.zeros_like(C0)
            for i, bn in enumerate(B):
                u = up[i]
                if u < 0: DD[i] = np.array([0, 0, 0, 1.]); NQ[i] = R0[i]; NX[i] = C0[i]; continue
                DD[i] = dl.get(key(bn), DD[u]); q = mul(DD[i], R0[i]); NQ[i] = q / np.linalg.norm(q); NX[i] = s[PE] if key(bn) == 'Pelvis' else NX[u] + rot(DD[u], C0[i] - C0[u])
            comp.append(NQ); loc.append(NX)
        tr = {}
        for i, bn in enumerate(B):
            u = up[i]; ps, rs = [], []; last = None
            for f in range(len(comp)):
                if u < 0: pv, qv = loc[f][i], comp[f][i]
                else: iq = inv(comp[f][u]); pv = rot(iq, loc[f][i] - loc[f][u]); qv = mul(iq, comp[f][i])
                if last is not None and last @ qv < 0: qv = -qv
                last = qv; ps.append([round(float(v), 4) for v in pv]); rs.append([round(float(v), 6) for v in qv])
            tr[bn] = (ps, rs)
        res[n][f'MM_Fall_{fi + 1:02d}'] = {'from': src, 'n': len(comp), 'tracks': tr}
        e = S[-1]; print('HIGH' if max(q[HD][2] for q in S) > 190 else 'ok', n, fi + 1, src, 'frames', len(comp), 'hip %.0f neck %.0f head %.0f knees %.0f %.0f feet %.0f %.0f still %.2f' % (e[PE][2], e[NE][2], e[HD][2], e[LK][2], e[RK][2], e[LA][2], e[RA][2], np.abs(S[-1] - S[-2]).max())); shots.append((n, fi, [loc[k][ix] for k in (0, c, c + 6, c + 12, c + 20, len(loc) - 1)]))
json.dump(res, open(OUT, 'w'))
if PIC:
    import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
    L = [(PE, NE), (NE, HD), (NE, LS), (NE, RS), (LS, LE), (LE, LW), (RS, RE), (RE, RW), (PE, LH), (PE, RH), (LH, LK), (LK, LA), (LA, LT), (RH, RK), (RK, RA), (RA, RT)]; S8 = shots[:8]; fig, ax = plt.subplots(8, 6, figsize=(18, 20))
    for i, (n, fi, ps) in enumerate(S8):
        for j, p in enumerate(ps):
            a = ax[i, j]
            for k, (x, y) in enumerate(L): g = lambda q: (q[1] * .8 + q[0] * .6, q[2] + (q[0] * .8 - q[1] * .6) * .18); A, Z = g(p[x]), g(p[y]); a.plot([A[0], Z[0]], [A[1], Z[1]], color='#c33' if k in (4, 5, 10, 11, 12) else '#246' if k in (6, 7, 13, 14, 15) else '#222', lw=3)
            o = g(p[0]); a.set_xlim(o[0] - 110, o[0] + 110); a.set_ylim(-30, 180); a.set_aspect('equal'); a.axis('off'); a.plot([o[0] - 110, o[0] + 110], [0, 0], color='#aaa', lw=1)
    plt.tight_layout(); plt.savefig(PIC, dpi=60)
