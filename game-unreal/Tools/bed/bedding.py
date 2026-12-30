# /// script
# dependencies = ["numpy","scipy"]
# ///
# bedding.py OUTDIR FALLEN.npz|sheet ... : what fall.py let fall, made finer and thick: quilts sewn through in diamonds, with a corded edge, pressed flat where the chessboard and the crate lie; a pillow with its piping; and the sheet under it all. Turned into the game's own axes: x across, y up, z towards the head, the mattress at 0
import sys, os
OUT = sys.argv[1]; SRC = sys.argv[2:]; here = os.path.dirname(os.path.abspath(__file__)); sys.argv = ['things.py', OUT, 'none']; exec(open(here + '/../place/things.py').read().split("want = lambda")[0])
def finer(g, k): a, b = g.shape[:2]; i, j = np.meshgrid(np.linspace(0, a - 1, (a - 1) * k + 1), np.linspace(0, b - 1, (b - 1) * k + 1), indexing='ij'); return np.stack([map_coordinates(g[..., c].astype(np.float64), [i, j], order=3, mode='nearest') for c in range(3)], -1)
def normal(p): n = np.cross(np.gradient(p, axis=1), np.gradient(p, axis=0)); return n / (np.linalg.norm(n, axis=-1, keepdims=True) + 1e-12)
def folded(h):   # each square split along the corner that is nearer level: split all one way, a seam that runs against it comes out as a saw
    a, b = h.shape; k = np.arange(a * b).reshape(a, b); p, q, r, s = k[:-1, :-1].ravel(), k[:-1, 1:].ravel(), k[1:, :-1].ravel(), k[1:, 1:].ravel(); f = np.abs(h[:-1, 1:] - h[1:, :-1]).ravel() <= np.abs(h[:-1, :-1] - h[1:, 1:]).ravel(); return np.where(f[:, None], np.stack([p, q, r, q, s, r], -1), np.stack([p, q, s, p, s, r], -1)).reshape(-1, 3)
turn = lambda p: np.stack([p[..., 0], p[..., 2], p[..., 1]], -1)
# what lies on the quilts and presses them: x from, x to, z from, z to, in the room's own metres. The board he plays the clock on; the crate
PRESS = [(-.74, .74, 1.55, 3.06), (.68, 1.90, .16, 1.74)]
def pressed(x, z, h, floor=.011, soft=.16):
    for a, b, c, d in PRESS: e = np.maximum(np.maximum(a - x, x - b), np.maximum(c - z, z - d)); t = np.clip(e / soft, 0, 1); t = t * t * (3 - 2 * t); h = np.where(e < soft, floor + .10 * (h - floor) * (1 - t) + (h - floor) * t, h)
    return h
for f in SRC:
    if f == 'sheet':   # a sheet on the mattress, fifteen metres of it, drawn tight at the edges and slept on in the middle
        a, b = 640, 760; z, x = np.meshgrid(np.linspace(-6.40, 6.40, a), np.linspace(-7.56, 7.56, b), indexing='ij'); p3 = np.stack([x, z, x * 0], -1); y = .010 * noise(p3, 1.4, 3, 1) + .0075 * (1 - np.abs(noise(p3 * [1, .55, 1], .34, 3, 2))) ** 3 + .0030 * noise(p3, .10, 2, 3); y = y - y.min() + .002; e = np.maximum(np.abs(x) - 7.46, np.abs(z) - 6.30); y = np.where(e > 0, y - 2.0 * e, y); o = Heap(); w = np.stack([x, y, z], -1); up = np.median(np.cross(w[1:, :-1] - w[:-1, :-1], w[:-1, 1:] - w[:-1, :-1])[..., 1]); i = grid(a, b); o.add(w, i if up < 0 else i[:, ::-1], np.stack([x, z], -1))
        L = np.array([[7.56, -6.40], [7.56, 6.40], [-7.56, 6.40], [-7.56, -6.40], [7.56, -6.40]])   # its sides, tucked in
        for k in range(4): s = np.linspace(0, 1, 300); q0 = L[k] * (1 - s)[:, None] + L[k + 1] * s[:, None]; yy = np.linspace(0, -.17, 10); X, Yy = np.meshgrid(s, yy, indexing='ij'); g = np.stack([q0[:, None, 0] + 0 * Yy, Yy - .19 * 0 + np.interp(s, [0, 1], [0, 0])[:, None], q0[:, None, 1] + 0 * Yy], -1); g[..., 0] += .006 * noise(g, .25, 2, 7 + k); g[..., 2] += .006 * noise(g, .25, 2, 17 + k); n_ = np.cross(g[1, 0] - g[0, 0], g[0, 1] - g[0, 0]); i = grid(300, 10); mid = g[150, 5]; o.add(g, i if (n_ @ mid) < 0 else i[:, ::-1], np.stack([X * 13, Yy], -1))
        o.save('bed_sheet', 60, .0001); continue
    d = np.load(f); name = os.path.basename(f)[:-4]; o = Heap(); n, m = int(d['n']), int(d['m']); P = d['p']
    if name.startswith('row'):
        Y0 = float(d['Y']); K = 4 if name == 'row0' else 3; g = P.reshape(m, n, 3); q = finer(g, K); q[..., 2] = pressed(q[..., 0], q[..., 1], q[..., 2]); q[..., 1] -= Y0; a, b = q.shape[:2]; N = normal(q); N *= np.sign((N[: a // 2, :, 2]).mean()); q = q + N * (noise(np.stack([q[..., 0], q[..., 1], q[..., 2]], -1), .30, 3, 5) * .0016)[..., None]; q[..., 2] = np.maximum(q[..., 2], .010)
        v, u = np.meshgrid(np.linspace(0, float(d['H']), a), np.linspace(0, float(d['W']), b), indexing='ij'); uv = np.stack([u, v], -1); DI = .27; s1, s2 = (u + v) / DI, (u - v) / DI; e = DI * np.minimum(np.abs(s1 - np.round(s1)), np.abs(s2 - np.round(s2))) / 1.414; ed = np.minimum(np.minimum(v, float(d['H']) - v), np.minimum(u, float(d['W']) - u)); puff = (1 - np.exp(-(e / .030) ** 1.5)) * np.clip((ed - .03) / .05, 0, 1); hem = 1 - np.exp(-((ed - .035) / .006) ** 2); Hc = float(d['H']) - .40; under = np.clip((np.abs(v - (Hc - .20)) - .20) / .05, 0, 1) * (v < Hc) + .0 * (v >= Hc); puff = puff * under;   # flat where the turned-back top lies on it, or the two come through each other in specks
        th = .0045 + .0125 * puff * hem; N2 = np.stack([gf(N[..., c], 1.5) for c in range(3)], -1); N2 /= np.linalg.norm(N2, axis=-1, keepdims=True); T_, B_ = q + N2 * th[..., None], q - N2 * .0045; i = folded(th)
        w = turn(T_); f0 = np.cross(w[1, 0] - w[0, 0], w[0, 1] - w[0, 0]); up = np.median(np.cross(w[1:, :-1] - w[:-1, :-1], w[:-1, 1:] - w[:-1, :-1])[: a // 2, :, 1]) ; i = i if up < 0 else i[:, ::-1]; o.add(w, i, uv); k = 2; Bw = turn(B_)[::k, ::k]; o.add(Bw, grid(*Bw.shape[:2])[:, ::-1] if up < 0 else grid(*Bw.shape[:2]), uv[::k, ::k])
        for e in (q[0], q[-1], q[:, 0], q[:, -1]): t = tube(turn(e[::2]), .0105, 9, vs=1.0); [o.add(pp, ii - int(ii.min()), uu) for pp, ii, uu in zip(t.p, t.i, t.u)]
        o.save('quilt' + name[3:], 75, .0001)
    else:
        g = P[:n * m].reshape(m, n, 3); low = P[d['low']].reshape(m, n, 3); z0 = min(g[..., 2].min(), low[..., 2].min())
        for s, t in ((1, g), (-1, low)):
            q = finer(t, 4); a, b = q.shape[:2]; N = normal(q); N *= np.sign(N[..., 2].mean()) * s; q = q + N * (noise(q, .11, 3, 3) * .0011)[..., None]; q[..., 2] -= z0; w = turn(q); up = np.median(np.cross(w[1:, :-1] - w[:-1, :-1], w[:-1, 1:] - w[:-1, :-1])[..., 1]); i = grid(a, b); i = i if (up < 0) == (s > 0) else i[:, ::-1]; v, u = np.meshgrid(np.linspace(0, float(d['H']), a), np.linspace(0, float(d['W']), b), indexing='ij'); o.add(w, i, np.stack([u, v], -1))
        r = np.concatenate([g[0], g[1:, -1], g[-1, ::-1][1:], g[::-1, 0][1:]]) - [0, 0, z0]; r = np.stack([gf(r[:, c], .8, mode='wrap') for c in range(3)], -1); t = tube(turn(r), .0050, 8, cap=False, vs=1.0); [o.add(pp, ii - int(ii.min()), uu) for pp, ii, uu in zip(t.p, t.i, t.u)]; o.save('bed_' + name, 75, .0001)
