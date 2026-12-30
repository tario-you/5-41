# /// script
# dependencies = ["numpy","scipy"]
# ///
# works.py OUTDIR [slat] [frame] [lever] [stand] [filler] [gauge] [glass] : Works No. 4, the belt and the machine he works at. Metres, y up; frame and filler stand where they stand in the game (x right, z towards the wall behind him), the rest round its own middle.
# Surfaces: 0 iron painted black, 1 bare steel, 2 brass, 3 iron painted green, 4 explosive gone hard, 5 enamel plate, 6 red knob, 7 glass, 8 lagging. A corner's numbers: R worn bare, G oil and grease, B which one, A dust. Ours, all of it
import sys, os; OUT, ONLY = sys.argv[1], sys.argv[2:]; here = os.path.dirname(os.path.abspath(__file__)); sys.argv = ['things.py', OUT, 'none']; exec(open(here + '/things.py').read().split('# ---- a sandbag')[0]); want = lambda n: not ONLY or n in ONLY; R = np.random.default_rng(1916); A_ = lambda *v: np.array(v, float)
exec('def tube' + open(here + '/things.py').read().split('\ndef tube')[1].split('\ndef ball')[0]) if 'tube' not in globals() else None
def ears(p):   # triangles over a flat outline without holes
    p = np.asarray(p, float); idx = list(range(len(p))); cr = lambda a, b, c: (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0]); area = sum(p[i][0] * p[(i + 1) % len(p)][1] - p[(i + 1) % len(p)][0] * p[i][1] for i in range(len(p))); idx = idx if area > 0 else idx[::-1]; out = []; stuck = 0
    while len(idx) > 3 and stuck < 2 * len(idx) + 5:
        a, b, c = idx[0], idx[1], idx[2]; ok = cr(p[a], p[b], p[c]) > 1e-14
        if ok:
            q = p[[i for i in idx if i not in (a, b, c)]]; s = [(v[1][0] - v[0][0]) * (q[:, 1] - v[0][1]) - (v[1][1] - v[0][1]) * (q[:, 0] - v[0][0]) for v in ((p[a], p[b]), (p[b], p[c]), (p[c], p[a]))]; ok = not ((s[0] >= -1e-14) & (s[1] >= -1e-14) & (s[2] >= -1e-14)).any()
        if ok: out.append((a, b, c)); idx.pop(1); stuck = 0
        else: idx.append(idx.pop(0)); stuck += 1
    out.append(tuple(idx[:3])); return np.array(out)
def bev(P, b=.002, closed=True, near=4):   # knocks the corners of an outline off and marks them: they are where the paint goes first
    P = np.asarray(P, float); n = len(P); q, w = [], []
    for i in range(n):
        if not closed and i in (0, n - 1): q.append(P[i]); w.append(0); continue
        a, c, e = P[i - 1] - P[i], P[(i + 1) % n] - P[i], P[i]; la, lc = np.linalg.norm(a), np.linalg.norm(c); a, c = a / la, c / lc
        if a @ c < -.94: q.append(e); w.append(0); continue
        d = min(b, la * .3, lc * .3); f = [min(d * near, la * .45), min(d * near, lc * .45)]; m = e + (a + c) * d * .38; q += [e + a * f[0], e + a * d, m, e + c * d, e + c * f[1]]; w += [0, .8, 1, .8, 0]
    return np.array(q), np.array(w, float)
def turnto(ax, up=(0, 1, 0)):   # x' y' z' of a piece whose z' is to lie along ax
    z = np.asarray(ax, float); z = z / np.linalg.norm(z); u = np.asarray(up, float); u = u if abs(u @ z) < .95 else A_(1, 0, 0); x = np.cross(u, z); x /= np.linalg.norm(x); return np.stack([x, np.cross(z, x), z], 1)
def inset(P, D):   # the outline drawn in by D, corner by corner; which of bev's points belongs to which corner
    P = np.asarray(P, float); n = len(P); ar = (P[:, 0] * np.roll(P[:, 1], -1) - np.roll(P[:, 0], -1) * P[:, 1]).sum(); e = np.roll(P, -1, 0) - P; e /= np.linalg.norm(e, axis=1)[:, None]; m = np.stack([-e[:, 1], e[:, 0]], 1) * np.sign(ar); m0 = np.roll(m, 1, 0); Q_ = P + (m + m0) / np.maximum(1 + (m * m0).sum(1), .35)[:, None] * D; back = -np.roll(e, 1, 0); one = (back * e).sum(1) < -.94; return Q_, np.concatenate([[i] * (1 if one[i] else 5) for i in range(n)])
def fill(P):   # its flat face: every bit of it, or say so
    t = ears(P); q = P[t]; a = abs((P[:, 0] * np.roll(P[:, 1], -1) - np.roll(P[:, 0], -1) * P[:, 1]).sum()) / 2; b = np.abs((q[:, 1, 0] - q[:, 0, 0]) * (q[:, 2, 1] - q[:, 0, 1]) - (q[:, 1, 1] - q[:, 0, 1]) * (q[:, 2, 0] - q[:, 0, 0])).sum() / 2; return t, abs(a - b) < .01 * a
OPEN = [0]; KN = [0]
def solid(o, poly, t, b=.002, T=np.eye(3), at=(0, 0, 0), m=0, oil=0, nz=1, wear=1.0, paint=None, mid=True, dust=0):   # an outline (x, y) given a thickness along z, every edge broken
    KN[0] += 1; q, w = bev(poly, b); w = w * wear; n = len(q); a, c = np.roll(q, 1, 0) - q, np.roll(q, -1, 0) - q; e = np.roll(q, -1, 0) - np.roll(q, 1, 0); nor = np.stack([-e[:, 1], e[:, 0]], 1) / np.maximum(np.linalg.norm(e, axis=1), 1e-9)[:, None]; ar = (q[:, 0] * np.roll(q[:, 1], -1) - np.roll(q[:, 0], -1) * q[:, 1]).sum(); nor = nor if ar > 0 else -nor   # inwards
    thin = abs(ar) / np.linalg.norm(e / 2, axis=1).sum(); b = min(b, t * .3, thin * .28); zs = [-t / 2] + list(np.linspace(-t / 2 + b, t / 2 - b, nz + 1)) + [t / 2]; rows = [(q + nor * b, zs[0], 1.0)] + ([(q, -t / 2 + b, 1.0), (q, -t / 2 + min(b * 4, t * .4), 0)] if t > 6 * b else [(q, -t / 2 + b, .8)]) + [(q, z, 0) for z in zs[2:-2]] + ([(q, t / 2 - min(b * 4, t * .4), 0), (q, t / 2 - b, 1.0)] if t > 6 * b else [(q, t / 2 - b, .8)]) + [(q + nor * b, zs[-1], 1.0)]
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(np.r_[q, q[:1]], axis=0), axis=1))]; V = np.stack([np.c_[np.r_[r, r[:1]], np.full(n + 1, z)] for r, z, _ in rows]); W_ = np.stack([np.maximum(np.r_[w, w[:1]] * (1 if 1 else 0), k * wear) for _, z, k in rows]); W_[0] = W_[-1] = wear; k_ = KN[0] * .377; UV = np.stack(np.broadcast_arrays(np.r_[s][None] + k_, np.array([z for _, z, _ in rows])[:, None] + k_ * 1.7), -1)
    def out(P, I, U, wr): P = P.reshape(-1, 3); c = np.stack([wr.ravel(), np.full(len(P), oil), np.full(len(P), (KN[0] * .377) % 1), np.full(len(P), dust)], -1).astype(float); c = paint(P, c) if paint else c; o.add(P @ np.asarray(T).T + np.asarray(at), I, U, c, m)
    out(V, grid(len(rows), n + 1), UV, W_)
    for D in (min(b * 4, .35 * thin), .18 * thin, .08 * thin, 0.):
        r3, who = inset(poly, max(D, b)); tri, ok = fill(r3)
        if ok and len(who) == n: break
    OPEN[0] += not ok or len(who) != n; r1 = q + nor * b; r2 = r3[who] if len(who) == n else r1; nr = len(r3)
    for z, sg in ((-t / 2, -1), (t / 2, 1)):
        P = np.c_[np.r_[r1, r1[:1], r2, r2[:1], r3], np.full(2 * n + 2 + nr, z)]; I = np.r_[grid(2, n + 1).reshape(-1, 3), (tri if ar > 0 else tri[:, ::-1]) + 2 * n + 2]; out(P, I if sg > 0 else I[:, ::-1], P[:, :2] + k_, np.r_[np.full(n + 1, wear), np.zeros(n + 1 + nr)])
rect = lambda w, h, x=0, y=0: [(x - w / 2, y - h / 2), (x + w / 2, y - h / 2), (x + w / 2, y + h / 2), (x - w / 2, y + h / 2)]
def block(o, w, h, d, at, m=0, T=np.eye(3), b=.003, **k): solid(o, rect(w, h), d, b, T, at, m, **k)
def lathe(o, prof, n=40, at=(0, 0, 0), T=np.eye(3), m=0, b=.002, oil=0, wear=1.0, a0=0, a1=2 * pi, paint=None, dust=0):   # an outline (radius, height) turned round the upright. No radius at an end: closed there
    KN[0] += 1; q, w = bev(prof, b, False); a = np.linspace(a0, a1, n + 1); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]; r = max(q[:, 0].mean(), .004); P = np.stack([q[:, None, 0] * np.cos(a), np.broadcast_to(q[:, None, 1], (len(q), n + 1)), q[:, None, 0] * np.sin(a)], -1); k_ = KN[0] * .377; c = np.zeros(P.shape[:2] + (4,)); c[..., 0] = w[:, None] * wear; c[..., 1] = oil; c[..., 2] = k_ % 1; c[..., 3] = dust; P2 = P.reshape(-1, 3); c = c.reshape(-1, 4); c = paint(P2, c) if paint else c; o.add(P2 @ np.asarray(T).T + np.asarray(at), grid(len(q), n + 1)[..., ::-1], np.stack(np.broadcast_arrays(a[None] * r + k_, s[:, None] + k_ * 1.7), -1), c, m)
Yup = lambda ax: turnto(ax) @ np.array([[1, 0, 0], [0, 0, -1], [0, 1, 0.]]) if 1 else 0   # what a lathe piece needs for its height to lie along ax
def bolt(o, at, ax, s=.012, m=0, k=0, wear=.8, oil=.0):   # a washer, a six-sided head, the end of the bolt; s: half across the flats
    T = Yup(ax); an = k + R.uniform(0, 1); lathe(o, [(0, 0), (s * 1.55, 0), (s * 1.55, s * .22), (0, s * .22)], 14, at, T, m, .0008, oil, wear * .6); lathe(o, [(0, s * .2), (s * 1.13, s * .2), (s * 1.13, s * 1.0), (s * .92, s * 1.18), (0, s * 1.18)], 6, at, T @ rot(0, an, 0), m, .0010, oil, wear); lathe(o, [(0, s), (s * .55, s), (s * .55, s * 1.7), (s * .42, s * 1.85), (0, s * 1.85)], 10, at, T, m, .0006, oil, wear)
def rivet(o, at, ax, r=.010, m=0, wear=.55, oil=0): t = np.linspace(0, pi / 2, 5); lathe(o, [(0, -r * .1), (r * 1.02, 0)] + [(r * np.cos(x), r * .72 * np.sin(x)) for x in t[1:-1]] + [(0, r * .72)], 10, at, Yup(ax), m, .0003, oil, wear)
def pipe(o, P, r, m=0, n=24, oil=0, bend=.10, dust=0):   # straight runs with round corners
    P = [np.asarray(p, float) for p in P]; L = [P[0]]
    for i in range(1, len(P) - 1):
        a, c = P[i - 1] - P[i], P[i + 1] - P[i]; d = min(bend, np.linalg.norm(a) * .48, np.linalg.norm(c) * .48); a, c = a / np.linalg.norm(a) * d, c / np.linalg.norm(c) * d; t = np.linspace(0, 1, 12)[:, None]; L += list((1 - t) ** 2 * (P[i] + a) + 2 * t * (1 - t) * P[i] + t * t * (P[i] + c))
    L.append(P[-1]); KN[0] += 1; h = tube(np.array(L), r, n); o.add(np.concatenate(h.p), np.concatenate(h.i), np.concatenate(h.u) + KN[0] * .377, (0, oil, (KN[0] * .377) % 1, dust), m)
def flange(o, at, ax, r, R_, n=6, t=.014, m=0, oil=0):   # two of them face to face with their bolts
    T = Yup(ax); ax = np.asarray(ax, float) / np.linalg.norm(ax); [lathe(o, [(0, a), (R_, a), (R_, a + t), (0, a + t)], 36, at, T, m, .0016, oil) for a in (.0008, -.0008 - t)]; [lathe(o, [(0, e), (r * 1.28, e), (r * 1.02, e + g), (0, e + g)], 28, at, T, m, .003, oil, .4) for e, g in ((t, .018), (-t, -.018))]
    for k in range(n): a = (k + .5) / n * 2 * pi; d = T @ A_(np.cos(a), 0, np.sin(a)) * (r * 1.28 + R_) / 2; bolt(o, np.asarray(at) + d + ax * t, ax, .0075, m, k); bolt(o, np.asarray(at) + d - ax * t, -ax, .0075, m, k)
def drip(o, at, r, L, k=0, m=4):   # it ran while it was hot and stopped there: thin neck, thick end
    t = np.linspace(0, 1, 12); w = r * (1.5 * np.exp(-(t / .10) ** 2) + .55 + .25 * np.sin(t * 5 + k) * t + .35 * np.exp(-((t - .90) / .07) ** 2)) * np.clip((1.03 - t) * 14, 0, 1) ** .5; h = tube(np.stack([np.sin(t * 3 + k) * r * .5, -t * L, np.cos(t * 2.3 + k) * r * .4], -1) + at, w, 9); o.add(np.concatenate(h.p), np.concatenate(h.i), np.concatenate(h.u), (0, 0, (k * .37) % 1, 0), m)
def crust(o, at, r, k, m=4, flat=.35, lob=.35):   # a lump of it, set
    u, v = np.meshgrid(np.linspace(0, pi / 2, 10), np.linspace(0, 2 * pi, 28), indexing='ij'); d = np.stack([np.sin(u) * np.cos(v), np.cos(u) * flat, np.sin(u) * np.sin(v)], -1); f = 1 + lob * noise(np.stack([d[..., 0], d[..., 1] * 0 + k, d[..., 2]], -1), 1.1, 3, k); o.add(d * f[..., None] * r + at, grid(10, 28), np.stack([d[..., 0], d[..., 2]], -1) * r, (0, 0, (k * .37) % 1, 0), m)
PITCH, NS, RT, X0, X1, Y0, Z0 = 29.7086 / 238, 238, .1195, -1.36, 13.12, .875, -10.0   # (FFWorker.cpp has the same: Slats)
if want('slat'):   # one plate of the belt with its two links of chain; its middle on the belt's line, top at 0, it travels along x
    o = Heap(); h = PITCH / 2; top = [(-h - .010, -.0005), (-h - .003, .0030), (-h + .006, .0034), (-h + .013, .0004), (-h + .020, 0), (0, -.0008), (h - .018, 0), (h - .010, -.0044), (h + .001, -.0058)]; th = .0036; poly = [(x, y - th) for x, y in top] + top[::-1]
    def paint(P, c): z = np.abs(P[:, 2]); up = P[:, 1] > -.0070; n_ = noise(np.stack([P[:, 0], P[:, 2] * .3, P[:, 2] * 0], -1), .05, 3, 5); c[:, 0] = np.clip(np.maximum(c[:, 0] * .8, (.80 * np.exp(-(z / .175) ** 4) + .08 * n_ + .14) * up), 0, 1); c[:, 1] = np.clip((z - .215) / .055 + .22 * n_, 0, 1) * .85; return c
    solid(o, poly, .598, .0008, np.eye(3), (0, 0, 0), 1, nz=36, paint=paint)
    for s in (-1, 1):
        for x in (-.030, .030): rivet(o, (x, -.0004, s * .262), (0, 1, 0), .0078, 1, .9, .55)
        for i, z in enumerate((.248, .276)): solid(o, [(-h - .013, -.019), (-h, -.028), (h, -.028), (h + .013, -.019), (h + .013, -.010), (h, -.004), (-h, -.004), (-h - .013, -.010)], .0045, .0008, np.eye(3), (0, 0, s * (z + (.0052 if i else -.0052) * 0)), 1, oil=.9)
        lathe(o, [(0, -.018), (.0175, -.018), (.0175, .018), (0, .018)], 18, (-h, -.016, s * .262), Yup((0, 0, 1)), 1, .001, .9, .9)
    o.save('slat', 38, .0001)
if want('frame'):   # what carries it: two rails of channel iron, eleven cast frames, the wheels at the end, the pulley it was driven by
    o = Heap(); C = [(0, 0), (.046, 0), (.046, .0075), (.0085, .0105), (.0085, .1225), (.046, .1255), (.046, .133), (0, .133)]; y0 = .762
    for s in (-1, 1):
        x = -1.46
        for k in range(6):
            e = min(x + 2.8, 13.22); L = e - x - .004; T = np.array([[0, 0, 1], [0, 1, 0], [s, 0, 0.]]); solid(o, C, L, .0016, T, ((x + e) / 2, y0, Z0 + s * .3445), 0, nz=1, wear=1.0)
            for q in np.arange(x + .18, e - .05, .35): bolt(o, (q, y0 + .066, Z0 + s * .3530), (0, 0, s), .0095, 0, q)
            if e < 13: block(o, .22, .088, .0085, (e, y0 + .0665, Z0 + s * .3575), 0, b=.0016); [bolt(o, (e + dx, y0 + .0665 + dy, Z0 + s * .3618), (0, 0, s), .0085, 0, dx) for dx in (-.075, -.03, .03, .075) for dy in (-.022, .022)]
            x = e
    for k in range(11):
        x = -1.16 + 1.4 * k; t = np.linspace(0, pi, 15); inner = [(-.330, .0), (-.312, .40)] + [(-.312 * np.cos(q), .43 + .262 * np.sin(q) ** .8) for q in t[1:-1]] + [(.312, .40), (.330, .0)]; out = [(.425, 0), (.416, .035), (.388, .10), (.374, .52), (.386, .70), (.392, .762), (-.392, .762), (-.386, .70), (-.374, .52), (-.388, .10), (-.416, .035), (-.425, 0)]
        solid(o, [(a, b) for a, b in inner[::-1]][::-1] + out, .020, .0022, np.array([[0, 0, 1], [0, 1, 0], [1, 0, 0.]]), (x, 0, Z0), 0, wear=.8)
        for s in (-1, 1): pipe(o, [(x, .03, Z0 + s * .402), (x, .11, Z0 + s * .378), (x, .52, Z0 + s * .366), (x, .70, Z0 + s * .378), (x, .762, Z0 + s * .384)], .0125, 0, 10, bend=.05); solid(o, rect(.150, .100), .014, .003, turnto((0, 1, 0), (0, 0, 1)), (x, .007, Z0 + s * .375), 0); [bolt(o, (x + d, .014, Z0 + s * .375), (0, 1, 0), .011, 0, d) for d in (-.052, .052)]
        pipe(o, [(x + .02, .185, Z0 - .375), (x + .02, .185, Z0 + .375)], .010, 0, 10); [bolt(o, (x + .02, .185, Z0 + s * .383), (0, 0, s), .012, 0) for s in (-1, 1)]
        lathe(o, [(0, -.300), (.0125, -.300), (.0125, -.285), (.036, -.285), (.036, .285), (.0125, .285), (.0125, .300), (0, .300)], 20, (x + .7, Y0 - .075, Z0), Yup((0, 0, 1)), 1, .002, .5); lathe(o, [(0, -.330), (.032, -.330), (.032, .330), (0, .330)], 18, (x + .35, .565 + .02, Z0), Yup((0, 0, 1)), 1, .002, .7)
    yc = Y0 - RT
    lathe(o, [(0, -.52), (.024, -.52), (.024, .46), (0, .46)], 24, (X0, yc, Z0), Yup((0, 0, 1)), 1, .002, .3)
    for s in (-1, 1):
        lathe(o, [(0, -.016), (.086, -.016), (.086, .016), (0, .016)], 6, (X0, yc, Z0 + s * .262), Yup((0, 0, 1)) @ rot(0, pi / 6, 0), 1, .003, .9); lathe(o, [(.02, -.05), (.05, -.05), (.05, .05), (.02, .05)], 24, (X0, yc, Z0 + s * .20), Yup((0, 0, 1)), 1, .003, .9)
        t = np.linspace(0, pi, 13); solid(o, [(-.095, -.058), (.095, -.058), (.095, -.036), (.062, -.030)] + [(.056 * np.cos(q), .052 * np.sin(q)) for q in t] + [(-.062, -.030), (-.095, -.036)], .062, .004, np.eye(3), (X0, yc, Z0 + s * .398), 0, oil=.25); [bolt(o, (X0 + d, yc - .036, Z0 + s * .398), (0, 1, 0), .012, 0, d) for d in (-.078, .078)]; lathe(o, [(0, 0), (.014, 0), (.011, .020), (0, .020)], 12, (X0, yc + .050, Z0 + s * .398), m=2); block(o, .20, .05, .066, (X0 + .02, yc - .084, Z0 + s * .398), 0)
    rr = .235; lathe(o, [(rr - .012, -.052), (rr, -.050), (rr + .003, 0), (rr, .050), (rr - .012, .052), (rr - .012, .008), (rr - .014, -.008), (rr - .012, -.052)], 64, (X0, yc, Z0 - .49), Yup((0, 0, 1)), 1, .001, .15); lathe(o, [(.022, -.06), (.055, -.06), (.055, .06), (.022, .06)], 24, (X0, yc, Z0 - .49), Yup((0, 0, 1)), 0, .004, .2)
    for k in range(6):   # bent spokes, as pulleys had them
        a = k * pi / 3; t = np.linspace(0, 1, 12); L = np.stack([np.cos(a + .55 * np.sin(t * pi) * (1 - t * .4)) * (.05 + t * (rr - .062)), np.sin(a + .55 * np.sin(t * pi) * (1 - t * .4)) * (.05 + t * (rr - .062)), t * 0], -1) + (X0, yc, Z0 - .49); h = tube(L, .017 - .006 * t, 10); o.add(np.concatenate(h.p), np.concatenate(h.i), np.concatenate(h.u), (.1, .1, .3, 0), 0)
    o.save('frame', 38, .03)
if want('lever'):   # from its pivot up; 0.5 m to the middle of the knob
    o = Heap(); X = turnto((1, 0, 0)); solid(o, [(-.024, -.045), (.024, -.045), (.030, 0), (.0185, .06), (.0125, .30), (.0090, .405), (-.0090, .405), (-.0125, .30), (-.0185, .06), (-.030, 0)], .0135, .0022, np.array([[0, 0, 1], [0, 1, 0], [1, 0, 0.]]), (0, 0, 0), 1, nz=1, oil=.12)
    lathe(o, [(0, .398), (.0125, .398), (.0135, .415), (.0088, .428), (.0088, .455), (.0150, .464), (.0150, .468), (0, .468)], 28, m=1, b=.0012); t = np.linspace(-pi / 2 + .42, pi / 2, 26); lathe(o, [(0, .4655)] + [(.0345 * np.cos(q), .5 + .0345 * np.sin(q)) for q in t[:-1]] + [(0, .5345)], 48, m=6, b=.0001, paint=lambda P, c: np.c_[np.clip(.42 + .50 * (P[:, 1] - .5) / .034 + .55 * np.clip(-P[:, 2] / .034, 0, 1) + .32 * noise(P, .035, 4, 9), 0, 1), c[:, 1] + .15, c[:, 2:]])
    lathe(o, [(0, -.028), (.036, -.028), (.036, .028), (0, .028)], 32, T=Yup((1, 0, 0)), m=1, b=.003, oil=.5); [bolt(o, (s * .046, 0, 0), (s, 0, 0), .0165, 1, s, oil=.4) for s in (-1, 1)]; lathe(o, [(0, -.046), (.0135, -.046), (.0135, .046), (0, .046)], 16, T=Yup((1, 0, 0)), m=1)
    pipe(o, [(.0, .165, -.030), (.0, .372, -.0225)], .0036, 1, 10, .3); pipe(o, [(0, .372, -.0225), (0, .392, -.030), (0, .440, -.041)], .0042, 1, 10, bend=.012); [block(o, .020, .014, .014, (0, y, z), 1, b=.0015, oil=.3) for y, z in ((.245, -.0285), (.335, -.024))]; block(o, .013, .060, .012, (0, .150, -.031), 1, b=.0015, oil=.4)   # the catch, its rod, the tooth it drops into the notches
    o.save('lever', 38, .0001)
if want('stand'):   # foot on the floor, pivot at 1.05
    o = Heap(); lathe(o, [(0, 0), (.150, 0), (.150, .018), (.140, .024), (.085, .034), (.060, .060), (.049, .13), (.043, .60), (.046, .84), (.058, .885), (.058, .905), (.044, .918), (0, .918)], 44, m=3, b=.003, wear=.8, paint=lambda P, c: np.c_[c[:, 0], np.clip((P[:, 1] - .80) / .15, 0, .5), c[:, 2:]]); [bolt(o, (.115 * np.cos(a), .0215, .115 * np.sin(a)), (0, 1, 0), .014, 0, a) for a in np.arange(4) * pi / 2 + .6]
    a0, a1, r = -.92, .42, .200; th = np.linspace(a0, a1, 181); saw = ((th - a0) / (a1 - a0) * 15) % 1; rr = r - .013 * ((saw > .30) & (saw < .70)) * (th > a0 + .03) * (th < a1 - .03); arc = [(rr[i] * np.sin(th[i]), rr[i] * np.cos(th[i])) for i in range(181) if i in (0, 180) or abs(rr[i] - rr[i - 1]) > .001 or abs(rr[min(i + 1, 180)] - rr[i]) > .001]
    inn = [(.150 * np.sin(q), .150 * np.cos(q)) for q in np.linspace(a1 - .15, a0 + .15, 12)]; Tz = np.array([[0, 0, 1], [0, 1, 0], [1, 0, 0.]])
    for sx in (-1, 1):   # a cheek either side, a toothed bow over it
        solid(o, (arc if sx > 0 else [((r - .016) * np.sin(q), (r - .016) * np.cos(q)) for q in np.linspace(a0, a1, 26)]) + [(.150 * np.sin(a1), .150 * np.cos(a1))] + inn + [(.150 * np.sin(a0), .150 * np.cos(a0))], .011, .0011, Tz, (sx * .0165, 1.05, 0), 1, oil=.35); solid(o, [(-.040, -.145), (.040, -.145), (.034, -.03), (.020, .034), (-.020, .034), (-.034, -.03)], .013, .0024, Tz, (sx * .0385, 1.05, 0), 3)
        for a in (a0 + .06, a1 - .06): d = A_(sx * .030, .160 * np.cos(a), .160 * np.sin(a)); solid(o, [(-.011, 0), (.011, 0), (.009, .172), (-.009, .172)], .009, .0016, np.stack([[0, -np.sin(a), np.cos(a)], [0, np.cos(a), np.sin(a)], [1, 0, 0.]], 1), (sx * .029, 1.05, 0), 3); bolt(o, d + (sx * .004, 1.05, 0), (sx, 0, 0), .0075, 1, a)
    block(o, .098, .030, .070, (0, .925, 0), 3, b=.004); o.save('stand', 38, .03)
if want('filler'):   # the pan the stuff is melted in, on its four legs, the cock under it, the pipe over the belt, the mouth it runs from (4, 1.63, -10)
    o = Heap(); K = (4.0, 0, -11.3); ln = lambda P, c: np.c_[np.clip(c[:, 0] + .22 * np.exp(-((P[:, 1] - 2.10) / .10) ** 2), 0, 1), c[:, 1], c[:, 2], np.clip((P[:, 1] - 4.0) / .1, 0, .7)]
    lathe(o, [(.050, 2.045), (.075, 2.045), (.080, 2.07), (.552, 2.545), (.558, 2.60), (.558, 3.32), (.564, 3.322), (.564, 4.02), (.632, 4.02), (.632, 4.045), (.632, 4.048), (.632, 4.075), (.585, 4.078), (.50, 4.165), (.30, 4.235), (.12, 4.255), (.12, 4.33), (0, 4.33)], 80, K, m=3, b=.005, wear=.75, paint=ln)
    for y, r_ in ((2.625, .5585), (2.665, .5585), (3.285, .5585), (3.36, .5645), (3.98, .5645)): [rivet(o, (4 + r_ * np.cos(a), y, -11.3 + r_ * np.sin(a)), (np.cos(a), 0, np.sin(a)), .0125, 3) for a in np.arange(46) * 2 * pi / 46 + (y * 7 % 1) * .1]
    for y in np.arange(2.70, 3.97, .062): [rivet(o, (4 + r_ * np.cos(a), y, -11.3 + r_ * np.sin(a)), (np.cos(a), 0, np.sin(a)), .011, 3) for r_, a in ((.5605, 1.15), (.5605, 1.23))]
    for k in range(24): a = (k + .5) * pi / 12; bolt(o, (4 + .605 * np.cos(a), 4.075, -11.3 + .605 * np.sin(a)), (0, 1, 0), .014, 3); bolt(o, (4 + .605 * np.cos(a), 4.020, -11.3 + .605 * np.sin(a)), (0, -1, 0), .014, 3)
    Lp = [(0, 0), (.070, 0), (.070, .008), (.008, .008), (.008, .070), (0, .070)]
    for sx in (-1, 1):
        for sz in (-1, 1): T = np.stack([[-sx, 0, 0], [0, 0, -sz], [0, 1, 0.]], 1); solid(o, Lp, 2.72, .0018, T, (4 + sx * .60, 1.36, -11.3 + sz * .50), 0); solid(o, rect(.17, .17), .014, .003, turnto((0, 1, 0), (0, 0, 1)), (4 + sx * .565, .007, -11.3 + sz * .465), 0); [bolt(o, (4 + sx * (.565 + .055 * i), .014, -11.3 + sz * (.465 + .055 * j)), (0, 1, 0), .011, 0) for i, j in ((1, -1), (-1, 1))]
        solid(o, Lp, 1.0, .0018, np.stack([[0, -1, 0], [-sx, 0, 0], [0, 0, 1.]], 1), (4 + sx * .60, 2.72, -11.3), 0); solid(o, Lp, 1.0, .0018, np.stack([[0, -1, 0], [-sx, 0, 0], [0, 0, 1.]], 1), (4 + sx * .60, .55, -11.3), 0)
        for sg in (-1, 1): d = A_(0, 2.0 * sg, .96); L = np.linalg.norm(d); solid(o, rect(.045, .007), L, .0014, turnto(d, (1, 0, 0)) @ rot(0, 0, pi / 2), (4 + sx * (.606 + .004 * sg), 1.62, -11.3), 0)
    for sz in (-1, 1):
        solid(o, Lp, 1.2, .0018, np.stack([[0, -1, 0], [0, 0, -sz], [1, 0, 0.]], 1), (4, 2.72, -11.3 + sz * .50), 0)
        for sx in (-1, 1): solid(o, [(0, 0), (.19, 0), (.19, -.03), (.03, -.19), (0, -.19)], .009, .002, np.stack([[-sx, 0, 0], [0, 1, 0], [0, 0, 1.]], 1), (4 + sx * .592, 2.712, -11.3 + sz * .494), 0); [bolt(o, (4 + sx * (.592 - a), 2.712 - b, -11.3 + sz * .500), (0, 0, sz), .011, 0) for a, b in ((.035, .035), (.12, .035), (.035, .12))]; block(o, .09, .045, .10, (4 + sx * .545, 2.70, -11.3 + sz * .30), 0)
    yp = 1.90; pipe(o, [(4, 2.05, -11.3), (4, yp, -11.3), (4, yp, -10.0), (4, 1.76, -10.0)], .043, 0, 32, .25, .075); [flange(o, p, a, .043, .088, 6, m=0, oil=.3) for p, a in (((4, 2.040, -11.3), (0, 1, 0)), ((4, yp, -11.02), (0, 0, 1)), ((4, yp, -10.42), (0, 0, 1)))]
    lathe(o, [(.0445, -.24), (.068, -.232), (.071, -.16), (.0695, .0), (.071, .15), (.067, .232), (.0445, .24)], 30, (4, yp, -10.72), Yup((0, 0, 1)), 8, .004, .10, .2, paint=lambda P, c: np.c_[c[:, :3], np.clip(.35 + .4 * noise(P, .12, 3, 3), 0, 1)]); [lathe(o, [(.0715, -.009), (.0735, -.009), (.0735, .009), (.0715, .009)], 30, (4, yp, -10.72 + z), Yup((0, 0, 1)), 1, .0006, .1) for z in (-.17, 0, .17)]   # lagging, tied round with band iron
    lathe(o, [(0, -.075), (.052, -.075), (.060, -.050), (.060, .050), (.052, .075), (0, .075)], 32, (4, yp, -11.16), Yup((0, 0, 1)), 2, .003, .2); lathe(o, [(0, 0), (.036, 0), (.036, .085), (.026, .095), (.026, .125), (.0165, .13), (.0165, .20), (0, .20)], 28, (4, yp + .040, -11.16), m=2, b=.002, oil=.2)
    w = (4, yp + .225, -11.16); a = np.linspace(0, 2 * pi, 49); h = tube(np.stack([.105 * np.cos(a), a * 0, .105 * np.sin(a)], -1) + w, .0105, 12, False); o.add(np.concatenate(h.p), np.concatenate(h.i), np.concatenate(h.u), (.75, .15, .4, 0), 3); [pipe(o, [w, (w[0] + .1 * np.cos(q), w[1], w[2] + .1 * np.sin(q))], .0080, 3, 10) for q in np.arange(5) * 2 * pi / 5]; lathe(o, [(0, -.018), (.024, -.018), (.024, .018), (0, .018)], 20, w, m=3, b=.002); bolt(o, (w[0], w[1] + .016, w[2]), (0, 1, 0), .010, 2)
    flange(o, (4, 1.775, -10), (0, 1, 0), .043, .080, 6, .012, 0, .3); lathe(o, [(0, 1.762), (.050, 1.762), (.050, 1.738), (.041, 1.728), (.034, 1.690), (.0295, 1.650), (.0320, 1.645), (.0320, 1.630), (.0235, 1.630), (.0215, 1.660), (0, 1.660)], 40, (4, 0, -10), m=2, b=.0014, paint=lambda P, c: np.c_[np.clip(c[:, 0] + .4, 0, 1), np.clip((P[:, 1] - 1.70) / .06, 0, .4), c[:, 2:]])
    for k, (p, r_, L) in enumerate((((4.026, 1.640, -9.984), .0050, .046), ((3.977, 1.642, -9.987), .0040, .026), ((4.004, 1.638, -9.970), .0034, .017), ((4.05, 1.755, -9.948), .0060, .062), ((3.945, 1.758, -9.962), .0048, .038), ((4.03, yp - .080, -10.42), .0062, .075), ((3.98, yp - .082, -10.40), .0050, .045), ((4.02, yp - .080, -11.02), .0060, .06), ((4.06, 2.02, -11.25), .0070, .085), ((3.95, 2.02, -11.26), .0055, .05), ((4.02, 2.02, -11.22), .0048, .035))): drip(o, p, r_, L, k)
    for k, (p, r_) in enumerate((((4.0, 1.7895, -9.955), .034), ((4.05, 1.7895, -9.985), .024), ((3.955, 1.7895, -10.0), .020), ((4.0, yp + .042, -10.41), .030))): crust(o, p, r_, k + 3)
    o.save('filler', 38, .03)
if want('gauge'):   # the tube stands at 0; what it is fastened to is behind it (-z). Its two marks: nothing at 1.42, full at 1.86, the red line at 1.761
    o = Heap(); zb = -.100
    for y, up in ((1.392, 1), (1.888, -1)):
        lathe(o, [(0, 0), (.024, 0), (.024, .010), (.0305, .012), (.0305, .034), (.0265, .0375), (0, .0375)], 6, (0, y, 0), np.diag([1, up, 1.]) if up > 0 else np.array([[1, 0, 0], [0, -1, 0], [0, 0, -1.]]), 2, .0018, .1); lathe(o, [(0, -.034), (.0215, -.034), (.0235, -.024), (.0235, .004), (0, .004)], 28, (0, y, 0), m=2, b=.002) if up > 0 else lathe(o, [(0, -.004), (.0235, -.004), (.0235, .024), (.0215, .034), (.012, .040), (.012, .050), (0, .050)], 28, (0, y, 0), m=2, b=.002)
        lathe(o, [(0, 0), (.0145, 0), (.0145, .040), (.0225, .042), (.0225, .058), (.013, .060), (.013, .100), (0, .100)], 6 if 0 else 24, (0, y - .008 * up, -.012), Yup((0, 0, -1)), 2, .0014, .1); lathe(o, [(0, 0), (.012, 0), (.012, .034), (.0165, .036), (.0165, .046), (0, .046)], 20, (.0, y - .008 * up, -.056), Yup((1, 0, 0)), 2, .001); pipe(o, [(.052, y - .008 * up - .036, -.056), (.052, y - .008 * up + .036, -.056)], .0052, 2, 12); lathe(o, [(0, -.007), (.009, -.007), (.009, .007), (0, .007)], 14, (.052, y - .008 * up, -.056), Yup((1, 0, 0)), 2, .001)   # a cock with a cross handle in each arm
    for s in (-1, 1): pipe(o, [(s * .0355, 1.40, .004), (s * .0355, 1.880, .004)], .0030, 2, 10); [block(o, .090, .0075, .016, (0, y, .004), 2, b=.0012) for y in (1.4305, 1.8515)] if s > 0 else None
    pipe(o, [(0, 1.330, zb - .004), (0, 1.905, zb - .004)], .0215, 0, 24, .2); lathe(o, [(0, 0), (.030, 0), (.030, .020), (.022, .026), (0, .026)], 6, (0, 1.312, zb - .004), m=0, b=.002); [lathe(o, [(.0215, -.017), (.029, -.017), (.029, .017), (.0215, .017)], 24, (0, y, zb - .004), m=0, b=.002) for y in (1.384, 1.896)]
    solid(o, [(-.082, 1.415), (.082, 1.415), (.088, 1.421), (.088, 1.869), (.082, 1.875), (-.082, 1.875), (-.088, 1.869), (-.088, 1.421)], .0042, .0012, np.eye(3), (0, 0, -.0465), 0, wear=.7)
    pl = Heap(); n1, n2 = 24, 60; U_, V_ = np.meshgrid(np.linspace(0, 1, n1), np.linspace(0, 1, n2), indexing='ij'); e_ = np.minimum(np.minimum(U_, 1 - U_) * .172, np.minimum(V_, 1 - V_) * .456); bow = -.0022 * np.exp(-e_ / .004); o.add(np.stack([-.086 + .172 * U_, 1.417 + .456 * V_, -.0420 + bow], -1), grid(n1, n2)[..., ::-1], np.stack([U_, 1 - V_], -1), np.stack([np.exp(-e_ / .006), e_ * 0, e_ * 0 + .3, e_ * 0], -1).reshape(-1, 4), 5)
    [bolt(o, (sx * .074, y, -.0418), (0, 0, 1), .0048, 2, y) for sx in (-1, 1) for y in (1.429, 1.861)]; drip(o, (.012, 1.358, .012), .0045, .038, 2); drip(o, (-.010, 1.358, .016), .0035, .022, 5); crust(o, (.0, 1.9255, .004), .020, 11)
    o.save('gauge', 38, .0001)
if want('branch'):   # from the pipe to the gauge
    o = Heap(); g = A_(4.30, 0, -10.16); a = -.52; q = g + A_(-np.sin(a) * -.104 * -1, 0, -.104 * np.cos(a)); pipe(o, [(4.03, 1.90, q[2]), (q[0], 1.90, q[2]), (q[0], 1.88, q[2])], .0215, 0, 24, .2, .03); lathe(o, [(.0215, 0), (.031, 0), (.031, .026), (.0215, .026)], 24, (4.040, 1.90, q[2]), Yup((1, 0, 0)), 0, .002); print('standpipe at', q); o.save('branch', 38, .0001)
if want('glass'): o = Heap(); lathe(o, [(.0262, 1.402), (.0262, 1.880)], 40, m=7, b=.0001); o.save('glass', 60, .0001)
# ---- the hall. 9 cream paint, 10 leather strap, 11 wood, 12 the board, 13 shell paint, 14 copper
def pulley(o, at, ax, r, w=.10, hub=.052, k0=0):
    T = Yup(ax); h = w / 2; lathe(o, [(r - .012, -h), (r, -h), (r + .003, 0), (r, h), (r - .012, h), (r - .013, .010), (r - .016, -.010), (r - .012, -h)], 64, at, T, 1, .001, .15); lathe(o, [(.02, -h * 1.15), (hub, -h * 1.15), (hub, h * 1.15), (.02, h * 1.15)], 24, at, T, 0, .004, .2)
    for k in range(6): a = k * pi / 3 + k0; t = np.linspace(0, 1, 12); q = a + .5 * np.sin(t * pi) * (1 - t * .4); e = hub - .006 + t * (r - hub - .004); L = np.stack([np.cos(q) * e, t * 0, np.sin(q) * e], -1) @ T.T + np.asarray(at); H_ = tube(L, .017 - .005 * t, 10); o.add(np.concatenate(H_.p), np.concatenate(H_.i), np.concatenate(H_.u), (.1, .1, .3, 0), 0)
def strap(o, c1, r1, c2, r2, ax, w=.085, sag=.03):   # a leather belt round two pulleys whose axles lie alike; u runs along it, so it can be made to travel
    ax = np.asarray(ax, float); c1, c2 = A_(*c1), A_(*c2); d = c2 - c1; D = np.linalg.norm(d); e = d / D; s = np.cross(ax, e); b = np.arcsin((r2 - r1) / D); L = []
    for t in np.linspace(pi / 2 + b, 3 * pi / 2 - b, 24): L.append(c1 + r1 * (np.cos(t) * e + np.sin(t) * s))
    p, q = L[-1], c2 + r2 * (np.cos(-pi / 2 - b) * e + np.sin(-pi / 2 - b) * s); L += [p + (q - p) * t + (s * sag * np.sin(pi * t)) for t in np.linspace(0, 1, 26)[1:-1]]
    for t in np.linspace(-pi / 2 - b, pi / 2 + b, 24): L.append(c2 + r2 * (np.cos(t) * e + np.sin(t) * s))
    p, q = L[-1], L[0]; L += [p + (q - p) * t - (s * sag * .4 * np.sin(pi * t)) for t in np.linspace(0, 1, 26)[1:]]
    L = np.array(L) + 0; g = np.gradient(L, axis=0); g /= np.linalg.norm(g, axis=1)[:, None]; nr = np.cross(ax, g); sl = np.r_[0, np.cumsum(np.linalg.norm(np.diff(L, axis=0), axis=1))]; sl = sl / sl[-1] * round(sl[-1] * 2) / 2; th = .0035; ring = [(-w / 2, th), (w / 2, th), (w / 2, -th), (-w / 2, -th), (-w / 2, th)]; P = np.stack([L + ax * a + nr * b_ for a, b_ in ring], 1); o.add(P, grid(len(L), 5), np.stack(np.broadcast_arrays(sl[:, None], np.array([0, w, w + .007, 2 * w, 2 * w + .007])[None]), -1), np.tile([[.6, .2, 0, 0], [.6, .2, 0, 0], [.6, .2, 0, 0], [.6, .2, 0, 0], [.6, .2, 0, 0]], (len(L), 1)), 10)
RECT = lambda: [(0, 0), (.055, 0), (.055, .007), (.007, .007), (.007, .055), (0, .055)]
if want('column'):   # put together from plate and angle iron, a rivet every hand's breadth; dark paint to the shoulder, cream above it
    o = Heap(); W2, F2_ = .115, .095
    for y0, y1, m in ((.03, 1.55, 3), (1.55, 6.62, 9)):
        L = y1 - y0; up = np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0.]]); cy = (y0 + y1) / 2; solid(o, rect(.008, 2 * W2), L, .0015, np.stack([[1, 0, 0], [0, 0, 1], [0, 1, 0.]], 1), (0, cy, 0), m)
        for sz in (-1, 1):
            solid(o, rect(2 * F2_, .010), L, .002, np.stack([[1, 0, 0], [0, 0, 1], [0, 1, 0.]], 1), (0, cy, sz * (W2 + .005)), m, dust=.08)
            for sx in (-1, 1):
                solid(o, RECT(), L, .0015, np.stack([[sx, 0, 0], [0, 0, -sz], [0, 1, 0.]], 1), (sx * .004, cy, sz * W2), m)
                for y in np.arange(y0 + .06, y1 - .02, .115): rivet(o, (sx * .055, y, sz * (W2 + .010)), (0, 0, sz), .0125, m, .35); rivet(o, (sx * .011, y + .05, sz * (W2 - .036)), (sx, 0, 0), .0125, m, .35)
    solid(o, rect(.52, .52), .030, .004, turnto((0, 1, 0), (0, 0, 1)), (0, .015, 0), 3, oil=.1); [bolt(o, (sx * .205, .03, sz * .205), (0, 1, 0), .019, 3) for sx in (-1, 1) for sz in (-1, 1)]
    for s in (-1, 1):
        g = [(0, 0), (.125, 0), (.125, .03), (.02, .26), (0, .26)]; solid(o, g, .012, .002, np.stack([[0, 0, s], [0, 1, 0], [1, 0, 0.]], 1), (0, .03, s * (W2 + .010)), 3); [solid(o, g, .012, .002, np.stack([[s, 0, 0], [0, 1, 0], [0, 0, 1.]], 1), (s * F2_, .03, sz * (W2 + .004)), 3) for sz in (-1, 1)]
        t = np.linspace(0, pi / 2, 12); k_ = [(0, 0), (0, -.95)] + [(.95 - .95 * np.cos(q) + .03, -.95 + .95 * np.sin(q) - .035) for q in t] + [(.98, 0)]; solid(o, k_, .010, .002, np.stack([[0, 0, s], [0, 1, 0], [1, 0, 0.]], 1), (0, 6.60, s * (W2 + .010)), 9); [rivet(o, (sx * .006, 6.60 - .05, s * (W2 + .06 + q)), (sx, 0, 0), .012, 9) for q in np.arange(0, .85, .12) for sx in (-1, 1)]
    solid(o, rect(.42, .42), .022, .003, turnto((0, 1, 0), (0, 0, 1)), (0, 6.63, 0), 9); o.save('column', 38, .10)
YS, ZS, XS = 5.72, -15.4, -1.36
if want('shaftx'):   # along x over the presses; its own nought in its middle line: it turns
    o = Heap(); lathe(o, [(0, -8.35), (.033, -8.35), (.033, 8.35), (0, 8.35)], 24, (0, 0, 0), Yup((1, 0, 0)), 1, .003, .25, 1.0); [flange(o, (x, 0, 0), (1, 0, 0), .034, .085, 6, .018, 0, .3) for x in (-5.6, -1.7, 2.3, 6.2)]; [pulley(o, (x - 4.6, 0, 0), (1, 0, 0), r, .12, .06, x) for x, r in ((9.42, .30), (12.02, .30), (1.9, .42), (-2.2, .24), (6.0, .34))]; o.save('shaftx', 38, .0001)
if want('shaftz'):
    o = Heap(); lathe(o, [(0, -9.3), (.033, -9.3), (.033, 9.3), (0, 9.3)], 24, (0, 0, 0), Yup((0, 0, 1)), 1, .003, .25, 1.0); [flange(o, (0, 0, z), (0, 0, 1), .034, .085, 6, .018, 0, .3) for z in (-6.2, -2.4, 1.6, 5.4)]; [pulley(o, (0, 0, z + 10), (0, 0, 1), r, .12, .06, z) for z, r in ((-10.49, .20), (-13.2, .36), (-5.4, .30), (-17.6, .42))]; o.save('shaftz', 38, .0001)
def hanger(o, at, along):   # a cast arm down from the roof, a bearing in its fist, a cup of oil on top
    T = np.stack([np.cross((0, 1, 0), along), (0, 1, 0), along], 1).astype(float); t = np.linspace(0, 1, 14); top = 6.66 - at[1]; L_ = [(.17 * (1 - q) ** .7 * np.cos(q * 1.2) + .020 * 0, top * (1 - q) - .02) for q in t]; at = np.asarray(at, float)
    for s in (-1, 1): h = tube(np.array([T @ A_(s * (.20 * (1 - q) ** .55 + .055), top * (1 - q) - .03 * q, 0) + at for q in t]), .024 - .006 * t, 12); o.add(np.concatenate(h.p), np.concatenate(h.i), np.concatenate(h.u), (.1, .1, .3, .2), 0)
    solid(o, rect(.56, .14), .024, .004, T @ turnto((0, 1, 0), (0, 0, 1)), at + (0, top, 0), 0); [bolt(o, at + T @ A_(s * .235, top - .012, z), (0, -1, 0), .013, 0) for s in (-1, 1) for z in (-.045, .045)]; lathe(o, [(.034, -.075), (.062, -.075), (.070, -.055), (.070, .055), (.062, .075), (.034, .075)], 28, at, T @ Yup((0, 0, 1)), 0, .003, .55); block(o, .15, .045, .10, at - (0, .062, 0), 0, T, oil=.4); lathe(o, [(0, .068), (.010, .068), (.010, .085), (.021, .092), (.021, .125), (.014, .132), (0, .132)], 16, at, m=2)
if want('hung'):
    o = Heap(); [hanger(o, (x, YS, ZS), (1, 0, 0)) for x in (-3.4, .4, 4.2, 8.0, 11.8)]; C2 = [(0, 0), (.05, 0), (.05, .008), (.008, .010), (.008, .11), (.05, .112), (.05, .12), (0, .12)]
    for z in (-1.4, -4.9, -8.4, -11.9, -15.0, -18.4): hanger(o, (XS, YS, z), (0, 0, 1)); [solid(o, C2, 3.9, .0015, np.stack([[0, 0, s], [0, 1, 0], [1, 0, 0.]], 1), (-1.5, 6.675, z + s * .02), 0) for s in (-1, 1)]
    for dx, dz in ((-3.0, 0), (3.0, 0)): pass
    o.save('hung', 38, .0001)
if want('straps'):
    o = Heap(); strap(o, (9.42, 2.5, ZS), .69, (9.42, YS, ZS), .30, (1, 0, 0), .10, .05); strap(o, (12.02, 2.5, ZS), .69, (12.02, YS, ZS), .30, (1, 0, 0), .10, .06); strap(o, (XS, .7555, -10.49), .2385, (XS, YS, -10.49), .2035, (0, 0, 1), .085, .05); o.save('straps', 60, .0001)
if want('rails'):   # let into the floor, their heads worn white, a groove beside each; a turning plate where they branch to the gate
    o = Heap(); zr, xb = -12.75, 6.9
    def run(a, b, along):
        L = b - a; T = np.stack([(0, 0, 1) if along == 'x' else (1, 0, 0), (0, 1, 0), (1, 0, 0) if along == 'x' else (0, 0, 1)], 1).astype(float)
        for s in (-1, 1):
            at = ((a + b) / 2, 0, zr + s * .30) if along == 'x' else (xb + s * .30, 0, (a + b) / 2); solid(o, rect(.048, .030, 0, -.0115), L, .003, T, at, 1, oil=.05, wear=1.0, paint=lambda P, c: np.c_[np.clip(c[:, 0] + .75, 0, 1), c[:, 1:]]); d = -s * .044; solid(o, rect(.036, .020, d, -.0175), L, .001, T, at, 0, oil=1.0); solid(o, rect(.012, .028, d - s * .024, -.0115), L, .002, T, at, 1, oil=.3)
    run(-3.75, xb - .79, 'x'); run(xb + .79, 12.8, 'x'); run(-19.75, zr - .79, 'z')
    lathe(o, [(0, -.02), (.755, -.02), (.755, .004), (0, .004)], 96, (xb, 0, zr), m=0, b=.002, oil=.25, paint=lambda P, c: np.c_[np.clip(c[:, 0] + .40 * np.exp(-((np.hypot(P[:, 0], P[:, 2]) - .3) / .3) ** 2), 0, 1), c[:, 1:]]); lathe(o, [(.760, -.02), (.800, -.02), (.800, .0055), (.760, .0055)], 96, (xb, 0, zr), m=1, b=.002)
    for ax_ in (0, 1):
        for s in (-1, 1): T = np.stack([(0, 0, 1), (0, 1, 0), (1, 0, 0)] if ax_ == 0 else [(1, 0, 0), (0, 1, 0), (0, 0, 1)], 1).astype(float); solid(o, rect(.044, .012, s * .30, .0055), 1.36, .003, T, (xb, 0, zr), 1, paint=lambda P, c: np.c_[np.clip(c[:, 0] + .7, 0, 1), c[:, 1:]])
    for i in range(-10, 11):
        for j in range(-10, 11):
            x, z = i * .068, j * .068
            if np.hypot(x, z) < .69 and min(abs(abs(x) - .30), abs(abs(z) - .30)) > .045: solid(o, [(-.021, 0), (0, -.0055), (.021, 0), (0, .0055)], .004, .001, turnto((0, 1, 0), (0, 0, 1)) @ rot(0, 0, pi / 4 * (1 if (i + j) % 2 else -1)), (xb + x, .0055, zr + z), 1, mid=False)
    lathe(o, [(0, .004), (.055, .004), (.055, .010), (0, .010)], 32, (xb, 0, zr), m=1, b=.002)
    gx, gz = 5.55, -11.65; block(o, .46, .003, .46, (gx, .0012, gz), 0, oil=1.0); [block(o, *((.46, .012, .03) if a else (.03, .012, .46)), (gx + (0 if a else s * .215), .006, gz + (s * .215 if a else 0)), 0, oil=.1) for a in (0, 1) for s in (-1, 1)]; [block(o, .012, .010, .41, (gx + q, .005, gz), 0, oil=.15, b=.0015) for q in np.linspace(-.18, .18, 12)]; o.save('rails', 38, .0001)
SB = [(0, 0), (.090, 0), (.0985, .006), (.0985, .040), (.0965, .045), (.0965, .068), (.0985, .073), (.0985, .37)] + [(.0985 - .0665 * ((t / .23) ** 2.2), .37 + t) for t in np.linspace(.02, .23, 9)] + [(.032, .605), (0, .605)]
def shell(o, at, T=np.eye(3), k=0, plug=True):
    c = Heap(); a = rot(0, k * 2.399, 0); lathe(c, SB, 28, (0, 0, 0), a, 13, .0012, wear=.8, dust=.0); lathe(c, [(.0966, .045), (.0995, .0465), (.0995, .0555), (.0982, .0565), (.0995, .0575), (.0995, .0665), (.0966, .068)], 28, m=14, b=.0005); lathe(c, [(0, .604), (.0315, .604), (.0315, .612), (.0285, .614), (.0285, .640), (.020, .650), (0, .650)] if plug else [(0, .604), (.0315, .604), (.030, .620), (.021, .672), (.013, .690), (0, .690)], 20, m=2, b=.0012)
    for p, i, u, c_, m in zip(c.p, c.i, c.u, c.c, c.m): o.add(p @ np.asarray(T).T + np.asarray(at), np.asarray(i, np.int64) - int(np.min(i)), u + k * .17, c_ * [1, 1, 0, 1] + [0, 0, (k * .377) % 1, 0], int(m[0]))
if want('rows'):   # finished ones on battens, eleven by seven, a few taken
    o = Heap(); Q = np.random.default_rng(44)
    for j in range(3): solid(o, rect(.095, .045), 2.75, .003, np.stack([(0, 0, 1), (0, 1, 0), (1, 0, 0)], 1).astype(float), (0, .0225, (j - 1) * .66), 11)
    for i in range(14): x = -1.29 + i * .1985; solid(o, rect(.165, .022), 1.62, .002, np.stack([(1, 0, 0), (0, 1, 0), (0, 0, 1)], 1).astype(float) @ rot(0, 0, 0), (x, .056, Q.normal(0, .012)), 11)
    n = 0
    for i in range(11):
        for j in range(7):
            n += 1
            if (i, j) in ((10, 6), (9, 6), (10, 5), (3, 6)): continue
            shell(o, (-1.20 + i * .240 + Q.normal(0, .006), .067, -.69 + j * .230 + Q.normal(0, .006)), rot(Q.normal(0, .006), 0, Q.normal(0, .006)), n, Q.random() < .93)
    o.save('rows', 38, .0001)
if want('pile'):   # lying, eight in the lowest row, wedged
    o = Heap(); Q = np.random.default_rng(45); n = 0; d = .199
    for s in (-1, 1): solid(o, rect(.09, .04), 1.75, .003, np.stack([(0, 0, 1), (0, 1, 0), (1, 0, 0)], 1).astype(float), (0, .02, s * .17 + .02), 11); [solid(o, [(0, 0), (.13, 0), (0, .075)], .07, .003, np.stack([(s2, 0, 0), (0, 1, 0), (0, 0, 1)], 1).astype(float), (s2 * .795, .04, s * .17 + .02), 11) for s2 in (-1, 1)]
    for r in range(6):
        for i in range(8 - r): n += 1; shell(o, ((i - (7 - r) / 2) * d + Q.normal(0, .001), .04 + .0985 + r * d * .866, -.30 + Q.normal(0, .010)), Yup((0, 0, 1)) @ rot(0, Q.uniform(0, 6), 0), n)
    o.save('pile', 38, .0001)
if want('truck'):   # a flat truck on the rails, half loaded
    o = Heap(); Q = np.random.default_rng(46)
    for sx in (-1, 1):
        lathe(o, [(0, -.40), (.021, -.40), (.021, .40), (0, .40)], 20, (sx * .46, .150, 0), Yup((0, 0, 1)), 1, .002, .4)
        for sz in (-1, 1): lathe(o, [(.022, -.034), (.052, -.034), (.052, -.012), (.120, -.008), (.128, -.026), (.148, -.026), (.148, .016), (.172, .020), (.172, .030), (.128, .030), (.120, .010), (.052, .014), (.052, .030), (.022, .030)], 48, (sx * .46, .150, sz * .300), Yup((0, 0, -sz)), 1, .002, .2, .9, paint=lambda P, c: np.c_[np.clip(c[:, 0] + .5 * (np.hypot(P[:, 0], P[:, 2]) > .145), 0, 1), c[:, 1:]]); block(o, .14, .13, .05, (sx * .46, .165, sz * .385), 0, b=.006, oil=.5)
    CH = [(0, 0), (.045, 0), (.045, .008), (.008, .010), (.008, .10), (.045, .102), (.045, .11), (0, .11)]; [solid(o, CH, 1.56, .0016, np.stack([(0, 0, s), (0, 1, 0), (1, 0, 0)], 1).astype(float), (0, .225, s * .365), 0) for s in (-1, 1)]; [block(o, .05, .10, .72, (x, .28, 0), 0) for x in (-.76, 0, .76)]
    for i in range(11): x = -.745 + i * .149; solid(o, rect(.140, .034), .92, .003, np.eye(3), (x, .354, Q.normal(0, .004)), 11)
    pipe(o, [(-.80, .30, -.34), (-.86, 1.02, -.34), (-.86, 1.02, .34), (-.80, .30, .34)], .017, 1, 16, bend=.10); n = 0
    for i in range(6):
        for j in range(4):
            n += 1
            if i == 5 and j > 0 or (i, j) == (4, 3): continue
            shell(o, (-.60 + i * .232 + Q.normal(0, .005), .372, -.345 + j * .230 + Q.normal(0, .004)), rot(Q.normal(0, .006), 0, Q.normal(0, .006)), n + 100)
    o.save('truck', 38, .0001)
if want('pegs'):   # a board of pegs for the shift's coats; x along the wall, z out of it
    o = Heap(); solid(o, rect(2.9, .135), .024, .004, np.eye(3), (0, 1.80, .013), 11); [(lathe(o, [(0, 0), (.020, 0), (.020, .006), (.0095, .010), (.0085, .075), (.0155, .090), (.0155, .098), (0, .104)], 18, (x, 1.81, .025), Yup((0, .22, 1)), 11, .002)) for x in np.linspace(-1.3, 1.3, 9)]; o.save('pegs', 38, .0001)
if want('board'):   # how many today
    o = Heap(); [solid(o, rect(w_, .07), .035, .004, np.eye(3) if a else rot(0, 0, pi / 2), (x, y, .018), 11) for w_, a, x, y in ((1.62, 1, 0, 2.42), (1.62, 1, 0, 1.30), (1.19, 0, -.775, 1.86), (1.19, 0, .775, 1.86))]; X_, Y_ = np.meshgrid(np.linspace(-.75, .75, 40), np.linspace(1.32, 2.40, 30), indexing='ij'); o.add(np.stack([X_, Y_, X_ * 0 + .012], -1), grid(40, 30)[..., ::-1], np.stack([(X_ + .75) / 1.5, (2.40 - Y_) / 1.08], -1), (0, 0, .3, 0), 12); block(o, 1.4, .02, .07, (0, 1.285, .045), 11); o.save('board', 38, .0001)
if want('bench'):   # beside him: where the fuses wait. Its middle at (4.9, 0, -9.1)
    o = Heap(); Q = np.random.default_rng(49); UP_ = turnto((0, 1, 0), (0, 0, 1))
    for i in range(4): solid(o, rect(.122, .044), 1.92 + Q.normal(0, .012), .005, np.stack([(0, 0, 1), (0, 1, 0), (1, 0, 0)], 1).astype(float), (Q.normal(0, .004), .848 + Q.normal(0, .0015), -.186 + i * .124), 11)
    for sx in (-1, 1):
        for sz in (-1, 1): solid(o, rect(.072, .072), .826, .005, UP_, (sx * .84, .413, sz * .185), 11)
        solid(o, rect(.090, .030), .44, .004, np.eye(3), (sx * .84, .775, 0), 11); solid(o, rect(.070, .026), .44, .004, np.eye(3), (sx * .84, .21, 0), 11)
    for i in range(3): solid(o, rect(.125, .022), 1.74, .004, np.stack([(0, 0, 1), (0, 1, 0), (1, 0, 0)], 1).astype(float), (0, .256, -.13 + i * .13), 11)
    def fuse(at, T=np.eye(3)): lathe(o, [(0, 0), (.0275, 0), (.0275, .020), (.0318, .022), (.0318, .030), (.0305, .034), (.0265, .055), (.0265, .058), (.0235, .060), (.0150, .088), (.0095, .094), (0, .095)], 26, at, T, 2, .0010, paint=lambda P, c: np.c_[np.clip(c[:, 0] + .25, 0, 1), c[:, 1:]])
    y = .8705; solid(o, rect(.52, .030), .23, .004, np.eye(3), (.42, y + .015, -.09), 11)
    for i in range(6):
        for j in range(3):
            if (i, j) in ((5, 2), (4, 2), (5, 1), (2, 2)): continue
            fuse((.42 - .205 + i * .082, y + .029, -.09 - .075 + j * .075))
    fuse((-.02, y + .0318, .06), Yup((.8, 0, .5))); fuse((.06, y + .0318, .13), Yup((-.3, 0, 1)))
    T = Yup((.94, 0, .34)); lathe(o, [(0, -.055), (.026, -.055), (.030, -.040), (.030, .040), (.026, .055), (0, .055)], 28, (-.36, y + .030, .05), T, 14, .003); a = A_(-.36, y + .030, .05); d = A_(-.34, 0, .94); solid(o, [(-.013, -.14), (.013, -.14), (.015, -.08), (.011, .13), (-.011, .13), (-.015, -.08)], .020, .006, np.stack([np.cross((0, 1, 0), d), d, (0, 1, 0)], 1), a + d * .125 - (0, .014, 0), 11)   # a copper mallet: nothing here may strike a spark
    lathe(o, [(.008, 0), (.009, .055), (.060, .115), (.064, .118), (.064, .121), (.058, .118), (.007, .056), (.006, 0)], 40, (-.62, y + .121, -.09), rot(pi, .3, 0), 1, .0008, .1); lathe(o, [(0, 0), (.052, 0), (.054, .004), (.054, .060), (.050, .072), (.018, .095), (.011, .100), (.009, .150)], 36, (.80, y, .05), m=1, b=.0016, oil=.35); pipe(o, [(.80, y + .145, .05), (.80, y + .20, .05), (.71, y + .245, .09)], .0045, 1, 10, bend=.05); pipe(o, [(.853, y + .055, .05), (.885, y + .055, .05), (.885, y + .012, .05), (.853, y + .012, .05)], .0035, 1, 8, bend=.015)
    lathe(o, [(0, .003), (.036, .003), (.038, .085), (.0405, .088), (.0405, .091), (.0365, .088), (.0345, .006), (0, .006)], 36, (-.80, y, .10), m=1, b=.0008, wear=.8); h = tube(np.stack([.038 + .026 * np.sin(np.linspace(0, pi, 16)), .018 + .054 * np.linspace(0, 1, 16), 0 * np.linspace(0, 1, 16)], -1) + (-.80, y, .10), .0032, 8); o.add(np.concatenate(h.p), np.concatenate(h.i), np.concatenate(h.u), (.5, .1, .3, 0), 1)
    u, v = np.meshgrid(np.linspace(0, pi, 40), np.linspace(0, 2 * pi, 80), indexing='ij'); D = np.stack([np.sin(u) * np.cos(v), np.cos(u), np.sin(u) * np.sin(v)], -1); f = 1 + .26 * noise(D * .8, 1.3, 2, 3) - .20 * np.abs(noise(D * 1.0 + 9, 1.2, 2, 5)); p = D * f[..., None] * [.105, .040, .075]; p[..., 1] = np.maximum(p[..., 1], -.012) + .012; o.add(p + (.13, y, -.12), grid(40, 80), np.stack([v * .09, u * .09], -1), np.stack([v * 0 + .2, v * 0 + .4, v * 0 + .3, v * 0 + .5], -1).reshape(-1, 4), 8)
    for i, x in enumerate((-.42, .30)): [solid(o, rect(.50, .145), .016, .003, np.eye(3), (x, .345, s * .155), 11) for s in (-1, 1)]; [solid(o, rect(.30, .145), .016, .003, turnto((1, 0, 0)), (x + s * .242, .345, 0), 11) for s in (-1, 1)]; [fuse((x - .18 + a * .073 + Q.normal(0, .004), .31 + Q.normal(0, .004), -.10 + b * .067), rot(Q.normal(0, .06), 0, Q.normal(0, .06))) for a in range(6) for b in range(4)]
    o.save('bench', 38, .06)
if want('coats'):   # the shift's own coats on the pegs, seven of nine; a cap over some. 15 brown wool, 16 navy, 17 grey
    o = Heap(); Q = np.random.default_rng(61)
    for i, px in enumerate(np.linspace(-1.3, 1.3, 9)):
        if i in (3, 7): continue
        m = 15 + (i * 2 + i // 4) % 3; H_ = Q.uniform(.86, 1.10) * (1 if i != 5 else .62); wK = Q.uniform(.17, .215); py = 1.835; k = 7.3 * i; u, t = np.meshgrid(np.linspace(0, 2 * pi, 260), np.linspace(0, 1, 170), indexing='ij'); c, s = np.cos(u), np.sin(u)
        ty = t * H_; sh = np.clip(ty / .17, 0, 1); w = .040 + (wK - .02) * (sh * sh * (3 - 2 * sh)) ** .75 - .022 * np.exp(-((ty - .42) / .16) ** 2) + .035 * t ** 2; d = .036 + .055 * t ** .6; f1 = noise(np.stack([c * 1.4, s * 1.4, t * .22 + k], -1), .75, 4, k); f2 = noise(np.stack([c * 2.2, s * 2.2, t * .5 + k], -1), .55, 4, k + 3); amp = .010 + .030 * t ** .8; r_ = 1 + (.55 * f1 + .30 * f2) * amp / np.maximum(d, .02) * .8; op = np.exp(-((u - pi / 2 - .25) / .10) ** 2); hem = .02 * noise(np.stack([c, s, t * 0 + k], -1), 1.2, 3, k)
        X = px + c * w * (1 + .10 * f1 * t) + .02 * np.sin(t * 2 + k) * t; Z = .118 * np.exp(-t * 7) + .030 + d + s * d * r_ * 1.15 - op * .020 * t; Z = np.maximum(Z, .030 + .004 * f2); Y = py - t * H_ + hem * t + .012 * f2 * np.sin(pi * t); o.add(np.stack([X, Y, Z], -1), grid(260, 170)[..., ::-1], np.stack([u / (2 * pi) * 1.1, t * H_], -1), np.stack([.25 + .3 * t, .2 * op, t * 0 + (k * .37) % 1, t * 0], -1).reshape(-1, 4), m)
        for sg in (-1, 1):   # sleeves, empty
            if i == 5: continue
            n = 60; tt = np.linspace(0, 1, n); L_ = .56 * H_; P = np.stack([px + sg * (wK * .93 + .010 + .016 * np.sin(tt * 2.4 + k)), py - .125 - tt * L_, .075 + .035 * np.sin(tt * 1.7 + k * sg) + .02 * tt], -1); a = np.linspace(0, 2 * pi, 41); e = (.052 - .014 * tt) * np.clip(tt / .10 + .02, 0, 1) ** .5; fz = noise(np.stack(np.broadcast_arrays(np.cos(a)[None] * .8, tt[:, None] * 2.6, np.sin(a)[None] * .8 + k + sg), -1), .5, 4, k + 9); q = np.stack([P[:, None, 0] + np.cos(a)[None] * e[:, None] * (1 + .22 * fz), P[:, None, 1] + .010 * fz, P[:, None, 2] + np.sin(a)[None] * e[:, None] * .72 * (1 + .30 * fz)], -1); o.add(q, grid(n, 41), np.stack(np.broadcast_arrays(a[None] * .045, tt[:, None] * L_), -1), (.35, 0, (k * .37) % 1, 0), m)
        t2 = np.linspace(0, 2 * pi, 61); v2 = np.linspace(0, 1, 9); C_ = np.stack([px + np.cos(t2)[None] * (.062 + .016 * v2[:, None]), py - .002 - .055 * v2[:, None] + .018 * np.cos(t2 * 2)[None], .085 + np.sin(t2)[None] * (.036 + .016 * v2[:, None])], -1); o.add(C_, grid(9, 61), np.stack(np.broadcast_arrays(t2[None] * .07, v2[:, None] * .055), -1), (.4, 0, (k * .37) % 1, 0), m)
        for j in range(4 if i != 5 else 0): y = py - .24 - j * .13 * H_; g = np.argmin(np.abs(t[0] - (py - y) / H_)); a = np.argmin(np.abs(u[:, 0] - pi / 2 + .12)); lathe(o, [(0, 0), (.0105, 0), (.0115, .002), (.0095, .0042), (.004, .003), (0, .003)], 14, (X[a, g], Y[a, g], Z[a, g] - .001), Yup((0, 0, 1)), 0, .0006)
        if i in (0, 4, 8): p, i_, uv_ = ball(30); g = noise(p + k, .9, 3, k); q = p * np.array([.135, .040, .120]) * (1 + .12 * g[..., None]); q[..., 1] -= .05 * np.clip(q[..., 2] / .12, 0, 1) ** 2; o.add(q @ rot(.75, 0, .12 * (i - 4)).T + (px + .01, py + .030, .135), i_, uv_ * .25, (.3, 0, .5, 0), 15 + (i // 4))
    o.save('coats', 60, .0001)
print('faces left open:', OPEN[0])
