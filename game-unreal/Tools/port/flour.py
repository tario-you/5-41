# /// script
# dependencies = ["numpy","scipy","pillow"]
# ///
# flour.py OUT.png [LOOK.jpg] : flour on the baker's table, thrown by hand and wiped with a forearm. Before (12-28, 2:45 PM) it was soft round blobs with dots of one size between them. Colour in RGB, how thick it lies in alpha
import sys, numpy as np; from scipy.ndimage import gaussian_filter as G, map_coordinates as at, zoom; from PIL import Image
W, H = 2048, 1024; g = np.random.default_rng(402); Y, X = np.mgrid[0:H, 0:W].astype(np.float32)
def noise(cell, sx=1., sy=1.):   # smooth noise, cell points wide
    n = g.normal(size=(int(H / (cell * sy)) + 4, int(W / (cell * sx)) + 4)); r = at(n, [Y / (cell * sy) + 1, X / (cell * sx) + 1], order=3); return (r / r.std()).astype(np.float32)
fbm = sum(noise(c) * w for c, w in ((180, .5), (80, .3), (34, .2), (14, .13), (6, .09)))
D = np.full((H, W), -1.25, np.float32)
for _ in range(15):   # a throw: narrow where the hand opened, wide where it landed, thinning out
    x, y, a, L, w = np.clip(g.normal(W / 2, 430), 160, W - 160), np.clip(g.normal(H * .52, 210), 100, H - 100), g.uniform(-.7, .7) + g.integers(0, 2) * np.pi, g.uniform(260, 620), g.uniform(.20, .42)
    u = (X - x) * np.cos(a) + (Y - y) * np.sin(a); v = -(X - x) * np.sin(a) + (Y - y) * np.cos(a); u += fbm * 26; v += noise(60) * 16
    t = u / L; wide = 34 + np.clip(u, 0, None) * w; D = np.logaddexp(D * 2.2, (1.35 - 1.5 * (v / wide) ** 2 - 2.3 * (t - .38) ** 2 * 4) * 2.2) / 2.2
D += fbm * .55
for _ in range(11):   # and a forearm or the side of a hand through it: streaks along an arc
    cx, cy, r, w, a0, da = np.clip(g.normal(W / 2, 420), 250, W - 250), g.uniform(H * .9, H * 1.7), g.uniform(380, 900), g.uniform(28, 70), g.uniform(-2.5, -1.2), g.uniform(.35, .8)
    R = np.hypot(X - cx, Y - cy); A = np.arctan2(Y - cy, X - cx); line = np.interp(((R - r) * 1.0) % 512, np.arange(512), G(g.normal(size=512), 1.3, mode='wrap') * 2.2)
    m = np.exp(-((R - r) / w) ** 4) * np.clip((A - a0) / .10, 0, 1) * np.clip((a0 + da - A) / .16, 0, 1); D -= m * (1.15 + .55 * line)
    D += .55 * np.exp(-((R - r - w * 1.12) / 7) ** 2) * np.clip((A - a0) / .10, 0, 1) * np.clip((a0 + da - A) / .16, 0, 1)   # what it pushed aside
grit = g.normal(size=(H, W)).astype(np.float32); grit = G(grit, .75); grit /= grit.std(); lump = G(g.normal(size=(H, W)).astype(np.float32), 2.0); lump /= lump.std()
T = np.clip((D + grit * .42 + lump * .22) * .62, 0, 1) ** .9   # it ends in grains, not in a blur
few = (g.random((H, W)) < .010 * np.clip(D + 1.35, 0, 1.6) ** 2).astype(np.float32); few = np.clip(G(few, .8) * 5.5, 0, 1); T = np.clip(np.maximum(T * .97, few * .9), 0, 1)
film = np.clip(G(D, 9) * .30 + .30, 0, .46) * (1 + .22 * lump * .5 + .30 * noise(9)).clip(.3, 1.5); T = np.clip(T + (1 - T) * film.clip(0, .5), 0, 1)   # the finest of it, which only dulls the wood
edge = np.clip(np.minimum.reduce([X, W - X, Y, H - Y]) / 40, 0, 1); T *= edge
s = 1 + .10 * np.clip(G(T, 1.2) - G(T, 5), -.5, .5) * 4 + .025 * lump; C = np.stack([.90 * s, .865 * s, .79 * s], -1).clip(0, 1)
im = np.dstack([C, T * .93]); Image.fromarray((im * 255 + .5).astype(np.uint8), 'RGBA').save(sys.argv[1]); print('covered', round(float((T > .3).mean()), 2))
if len(sys.argv) > 2: w = np.array([.17, .075, .04]) * (1 + .12 * noise(300, 3, .1)[..., None]); Image.fromarray(((w * (1 - im[..., 3:]) + C * im[..., 3:] * .8).clip(0, 1) * 255).astype(np.uint8)).save(sys.argv[2], quality=90)
