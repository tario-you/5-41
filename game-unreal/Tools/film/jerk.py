#!/usr/bin/env python3
"""jerk.py FILM... : the whole picture jumps to one side for one or two pictures and comes back (a twitch of the lens, not a step or a turn). Shift of each picture against the one before, by phase correlation, in hundredths of the picture's width."""
import sys, numpy as np; sys.path.insert(0, __file__.rsplit('/', 1)[0]); from flash import pictures, W, H
def look(f):
    w = np.outer(np.hanning(H), np.hanning(W)); last = None; D = []
    for p in pictures(f):
        g = p.mean(axis=2); F = np.fft.rfft2((g - g.mean()) * w)
        if last is None: D.append((0, 0, 1)); last = F; continue
        c = F * np.conj(last); r = np.fft.irfft2(c / (np.abs(c) + 1e-3), s=(H, W)); k = int(r.argmax()); y, x = divmod(k, W); last = F
        def sub(a, i, n):   # finer than a dot
            u, v, z = a[(i - 1) % n], a[i], a[(i + 1) % n]; d = u - 2 * v + z; return i + (0 if d == 0 else .5 * (u - z) / d)
        fx, fy = sub(r[y], x, W), sub(r[:, x], y, H); fx = fx - W if fx > W / 2 else fx; fy = fy - H if fy > H / 2 else fy; D.append((fx / W * 100, fy / W * 100, r.max()))
    D = np.array(D); out = []
    for i in range(3, len(D) - 4):
        a = D[i, :2]; m = np.hypot(*a)
        if not .7 < m < 25 or D[i, 2] < .08: continue
        for k in (1, 2):
            b = D[i + k, :2]
            if D[i + k, 2] >= .08 and np.hypot(*(a + b)) < .45 * m and np.hypot(*b) > .5 * m and max(np.hypot(*D[j, :2]) for j in (i - 1, i - 2, i + k + 1, i + k + 2)) < .5 * m: out.append(f'{i / 30:.2f} s ({a[0]:+.1f} {a[1]:+.1f}, {k})'); break
    return f"{f.split('/')[-1]}: " + ('; '.join(out) or 'steady')
for f in sys.argv[1:]: print(look(f), flush=True)
