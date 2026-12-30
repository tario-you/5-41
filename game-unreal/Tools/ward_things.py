# /// script
# dependencies = ["numpy","scipy"]
# ///
# ward_things.py OUTDIR : what the surgeon works with, made here out of numbers with the shapes of place/things.py: a bone saw, a stretcher, an ampoule, a slice of bread, three splinters of a shell.
# Until 12-28, 9:02 AM all of them were plain blocks and cones, a hand's breadth from his face. Metres, y up, x along the saw, z along the stretcher. OUTDIR/NAME/NAME.glb each, for Tools/ward_in.py
import sys, os; here = os.path.dirname(os.path.abspath(__file__)); OUT = sys.argv[1]; sys.argv = ['things.py', OUT, 'none']; exec(open(here + '/place/things.py').read().split("want = lambda")[0]); from scipy.interpolate import splprep, splev
def out(h, name, *a): global O; O = f'{OUT}/{name}'; os.makedirs(O, exist_ok=True); h.save(name, *a)
def put(o, h, at=(0, 0, 0), T=np.eye(3), m=0): o.add(np.concatenate(h.p) @ np.asarray(T).T + at, np.concatenate(h.i), np.concatenate(h.u), np.concatenate(h.c), m); return o
def lathe(prof, k=36): prof = np.asarray(prof, float); a = np.linspace(0, 2 * pi, k + 1); q = np.stack([prof[:, None, 0] * np.cos(a), np.broadcast_to(prof[:, None, 1], (len(prof), k + 1)), prof[:, None, 0] * np.sin(a)], -1); return Heap().add(q, grid(len(prof), k + 1)[:, ::-1], np.stack(np.broadcast_arrays(a[None] * .01, prof[:, None, 1]), -1))
# ---- the saw. slots: steel, wood, brass, what is on it
o = Heap(); n = 86; x = np.linspace(-.19, .206, 2 * n + 1); k = np.arange(len(x)); top = np.interp(x, [-.19, .186, .199, .206], [.034, .034, .029, .012]); bot = np.where(x > .197, np.interp(x, [.197, .206], [-.031, -.020]), -.031 + .0034 * (k % 2)); lean = np.where((k % 2 == 0) & (x < .197), np.where(k // 2 % 2, .00055, -.00055), 0); t = np.linspace(0, 1, 8)
P = np.stack([np.repeat(x[:, None], 8, 1), top[:, None] * (1 - t) + bot[:, None] * t, lean[:, None] * t ** 9], -1)
for s in (1, -1): o.add(P + [0, 0, s * .0006], grid(len(x), 8)[:, ::s], P[..., :2])
for B, e in ((P[:, 0], 1), (P[:, -1], -1), (P[0], -1), (P[-1], 1)): q = np.stack([B + [0, 0, .0006], B - [0, 0, .0006]], 1); o.add(q, grid(len(B), 2)[:, ::e], np.stack([q[..., 0] + q[..., 1], q[..., 2]], -1))
put(o, box(.392, .0086, .0056, .0016, .012), (.001, .0362, 0))
C = np.array([(-.207, .026), (-.236, .041), (-.274, .047), (-.306, .037), (-.321, .008), (-.318, -.028), (-.301, -.055), (-.271, -.061), (-.240, -.047), (-.213, -.024)]); tck, _ = splprep(np.r_[C, C[:1]].T, s=0, per=1); q = np.array(splev(np.linspace(0, 1, 97), tck)).T; back = np.exp(-((q[:, 0] + .320) / .020) ** 2)
put(o, tube(np.c_[q, q[:, 0] * 0], .0112 + .0034 * back, 22, False, vs=1.0), T=np.diag([1, 1, .90]), m=1); put(o, box(.060, .060, .0215, .007, .008), (-.199, .002, 0), m=1)
for a, b in ((-.184, .018), (-.184, -.016), (-.212, .002)): put(o, tube(np.array([[a, b, -.0121], [a, b, -.0116], [a, b, 0], [a, b, .0116], [a, b, .0121]]), np.array([.0030, .0043, .0043, .0043, .0030]), 18), m=2)
xb = np.linspace(-.150, .203, 150); h = np.clip(.011 + .013 * noise(np.c_[xb, xb * 0, xb * 0], .045, 3) + .010 * np.exp(-((xb - .03) / .07) ** 2), .0015, .046); run = np.clip(noise(np.c_[xb, xb * 0 + 9, xb * 0], .010, 2) - .9, 0, 1) * .022; h = np.minimum(h + run, .055); v = np.linspace(0, 1, 6)
for s in (1, -1): q = np.stack([np.repeat(xb[:, None], 6, 1), -.0275 + h[:, None] * v, s * (.00075 + .00055 * np.sin(v * pi) ** .6)[None] * np.ones((150, 1))], -1); o.add(q, grid(150, 6)[:, ::-s], q[..., :2], m=3)
out(o, 'bonesaw', 38)
# ---- the stretcher: two ash poles worn round at the ends, canvas slung between them, iron underneath. slots: wood, canvas, iron
o = Heap(); Y = rot(0, pi / 2, 0)
for s in (-1, 1):
    put(o, box(2.32, .042, .042, .010, .025), (s * .28, 0, 0), Y); put(o, box(2.0, .0462, .0462, .013, .02, lambda p: p + np.stack([p[..., 0] * 0, .0011 * noise(p, .05, 3, 4), .0011 * noise(p, .05, 3, 8)], -1)), (s * .28, 0, 0), Y, 1)
    for e in (-1, 1):
        z = np.array([1.14, 1.16, 1.20, 1.28, 1.325, 1.340, 1.345]); put(o, tube(np.c_[z * 0 + s * .28, z * 0, z * e], np.array([.0205, .0185, .0180, .0188, .0190, .0150, .0060]), 18)); put(o, tube(np.array([[s * .28, 0, e * 1.12], [s * .28, 0, e * 1.150]]), .0262, 20), m=2)
        w = np.array([[-.075, -.018], [-.068, -.060], [-.050, -.088], [-.02, -.097], [.02, -.097], [.050, -.088], [.068, -.060], [.075, -.018]]); tck, _ = splprep(w.T, s=0); w = np.array(splev(np.linspace(0, 1, 28), tck)).T; put(o, tube(np.c_[w[:, 0] * 0 + s * .28, w[:, 1], w[:, 0] + e * .80], .0058, 10), m=2)
for e in (-1, 1): put(o, box(.56, .005, .024, .0015, .03), (0, -.026, e * .94), m=2)
a, b = 90, 200; x, z = np.meshgrid(np.linspace(-.262, .262, a), np.linspace(-1, 1, b), indexing='ij'); f = 1 - (x / .262) ** 2; y = .0215 - .0150 * f - .006 * f * np.exp(-((np.abs(z) - 0) / .5) ** 2) + .0035 * f ** .5 * noise(np.stack([x * .55, x * 0, z * 1.6], -1), .10, 4, 3) + .0016 * noise(np.stack([x * 2.5, x * 0, z * .5], -1), .05, 3, 6)
for d, s in ((0, -1), (-.0022, 1)): o.add(np.stack([x, y + d, z], -1), grid(a, b)[:, ::s], np.stack([x, z], -1), np.stack([.25 + .5 * np.exp(-(x / .12) ** 2 - ((z + .2) / .35) ** 2), x * 0, x * 0, x * 0], -1).reshape(-1, 4), 1)
out(o, 'stretcher', 45)
# ---- the last ampoule
out(lathe([(0, -.0315), (.0070, -.0313), (.0083, -.0298), (.0085, -.0280), (.0085, -.010), (.0085, .0045), (.0080, .0080), (.0062, .0112), (.0042, .0133), (.0034, .0165), (.0040, .0188), (.0050, .0212), (.0052, .0245), (.0044, .0278), (.0026, .0302), (.0010, .0314), (0, .0317)]), 'ampoule', 70)
# ---- a slice. slots: crumb, crust
o = Heap(); na, nr = 121, 26; g = np.linspace(0, 2 * pi, na); c, s = np.cos(g), np.sin(g); rx = .0625 * np.sign(c) * np.abs(c) ** .62; rz = .058 * np.sign(s) * np.abs(s) ** .70; rx = rx * (1 + .075 * np.clip(rz / .058, 0, 1) - .03 * np.clip(-rz / .058, 0, 1)); edge = np.stack([rx, rz], -1) * (1 + .012 * noise(np.stack([rx, rz, rx * 0], -1), .05, 2, 2))[:, None]; r = np.linspace(0, 1, nr) ** .8; F = edge[None] * r[:, None, None]
for q, e in ((1, -1), (-1, 1)):
    at = np.stack([F[..., 0], F[..., 0] * 0 + q * .01, F[..., 1]], -1); pore = np.clip(noise(at, .0075, 2, 5 + q) - .55, 0, 1.2); y = q * (.0103 - .0024 * pore + .0005 * noise(at, .03, 2, 9)) * (1 - .10 * r[:, None] ** 8); G = np.stack([F[..., 0], y, F[..., 1]], -1); cut = nr - 3; o.add(G[:cut], grid(cut, na)[:, ::e], F[:cut]); o.add(G[cut - 1:], grid(nr - cut + 1, na)[:, ::e], F[cut - 1:], m=1)
rimT = np.stack([F[-1, :, 0], F[-1, :, 0] * 0 + .0093, F[-1, :, 1]], -1); rimB = rimT * [1, -1, 1]; v = np.linspace(0, 1, 7)[:, None, None]; S_ = rimT[None] * (1 - v) + rimB[None] * v; S_ = S_ * (1 + .016 * np.sin(v * pi) * [1, 0, 1]); S_[..., [0, 2]] *= (1 + .010 * noise(S_, .012, 3, 3) * np.sin(v[..., 0] * pi))[..., None]; o.add(S_, grid(7, na), np.stack(np.broadcast_arrays(g[None] * .06, v[..., 0] * .02), -1), m=1); out(o, 'breadslice', 60)
# ---- three splinters of a shell: torn, not round
for j in range(3):
    p, i, u = ball(6); d = p.reshape(-1, 3); w = np.unique(np.round(d, 5), axis=0, return_inverse=True)[1].ravel(); G_ = np.random.default_rng(90 + j); f = G_.uniform(.55, 1.35, w.max() + 1)[w][:, None]; out(Heap().add(d * f * np.array([[.013, .0050, .019], [.010, .0062, .016], [.016, .0042, .013]][j]), i, u * .02), f'shard{j}', 8)
# ---- the pen she writes to them with: its point at nought, standing up. slots: ebonite, gold
o = Heap(); put(o, lathe([(.0016, .0205), (.0027, .0208), (.0033, .024), (.0040, .034), (.0047, .046), (.0050, .053), (.0050, .0535), (.0056, .0540), (.0058, .058), (.0059, .085), (.0058, .118), (.0052, .136), (.0040, .1455), (.0022, .1492), (0, .1500)], 32))
for y0 in (.0545, .0565): put(o, lathe([(.0050, y0 - .0008), (.0062, y0 - .0006), (.0063, y0), (.0062, y0 + .0006), (.0050, y0 + .0008)], 32), m=1)
u, v = np.meshgrid(np.linspace(-1, 1, 25), np.linspace(0, 1, 40), indexing='ij'); wd = np.interp(v, [0, .06, .45, .72, 1], [.00028, .0006, .0030, .0034, .0027]); ang = u * 1.05 * np.clip(v * 1.6, .25, 1); nib = np.stack([wd * np.sin(ang) / np.sin(1.05 * np.clip(v * 1.6, .25, 1)), v * .0245, .0030 * np.cos(ang) * np.clip(v * 1.4, 0, 1) - .0002 - .00035 * (np.abs(u) < .05) * (v < .62)], -1)
for d, s in ((0, 1), (-.0003, -1)): o.add(nib + [0, 0, d], grid(25, 40)[:, ::-s], nib[..., :2], m=1)
out(o, 'pen', 50)
