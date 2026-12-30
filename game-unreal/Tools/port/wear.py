# /// script
# requires-python = ">=3.11"
# dependencies = ["numpy", "pillow"]
# ///
"""wear.py [name ...] [-look DIR] : the folds of every body's clothes, read out of its bump picture and laid into the free fourth channel of its mask: dark in the creases, light where cloth rubs. .5 is flat.
The mask is halved on the way (it holds flat areas; 2048 is plenty), so the people take less memory than before, not more."""
import sys, glob, os, numpy as np
from PIL import Image
from concurrent.futures import ThreadPoolExecutor
A = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../Art/people/'); N = 2048; args = sys.argv[1:]; look = args[args.index('-look') + 1] if '-look' in args else None; want = [a for a in args if not a.startswith('-') and a != look]
fy = np.fft.fftfreq(N)[:, None]; fx = np.fft.rfftfreq(N)[None]; gauss = {s: np.exp(-2 * (np.pi * s) ** 2 * (fx ** 2 + fy ** 2)).astype(np.float32) for s in (1.2, 5, 14, 40)}
def blur(H, s): return np.fft.irfft2(H * gauss[s], s=(N, N)).astype(np.float32)
def one(n):
    nm = np.asarray(Image.open(f'{A}{n}_normal.png').convert('RGB').resize((N, N), Image.BOX), np.float32) / 127.5 - 1; z = np.clip(nm[..., 2], .35, 1); p, q = np.clip(-nm[..., 0] / z, -1.4, 1.4), np.clip(nm[..., 1] / z, -1.4, 1.4)
    curl = lambda s: np.abs(np.diff(p, axis=0)[:, :-1] - s * np.diff(q, axis=1)[:-1]).mean(); s = 1 if curl(1) <= curl(-1) else -1; q = q * s
    P, Q = np.fft.rfft2(p), np.fft.rfft2(q); d = fx ** 2 + fy ** 2; d[0, 0] = 1; H = (-1j * fx * P - 1j * fy * Q) / (2 * np.pi * d); H[0, 0] = 0
    m = Image.open(f'{A}{n}_mask.png').convert('RGBA').resize((N, N), Image.BOX); mk = np.asarray(m, np.float32) / 255; cloth = mk[..., 0] > .5; out = np.zeros((N, N), np.float32)
    for a, b, k in ((1.2, 5, 1.0), (5, 14, .9), (14, 40, .45)): v = blur(H, a) - blur(H, b); w = v[cloth].std() if cloth.any() else v.std(); out += k * np.tanh(v / (2.2 * max(w, 1e-4)))
    f = np.clip(.5 + np.where(out < 0, out * .34, out * .20), .02, 1); im = np.dstack([mk[..., :3], f]); Image.fromarray((im * 255 + .5).astype(np.uint8), 'RGBA').save(f'{A}{n}_mask2.png', compress_level=3)
    if look: c = np.asarray(Image.open(f'{A}{n}_colour.png').convert('RGB').resize((N, N), Image.BOX), np.float32) / 255; g = np.where(cloth[..., None], np.dstack([f] * 3), .5); L = c.mean(2, keepdims=True) * np.array([1.18, .98, .70], np.float32); c2 = np.where(cloth[..., None], L, c) * (.35 + 1.3 * g); o = Image.new('RGB', (2048, 1024)); o.paste(Image.fromarray((np.clip(c, 0, 1) * 255).astype(np.uint8)).crop((0, 1024, 1024, 2048)), (0, 0)); o.paste(Image.fromarray((np.clip(c2, 0, 1) * 255).astype(np.uint8)).crop((0, 1024, 1024, 2048)), (1024, 0)); o.save(f'{look}/{n}.jpg', quality=88)
    return n, s, round(float(f[cloth].std()) if cloth.any() else 0, 3)
def swatches():   # two small tiles everybody shares. T_wool: the weave's slope in red and green, its tone in blue. T_dent: the same for knocked-about steel, chips and scratches in blue, rust and dirt in alpha
    T = A + '../../../sleep-of-nations/public/assets/tex/'; L = lambda f, s: np.asarray(Image.open(T + f).convert('RGB').resize((s, s), Image.LANCZOS), np.float32) / 255
    w, c = L('poly_wool_herringbone_nor.jpg', 1024), L('poly_wool_herringbone_diff.jpg', 1024).mean(2); c = np.clip(.5 + (c - c.mean()) / (5 * c.std()), 0, 1); Image.fromarray((np.dstack([w[..., :2], c]) * 255 + .5).astype(np.uint8)).save(A + '../look/T_wool.png')
    r = np.random.default_rng(541); S = 1024; Y, X = np.mgrid[0:S, 0:S].astype(np.float32); H = np.zeros((S, S), np.float32); W = lambda d: (d + S / 2) % S - S / 2
    for _ in range(46): x, y, q, e, t = r.uniform(0, S), r.uniform(0, S), r.uniform(14, 85), r.uniform(.5, 1), r.uniform(0, 3.14); u, v = W(X - x), W(Y - y); a, b = u * np.cos(t) + v * np.sin(t), (v * np.cos(t) - u * np.sin(t)) / e; H -= r.uniform(.25, 1) * q * .16 * np.exp(-(a * a + b * b) / (2 * (q * .42) ** 2))
    f1 = np.fft.fftfreq(S)[:, None]; f2 = np.fft.rfftfreq(S)[None]; f = np.sqrt(f1 ** 2 + f2 ** 2); f[0, 0] = 1; N_ = lambda k, lo: (lambda z: (z - z.mean()) / z.std())(np.fft.irfft2(np.fft.rfft2(r.standard_normal((S, S))) * (f ** -k) * (f > lo), s=(S, S))); grain, patch = N_(.4, .02), N_(1.7, .003); chips = np.clip((patch - 1.15) * 3 + N_(1, .03) * .5, 0, 1)
    for _ in range(90): x, y, t, l = r.uniform(0, S), r.uniform(0, S), r.normal(.5, .6), r.uniform(20, 170); u, v = W(X - x), W(Y - y); a, b = u * np.cos(t) + v * np.sin(t), v * np.cos(t) - u * np.sin(t); chips = np.maximum(chips, np.clip(1.3 - np.abs(b), 0, 1) * (np.abs(a) < l) * r.uniform(.3, 1))
    H = H + grain * .16 - chips * .5; gx, gy = (np.roll(H, -1, 1) - np.roll(H, 1, 1)) / 2, (np.roll(H, -1, 0) - np.roll(H, 1, 0)) / 2; z = 1 / np.sqrt(1 + gx * gx + gy * gy); dirt = np.clip(.5 + N_(1.5, .002) * .24, .02, 1); Image.fromarray((np.dstack([.5 - gx * z / 2, .5 - gy * z / 2, chips, dirt]) * 255 + .5).astype(np.uint8), 'RGBA').save(A + '../look/T_dent.png')
if '-swatches' in args: swatches()
names = sorted(os.path.basename(f)[:-9] for f in glob.glob(A + '*_mask.png')); names = [n for n in names if not want or any(w in n for w in want)]
with ThreadPoolExecutor(2) as X:
    for r in X.map(one, names): print(*r, flush=True)
