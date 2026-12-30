# /// script
# requires-python = ">=3.11"
# dependencies = ["numpy"]
# ///
"""limits.py TAKE.json BODY.npz GRIP.json : the largest bend of either wrist, the largest swing of either arm, and how far a carrying sole slides, looked at 30 and at 120 times a second.
In between two pictures the game blends the bones' own turns, straight from one to the next; so does this."""
import sys, json, os, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from kin import *
T = json.load(open(sys.argv[1])); Z = np.load(sys.argv[2]); G = json.load(open(sys.argv[3])); B = Body(T['scene']['body']); I = B.I; F0 = T.get('fps', 30); L30 = np.array(T['local'], float); ld30 = np.array(T['load']); say = lambda *a: print('LIMIT', *a); clean = lambda x: x.replace('-', '').replace('_', '').replace(' ', '')
def finer(hz):
    if hz == F0: return L30, ld30
    x = np.arange(int((len(L30) - 1) * hz / F0 + 1e-6) + 1) * F0 / hz; i = np.minimum(x.astype(int), len(L30) - 2); f = (x - i)[:, None, None]; a, b = L30[i], L30[i + 1]; qa, qb = a[..., 3:], b[..., 3:]; qb = np.where(np.sum(qa * qb, -1, keepdims=True) < 0, -qb, qb); return np.concatenate([a[..., :3] * (1 - f) + b[..., :3] * f, N(qa * (1 - f) + qb * f)], -1), np.stack([np.interp(x, np.arange(len(L30)), l) for l in ld30])
at = {clean(b): i for i, b in enumerate(B.names)}; mp = np.array([at.get(clean(str(b)), 0) for b in Z['bones']]); K = np.where(Z['K'] >= 0, mp[np.maximum(Z['K'], 0)], 0); W = Z['W']; P0 = Z['P'].astype(float); own = K[np.arange(len(K)), W.argmax(1)]
for hz in (30, 120):
    L, ld = finer(hz); n = len(L); p, q = B.world(L[..., :3], L[..., 3:]); d = qm(q, qi(B.q0))
    for s, X in enumerate('LR'):
        f = np.where(np.isin(own, [I[X + 'Foot'], I[X + 'Toe0']]) & (P0[:, 2] < 1.2))[0]; Q = np.zeros((n, len(f), 3))
        for j in range(4): Q += W[f, j][None, :, None] * (qr(d[:, K[f, j]], P0[f] - B.p0[K[f, j]]) + p[:, K[f, j]])
        worst = (0, 0)
        for on, off, _, _ in T['down'][s]:
            a, b = max(0, int(np.ceil(on * hz - 1e-6))), min(n - 1, int(np.floor(off * hz + 1e-6))); run = np.zeros(len(f))
            for m in range(a, b):
                if min(ld[s, m], ld[s, m + 1]) < .03: run[:] = 0; continue
                low = min(Q[m, :, 2].min(), Q[m + 1, :, 2].min()); t_ = (Q[m, :, 2] < low + .6) & (Q[m + 1, :, 2] < low + .6); run = np.where(t_, run + np.linalg.norm(Q[m + 1, :, :2] - Q[m, :, :2], axis=1), 0); worst = max(worst, (run.max(), m / hz))
        say(f'{hz} a second:', X, 'sole slides', round(worst[0], 3), 'cm at most, at', round(worst[1], 2), 's; deepest', round(float(Q[..., 2].min()), 2), 'cm')
p, q = B.world(L30[..., :3], N(L30[..., 3:])); n = len(p); t = np.arange(n) / F0; f0 = {'R': np.array(G['fingers']), 'L': np.array(G['fingers']) * [-1, 1, 1]}; walk = np.array(T['walk']); hips = np.array(T['hips']); chest = qr(qm(q[:, I['Spine2']], qi(B.q0[I['Spine2']])), np.array([0, 1., 0])) * [1, 1, 0]; chest = N(chest); acr = np.cross(chest, [0, 0, 1.])
for X in 'LR':
    fa = N(p[:, I[X + 'Hand']] - p[:, I[X + 'Forearm']]); h = qr(qm(q[:, I[X + 'Hand']], qi(B.q0[I[X + 'Hand']])), np.broadcast_to(f0[X], (n, 3))); w = np.degrees(np.arccos(np.clip(np.sum(fa * h, 1), -1, 1))); r0 = np.degrees(np.arccos(np.clip(N(B.p0[I[X + 'Hand']] - B.p0[I[X + 'Forearm']]) @ f0[X], -1, 1))); say(X, 'wrist: bends', round(float(w.max()), 1), 'degrees at most, at', round(float(t[w.argmax()]), 2), 's; over 28 in', int((w > 28).sum()), 'pictures', [round(float(x), 2) for x in t[w > 28][[0, -1]]] if (w > 28).any() else '', '(in his resting bones', round(float(r0), 1), ')')
    ua = N(p[:, I[X + 'Forearm']] - p[:, I[X + 'UpperArm']]); hd = p[:, I[X + 'Hand']] - p[:, I[X + 'UpperArm']]; sw = np.degrees(np.arctan2(np.sum(ua * chest, 1), -ua[:, 2])); rch = np.sum(hd * chest, 1)
    for nm, a, b in (('coming in', 0, T['scene']['lamp']['reach'] - .1), ('going out', T['scene']['out'], 99)): m = (t >= a) & (t <= b); say(X, 'arm', nm + ': upper arm swings from', round(float(sw[m].min()), 1), 'to', round(float(sw[m].max()), 1), 'degrees =', round(float(np.ptp(sw[m])), 1), '; the hand goes', round(float(np.ptp(rch[m])), 1), 'cm fore and aft')
