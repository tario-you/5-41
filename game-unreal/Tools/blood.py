# /// script
# requires-python = ">=3.10"
# dependencies = ["numpy", "scipy", "pillow"]
# ///
# blood.py OUT.png [LOOK.jpg] : four stains on one sheet, for the ground, for cloth and for glass. Red and green say which way the surface faces, blue how thick it lies, alpha how much is there.
# the old sheet was four ink splashes with rays round them, out of a comic: the same star under every dead man, on the hospital's floor and on the clock's glass (12-28, 9:43 AM).
# a pool goes where the ground lets it: it is grown over rough ground from where it runs out, and its own skin rounds the coast.
import sys, numpy as np
from scipy import ndimage as I
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import dijkstra
from PIL import Image
N = 1024; H = N // 2; rng = np.random.default_rng(541)
def rough(n, scales, seed):
    g = np.random.default_rng(seed); o = np.zeros((n, n))
    for s, a in scales: q = I.gaussian_filter(g.standard_normal((n, n)), s, mode='wrap'); o += a * q / q.std()
    return o / np.sqrt(sum(a * a for _, a in scales))
yy, xx = np.mgrid[0:H, 0:H]; U = (xx + .5) / H * 2 - 1; V = (yy + .5) / H * 2 - 1
def grown(seed, starts, share, hard=1.15, lean=(0, 0)): # what so much blood covers, let out at these places
    c = np.exp(hard * rough(H, ((46, 1.), (19, .7), (8, .45), (3, .2)), seed) + lean[0] * U + lean[1] * V); k = np.arange(H * H).reshape(H, H); R, C, D = [], [], []
    for dy, dx, w in ((0, 1, 1.), (1, 0, 1.), (1, 1, 2 ** .5), (1, -1, 2 ** .5)):
        a = k[:H - dy, max(0, -dx):H - max(0, dx)]; b = k[dy:, max(0, dx):H - max(0, -dx)]; R.append(a.ravel()); C.append(b.ravel()); D.append(w * (c.ravel()[a.ravel()] + c.ravel()[b.ravel()]) / 2)
    G = coo_matrix((np.concatenate(D), (np.concatenate(R), np.concatenate(C))), shape=(H * H, H * H)).tocsr(); T = np.full(H * H, np.inf)
    for x, y, late in starts: T = np.minimum(T, late + dijkstra(G, directed=False, indices=int((y + 1) / 2 * H) * H + int((x + 1) / 2 * H)))
    T = T.reshape(H, H); m = (T < np.quantile(T, share)).astype(float); return I.zoom((I.gaussian_filter(m, 3.2) > .5).astype(float), 2, order=1)
Y, X = np.mgrid[0:N, 0:N]; X = (X + .5) / N * 2 - 1; Y = (Y + .5) / N * 2 - 1
def depth(m, edge): m = I.gaussian_filter(m, 1.6) > .5; d = I.distance_transform_edt(m); return m, d, 1 - np.exp(-d / edge)
def drops(z, n, r0, r1, size, spread, big, long=2.6, seed=1, turn=None, arc=6.283): # thrown from the middle: the farther, the longer; most of them hardly there
    g = np.random.default_rng(seed)
    for _ in range(n):
        a = g.random() * arc + (0 if turn is None else turn - arc / 2); r = r0 + (r1 - r0) * g.random() ** 1.7; s = min(big, size * np.exp(spread * g.standard_normal())); x, y = np.cos(a) * r, np.sin(a) * r; L = 1 + (long - 1) * np.clip(r / r1, 0, 1) * g.random() ** .7; w = (s * L * 1.3 + .006) * N / 2; i0, i1 = int(max(0, (y + 1) * N / 2 - w)), int(min(N, (y + 1) * N / 2 + w + 1)); j0, j1 = int(max(0, (x + 1) * N / 2 - w)), int(min(N, (x + 1) * N / 2 + w + 1))
        if i1 <= i0 or j1 <= j0: continue
        dx, dy = X[i0:i1, j0:j1] - x, Y[i0:i1, j0:j1] - y; b = a + g.normal(0, .16); p = dx * np.cos(b) + dy * np.sin(b); t = -dx * np.sin(b) + dy * np.cos(b); k = np.where(p > 0, 1 + .55 * np.clip(p / (s * L), 0, 1) * (L > 1.5), 1) # a drop that came in flat ends in a point
        q = (p / (s * L)) ** 2 + (t * k / s) ** 2; z[i0:i1, j0:j1] = np.maximum(z[i0:i1, j0:j1], np.sqrt(np.clip(1 - q, 0, 1)) * min(1, .30 + s * 26))
    return z
def cell(m, edge, extra, wet=1.):
    m, d, t = depth(m, edge); rim = np.exp(-((d - 7) / 5) ** 2) * m * .16; z = np.maximum(m * (.30 + .70 * t) + rim, extra) * wet; a = np.clip(I.gaussian_filter(z, .8) * 5.5 - .28, 0, 1); h = I.gaussian_filter(np.minimum(z, .95) + .02 * rough(N, ((14, 1.), (5, .4)), 9) * m, 1.2); gy, gx = np.gradient(h * 9); l = np.sqrt(gx * gx + gy * gy + 1); return np.dstack([-gx / l * .5 + .5, -gy / l * .5 + .5, np.clip(I.gaussian_filter(z, 1.), 0, 1), a])
none = lambda: np.zeros((N, N))
# one: it ran out of somebody and lay down. two: the same, and he crawled. three: a hit, a fine spray one way. four: it dripped, and he stood there
a = cell(grown(11, ((0, 0, 0), (.16, -.10, 9)), .150), 26, drops(drops(none(), 46, .34, .80, .0085, .55, .030, 1.5, 21), 300, .20, .86, .0026, .5, .008, 2., 22))
s = grown(12, ((-.18, .05, 0), (-.05, -.12, 6)), .095); q = rough(N, ((2.2, 1.),), 31); q = I.gaussian_filter1d(q, 46, axis=1); q /= q.std(); w = np.exp(-((Y - .05 - .10 * np.sin(X * 3.1)) / .17) ** 2) * np.clip((X + .25) / .2, 0, 1) * np.clip((.86 - X) / .75, 0, 1); drag = I.gaussian_filter(np.clip(q * .42 + w * 1.9 - .95 - .5 * np.clip(X - .1, 0, 1), 0, 1), .9) * (w > .03) * .42
b = cell(s, 22, np.maximum(drag, drops(none(), 160, .25, .88, .0034, .6, .016, 1.9, 23)))
c = cell(grown(14, ((-.34, .02, 0), (-.20, .0, 12)), .030, .9), 13, drops(drops(drops(none(), 1500, .02, .98, .0019, .45, .006, 2.4, 24, 0, 1.9), 260, .05, .92, .0052, .60, .021, 3.4, 25, 0, 1.5), 60, .0, .34, .010, .5, .030, 1.3, 26))
g = np.random.default_rng(77); d = none()
for _ in range(120):
    r = .46 * g.random() ** .62; t = g.random() * 6.283; x, y = np.cos(t) * r * 1.15, np.sin(t) * r * .85; s = min(.075, .021 * np.exp(.55 * g.standard_normal())); k = 1 + .05 * np.sin(np.arctan2(Y - y, X - x) * g.integers(9, 17) + g.random() * 6) ; z = np.sqrt(np.clip(1 - ((X - x) ** 2 + (Y - y) ** 2) / (s * k) ** 2, 0, 1)); d = np.maximum(d, z * min(1, .34 + s * 12))
m = (I.gaussian_filter((d > .12).astype(float), 5) > .5).astype(float); d = cell(m, 17, drops(d, 420, .10, .80, .0030, .5, .010, 1.3, 27))
S = np.zeros((2 * N, 2 * N, 4)); S[:N, :N], S[:N, N:], S[N:, :N], S[N:, N:] = a, b, c, d; S = np.clip(S * 255 + .5, 0, 255).astype(np.uint8); Image.fromarray(S, 'RGBA').save(sys.argv[1]); print('blood', [round(float(k[..., 3].mean()), 3) for k in (a, b, c, d)])
if len(sys.argv) > 2: # as it would lie on wet mud, with the light from one side
    T, A = S[..., 2] / 255., S[..., 3] / 255.; nx, ny = S[..., 0] / 127.5 - 1, S[..., 1] / 127.5 - 1; nz = np.sqrt(np.clip(1 - nx * nx - ny * ny, 0, 1)); mud = np.dstack([.115 + .02 * rough(2 * N, ((9, 1.), (3, .7), (1.2, .4)), 3)] * 3) * (1, .87, .72); B = np.array((.115, .0105, .0075)) * (1 - T[..., None]) + np.array((.030, .0040, .0032)) * T[..., None]; L = np.array((-.45, -.5, .74)); dif = np.clip(nx * L[0] + ny * L[1] + nz * L[2], 0, 1); h = L + (0, 0, 1); h /= np.linalg.norm(h); sp = np.clip(nx * h[0] + ny * h[1] + nz * h[2], 0, 1) ** 260 * .5; a = (A * (.62 + .38 * T))[..., None]; o = (mud * (1 - a) + B * a) * dif[..., None] * 2.1 + (sp * A)[..., None]; Image.fromarray((np.clip(o, 0, 1) ** (1 / 2.2) * 255).astype(np.uint8)).resize((1400, 1400), Image.LANCZOS).save(sys.argv[2], quality=90)
