# /// script
# dependencies = ["numpy","pillow"]
# ///
# film.py OUT.png [still.png ... -> OUT-look.jpg] : the film this is shot on, as a 16-step colour table (256x16) the engine lays over the finished picture. Real blacks, cold shadows, highlights that go cream and lose their colour, greens and oranges held back
import sys, numpy as np; from PIL import Image
S = lambda a, b, v: (lambda t: t * t * (3 - 2 * t))(np.clip((v - a) / (b - a), 0, 1)); W3 = np.array([.2126, .7152, .0722])
def film(c):
    c = np.clip(c, 0, 1); l = (c @ W3)[..., None]
    k = lambda v: np.interp(v, [0, .03, .10, .25, .45, .62, .78, .90, 1], [0, .014, .076, .230, .440, .612, .762, .866, .940]); m = k(l); c = c * (m / np.maximum(l, 1e-4)); c = np.where(c > .93, .93 + (c - .93) * .2, c)
    mx, mn = c.max(-1, keepdims=True), c.min(-1, keepdims=True); d = np.maximum(mx - mn, 1e-5); r, g, b = c[..., :1], c[..., 1:2], c[..., 2:]
    warm = np.clip((np.minimum(r, g) - b) / d, 0, 1) * S(.02, .10, d); grn = np.clip((g - np.maximum(r, b)) / d, 0, 1); sat = .80 - .22 * warm * S(.12, .45, d) - .45 * grn - .30 * S(.62, .95, m) - .20 * (1 - S(.02, .16, m)); red = np.clip((r - np.maximum(g, b)) / d, 0, 1) * S(.25, .5, d); sat = sat + .16 * red
    g0 = (c @ W3)[..., None]; c = g0 + (c - g0) * sat
    sh, hi = 1 - S(.06, .52, m), S(.50, .95, m); c = c + sh * np.array([-.011, .001, .016]) * S(0, .10, m) + hi * np.array([.010, .003, -.014]); return np.clip(c, 0, 1)
i = np.arange(16) / 15.; B, G, R = np.meshgrid(i, i, i, indexing='ij'); t = film(np.stack([R, G, B], -1)); Image.fromarray((np.concatenate(list(t), 1) * 255 + .5).astype(np.uint8)).save(sys.argv[1])
if len(sys.argv) > 2:
    rows = []
    for f in sys.argv[2:]:
        a = np.asarray(Image.open(f).convert('RGB').resize((640, 360), Image.LANCZOS)) / 255.; lin = lambda v: v ** 2.2; ex = np.clip(lin(a) * .62, 0, 1) ** (1 / 2.2); rows.append(np.concatenate([a, film(ex)], 1))
    Image.fromarray((np.concatenate(rows, 0) * 255).astype(np.uint8)).save(sys.argv[1].replace('.png', '-look.jpg'), quality=90)
