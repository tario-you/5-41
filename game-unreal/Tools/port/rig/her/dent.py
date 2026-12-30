# dent.py : a sleeve gives way where a chess piece stands in it: the cloth goes in towards the arm, softly, just far enough
import numpy as np, sys
sys.path.insert(0, '/tmp/541/541u/faces/rig'); import pieces as pc
BT = 80.4; PCS = [(np.array([-a[0], 112-a[1]], float), np.array(sorted(pr, key=lambda q: q[1]))) for L_ in (pc.WHITE, pc.BLACK) for n, pr, a in L_]
def depth(v, at, pr): h = v[:, 2]-BT; d = np.linalg.norm(v[:, :2]-at, axis=1)-np.interp(h, pr[:, 1], pr[:, 0]); return np.where(h > pr[-1, 1], np.hypot(np.maximum(d, 0), h-pr[-1, 1]), np.where(h < 0, 9, d))
def dent(v, own, P, IX, skip=(), gap=.10, wide=2.6):   # v: her points now; own: which bone each hangs on most; skip: places of pieces that are elsewhere now
    v = v.copy(); most = 0.
    for S in 'RL':
        for bn, a, b in ((f'Bip01 {S} Forearm', 'Forearm', 'Hand'), (f'Bip01 {S} UpperArm', 'UpperArm', 'Forearm')):
            m = np.nonzero(own == bn)[0]; A, E = P[IX[f'Bip01 {S} {a}']], P[IX[f'Bip01 {S} {b}']]; L = np.linalg.norm(E-A); ax = (E-A)/L
            for at, pr in PCS:
                if any(np.hypot(*(at-s)) < .1 for s in skip): continue
                for _ in range(3):
                    q = v[m]; d = depth(q, at, pr); hit = d < gap
                    if not hit.any(): break
                    c = q[hit].mean(0); t = np.clip((c-A)@ax, 0, L); go = A+ax*t-c; ln = np.linalg.norm(go); go = go/max(ln, 1e-6); w = np.exp(-(np.linalg.norm(q-c, axis=1)/wide)**2)
                    for s in np.arange(.1, 4.3, .1):
                        if depth(q[hit]+go*(s*w[hit])[:, None], at, pr).min() >= gap: break
                    v[m] = q+go*(s*w)[:, None]; most = max(most, s)
    return v, most
