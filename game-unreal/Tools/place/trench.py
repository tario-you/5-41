# /// script
# dependencies = ["numpy","scipy"]
# ///
# trench.py OUTDIR : what makes our own trench a place somebody has lived in since autumn: a fire step, a dugout with a blanket for a door, boxes, a shelf, two signs, the telephone wire. Stands on the trench's floor like camp.py's trenchwood (its nought is the game's 0, -2.10, 0; he walks at .13).
# And trench.json: what of the battlefield's own things lies about in it (bags, tins, hats, a spade), and the parapet where the bridge was. Metres, x right, y up, z towards the tents. The front wall stands at z .12, the back one at 2.55; you jump in at x -2.4 to 2.4 over the back one. Ours, all of it
# Surfaces: 0 timber, 1 rope, 2 blanket, 3 dark, 4 boxwood, 5 iron, 6 brass, 7 signs, 8 candle, 9 bag cloth
import sys, os, json; OUT = sys.argv[1]; here = os.path.dirname(os.path.abspath(__file__)); sys.argv = ['own.py', OUT, 'none']; __file__ = here + '/own.py'; exec(open(__file__).read().split("if want('owntent')")[0]); own = dict(plank=plank, box=box, pole=pole, lash=lash)
_s = open(here + '/works.py').read().split('PITCH, NS, RT')[0]; __file__ = here + '/works.py'; sys.argv = ['works.py', OUT, 'none']; exec(_s); plank, box, pole, lash = (own[k] for k in ('plank', 'box', 'pole', 'lash')); R = np.random.default_rng(1915); U = R.uniform; G = 2.10; F = .13; o = Heap(); kk = 900
def lay(L, H, D, T, at, m=0, broken=(0, 0), worn=1.2, res=.05): global kk; kk += 1; b = plank(L, H, D, kk, broken, res=res, worn=worn); o.add(np.concatenate(b.p) @ np.asarray(T, float).T + np.asarray(at), np.concatenate(b.i), np.concatenate(b.u), (.1, .35 + .3 * (kk % 2), (kk * .37) % 1, 0), m)
def log_(a, b, r, m=0): global kk; kk += 1; pole(o, a, b, r, kk % 9, m, bend=.010, res=.05)
UPR = np.array([[0, 0, 1.], [1, 0, 0], [0, 1, 0]]); ALONG = np.eye(3); FACE = np.array([[1., 0, 0], [0, 0, 1], [0, -1, 0]])   # standing (its width along the trench); lying along it; lying along it on edge
# ---- the fire step, between the ladders: two boards on stakes, worn hollow, earth and a bag where one gave way
H_ = F + .50
for x0, x1 in ((-9.05, -6.98), (-6.02, -3.55), (-2.05, 2.72), (3.68, 6.52), (7.48, 9.3)):
    x = x0
    while x < x1 - .3:
        L = min(U(1.5, 2.3), x1 - x); L = x1 - x if x1 - x - L < .5 else L
        for j, z in enumerate((.225, .405)): lay(L - U(.004, .02), .036, .168, rot(R.normal(0, .02), R.normal(0, .006), R.normal(0, .004)), (x + L / 2, H_ - .018 + R.normal(0, .005), z), broken=(0, U(.05, .15) if R.random() < .2 else 0))
        for j, y in enumerate((H_ - .125, H_ - .305)): lay(L - U(.004, .03), .026, .165, rot(0, 0, R.normal(0, .007)) @ FACE, (x + L / 2, y, .468 + R.normal(0, .004)))
        x += L
    for x in np.arange(x0 + .12, x1, (x1 - x0 - .24) / max(1, round((x1 - x0) / 1.05)) - 1e-6): log_((x, -.05, .505), (x + R.normal(0, .01), H_ - .012 + U(-.01, .03), .500), .034)
# ---- the dugout: two props, a cap, a sill, steps nobody sees, and an army blanket on nails
dx = 6.14; zf = 2.47; w2 = .47; hd = 1.62
for s in (-1, 1): lay(hd, .13, .14, UPR, (dx + s * (w2 + .07), F + hd / 2 - .02, zf + .01), worn=1.6)
lay(1.52, .17, .16, rot(0, 0, .012), (dx + .02, F + hd + .065, zf), worn=1.6); lay(1.36, .035, .24, rot(.30, 0, -.01), (dx, F + hd + .19, zf - .03)); lay(.98, .05, .16, ALONG, (dx, F + .015, zf - .04))
q = np.array([[dx - w2, F - .05, zf - .052], [dx + w2, F - .05, zf - .052], [dx + w2, F + hd, zf - .052], [dx - w2, F + hd, zf - .052]]); o.add(q, np.array([[0, 2, 1], [0, 3, 2]]), np.array([[0, 0], [1, 0], [1, 1], [0, 1.]]), (0, 0, 0, 0), 3)
u, v = np.meshgrid(np.linspace(0, 1, 260), np.linspace(0, 1, 280), indexing='ij'); hook = np.exp(-((v - .60) / .34) ** 2) * st_(v) if 0 else np.clip(np.sin(np.clip(v, 0, 1) * pi * .80), 0, 1) ** 1.4; pull = .36 * hook   # its left side is held back on a nail, for air
X = dx - w2 + .015 + (2 * w2 - .03) * (u + (1 - u) ** 1.3 * pull); nn = lambda a, b, s, oc, k: noise(np.stack([a, b, a * 0 + k], -1), s, oc, k); fo = np.sin(u * 2 * pi * 5.2 + 1.6 * nn(u, v * .3, .5, 3, 5)) * (.30 + .70 * v) * (1 + 1.6 * pull * (1 - u)); sag = .018 * np.abs(np.sin(u * pi * 5)) * (1 - v) ** 6; Y = F + hd - .035 - v * (hd - .10) - sag + .02 * nn(u, v * 0, .3, 3, 9) * v; Z = zf - .078 - .016 - .017 * fo - .012 * nn(u * 1.4, v, .22, 4, 11) - .03 * v ** 2
cl = lambda A, B, C, m, d=0: (lambda P, n: (o.add(P, grid(*A.shape)[:, ::-1], np.stack([A * 1.0, B * 1.0], -1), np.stack([np.clip(.15 + 1.1 * np.exp(-(B - F) / .16) + d, 0, 1), A * 0 + .4, A * 0 + .3, A * 0], -1).reshape(-1, 4), m), o.add(P + n * .004, grid(*A.shape), np.stack([A, B], -1), np.stack([np.clip(.15 + 1.1 * np.exp(-(B - F) / .16) + d, 0, 1), A * 0 + .4, A * 0 + .3, A * 0], -1).reshape(-1, 4), m)))(np.stack([A, B, C], -1), np.stack([A * 0, A * 0, A * 0 + 1], -1)); cl(X, Y, Z, 2)
for x in np.linspace(-w2 + .03, w2 - .03, 6): bolt(o, (dx + x, F + hd - .030, zf - .100), (0, 0, -1), .005, 5)
bolt(o, (dx - w2 - .06, F + .95, zf - .062), (0, 0, -1), .006, 5); own['pole'](o, (dx - w2 - .06, F + .95, zf - .085), (dx - w2 + .02, F + .93, zf - .085), .0035, 3, 1, 0, .02)
# ---- boxes: deal, two battens on the end, a rope through them
def crate(at, ry, L=.50, H=.21, D=.27, open_=False):
    M = rot(0, ry, 0); at = np.asarray(at, float); p = lambda v: M @ np.asarray(v, float) + at; t = .017
    for s in (-1, 1):
        lay(L, H / 2 - .002, t, M, p((0, H * .26, s * (D / 2 - t / 2))), 4, worn=.6, res=.03); lay(L, H / 2 - .002, t, M, p((0, H * .75, s * (D / 2 - t / 2))), 4, worn=.6, res=.03); lay(t, H, D - 2 * t, M, p((s * (L / 2 - .030), H / 2, 0)), 4, worn=.4, res=.03)
        for y in (.30, .72): lay(.018, .030, D - .006, M, p((s * (L / 2 - .004), H * y, 0)), 4, worn=.4, res=.03)
        a = np.linspace(0, 1, 26); h = tube(np.array([p((s * (L / 2 + .012 + .030 * np.sin(pi * q)), H * .52 - .055 * np.sin(pi * q), (q - .5) * D * .52)) for q in a]), .0068, 9, vs=8); o.add(np.concatenate(h.p), np.concatenate(h.i), np.concatenate(h.u), (.1, .3, 0, 0), 1)
        for x in (-.21, .21):
            for y in (.2, .8): bolt(o, p((x, H * y, s * (D / 2))), M @ A_(0, 0, s), .0026, 5)
    lay(L - .02, .014, D - .03, M, p((0, .010, 0)), 4, worn=.4, res=.04)
    if not open_: [lay(L + .006, .016, D / 2 - .002, M @ rot(0, R.normal(0, .008), 0), p((0, H + .008, s * D / 4)), 4, worn=.7, res=.03) for s in (-1, 1)]
    else:
        lay(L + .006, .016, D, M @ rot(1.18, .04, 0), p((.03, H * .52, D / 2 + .075)), 4, worn=.7, res=.03)
        for i in range(9):
            for j in range(5):
                if R.random() < .16: continue
                c = p((-.20 + i * .050 + R.normal(0, .002), H - .075 + R.normal(0, .003), -.096 + j * .048)); lathe(o, [(0, 0), (.0066, 0), (.0068, .036), (.0046, .044), (.0040, .056), (.0016, .070), (0, .072)], 10, c, M @ rot(R.normal(0, .05), 0, R.normal(0, .05)), 6, .0004, wear=.3)
for c in (((3.62, F, 2.30), .04), ((3.60, F + .228, 2.31), -.05), ((4.22, F, 2.28), .10), ((-3.35, F, 2.29), -.03), ((-3.86, F, 2.30), .05), ((-3.60, F + .228, 2.31), .02), ((-8.3, F, 2.29), .02), ((8.6, F, 2.28), -.06)): crate(*c)
crate((4.18, F + .228, 2.27), -.12, open_=True); crate((-2.05, H_ , .30), .06, .42, .17, .24, open_=True)
# ---- a shelf over the boxes, a candle on it in its own wax, a mug on a nail
sx, sy, sz = -6.78, F + 1.22, 2.44
lay(1.15, .028, .175, rot(0, 0, .010), (sx, sy, sz), worn=1.0)
for s in (-.42, .43): lay(.24, .026, .10, UPR, (sx + s, sy - .125, 2.515)); T = rot(0, pi / 2, 0) @ rot(0, 0, 0); lay(.20, .022, .030, rot(0, pi / 2, 0) @ rot(0, 0, -.80), (sx + s, sy - .092, 2.455))
lathe(o, [(0, 0), (.030, 0), (.034, .005), (.034, .115), (.026, .145), (.0135, .175), (.0125, .225), (.0155, .228), (.0155, .238), (.010, .240), (0, .232)], 28, (sx - .38, sy + .014, sz - .01), m=3, b=.0012, wear=0); lathe(o, [(0, .228), (.0095, .228), (.0092, .300), (.0070, .305), (.0040, .301), (0, .300)], 18, (sx - .38, sy + .014, sz - .01), m=8, b=.0008, paint=lambda P, c: np.c_[c[:, :3], c[:, 3]]); [drip(o, (sx - .38 + .0125 * np.cos(a), sy + .014 + .240, sz - .01 + .0125 * np.sin(a)), .0032, L, k, m=8) if 'm' in drip.__code__.co_varnames else None for k, (a, L) in enumerate(((.4, .05), (1.9, .08), (3.1, .03), (4.6, .065)))]
m_ = (sx + .66, F + .98, 2.462); lathe(o, [(0, .003), (.036, .003), (.040, .0), (.041, .070), (.043, .073), (.041, .075), (.0385, .071), (.0375, .005), (0, .006)], 32, m_, rot(.12, 0, .22), m=5, b=.0008); own['pole'](o, (sx + .66, F + 1.09, 2.54), (sx + .66, F + 1.095, 2.47), .003, 2, 5, 0, .02)
# ---- which way. A painted board on a stake at the ladder, and one over the blanket. The picture: Look/Set/Camp/T_signs, the upper half this one, the lower half that
def board(at, w, h, T, v0, v1):
    T = np.asarray(T, float); solid(o, [(-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2)], .020, .003, T, at, 0); a, b = np.meshgrid(np.linspace(-1, 1, 30), np.linspace(-1, 1, 14), indexing='ij'); P = np.stack([a * (w / 2 - .003), b * (h / 2 - .003), a * 0 - .0114], -1); o.add(P @ T.T + np.asarray(at, float), grid(30, 14), np.stack([(1 - a) / 2, v0 + (v1 - v0) * (1 - b) / 2], -1), (.1, .3, .4, 0), 7)
FR = rot(0, pi, 0) @ rot(0, 0, .035); log_((-2.27, -.02, .262), (-2.25, F + 2.17, .238), .028); board((-2.25, F + 1.97, .275), .56, .25, FR, 0, .5); [bolt(o, (-2.25 + s, F + 1.97, .288), (0, 0, 1), .0045, 5) for s in (-.02, .02)]
BK = rot(0, 0, -.03); board((dx + .05, F + hd + .335, zf - .015), .74, .165, BK, .5, 1); [lay(.20, .02, .05, UPR, (dx + .05 + s, F + hd + .28, zf + .012)) for s in (-.24, .24)]
# ---- the wire back to whoever gives the orders, from nail to nail
for y, k in ((F + 1.60, 0), (F + 1.55, 1)):
    N = np.arange(-9.4, 9.5, 1.35) + R.normal(0, .12, 14); N = np.array([n for n in N if abs(n - dx) > .75]); P = []
    for a, b in zip(N[:-1], N[1:]): t = np.linspace(0, 1, 22)[:-1]; P += [np.array([a + (b - a) * q, y + .02 * np.sin(a * 3) * (1 - q) + .02 * np.sin(b * 3) * q - U(.05, .06) * (b - a) * np.sin(pi * q) - (.42 if abs((a + b) / 2) < 2.2 else 0) + (.30 if b - a > 1.6 and abs((a + b) / 2 - dx) < 1.4 else 0) * np.sin(pi * q), 2.493 - .006 * k]) for q in t]
    h = tube(np.array(P), .0036, 6, vs=8); o.add(np.concatenate(h.p), np.concatenate(h.i), np.concatenate(h.u), (.3, .3, 0, 0), 3)
o.save('trenchlife', 42, .10); print('faces left open:', OPEN[0])
# ---- and what is there already in heaps: its own copies of it. The same rules as scatter.py
S = {}; _c = open(here + '/scatter.py').read(); exec('import numpy as np\nout = {}\npi = np.pi\n' + _c[_c.index('def ry('):_c.index('def lie(')], S); put, ry, rx, rz, out = (S[k] for k in ('put', 'ry', 'rx', 'rz', 'out')); y0 = F - G
for c in range(4):   # the parapet, closed where the bridge was
    x = -2.62 + (c % 2) * .27
    while x < 2.60: put(f'bag{R.integers(4)}', x + .27, .20 + c * .128 + .014 * np.sin(x * 2.3) + R.normal(0, .005), -.30 + c * .045 + R.normal(0, .022), ry((pi if R.random() < .5 else 0) + R.normal(0, .07)) @ rz(R.normal(0, .035)) @ rx(R.normal(0, .06)), (U(.96, 1.05), U(.88, 1.04), U(.95, 1.08))); x += .545 * U(.96, 1.03)
for c in range(2):
    x = -2.62 + (c % 2) * .27
    while x < 2.60: R.random() < .85 and put(f'bag{R.integers(4)}', x + .27, .19 + c * .128 + R.normal(0, .006), -.62 + c * .045 + R.normal(0, .03), ry(R.normal(0, .10)) @ rz(R.normal(0, .04)), (U(.96, 1.05), U(.88, 1.04), 1)); x += .545 * U(.96, 1.05)
bag = lambda x, y, z, a, *t: put(f'bag{R.integers(4)}', x, y0 + y, z, ry(a) @ rz(t[0] if t else 0) @ rx(t[1] if len(t) > 1 else 0), (1, U(.9, 1.02), 1))
for x, y, z, a in ((7.52, .055, 2.32, .1), (8.03, .055, 2.30, -.08), (7.78, .185, 2.32, .04), (-9.0, .055, 2.30, 0), (-4.75, .055, 2.31, .06), (-5.28, .055, 2.33, -.05), (-5.02, .185, 2.33, .10)): bag(x, y, z, a)
bag(1.35, H_ - F + .055, .30, .12); bag(4.4, H_ - F + .055, .29, -.06); bag(-8.0, H_ - F + .055, .30, .05)
yS = sy - G + .014   # on the shelf: y0 is his floor, the shelf is measured from the trench's nought
put('tin0', sx - .10, yS + .028, sz, ry(.6)); put('tin1', sx + .04, yS + .028, sz + .01, ry(2.1)); put('tin0', sx + .30, yS + .028, sz - .01, ry(3.9)); put('hat0', dx - w2 - .32, F + 1.42 - G, 2.44, rx(-pi / 2 + .25) @ ry(.4)); put('hat0', 4.72, F + .02 - G, 2.20, rz(.10)); put('spade', 7.22, .50 + y0, 2.40, rx(.14) @ rz(pi / 2) @ rx(0)); put('case', .55, H_ - G + .02, .31, ry(.3)); put('tin1', 2.2, y0 + .028, .80, rz(pi / 2) @ rx(.3))
json.dump(out, open(OUT + '/trench.json', 'w')); print({k: len(v) for k, v in out.items()})
