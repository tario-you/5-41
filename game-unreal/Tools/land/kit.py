# kit.py : what the town of the country is put together from (town.py says what stands there). Metres, y up, the ground at 0, a front looks along +z. A house is a heap of four-cornered faces, each with a surface, its place on that surface and a colour of its own; the colour is stored as light, and the engine keeps it in the steps an eye sees (StaticMeshBuilder.cpp:1759), so the surface has to turn it back. Ours, all of it
import numpy as np, struct, json
from scipy.ndimage import map_coordinates, gaussian_filter as gf
from PIL import Image, ImageDraw, ImageFont
pi = np.pi; UP = np.array([0., 1, 0]); A = lambda *v: np.array(v, float)
PATCH = dict(glow=1.0, shop=1.0, brick=.88, red=.82, plaster=2.3, stone=2.2, wood=1.0, tin=1.1, lead=1.6, pane=1.0, soil=1.4)   # how wide one picture of a surface is
_n = gf(np.random.default_rng(7).normal(size=(48, 48, 48)).astype(np.float32), 1.0, mode='wrap'); _n /= _n.std()
def noise(p, size, o=3, off=0.):
    p = np.asarray(p, np.float32); s = np.zeros(p.shape[:-1], np.float32); a = 1.; t = 0
    for i in range(o): q = p * (2.4 / size) * 2.03 ** i + off * 7.7 + i * 11.3; s += a * map_coordinates(_n, [q[..., 0], q[..., 1], q[..., 2]], order=1, mode='grid-wrap'); t += a * a; a *= .5
    return s / t ** .5
sm = lambda a, b, x: (lambda k: k * k * (3 - 2 * k))(np.clip((np.asarray(x, float) - a) / (b - a), 0, 1))
class Frame:   # a place to build at: x to the right as you stand in front of it, y up, z towards you
    def __init__(s, o, ux=(1, 0, 0)): s.o = np.asarray(o, float); s.u = np.asarray(ux, float); s.u = s.u / np.linalg.norm(s.u); s.n = np.cross(s.u, UP)
    def __call__(s, p): p = np.asarray(p, float); return s.o + p[..., :1] * s.u + p[..., 1:2] * UP + p[..., 2:3] * s.n
    def at(s, x, y, z=0., turn=0): f = Frame(s(A(x, y, z)), s.u); f.u = s.u * np.cos(turn) - s.n * np.sin(turn); f.n = np.cross(f.u, UP); return f
class Bag:
    def __init__(s, seed=1): s.L = []; s.R = np.random.default_rng(seed); s.seed = seed; s.grey, s.dim = .22, .80
    def add(s, mat, P, uv, col, N=None):
        P = np.asarray(P, float).reshape(-1, 4, 3); n = len(P)
        if not n: return
        c = np.asarray(col, float); c = c.reshape(-1, 4, 3) if c.size == n * 12 else c; c = np.broadcast_to(c if c.ndim != 2 else c[:, None], (n, 4, 3)).copy(); uv = np.asarray(uv, float); uv = uv.reshape(-1, 4, 2) if uv.size == n * 8 else uv
        if N is None: N = np.cross(P[:, 2] - P[:, 0], P[:, 3] - P[:, 1]); N = np.repeat((N / np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-12))[:, None], 4, 1)
        s.L.append((mat, P, np.broadcast_to(uv, (n, 4, 2)).copy(), c, np.asarray(N, float).reshape(-1, 4, 3)))
    # ---- boxes, many at once: lo and hi in the frame. skip: faces nobody sees (b back, u under)
    def box(s, F, lo, hi, mat, col, skip='b', vary=.0):
        lo = np.atleast_2d(np.asarray(lo, float)); hi = np.atleast_2d(np.asarray(hi, float)); n = max(len(lo), len(hi)); lo, hi = np.broadcast_to(lo, (n, 3)), np.broadcast_to(hi, (n, 3)); col = np.broadcast_to(np.asarray(col, float), (n, 3)) * (1 + vary * s.R.normal(size=(n, 1))); k = PATCH[mat]
        x0, y0, z0 = lo.T; x1, y1, z1 = hi.T; st = lambda *c: np.stack([np.stack(q, -1) for q in c], 1); off = s.R.uniform(0, 5, (n, 1, 2))
        for f, c, a, b in (('f', st((x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)), 0, 1), ('b', st((x1, y0, z0), (x0, y0, z0), (x0, y1, z0), (x1, y1, z0)), 0, 1), ('l', st((x0, y0, z0), (x0, y0, z1), (x0, y1, z1), (x0, y1, z0)), 2, 1), ('r', st((x1, y0, z1), (x1, y0, z0), (x1, y1, z0), (x1, y1, z1)), 2, 1), ('t', st((x0, y1, z1), (x1, y1, z1), (x1, y1, z0), (x0, y1, z0)), 0, 2), ('u', st((x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1)), 0, 2)):
            if f not in skip: s.add(mat, F(c), c[..., [a, b]] / k + off, col)
    def tube(s, P, r, mat, col, k=8, cap=True):   # in the world, along a line
        P = np.asarray(P, float); r = np.broadcast_to(np.asarray(r, float), len(P)); t = np.gradient(P, axis=0); t /= np.linalg.norm(t, axis=1, keepdims=True); v = np.cross(UP if abs(t[0][1]) < .9 else A(1, 0, 0), t[0]); fr = []
        for j in range(len(P)): v = v - t[j] * (v @ t[j]); v /= np.linalg.norm(v); fr.append(v)
        n = np.array(fr); b = np.cross(t, n); a = np.linspace(0, 2 * pi, k + 1); d = n[:, None] * np.cos(a)[None, :, None] + b[:, None] * np.sin(a)[None, :, None]; q = P[:, None] + d * r[:, None, None]; L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
        g = lambda z: np.stack([z[:-1, :-1], z[:-1, 1:], z[1:, 1:], z[1:, :-1]], 2).reshape(-1, 4, z.shape[-1]); uv = np.stack(np.broadcast_arrays(a[None] * r.mean(), L[:, None]), -1) / PATCH[mat]; col = np.asarray(col, float); col = g(np.broadcast_to(col[:, None], q.shape)) if col.ndim == 2 else col; s.add(mat, g(q), g(uv), col, g(d))
        if cap: s.disc(P[-1], t[-1], r[-1], mat, col[-1] if np.ndim(col) > 1 else col, k)
    def disc(s, c, n, r, mat, col, k=12): n = n / np.linalg.norm(n); u = np.cross(n, UP if abs(n[1]) < .9 else A(1, 0, 0)); u /= np.linalg.norm(u); v = np.cross(n, u); a = np.linspace(0, 2 * pi, k + 1); q = c + (u * np.cos(a)[:, None] + v * np.sin(a)[:, None]) * r; o = np.broadcast_to(c, (k, 3)); s.add(mat, np.stack([o, q[:-1], (q[:-1] + q[1:]) / 2, q[1:]], 1), np.zeros((k, 4, 2)), np.asarray(col, float) if np.ndim(col) < 3 else np.asarray(col)[0, 0])
    def lathe(s, F, x, z, prof, mat, col, k=12, turn=0., square=False):   # turned round the upright: (radius, height)
        pr = np.asarray(prof, float); a = np.linspace(0, 2 * pi, k + 1) + turn; d = np.stack([np.cos(a), a * 0, -np.sin(a)], -1); q = A(x, 0, z) + d[None] * pr[:, :1, None] + UP * pr[:, 1:, None]; g = lambda m: np.stack([m[:-1, :-1], m[:-1, 1:], m[1:, 1:], m[1:, :-1]], 2).reshape(-1, 4, m.shape[-1]); L = np.r_[0, np.cumsum(np.hypot(*np.diff(pr, axis=0).T))]
        sl = np.gradient(pr[:, 0]) / np.maximum(np.abs(np.gradient(L)), 1e-6); nn = d[None] * np.sqrt(np.clip(1 - sl ** 2, 0, 1))[:, None, None] - UP * sl[:, None, None] * np.sign(np.gradient(pr[:, 1]) + 1e-9)[:, None, None]; w = F(g(q)); M = lambda v: v[..., :1] * F.u + v[..., 1:2] * UP + v[..., 2:3] * F.n
        s.add(mat, w, g(np.stack(np.broadcast_arrays(a[None] * pr[:, 0].mean(), L[:, None]), -1)) / PATCH[mat], col, None if square else M(g(nn)))
    # ---- a wall with holes in it. holes: (x, y, w, h). It is dirty where rain runs and where the street splashes, and it may be broken off (cut) or shed its plaster (peel)
    def wall(s, F, w, y0, y1, holes, mat, col, cell=.13, deep=.075, eave=True, top=None, cut=None, peel=0., under=('red', (.25, .115, .075)), grime=1., paint=None, z=0., back=False, foot=True, thick=0., inner=(.30, .27, .22), wear=1.):
        f = lambda a, b, ex: (lambda v: v[np.r_[True, np.diff(v) > 1e-6]])(np.sort(np.r_[ex, [q for q in np.linspace(a, b, max(2, int(round((b - a) / cell)) + 1)) if not len(ex) or np.abs(np.asarray(ex) - q).min() > cell * .38]]))
        ex = np.unique(np.round([0, w] + [v for h in holes for v in (h[0], h[0] + h[2])], 5)); ey = np.unique(np.round([y0, y1] + [v for h in holes for v in (h[1], h[1] + h[3])], 5)); xs, ys = f(0, w, ex), f(y0, y1, ey); X, Y = np.meshgrid(xs, ys); fx, fy = ~np.isin(np.round(xs, 5), ex), ~np.isin(np.round(ys, 5), ey); jig = .0 if not (cut or peel) else .36
        X = X + jig * cell * s.R.uniform(-1, 1, X.shape) * fx[None]; Y = Y + jig * cell * s.R.uniform(-1, 1, Y.shape) * fy[:, None]
        if top is not None:   # the wall grows with the roof only above its highest opening, or a window is drawn out into an arch
            t = top(X); yb = max([y0] + [h[1] + h[3] + .02 for h in holes]); yb = yb if yb < y1 - .05 and np.min(t) > yb + .05 else y0; Y = np.where(Y > yb, yb + (Y - yb) * (t - yb) / (y1 - yb), Y)
        cx, cy = (xs[1:] + xs[:-1]) / 2, (ys[1:] + ys[:-1]) / 2; CX, CY = np.meshgrid(cx, cy); keep = np.ones(CX.shape, bool)
        for h in holes: keep &= ~((CX > h[0]) & (CX < h[0] + h[2]) & (CY > h[1]) & (CY < h[1] + h[3]))
        if cut is not None: keep &= cut(CX, CY)
        W3 = F(np.stack([X, Y, X * 0 + z], -1)); T = top(X) if top is not None else y1; d = np.zeros_like(X); n1, n2, n3 = noise(W3 + s.seed, 1.7, 3, 1), noise(W3 * [1, .22, 1] + s.seed, .16, 3, 2), noise(W3 + s.seed, .30, 3, 3)
        if foot: d += np.exp(-np.maximum(Y, 0) / .20) * (.55 + .2 * n3) + np.exp(-np.maximum(Y, 0) / .7) * .12
        if eave: d += np.exp(-np.maximum(T - Y, 0) / .22) * (.42 + .22 * n2) + np.exp(-np.maximum(T - Y, 0) / .8) * np.clip(.18 + .20 * n2, 0, 1)
        for h in holes:
            for sx, k in ((h[0] - .03, .34), (h[0] + h[2] + .03, .34), (h[0] + h[2] / 2, .20)): dy = h[1] - Y; d += k * np.exp(-((X - sx) / (.05 + .10 * np.clip(dy, 0, 1))) ** 2) * np.where(dy > -.02, np.exp(-np.maximum(dy, 0) / .38), 0) * np.clip(1 + .5 * n2, 0, 2)
        c = np.asarray(col, float) * (1 + .13 * n1 + .10 * n3)[..., None]; soot = A(.030, .027, .024) * 1.3
        if paint is not None: m, pc = paint(X, Y); m = m * np.clip(1 - wear * (.2 + .35 * np.clip(n3, -.5, 2) + .25 * np.clip(n1, 0, 2)), 0, 1); c = c + (np.asarray(pc) - c) * m[..., None]
        g = np.clip(d * .85 * grime, 0, .88)[..., None]; c = c * (1 - g) + soot * g; gq = lambda q: np.stack([q[:-1, :-1], q[:-1, 1:], q[1:, 1:], q[1:, :-1]], 2); P, C = gq(np.stack([X, Y, X * 0 + z], -1)), gq(c); U = P[..., :2].copy(); bare = np.zeros(keep.shape, bool)
        if peel > 0: q = noise(F(np.stack([CX, CY, CX * 0], -1)) + s.seed * 3, .75, 4, 9) + .9 * np.exp(-CY / .5) + .5 * np.exp(-(y1 - CY) / .3) + .10 * s.R.normal(size=CX.shape); bare = (q > 2.1 - peel) & keep
        flip = (lambda q: q[..., ::-1, :]) if back else (lambda q: q); a = keep & ~bare; s.add(mat, F(flip(P[a])), flip(U[a]) / PATCH[mat], flip(C[a]))
        if bare.any(): Q = P[bare].copy(); Q[..., 2] -= .012; k = C[bare] / np.maximum(np.asarray(col), 1e-3) * np.asarray(under[1]); s.add(under[0], F(flip(Q)), flip(U[bare]) / PATCH[under[0]], flip(np.clip(k, 0, 1)))
        if thick:   # what is left of it: its other side, and its edges
            k = keep; Q = P.copy(); Q[..., 2] -= thick; n4 = noise(F(Q) + s.seed * 2, .5, 3, 12); ic = np.asarray(inner) * (np.exp(.22 * n4) * np.where(n4 > .5, .30, 1.))[..., None]; s.add('plaster', F(Q[k][:, ::-1]), Q[k][:, ::-1, :2] / PATCH['plaster'], ic[k][:, ::-1]); pad = np.pad(k, 1); raw = np.asarray(under[1] if mat == 'plaster' else col)
            for (i, j), (dy, dx) in {(3, 2): (1, 0), (1, 0): (-1, 0), (2, 1): (0, 1), (0, 3): (0, -1)}.items(): e = k & ~pad[1 + dy:pad.shape[0] - 1 + dy, 1 + dx:pad.shape[1] - 1 + dx]; q = np.stack([P[e][:, i], P[e][:, j], Q[e][:, j], Q[e][:, i]], 1); s.add('red' if mat == 'plaster' else mat, F(q), q[..., [0, 2]] / .8 + q[..., [1, 1]], raw * s.R.uniform(.45, 1.1, (int(e.sum()), 1)))
            return k
        for h in holes:   # what you see of its thickness
            if cut is not None and not cut(np.array(h[0] + h[2] / 2), np.array(h[1] + h[3] / 2)): continue
            a, b, q, r = h[0], h[1], h[0] + h[2], h[1] + h[3]; R4 = np.array([[(a, b, z), (a, b, z - deep), (a, r, z - deep), (a, r, z)], [(q, b, z - deep), (q, b, z), (q, r, z), (q, r, z - deep)], [(a, r, z - deep), (q, r, z - deep), (q, r, z), (a, r, z)], [(a, b, z), (q, b, z), (q, b, z - deep), (a, b, z - deep)]], float); s.add(mat, F(R4), R4[..., [2, 1]] / PATCH[mat], np.asarray(col) * .62)
        return keep & ~bare
    def ashlar(s, F, w, y0, y1, holes, col, h=.30, L=.62, out=.014, gap=.010, back=True, dirt=1., top=None):   # a wall of cut stones. The deeper the gaps, the nearer the ground
        n = max(1, int(round((y1 - y0) / h))); h = (y1 - y0) / n; lo, hi, cc = [], [], []
        for j in range(n):
            a, b = y0 + j * h, y0 + (j + 1) * h; cut = sorted((q[0], q[0] + q[2]) for q in holes if q[1] < b - .02 and q[1] + q[3] > a + .02); x = 0; run = []
            for c, d in cut: run += [(x, c)] if c - x > .02 else []; x = max(x, d)
            if w - x > .02: run.append((x, w))
            for c, d in run: m = max(1, int(round((d - c) / L))); q = np.linspace(c, d, m + 1); q[1:-1] += (.25 if j % 2 else -.25) * (d - c) / m if m > 1 else 0; lo += [(q[i] + gap / 2, a + gap / 2, 0) for i in range(m)]; hi += [(q[i + 1] - gap / 2, b - gap / 2, out) for i in range(m)]
        lo, hi = np.array(lo), np.array(hi); mid = (lo + hi) / 2
        if top is not None: k = mid[:, 1] < top(mid[:, 0]); lo, hi, mid = lo[k], hi[k], mid[k]
        W3 = F(mid); n1, n2 = noise(W3 + s.seed, 2.6, 3, 1), noise(W3 * [1, .25, 1] + s.seed, .5, 3, 2); d = np.exp(-mid[:, 1] / .5) * .30 + np.exp(-(y1 - mid[:, 1]) / .35) * (.24 + .2 * n2) + np.clip(.10 * n2, 0, 1)
        for q in holes: dy = q[1] - mid[:, 1]; d += .30 * (np.abs(mid[:, 0] - q[0] - q[2] / 2) < q[2] * .62) * np.where(dy > 0, np.exp(-np.maximum(dy, 0) / .45), 0) * np.clip(1 + .6 * n2, 0, 2)
        c = np.asarray(col, float) * np.exp(.12 * n1 + .11 * s.R.normal(size=len(lo)))[:, None] * (1 + .03 * s.R.normal(size=(len(lo), 3))); g = np.clip(d * dirt, 0, .85)[:, None]; s.box(F, lo, hi, 'stone', c * (1 - g) + A(.036, .032, .029) * g)
        if back: s.wall(F, w, y0, y1, holes, 'stone', np.asarray(col) * .30, cell=.6, deep=.11, eave=False, foot=False, top=top)
    # ---- a sash window in a hole of that wall
    def window(s, F, h, z=0., deep=.075, frame=(.50, .47, .40), sill=(.42, .39, .33), head=None, bars=(2, 3), shut=None, dead=0., sills=True, arch=False):
        x, y, w, t = h; b = .030; zg = z - deep; fr = np.asarray(frame) * s.R.uniform(.75, 1.08); bx, by = bars; lo = [(x, y, zg), (x + w - b, y, zg), (x, y, zg), (x, y + t - b, zg)]; hi = [(x + b, y + t, zg + .035), (x + w, y + t, zg + .035), (x + w, y + b * 1.3, zg + .035), (x + w, y + t, zg + .035)]
        for i in range(1, bx): q = x + w * i / bx; lo.append((q - .010, y, zg)); hi.append((q + .010, y + t, zg + .024))
        for i in range(1, by): q = y + t * i / by; big = i * 2 in (by, by + 1); lo.append((x, q - (.015 if big else .008), zg)); hi.append((x + w, q + (.015 if big else .008), zg + (.030 if big else .022)))
        s.box(F, lo, hi, 'plaster', fr); r = s.R.random(3)
        if s.R.random() < dead: s.box(F, [(x + .02, y + t * k / 5 + .012, zg + .03) for k in range(5)], [(x + w - .02, y + t * (k + 1) / 5 - .012, zg + .045) for k in range(5)], 'wood', (.16, .115, .075), vary=.25)   # nailed up
        s.add('pane', F(np.array([[(x, y, zg + .008), (x + w, y, zg + .008), (x + w, y + t, zg + .008), (x, y + t, zg + .008)]])), [[(0, 0), (1, 0), (1, 1), (0, 1)]], r ** 2)
        if sills: s.box(F, (x - .045, y - .045, z - .02), (x + w + .045, y, z + .055), 'stone', np.asarray(sill) * s.R.uniform(.75, 1.05), skip='b')
        if head == 'stone': s.box(F, (x - .06, y + t, z - .01), (x + w + .06, y + t + .085, z + .022), 'stone', np.asarray(sill) * .95); s.box(F, (x + w / 2 - .035, y + t - .005, z), (x + w / 2 + .035, y + t + .11, z + .036), 'stone', np.asarray(sill))
        elif head in ('ped', 'arc'):
            c = np.asarray(sill); a, e = x - .11, x + w + .11; s.box(F, [(x - .09, y, z), (x + w, y, z), (x - .09, y + t, z), (a, y + t + .10, z)], [(x, y + t, z + .03), (x + w + .09, y + t, z + .03), (x + w + .09, y + t + .10, z + .04), (e, y + t + .15, z + .12)], 'stone', c); m = 9; q = np.linspace(a, e, m + 1); r = (lambda v: .20 * (1 - np.abs(v - x - w / 2) / (w / 2 + .11))) if head == 'ped' else (lambda v: .17 * np.sqrt(np.clip(1 - ((v - x - w / 2) / (w / 2 + .11)) ** 2, 0, 1))); yb = y + t + .15
            f = np.stack([np.stack([q[:-1], q[:-1] * 0 + yb, q[:-1] * 0 + z + .05], -1), np.stack([q[1:], q[1:] * 0 + yb, q[1:] * 0 + z + .05], -1), np.stack([q[1:], yb + r(q[1:]), q[1:] * 0 + z + .05], -1), np.stack([q[:-1], yb + r(q[:-1]), q[:-1] * 0 + z + .05], -1)], 1); s.add('stone', F(f), f[..., :2] / 2, c * .8); u = np.stack([np.stack([q[:-1], yb + r(q[:-1]), q[:-1] * 0 + z + .13], -1), np.stack([q[1:], yb + r(q[1:]), q[1:] * 0 + z + .13], -1), np.stack([q[1:], yb + r(q[1:]) + .045, q[1:] * 0 + z + .13], -1), np.stack([q[:-1], yb + r(q[:-1]) + .045, q[:-1] * 0 + z + .13], -1)], 1); s.add('stone', F(u), u[..., :2] / 2, c); v = u.copy(); v[:, 0], v[:, 1] = u[:, 3], u[:, 2]; v[:, 2], v[:, 3] = u[:, 2] * [1, 1, 0], u[:, 3] * [1, 1, 0]; s.add('stone', F(v), v[..., [0, 2]] / 2, c * .7)
        elif head == 'hood': s.box(F, [(x - .06, y + t, z), (x - .085, y + t + .07, z)], [(x + w + .06, y + t + .07, z + .02), (x + w + .085, y + t + .105, z + .075)], 'stone', np.asarray(sill))
        elif head: n = max(5, int(w / .045)); q = np.linspace(x - .045, x + w + .045, n + 1); s.box(F, np.stack([q[:-1] + .002, np.full(n, y + t), np.full(n, z)], -1), np.stack([q[1:] - .002, np.full(n, y + t + .095) + .02 * np.sin(np.linspace(0, pi, n)), np.full(n, z + .010)], -1), 'plaster', np.asarray(head), vary=.16)   # bricks on end
        if shut is not None:
            for sd in (-1, 1):
                if s.R.random() < .10: continue
                a = x - w * .5 - .012 if sd < 0 else x + w + .012; k = 7; s.box(F, (a, y, z), (a + w * .5, y + t, z + .016), 'plaster', np.asarray(shut) * s.R.uniform(.7, 1.1)); q = np.linspace(y + .03, y + t - .03, k + 1); s.box(F, [(a + .02, v, z + .016) for v in q[:-1]], [(a + w * .5 - .02, v + (q[1] - q[0]) * .72, z + .024) for v in q[:-1]], 'plaster', np.asarray(shut) * .85)
    # ---- a slope of tiles or slates, each one laid. E0: the eave's left end, u along it, v up the slope; keep(a, b): which of them there are
    def slope(s, E0, u, v, L, H, kind, col, keep=None, moss=.25, soot=.25, lost=.004, bed=True, patch=.5):
        u, v = np.asarray(u, float), np.asarray(v, float); n = np.cross(u, v); e, w, th, k = dict(tile=(.150, .118, .024, 3), slate=(.115, .140, .011, 1), flat=(.125, .105, .016, 1))[kind]; nj, ni = max(1, int(round(H / e))), max(1, int(round(L / w))); e, w = H / nj, L / ni; J, I = np.meshgrid(np.arange(nj), np.arange(-1, ni + 1), indexing='ij'); J, I = J.ravel(), I.ravel(); a = I + (.5 * (J % 2) if kind != 'tile' else 0.); lo, hi = np.clip(a * w, 0, L), np.clip((a + 1) * w, 0, L); ok = hi - lo > .012
        if keep is not None: ok &= keep((lo + hi) / 2, (J + .5) * e)
        full = ok.copy(); ok &= s.R.random(len(J)) > lost; J, lo, hi = J[ok], lo[ok], hi[ok]; m = len(J); lift = np.abs(s.R.normal(size=m)) * .004 + (s.R.random(m) < .02) * .012; slip = s.R.normal(size=m) * .004 + (s.R.random(m) < .012) * -.03; tw = s.R.normal(size=m) * .0035
        prof = np.array([.0, .020, .024, .004]) if k == 3 else np.array([0., 0.]); t = np.linspace(0, 1, k + 1); px = lo[:, None] + (hi - lo)[:, None] * t; bot, tp = J * e + slip, (J + 1.12) * e + slip; z0 = th + lift; q = lambda b, z: np.asarray(E0) + px[..., None] * u + (b[:, None] + (t - .5) * tw[:, None])[..., None] * v + (z + prof)[..., None] * n
        lowr, upr, un = q(bot, np.broadcast_to(z0[:, None], px.shape)), q(np.minimum(tp, H + .01), np.broadcast_to(lift[:, None] * .3, px.shape)), q(bot, np.broadcast_to((z0 - th)[:, None], px.shape)); mid = lowr.mean(1); base = np.asarray(col, float)
        nn, n2 = noise(mid + s.seed, 1.3, 3, 4), noise(mid + s.seed, .34, 3, 5); c = base * np.exp(s.R.normal(size=(m, 1)) * .17 + nn[:, None] * .10) * (1 + s.R.normal(size=(m, 3)) * .035); ms = np.clip((n2 + nn * .6 - .9 + .6 * (1 - J * e / H)) * moss, 0, .75)[:, None]; c = c + (A(.115, .120, .060) * (1 + .3 * s.R.normal(size=(m, 1))) - c) * ms; st = np.clip(soot * (.7 + .5 * nn + .5 * n2), 0, .8)[:, None]; c = c * (1 - st) + A(.035, .032, .030) * st
        new = (noise(mid + s.seed * 5 + 40, 1.0, 2, 8) > 2.4 - patch) & (s.R.random(m) < .85); c[new] = (base * [1.25, 1.2, 1.15] * s.R.uniform(.85, 1.15, (m, 1)))[new]; c = np.clip(c, .004, .95)
        for i in range(k): f = np.stack([lowr[:, i], lowr[:, i + 1], upr[:, i + 1], upr[:, i]], 1); g = np.stack([un[:, i], un[:, i + 1], lowr[:, i + 1], lowr[:, i]], 1); uv = np.stack([np.stack([px[:, i], bot], -1), np.stack([px[:, i + 1], bot], -1), np.stack([px[:, i + 1], tp], -1), np.stack([px[:, i], tp], -1)], 1) / PATCH['plaster'] + s.R.uniform(0, 1, (m, 1, 2)); s.add('plaster', f, uv, c); s.add('plaster', g, uv * .2, c * .45)
        if bed:   # the boards they lie on
            J, I = np.meshgrid(np.arange(nj), np.arange(ni), indexing='ij'); J, I = J.ravel(), I.ravel(); a0, a1, b0, b1 = I * w, (I + 1) * w, J * e, (J + 1) * e; r = np.ones(len(J), bool) if keep is None else keep((a0 + a1) / 2, (b0 + b1) / 2); p = lambda a, b: np.asarray(E0) + a[:, None] * u + b[:, None] * v; s.add('wood', np.stack([p(a0, b0), p(a1, b0), p(a1, b1), p(a0, b1)], 1)[r], np.zeros((int(r.sum()), 4, 2)), (.020, .017, .014))
    def seams(s, E0, u, v, L, H, col, keep=None, w=.42, mat='lead'):   # sheet lead or zinc, with a roll where two sheets meet
        u, v = np.asarray(u, float), np.asarray(v, float); n = np.cross(u, v); ni, nj = max(1, int(round(L / w))), max(1, int(round(H / .16))); a, b = np.linspace(0, L, ni * 3 + 1), np.linspace(0, H, nj + 1); X, Y = np.meshgrid(a, b); P = np.asarray(E0) + X[..., None] * u + Y[..., None] * v; nn = noise(P * [1, 1, 1] + s.seed, .9, 4, 3); st = noise(np.stack([X * 1.0, Y * .15, X * 0], -1) + s.seed, .13, 3, 6)
        c = np.asarray(col, float) * np.exp(.20 * nn + .15 * st)[..., None] * (1 + .10 * np.sin(np.floor(X / (L / ni) + 1e-4) * 12.9898 + np.floor(Y / 1.1) * 4.1))[..., None]; c = c + (A(.30, .31, .30) - c) * np.clip(st - 1.1, 0, .5)[..., None]; P = P + n * (.006 * nn)[..., None]; g = lambda q: np.stack([q[:-1, :-1], q[:-1, 1:], q[1:, 1:], q[1:, :-1]], 2); ok = np.ones((nj, ni * 3), bool) if keep is None else keep(*np.meshgrid((a[1:] + a[:-1]) / 2, (b[1:] + b[:-1]) / 2)); s.add(mat, g(P)[ok], g(np.stack([X, Y], -1))[ok] / PATCH[mat], g(c)[ok])
        for i in range(ni + 1):
            x = i * L / ni; bb = np.linspace(0, H, max(3, int(H / .12))); r = np.ones(len(bb), bool) if keep is None else keep(np.full(len(bb), np.clip(x, .01, L - .01)), bb); r &= bb <= H
            if r.sum() > 1: b0, b1 = bb[r][0], bb[r][-1]; s.tube([np.asarray(E0) + x * u + b0 * v + n * .012, np.asarray(E0) + x * u + b1 * v + n * .012], .017, mat, np.asarray(col) * 1.15, 6)
        for j in range(1, int(H / 1.1) + 1): s.add(mat, *(lambda y: (np.asarray(E0) + np.array([[(0, y), (L, y), (L, y + .02), (0, y + .02)]])[..., :1] * u + np.array([[(0, y), (L, y), (L, y + .02), (0, y + .02)]])[..., 1:] * v + n * np.array([[.013, .013, .008, .008]])[..., None], np.zeros((1, 4, 2))))(j * 1.1), np.asarray(col) * .5) if keep is None else None
    def ridge(s, a, b, col, r=.052, mat='plaster'):   # round tiles, or a roll of lead, along an edge of a roof
        a, b = np.asarray(a, float), np.asarray(b, float); L = np.linalg.norm(b - a); n = max(1, int(L / .24)); t = (b - a) / L
        for i in range(n): p, q = a + t * L * i / n, a + t * L * (i + 1.08) / n; s.tube([p, p + (q - p) * .5, q], [r * 1.10, r, r * .94], mat, np.asarray(col) * s.R.uniform(.7, 1.15), 8)
    def gutter(s, a, b, down=(), col=(.055, .058, .056), ground=0.):
        a, b = np.asarray(a, float), np.asarray(b, float); s.tube([a, (a + b) / 2 - UP * .012, b], .034, 'lead', col, 8)
        for x in down: p = a + (b - a) * x; s.tube([p, p - UP * .08, [p[0], ground + .02, p[2]]], .024, 'lead', np.asarray(col) * 1.2, 7, False)
    # ---- a chimney: a stack, a cap that stands out in courses, and its pots, black at the lips
    def chimney(s, F, x, z, y0, y1, w=.62, d=.34, pots=3, mat='brick', col=(.27, .135, .085)):
        blk = lambda y: sm(y1 - .55, y1 + .1, y)
        for a, b, t in ((0, w, 0), (0, d, 1), (0, w, 2), (0, d, 3)):
            o = [(x - w / 2, d / 2 + z), (x + w / 2, z + d / 2), (x + w / 2, z - d / 2), (x - w / 2, z - d / 2)][t]; G = Frame(F(A(o[0], 0, o[1])), [F.u, -F.n, -F.u, F.n][t]); yy = np.linspace(y0, y1, max(3, int((y1 - y0) / .1))); q = np.array([[(a, p, 0), (b, p, 0), (b, r, 0), (a, r, 0)] for p, r in zip(yy[:-1], yy[1:])]); k = blk(q[..., 1])[..., None] * .75; s.add(mat, G(q), q[..., :2] / PATCH[mat], np.asarray(col) * s.R.uniform(.85, 1.1) * (1 - k) + A(.02, .018, .017) * k)
        dk = np.asarray(col) * .35; s.box(F, [(x - w / 2 - .03, y1 - .16, z - d / 2 - .03), (x - w / 2 - .055, y1 - .08, z - d / 2 - .055), (x - w / 2 - .03, y1, z - d / 2 - .03)], [(x + w / 2 + .03, y1 - .08, z + d / 2 + .03), (x + w / 2 + .055, y1, z + d / 2 + .055), (x + w / 2 + .03, y1 + .035, z + d / 2 + .03)], 'plaster', dk, skip='')
        for i in range(pots):
            px = x + (i - (pots - 1) / 2) * w / max(pots, 1) * .92; h = s.R.uniform(.20, .36); r = s.R.uniform(.052, .068); c = A(.36, .17, .095) * s.R.uniform(.55, 1.1) if s.R.random() < .8 else A(.33, .30, .22); y = y1 + .03; s.lathe(F, px, z, [(r * 1.15, y), (r * 1.1, y + .04), (r * .9, y + .07), (r * .82, y + h - .05), (r * 1.05, y + h - .03), (r * 1.05, y + h), (r * .7, y + h)], 'plaster', c * .8, 10); s.disc(F(A(px, y + h - .012, z)), UP, r * .8, 'plaster', (.006, .006, .006), 10)
    def bits(s, at, size, mat, col, tilt=1., vary=.2):   # loose pieces, each lying as it fell
        at, size = np.asarray(at, float), np.asarray(size, float); n = len(at); size = np.broadcast_to(size, (n, 3)); a = s.R.uniform(0, 2 * pi, n); b, c = s.R.normal(size=(2, n)) * .5 * tilt; ca, sa, cb, sb, cc, sc = np.cos(a), np.sin(a), np.cos(b), np.sin(b), np.cos(c), np.sin(c); o = a * 0
        Ry = np.stack([np.stack([ca, o, sa], -1), np.stack([o, o + 1, o], -1), np.stack([-sa, o, ca], -1)], 1); Rx = np.stack([np.stack([o + 1, o, o], -1), np.stack([o, cb, -sb], -1), np.stack([o, sb, cb], -1)], 1); Rz = np.stack([np.stack([cc, -sc, o], -1), np.stack([sc, cc, o], -1), np.stack([o, o, o + 1], -1)], 1); M = Ry @ Rx @ Rz; cl = np.broadcast_to(np.asarray(col, float), (n, 3)) * np.exp(vary * s.R.normal(size=(n, 1)))
        for f in ([(-1, -1, 1), (1, -1, 1), (1, 1, 1), (-1, 1, 1)], [(1, -1, -1), (-1, -1, -1), (-1, 1, -1), (1, 1, -1)], [(-1, -1, -1), (-1, -1, 1), (-1, 1, 1), (-1, 1, -1)], [(1, -1, 1), (1, -1, -1), (1, 1, -1), (1, 1, 1)], [(-1, 1, 1), (1, 1, 1), (1, 1, -1), (-1, 1, -1)]): q = np.asarray(f, float)[None] * size[:, None] / 2; s.add(mat, np.einsum('nij,nkj->nki', M, q) + at[:, None], q[..., [0, 2]] / PATCH[mat] + s.R.uniform(0, 1, (n, 1, 2)), cl)
    def leaves(s, at, size, col, n=1500, r=.07, flat=.75, seed=0, core=.79):   # a crown: clumps of leaves about these places
        at, size = np.atleast_2d(np.asarray(at, float)), np.atleast_1d(np.asarray(size, float))
        if core:   # the mass of it behind the single leaves: the engine drops leaves far off, and the planes on the square stood bare in the morning (12-28, 1:49 PM)
            a_, e_ = np.linspace(-pi / 2, pi / 2, 9), np.linspace(0, 2 * pi, 15)
            for c_, z_ in zip(at, size): d_ = np.stack([np.cos(a_)[:, None] * np.cos(e_), np.broadcast_to(np.sin(a_)[:, None], (9, 15)), -np.cos(a_)[:, None] * np.sin(e_)], -1); q_ = c_ + d_ * z_ * core * [1, flat, 1] * (1 + .10 * noise(c_ + d_ * z_, .5 * z_ + .06, 2, seed + 7))[..., None]; g_ = lambda w: np.stack([w[:-1, :-1], w[:-1, 1:], w[1:, 1:], w[1:, :-1]], 2); s.add('plaster', g_(q_), 0, np.clip(np.asarray(col, float) * .62 * np.exp(.30 * noise(g_(q_), .16, 2, seed + 3))[..., None], .003, .9), g_(d_))
        k = s.R.choice(len(at), n, p=size ** 2 / (size ** 2).sum()); d = s.R.normal(size=(n, 3)); d /= np.linalg.norm(d, axis=1, keepdims=True); rr = size[k] * s.R.uniform(.55, 1.05, n) ** .5; p = at[k] + d * (rr[:, None] * [1, flat, 1]); u = np.cross(d + s.R.normal(size=(n, 3)) * .55, s.R.normal(size=(n, 3))); u /= np.linalg.norm(u, axis=1, keepdims=True); v = np.cross(d + s.R.normal(size=(n, 3)) * .45, u); v /= np.linalg.norm(v, axis=1, keepdims=True); q = r * s.R.uniform(.6, 1.3, (n, 1)); P = np.stack([p - u * q - v * q * .6, p + u * q * .3 - v * q, p + u * q + v * q * .5, p - u * q * .2 + v * q], 1); nn = noise(p, .5, 3, seed); c = np.asarray(col, float) * np.exp(.28 * s.R.normal(size=n) + .25 * nn)[:, None] * (1 + s.R.normal(size=(n, 3)) * .06); s.add('plaster', P, np.zeros((n, 4, 2)), c, np.repeat((d * .8 + UP * .35)[:, None], 4, 1) / 1.0); s.add('plaster', P[:, ::-1], np.zeros((n, 4, 2)), c * .8, np.repeat((d * .8 + UP * .35)[:, None], 4, 1))
    def words(s, text, W, H, font, size, col, x0, y0, k=200, soft=2.0):   # painted letters: paint(X, Y) for a wall
        im = Image.new('L', (int(W * k), int(H * k)), 0); d = ImageDraw.Draw(im); f = ImageFont.truetype(font, int(size * k)); L = text.split('/')
        for i, t in enumerate(L): bb = d.textbbox((0, 0), t, font=f); d.text(((W * k - (bb[2] - bb[0])) / 2 - bb[0], (H * k) * (i + .5) / len(L) - (bb[1] + bb[3]) / 2), t, fill=255, font=f)
        m = gf(np.asarray(im, np.float32) / 255, soft)
        def P(X, Y): u, v = (X - x0) * k, (H - (Y - y0)) * k; return map_coordinates(m, [v, u], order=1, cval=0.), col
        return P
    # ---- dirt where nothing gets at it, from the shape itself: rays from every corner
    def bake(s, reach=1.1, rays=56, ground=True):
        import embreex.rtcore_scene as rs, embreex.mesh_construction as mc; P = np.concatenate([q[1] for q in s.L]); T = np.concatenate([P[:, [0, 1, 2]], P[:, [0, 2, 3]]])
        if ground: g = np.array([[-30, 0, -30], [30, 0, -30], [30, 0, 30], [-30, 0, 30]], float); T = np.concatenate([T, g[[[0, 2, 1], [0, 3, 2]]]])
        sc = rs.EmbreeScene(); mc.TriangleMesh(sc, T.astype(np.float32)); q = np.random.default_rng(3); i = np.arange(rays) + .5; ph = i * 2.399963; r = np.sqrt(i / rays); D = np.stack([r * np.cos(ph), r * np.sin(ph), np.sqrt(1 - i / rays)], -1)
        for j, (mat, p, uv, c, n) in enumerate(s.L):
            v, m = p.reshape(-1, 3), n.reshape(-1, 3); mid = np.repeat(p.mean(1), 4, 0); v = v + (mid - v) * .06; key = np.round(np.c_[v, m] * 400).astype(np.int64); _, first, back = np.unique(key, axis=0, return_index=True, return_inverse=True); v, m = v[first], m[first]; t = np.cross(m, np.where(np.abs(m[:, 1:2]) < .9, UP, A(1, 0, 0))); t /= np.linalg.norm(t, axis=1, keepdims=True) + 1e-9; b = np.cross(m, t); ao = np.zeros(len(v))
            for a in range(0, len(v), 20000): V, M_, Tt, B = v[a:a + 20000], m[a:a + 20000], t[a:a + 20000], b[a:a + 20000]; d = D[None, :, :1] * Tt[:, None] + D[None, :, 1:2] * B[:, None] + D[None, :, 2:] * M_[:, None]; o = np.repeat(V + M_ * .004, rays, 0); h = sc.run(o.astype(np.float32), d.reshape(-1, 3).astype(np.float32), query='DISTANCE', dists=np.full(len(o), reach, np.float32)); ao[a:a + 20000] = np.clip(h / reach, 0, 1).reshape(-1, rays).mean(1)
            w = ao[back.ravel()].reshape(-1, 4); cv, cm = p.mean(1), n.mean(1); cm /= np.linalg.norm(cm, axis=1, keepdims=True) + 1e-9; bad = w.min(1) < .16; k = np.flatnonzero(bad)
            if len(k): m_ = cm[k]; t = np.cross(m_, np.where(np.abs(m_[:, 1:2]) < .9, UP, A(1, 0, 0))); t /= np.linalg.norm(t, axis=1, keepdims=True) + 1e-9; B = np.cross(m_, t); d = D[None, :, :1] * t[:, None] + D[None, :, 1:2] * B[:, None] + D[None, :, 2:] * m_[:, None]; o = np.repeat(cv[k] + m_ * .004, rays, 0); h = sc.run(o.astype(np.float32), d.reshape(-1, 3).astype(np.float32), query='DISTANCE', dists=np.full(len(o), reach, np.float32)); e = np.clip(h / reach, 0, 1).reshape(-1, rays).mean(1); w[k] = np.maximum(w[k], e[:, None] * .8)
            s.L[j] = (mat, p, uv, c, n, w)
        return s
    def gather(s, dirt=.55):   # one list of corners for each surface: place, normal, uv, colour and how open it lies
        O = {}
        for mat, p, uv, c, n, ao in s.L: k = 1. if mat in ('pane', 'glow', 'shop') else (1 - dirt + dirt * np.clip(ao * 1.15, 0, 1) ** 1.3)[..., None]; c = c if mat in ('pane', 'glow', 'shop') else (c * (1 - s.grey) + c.mean(-1, keepdims=True) * s.grey) * s.dim; O.setdefault(mat, []).append((p, n, uv, np.concatenate([np.clip(c * k, 0, 1), ao[..., None]], -1)))
        return {m: [np.concatenate([q[i] for q in v]) for i in range(4)] for m, v in O.items()}
    def save(s, path, dirt=.55, spin=0.):
        G = s.gather(dirt); blobs = []; acc = []; prim = []; mats = []; tri = 0
        def put(a, typ, comp, tgt, **kw): acc.append(dict(bufferView=len(blobs), componentType=comp, count=len(a), type=typ, **kw)); blobs.append((a.tobytes(), tgt)); return len(acc) - 1
        for m, (p, n, uv, c) in G.items():
            v = np.concatenate([p, n, uv, c], -1).reshape(-1, 12); _, first, back = np.unique(np.round(v * [2e4] * 1 if 0 else v * np.r_[[2e4] * 3, [200] * 3, [4e3] * 2, [600] * 4]).astype(np.int64), axis=0, return_index=True, return_inverse=True); v = v[first]; q = back.ravel().reshape(-1, 4); i = np.r_[q[:, [0, 1, 2]], q[:, [0, 2, 3]]]; a, b, d = (v[i[:, k], :3] for k in range(3)); i = i[np.linalg.norm(np.cross(b - a, d - a), axis=1) > 1e-9]; tri += len(i)
            at = dict(POSITION=put(v[:, :3].astype('<f4'), 'VEC3', 5126, 34962, min=v[:, :3].min(0).tolist(), max=v[:, :3].max(0).tolist()), NORMAL=put((v[:, 3:6] / np.maximum(np.linalg.norm(v[:, 3:6], axis=1, keepdims=True), 1e-9)).astype('<f4'), 'VEC3', 5126, 34962), TEXCOORD_0=put((v[:, 6:8] * [1, -1]).astype('<f4'), 'VEC2', 5126, 34962), COLOR_0=put(np.clip(v[:, 8:], 0, 1).astype('<f4'), 'VEC4', 5126, 34962)); prim.append(dict(attributes=at, indices=put(i.ravel().astype('<u4'), 'SCALAR', 5125, 34963), material=len(mats))); mats.append(dict(name='t_' + m))
        off = np.cumsum([0] + [len(b) + (-len(b) % 4) for b, _ in blobs]); nm = path.rsplit('/', 1)[1][:-4]; j = json.dumps(dict(asset=dict(version='2.0'), scene=0, scenes=[dict(nodes=[0])], nodes=[dict(mesh=0, name=nm)], meshes=[dict(name=nm, primitives=prim)], materials=mats, accessors=acc, bufferViews=[dict(buffer=0, byteOffset=int(o), byteLength=len(b), target=t) for o, (b, t) in zip(off, blobs)], buffers=[dict(byteLength=int(off[-1]))])).encode(); j += b' ' * (-len(j) % 4)
        with open(path, 'wb') as g:
            g.write(struct.pack('<III', 0x46546C67, 2, 28 + len(j) + int(off[-1])) + struct.pack('<II', len(j), 0x4E4F534A) + j + struct.pack('<II', int(off[-1]), 0x004E4942)); [g.write(b + b'\0' * (-len(b) % 4)) for b, _ in blobs]
        P = np.concatenate([q[0].reshape(-1, 3) for q in G.values()]); print(f'{nm}: {tri} triangles, {P.min(0).round(2)} to {P.max(0).round(2)}, {" ".join(G)}', flush=True); return tri
