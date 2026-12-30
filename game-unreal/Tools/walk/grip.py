# grip.py CALM.json RUN OUT.json : how a recorded hand closes round something, out of a clip that holds a pistol, for take.py's "grip". The first finger lay on a trigger there: it takes the bend of the one beside it.
import sys, json, os, math, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from kin import *
B = Body(sys.argv[1]); p, q, _ = B.clip(sys.argv[2]); l = B.local(p, q)[1]; F = sorted(b for b in B.I if b.startswith('RFinger')); print(F)
m = {b: N(np.mean(np.where(np.sum(l[:, B.I[b]] * l[0, B.I[b]], -1, keepdims=True) < 0, -l[:, B.I[b]], l[:, B.I[b]]), 0)) for b in F}; rest = {b: B.lq[B.I[b]] for b in F}; bent = lambda b: qm(qi(rest[b]), m[b]); deg = lambda r: round(float(2 * np.degrees(np.arccos(min(1, abs(r[3]))))), 1)
print('bends', {b: deg(bent(b)) for b in F})
for a in ('', '1', '2'):
    x, y = 'RFinger1' + a, 'RFinger2' + a
    if x in m and y in m: m[x] = N(qm(rest[x], bent(y)))
# a wire is thinner than a pistol: the same bends, further
f0 = N(B.p0[B.I['RFinger2']] - B.p0[B.I['RHand']]); th = B.p0[B.I['RFinger1']] - B.p0[B.I['RFinger4']]; th = N(th - f0 * (th @ f0)); palm = np.cross(f0, th)
WANT = {'1': (56, 82, 40), '2': (60, 88, 42), '3': (63, 90, 44), '4': (66, 88, 46)}   # all about the line of the knuckles
for f, w in WANT.items():
    tot, up = 0, B.q0[B.I['RHand']]
    for a, d in zip(('', '1', '2'), w): b = 'RFinger' + f + a; tot += d; g = qm(ax(-th, math.radians(tot)), B.q0[B.I[b]]); m[b] = N(qm(qi(up), g)); up = g
lp, lq = B.lp[None], B.lq[None].copy()
for b in F: lq[0, B.I[b]] = m[b]
P, Q = B.world(lp, lq); h = B.I['RHand']; P = P[0] - P[0, h]; J = lambda b: P[B.I[b]]; c = np.zeros(3)
for f in '23': a, b = J('RFinger' + f + '1'), J('RFinger' + f + '2'); d = N(b - a); c += ((a + b) / 2 + N(np.cross(th, d)) * (1.15 if np.cross(th, d) @ (J('RFinger2') * .6 - (a + b) / 2) > 0 else -1.15)) / 2
say = lambda v: [round(float(v @ e), 1) for e in (f0, th, palm)]; print('along the fingers, to the thumb, out of the palm:', {b: say(J(b)) for b in F}); print('the wire', say(c)); json.dump(dict(bones=F, turns=[np.round(m[b], 5).tolist() for b in F], at=np.round(qr(qi(B.q0[h]), c), 3).tolist(), fingers=f0.tolist(), thumb=th.tolist(), palm=palm.tolist()), open(sys.argv[3], 'w'))
