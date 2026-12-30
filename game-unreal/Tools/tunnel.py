# /// script
# dependencies = ["numpy","scipy"]
# ///
# tunnel.py OUTDIR FIRS.json : the mouth of the tunnel the 8:15 goes into: a front of dressed stone, an arch with its keystone, two wings, the hill it goes into and the snow on all of it. Metres, y up, the front at z 0, the roof of the train at y 0. Ours, all of it
import sys, os, json
OUT, FIRS = sys.argv[1:3]; here = os.path.dirname(os.path.abspath(__file__)); sys.argv = ['things.py', OUT, 'none']; exec(open(here + '/place/things.py').read().split("want = lambda")[0])   # its noise, its way of writing things down
A, B, YS, RING, FOOT, TOP = 2.75, 2.42, -1.25, .80, -4.5, 5.0; Q = np.random.default_rng(815); T = Heap()   # half the opening, how high its arch goes, where the arch begins, how thick the ring is
def put(o, m=0, turn=None, at=(0, 0, 0)):
    p, u, i, c = o; p = np.asarray(p, float).reshape(-1, 3); p = p @ np.asarray(turn).T if turn is not None else p; T.add(p + np.asarray(at), i, u, c, m)
def stone(L, H, D=.5, r=.035, res=.085, rough=1.0, form=None):   # one dressed block: a pitched face, its edges knocked round, a side all round it that goes back into the wall. Its face at z 0
    def side(h): n = max(3, int(2 * (h - r) / res)); f = np.linspace(-(h - r), h - r, n); x = np.r_[-h, -h, -h + r * .3, f, h - r * .3, h, h]; z = np.r_[-D, -r, -r * .3, f * 0, -r * .3, -r, -D]; return x, z, np.r_[0, np.cumsum(np.hypot(np.diff(x), np.diff(z)))]
    x, zx, ux = side(L / 2); y, zy, uy = side(H / 2); X, Y = np.meshgrid(x, y, indexing='ij'); Z = np.minimum(zx[:, None], zy[None]); k = Q.uniform(0, 90); p = np.stack([X, Y, Z], -1); face = np.clip(1 + Z / .03, 0, 1); hump = (1 - np.abs(X / (L / 2)) ** 5) * (1 - np.abs(Y / (H / 2)) ** 5)
    p[..., 2] += face * rough * (hump * .030 + noise(p + k, .42, 4, k) * .016 * (.35 + hump)); chip = np.maximum(noise(p * 1.0 + k + 40, .16, 3, k) - 1.15, 0); p[..., 2] -= face * chip * .045 * rough; p = form(p) if form else p
    n, m = X.shape; s = Q.uniform(0, 7, 2); return p, np.stack(np.broadcast_arrays(ux[:, None] + s[0], uy[None] + s[1]), -1), grid(n, m)[:, ::-1], (0.10, Q.uniform(0, .5), Q.random(), 0)
open_ = lambda y, a, b: np.where(y < YS, a, a * np.sqrt(np.clip(1 - ((y - YS) / b) ** 2, 0, 1)))   # half the opening at a height
def wall(x0, x1, y0, top, h=.56, hole=None, turn=None, at=(0, 0, 0)):   # courses of blocks. top(x): how high it goes there
    j = 0; y = y0
    while True:
        xs = [x0 - (.55 if j % 2 else 0)]
        while xs[-1] < x1: xs.append(xs[-1] + Q.uniform(.82, 1.32))
        any_ = False
        for a, b in zip(xs[:-1], xs[1:]):
            a, b = max(a, x0), min(b, x1); w = hole(y + h / 2) if hole else 0
            for a_, b_ in ([(a, min(b, -w)), (max(a, w), b)] if w > 0 else [(a, b)]):
                if b_ - a_ < .16: continue
                if y + h * .55 > top((a_ + b_) / 2): continue
                any_ = True; put(stone(b_ - a_ - .014, h - .014), 0, turn, np.asarray(at) + (np.asarray(turn) if turn is not None else np.eye(3)) @ np.array([(a_ + b_) / 2, y + h / 2, Q.uniform(-.012, .012)]))
        j += 1; y += h
        if not any_ or y > 30: break
W0 = 9.6; wall(-W0, W0, FOOT, lambda x: TOP, hole=lambda y: max(0, float(open_(np.float64(y), A + RING, B + RING)) - .12))
# the bed the blocks lie in: without it you see between them
X, Y = np.meshgrid(np.linspace(-W0, W0, 160), np.linspace(FOOT, TOP + .9, 90), indexing='ij'); g = grid(160, 90); c = np.stack([X, Y], -1).reshape(-1, 2)[g].mean(1); keep_ = np.abs(c[:, 0]) > open_(c[:, 1], A + .3, B + .3); put((np.stack([X, Y, X * 0 - .07], -1), np.stack([X, Y], -1), g[keep_][:, ::-1], (.8, 0, 0, 0)))
# the ring: equal steps along it, the keystone in the middle bigger than the rest
t = np.linspace(0, pi, 2000); s = np.r_[0, np.cumsum(np.hypot(np.diff((A + .4) * np.cos(t)), np.diff((B + .4) * np.sin(t))))]; N = 19; cut = np.interp(np.linspace(0, s[-1], N + 1), s, t)
for k in range(N):
    key = k == N // 2; t0, t1 = cut[k], cut[k + 1]; lo, hi = (-.16, RING + .28) if key else (0, RING + (.07 if k % 2 else 0)); L = s[-1] / N; w = 1.18 if key else 1
    def bend(p, t0=t0, t1=t1, lo=lo, hi=hi, w=w): tt = (t0 + t1) / 2 - (p[..., 0] / L) * (t1 - t0) * w; q = lo + (p[..., 1] + .5) * (hi - lo); return np.stack([(A + q) * np.cos(tt), YS + (B + q) * np.sin(tt), p[..., 2]], -1)
    put(stone(L - .012, 1 - .012 / RING, .95, form=bend), at=(0, 0, .26 if key else .12))
for sx in (-1, 1):   # what the ring stands on, long and short by turns
    y = FOOT; j = 0
    while y < YS - .01: h = min(.6, YS - y); l = RING + (.34 if j % 2 else 0); put(stone(l - .012, h - .012, .95), at=(sx * (A + l / 2), y + h / 2, .12)); y += h; j += 1
def line(xs, y, z, H, D, over=0.0): [put(stone(b - a - .012, H, D), at=((a + b) / 2, y + H / 2, z + over)) for a, b in zip(xs[:-1], xs[1:])]
line(np.linspace(-W0 - .3, W0 + .3, 15), TOP, .34, .34, .9); wall(-W0, W0, TOP + .34, lambda x: TOP + 1.0, h=.42, at=(0, 0, .02)); line(np.linspace(-W0 - .15, W0 + .15, 13), TOP + .76, .16, .22, .7); CAP = TOP + .98
def drift(x0, x1, y, z, wd, ht, turn=None, at=(0, 0, 0), slope=0.0):   # snow that has settled on a ledge: fuller in the middle, a lip that hangs over
    n, m = max(12, int((x1 - x0) / .12)), 14; u, v = np.meshgrid(np.linspace(x0, x1, n), np.linspace(-1, 1, m), indexing='ij'); f = .75 + .32 * noise(np.stack([u, u * 0 + y, u * 0 + z], -1), 1.6, 3, y) ; h = ht * f * (1 - np.abs(v) ** 2.6); p = np.stack([u, y + h - .05 * (np.abs(v) > .93) + slope * (u - x0), z + v * wd / 2 * (1 + .10 * f)], -1); p += noise(p, .3, 3, 2)[..., None] * .012; put((p, np.stack([p[..., 0], p[..., 2]], -1) * .125, grid(n, m), (0, 0, 0, 0)), 1, turn, at)
drift(-W0 - .15, W0 + .15, CAP, -.18, .84, .26); drift(-W0 - .3, W0 + .3, TOP + .34, .20, .40, .13); [drift(sx * 5.9 - 3.2, sx * 5.9 + 3.2, FOOT + .3, .5, 1.6, .75) for sx in (-1, 1)]
# the wings: out and towards you, lower and lower
WL, WA, W1, W2 = 12.0, .62, 4.55, -2.9
for sx in (-1, 1):
    turn = rot(y=-sx * WA); at = np.array([sx * W0, 0, .02]); top = lambda x: W1 + (W2 - W1) * abs(x) / WL; wall(min(0, sx * WL), max(0, sx * WL), FOOT, top, turn=turn, at=at)
    n = 90; u, v = np.meshgrid(np.linspace(0, WL, n), np.linspace(-1, 1, 14), indexing='ij'); f = .8 + .3 * noise(np.stack([u, u * 0, u * 0 + sx], -1), 1.6, 3, 4); p = np.stack([sx * u, top(u) + .10 + .26 * f * (1 - np.abs(v) ** 2.6), -.22 + v * .50], -1); p += noise(p, .3, 3, 5)[..., None] * .012; put((p, p[..., [0, 2]] * .125, grid(n, 14) if sx > 0 else grid(n, 14)[:, ::-1], (0, 0, 0, 0)), 1, turn, at)
    x, y = np.meshgrid(np.linspace(0, WL, 60), np.linspace(0, 1, 30), indexing='ij'); yy = FOOT + (top(x) + .05 - FOOT) * y; put((np.stack([sx * x, yy, x * 0 - .07], -1), np.stack([x, yy], -1), grid(60, 30)[:, ::-1] if sx > 0 else grid(60, 30), (.8, 0, 0, 0)), 0, turn, at)
# the hill: each column begins at the wall and goes back from there
ex, ez = W0 + WL * np.cos(WA), WL * np.sin(WA)
def front(x): a = np.abs(x); u = np.clip((a - W0) / (ex - W0), 0, 1); z = np.where(a < W0, -.45, np.where(a < ex, -.45 + (ez + .1) * u, ez - .35 + (a - ex) * .16)); y = np.where(a < W0, CAP + .02, np.where(a < ex, W1 + (W2 - W1) * u + .14, np.maximum(-4.2, W2 - (a - ex) * .5))); return z, y
def hill(x, d): z0, y0 = front(x); z = z0 - d; H = 27 + 5 * noise(np.stack([x, x * 0, z], -1), 46, 2, 3) - np.abs(x) * .13; run = (H - y0) * (1 - np.exp(-d * .62 / np.maximum(H - y0, 4))); q = np.stack([x, x * 0, z], -1); ramp = 1 - np.exp(-d / 2.2); return np.stack([x, y0 + run + ramp * (noise(q, 9, 4, 6) * .95 + noise(q, 2.2, 3, 8) * .16), z], -1)
xs = np.unique(np.r_[np.linspace(-80, -24, 60), np.linspace(-24, 24, 150), np.linspace(24, 80, 60)]); ds = np.r_[0, np.geomspace(.12, 95, 95)]; X, D_ = np.meshgrid(xs, ds, indexing='ij'); p = hill(X, D_); put((p, p[..., [0, 2]] * .125, grid(len(xs), len(ds))[:, ::-1], (0, 0, 0, 0)), 1)
for k in range(46):   # rock that shows through it
    x = Q.uniform(-34, 34); d = Q.uniform(.6, 16) ** 1.0; c = hill(np.array([x]), np.array([d]))[0]; v, i, u = ball(16); r = Q.uniform(.5, 1.7); q = v * [r * Q.uniform(.9, 1.7), r * Q.uniform(.5, .9), r]; q = q @ rot(y=Q.uniform(0, 6), z=Q.uniform(-.4, .4)).T; q = q * (1 + .20 * noise(q + k * 5, 1.1, 4, k)[..., None] - .10 * np.abs(noise(q + k * 9, .5, 3, k))[..., None]); put((q, u * r * 1.4, i, (.2, .2, Q.random(), 0)), 0, None, c - [0, r * .30, 0]); w = q.copy(); up = np.clip((v[..., 1] - .30) / .4, 0, 1); w = w + np.stack([v[..., 0] * .02, .05 + .10 * up, v[..., 2] * .02], -1); keep_ = up.reshape(-1)[i].min(1) > .02; put((w, w[..., [0, 2]] * .125, i[keep_], (0, 0, 0, 0)), 1, None, c - [0, r * .30, 0])
# inside: soot
o = np.linspace(0, pi, 40); P_ = np.r_[[[A, FOOT]], np.stack([A * np.cos(o), YS + B * np.sin(o)], -1), [[-A, FOOT]]]; zz = np.linspace(.1, -46, 41)
for z0, z1 in zip(zz[:-1], zz[1:]): q = np.stack([np.stack([P_[:, 0], P_[:, 1], P_[:, 0] * 0 + z], -1) for z in (z0 - .0007, z1)], 1); put((q, q[..., [1, 2]], grid(len(P_), 2)[:, ::-1], (1, 0, 0, 0)), 2)   # a ring at a time: as one tube it counts as a solid, and its skin gets turned to the outside
put((np.array([[-A, FOOT, -46], [A, FOOT, -46], [A, 2, -46], [-A, 2, -46.]]), np.zeros((4, 2)), np.array([[0, 1, 2], [0, 2, 3]]), (1, 0, 0, 0)), 2)
T.save('tunnel', 48, .001)
L = []; tries = 0
while len(L) < 90 and tries < 4000:
    tries += 1; x, d = Q.uniform(-62, 62), 1.6 + 60 * Q.random() ** 1.5; c = hill(np.array([x]), np.array([d]))[0]
    if all(np.hypot(c[0] - a[0], c[2] - a[2]) > 2.6 for a in L): L.append([round(float(v), 2) for v in c] + [round(float(Q.uniform(7, 14)), 1)])
json.dump({'firs': L}, open(FIRS, 'w')); print(len(L), 'firs on it, the highest at', max(a[1] for a in L))
