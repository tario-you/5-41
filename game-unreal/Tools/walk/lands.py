# /// script
# requires-python = ">=3.11"
# dependencies = ["numpy"]
# ///
"""lands.py DIR : the picture at which each foot comes down, in all three takes side by side, seen on the soles themselves; for cutting from one pair to the other."""
import sys, json, os, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from kin import *
D = sys.argv[1]; clean = lambda x: x.replace('-', '').replace('_', '').replace(' ', ''); R = {}
for k in ('bare', 'boots', 'shoes'):
    T = json.load(open(f'{D}/take_{k}.json')); st = max(1, round(T['fps'] / 30)); Z = np.load(f'{D.split("/frozen")[0].rstrip("/")}/feet/man_{k}.npz'); B = Body(T['scene']['body']); I = B.I; L = np.array(T['local'], float)[::st]; p, q = B.world(L[..., :3], L[..., 3:]); d = qm(q, qi(B.q0)); at = {clean(b): i for i, b in enumerate(B.names)}; mp = np.array([at.get(clean(str(b)), 0) for b in Z['bones']]); K = np.where(Z['K'] >= 0, mp[np.maximum(Z['K'], 0)], 0); W = Z['W']; P0 = Z['P'].astype(float); own = K[np.arange(len(K)), W.argmax(1)]
    for s, X in enumerate('LR'):
        f = np.where(np.isin(own, [I[X + 'Foot'], I[X + 'Toe0']]) & (P0[:, 2] < 2))[0]; z = sum(W[f, j][None] * (qr(d[:, K[f, j]], P0[f] - B.p0[K[f, j]]) + p[:, K[f, j]])[..., 2] for j in range(4)).min(1)
        for on, off, _, _ in T['down'][s]:
            if 0 < on * 30 < len(z) - 1:
                a = int(np.ceil(on * 30 - 1e-6)); w = range(max(0, a - 4), min(len(z), a + 3)); hit = next((m for m in w if z[m] < .15), None); R.setdefault((on, 'left' if s == 0 else 'right'), {})[k] = (hit, round(float(z[a - 1]), 2), round(float(z[min(a, len(z) - 1)]), 2))
for (on, s), v in sorted(R.items()): print('LANDS', f'{on:5.2f} s', s.ljust(5), 'first picture on the floor:', {k: x[0] for k, x in v.items()}, ' sole over the floor one picture before and at it, cm:', {k: x[1:] for k, x in v.items()})
