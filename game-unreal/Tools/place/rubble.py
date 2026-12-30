# /// script
# dependencies = ["numpy","scipy"]
# ///
# rubble.py OUTDIR HEAPS.json [scatter.json works.npz] : a wall that came down. Single bricks each with its own chipped edges, chunks of wall as separate bricks with the mortar between them, crumbs, a bent girder and a broken window frame;
# then the heaps themselves, big pieces first: every piece comes to rest on what already lies there. Metres, y up. Ours, all of it
import sys, os, json; from scipy.ndimage import uniform_filter
OUT = sys.argv[1]; HEAPS = sys.argv[2]; REST = sys.argv[3:]; here = os.path.dirname(os.path.abspath(__file__)); sys.argv = ['things.py', OUT, 'none']; exec(open(here + '/things.py').read().split("want = lambda")[0])   # its shapes, its noise, its way of writing them down
# inside single bricks of the photographed wall, in its 1024 points: no mortar line gets printed on a loose brick
CELL = np.array([(22, 191, 77, 122), (212, 383, 77, 122), (400, 641, 77, 122), (112, 280, 142, 186), (302, 546, 142, 186), (564, 733, 142, 186), (14, 188, 334, 378), (394, 638, 334, 378), (657, 830, 334, 378), (14, 186, 462, 508), (202, 381, 462, 508), (397, 641, 462, 508), (22, 194, 847, 890), (405, 650, 847, 890)]) / 1024.0
tri = lambda x: 1 - np.abs(1 - np.mod(x, 2)); R = np.random.default_rng(1541)
def skin(a, b, cell): u0, u1, v0, v1 = CELL[cell % len(CELL)]; return np.stack([u0 + tri(a / .215) * (u1 - u0), v0 + tri(b / .060) * (v1 - v0)], -1)
def brick(L=.215, H=.065, D=.1025, res=.011, seed=0, ends=(0, 0), chip=1.0, tone=0.0, limed=1.0, least=5):   # ends: how raggedly each end broke off. c: R dirt, G a tone of its own, B mortar still on it
    h = np.array([L, H, D]) / 2; o = Heap(); r = .0035
    for ax in range(3):
        a, b = [(1, 2), (2, 0), (0, 1)][ax]; na, nb = [max(least, int(2 * h[k] / res) + 1) for k in (a, b)]
        for s in (-1, 1):
            u, v = np.meshgrid(np.linspace(-1, 1, na), np.linspace(-1, 1, nb), indexing='ij'); p = np.zeros(u.shape + (3,)); p[..., a], p[..., b], p[..., ax] = u * h[a], v * h[b], s * h[ax]; q = np.clip(p, -(h - r), h - r); d = p - q; l = np.linalg.norm(d, axis=-1, keepdims=True); t = p.copy(); p = q + d / np.maximum(l, 1e-9) * r
            near = np.sort(h - np.abs(t), axis=-1); edge = np.exp(-near[..., 1] / .009); bite = np.clip(noise(t + seed * .37, .055, 3, seed % 17) - .55, 0, 1.6) * edge * .011 * chip; p -= bite[..., None] * np.sign(t) * (np.abs(t) > h - .012); p += noise(t + seed * .21, .12, 2, seed % 13 + 3)[..., None] * .0011 * np.sign(t)
            for e, w in enumerate(ends):
                if w: k = np.clip((t[..., 0] * (1 if e else -1) / h[0] - .1) / .9, 0, 1) ** 1.5; p[..., 0] += (1 if e else -1) * k * w * (noise(np.stack([t[..., 0] * 0 + seed, t[..., 1], t[..., 2]], -1), .07, 4, seed % 11 + 5) * .6 - .5)
            uv = skin(*((t[..., 2] + h[2], t[..., 1] + h[1]) if ax == 0 else (t[..., 0] + h[0], (t[..., 2] + h[2]) if ax == 1 else (t[..., 1] + h[1]))), seed)
            lime = np.clip((noise(t + seed * .11, .075, 3, seed % 7 + 40) - .15) * 1.5, 0, 1) * (1.0 if ax == 1 else .45 if ax == 0 else .12) * limed; brk = sum((np.clip(t[..., 0] * (1 if e else -1) / h[0] * 6 - 5, 0, 1) for e, w in enumerate(ends) if w), np.zeros(u.shape)); lime = lime * (1 - brk); i = grid(na, nb); c = np.stack([lime * 0, lime * 0 + tone, lime, lime * 0], -1).reshape(-1, 4); o.add(p, i if s > 0 else i[:, ::-1], uv.reshape(-1, 2), c)
    return o
def lump(sz, seed, mortar=False, tone=0.0, least=5): o = brick(sz[0], sz[1], sz[2], res=.02, seed=seed, ends=(sz[0] * .5, sz[0] * .5), chip=2.1 * min(1, max(sz) / .06), tone=tone, limed=0, least=least); return paint(o, .85) if mortar else o
def paint(o, b): o.c = [np.c_[c[:, :2], np.full(len(c), b), c[:, 3]] for c in o.c]; return o
def chunk(a, b, W, seed, res=.019):   # a, b: half its length and height; W: how many half-bricks thick. English bond, broken along a ragged line that goes round bricks more than through them
    q = np.random.default_rng(seed); o = Heap(); ph, pw, pl = .075, .1125, .225; n = 0
    inside = lambda x, y, z: abs(x / a) ** 2.6 + abs(y / b) ** 2.6 + .5 * noise(np.array([[x, y, z]]) + seed, .30, 2, seed % 9)[0] < 1
    for c in range(-int(b / ph) - 2, int(b / ph) + 3):
        y = c * ph; heads = W >= 2 and c % 2; row = []
        if heads: row += [(x * pw + .03, (.5 - W / 2) * pw + pw / 2, pi / 2) for x in range(-12, 13)] + ([(x * pl + pw, (W / 2 - .5) * pw, 0) for x in range(-6, 7)] if W == 3 else [])
        else: row += [(x * pl + (w % 2) * pw, (w - W / 2 + .5) * pw, 0) for x in range(-6, 7) for w in range(W)]
        for x, z, yaw in row:
            if not inside(x, y, z): continue
            rim = not (inside(x * 1.32 + .01, y, z) and inside(x, y * 1.35 + .01, z)); cut = rim and q.random() < .40; L = .215 * (q.uniform(.45, .85) if cut else 1); T = rot(y=yaw + q.normal(0, .010 + .02 * rim), x=q.normal(0, .006 + .015 * rim), z=q.normal(0, .006 + .02 * rim)); at = np.array([x, y, z]) + q.normal(0, .0016, 3); n += 1
            o.join(brick(L, .065, .1025, res, int(q.integers(1e6)), ends=(0, .035) if cut else (0, 0), chip=1.2 if rim else .8, tone=q.random(), limed=.9 if rim else .25), T, at)
            m = brick(L + .013, .0655 + .0125, .1025 - (.004 if yaw else -.002), res * 1.25, int(q.integers(1e6)), chip=2.6 if rim else 1.2, tone=.5); m.p = [p + noise(p + seed, .05, 3, 7)[..., None] * .0022 for p in m.p]; paint(m, 1.0); o.join(m, rot(y=yaw), np.array([x, y, z]) - [0, 0, 0])
    p = np.concatenate(o.p); mid = np.array([(p[:, 0].min() + p[:, 0].max()) / 2, p[:, 1].min(), 0]); o.p = [v - mid for v in o.p]; print(n, 'bricks in it', end='; '); return o
def flat(o): m = min(p[:, 1].min() for p in o.p); o.p = [p - [0, m, 0] for p in o.p]; return o
S = {}; WHOLE = {}
def keep(name, o, low=.018): flat(o); WHOLE[name] = [np.concatenate(v) for v in (o.p, o.i, o.u, o.c)]; S[name] = np.concatenate(o.p)[::1 if sum(map(len, o.p)) < 4000 else 5]; o.save(name, 42, low)
def bar(P, prof, twist=0.0):   # a rolled section drawn along a bent line
    P = np.asarray(P, float); t = np.gradient(P, axis=0); t /= np.linalg.norm(t, axis=1, keepdims=True); up = np.array([0, 1., .02]); pr = np.r_[prof, prof[:1]]; ring = []
    for j in range(len(P)): s = np.cross(up, t[j]); s /= np.linalg.norm(s); v = np.cross(t[j], s); an = twist * j / len(P); ring.append(P[j] + pr[:, :1] * (s * np.cos(an) + v * np.sin(an)) + pr[:, 1:] * (v * np.cos(an) - s * np.sin(an)))
    o = Heap(); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; e = np.r_[0, np.cumsum(np.linalg.norm(np.diff(pr, axis=0), axis=1))]; g = grid(len(P), len(pr)); o.add(np.array(ring), g, np.stack(np.broadcast_arrays(d[:, None] / 1.2, e[None] / 1.2), -1), (0, .4, 0, 0)); return o
def ibeam(b=.075, h=.14, f=.010, w=.007): x, y = b / 2, h / 2; return np.array([(-x, -y), (x, -y), (x, -y + f), (w / 2, -y + f), (w / 2, y - f), (x, y - f), (x, y), (-x, y), (-x, y - f), (-w / 2, y - f), (-w / 2, -y + f), (-x, -y + f)])
# ---- one by one
keep('brick0', brick(seed=3, tone=.2)); keep('brick4', brick(seed=29, chip=1.7, tone=.75, limed=1.6)); keep('brick1', brick(.125, seed=8, ends=(0, .045), tone=.4)); keep('brick5', brick(.150, seed=14, ends=(0, .060), chip=1.8, tone=.9, limed=1.5)); keep('brick6', brick(.075, .060, .095, seed=21, ends=(.03, .04), chip=2.2, tone=.6, limed=.4))
keep('brick2', chunk(.20, .125, 2, 5)); keep('brick3', chunk(.40, .25, 3, 12)); keep('brick7', chunk(.30, .17, 3, 23)); keep('brick8', chunk(.17, .10, 1, 31)); keep('brick9', chunk(.33, .12, 2, 47))
def crumbs(k, least):
    o = Heap(); q = np.random.default_rng(60 + k)
    for j in range(64): sz = np.array([1, .75, .8]) * q.uniform(.012, .030) * (1 + 1.4 * q.random() ** 5); d = .23 * q.random() ** .6; a = q.uniform(0, 6.28); o.join(lump(sz, int(q.integers(1e6)), q.random() < .42, q.random(), least), rot(*q.uniform(0, 6.28, 3)), (np.cos(a) * d, sz[1] * .32 + .012 * (1 - d / .23), np.sin(a) * d))
    return o
for k in range(3): keep(f'crumb{k}', crumbs(k, 5), .008)
s = np.linspace(-1, 1, 60); keep('girder', bar(np.stack([s * 1.15, .16 * np.clip(s - .1, 0, 1) ** 1.4 * 2.2, .22 * np.clip(-s - .2, 0, 1) ** 1.5], -1), ibeam(), .5)); o = Heap()
for j in range(3): q = np.random.default_rng(80 + j); o.join(tube(np.stack([s * .62 + j * .05, .05 * j + .20 * np.clip(s - .2 * j, 0, 1) ** 2 * (1 + j), .10 * np.sin(s * 1.6 + j) + j * .06], -1), .0085, 7, vs=1.0, c=(0, .3, 0, 0)))
keep('rod', o)
o = Heap(); q = np.random.default_rng(91); lw, lh = 1.28, 1.30; tee = np.array([(-.015, 0), (.015, 0), (.015, .005), (.003, .005), (.003, .032), (-.003, .032), (-.003, .005), (-.015, .005)]); ang = np.array([(-.02, 0), (.02, 0), (.02, .006), (-.013, .006), (-.013, .045), (-.02, .045)]); bow = lambda x, z: .10 * np.clip(x / lw + z / lh - .15, 0, 1) ** 1.6 + .012 * np.sin(x * 3)   # a window of the works: iron bars for small panes, a corner of it gone, the rest bent
for i in range(5):
    x = -lw / 2 + i * lw / 4; end = lh * (.5 if i < 3 else .12 + .1 * (4 - i)); z = np.linspace(-lh / 2, end, 40); o.join(bar(np.stack([x + .03 * np.clip(z, 0, 1) ** 2 * (i - 2), bow(x, z), z], -1), ang if i in (0, 4) else tee))
for i in range(6):
    z = -lh / 2 + i * lh / 5; end = lw * (.5 if i < 4 else .1); x = np.linspace(-lw / 2, end, 40); o.join(bar(np.stack([x, bow(x, z), z + .02 * np.clip(x, 0, 1) ** 2 * i], -1), ang if i in (0, 5) else tee))
keep('frame', o)
np.savez(OUT + '/rubble.npz', **S)
exec(open(here + '/heaps.py').read())
