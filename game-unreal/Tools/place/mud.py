# /// script
# dependencies = ["numpy","opencv-python-headless","scipy"]
# ///
# mud.py OUTDIR [size] : eight metres of ground that hundreds of men have run over, made once and laid all over the field. It tiles.
# Out: mud_c (colour), mud_n (shape finer than the ground's own mesh), mud_p (R height, G hollows, B water, A how wet), mud_h.npy (height in metres, for the mesh)
import sys, os, cv2, numpy as np; from scipy.ndimage import label, minimum, gaussian_filter as gf
O = sys.argv[1]; os.makedirs(O, exist_ok=True); N = int(sys.argv[2]) if len(sys.argv) > 2 else 4096; M = 8.0; PX = N / M; R = np.random.default_rng(541); TEX = '/'.join(__file__.split('/')[:-4]) + '/sleep-of-nations/public/assets/tex/'
blur = lambda a, m: (lambda s: gf(a, s, mode='wrap') if s < 12 else cv2.resize(gf(cv2.resize(a, None, fx=1 / (k := int(s // 6)), fy=1 / k, interpolation=cv2.INTER_AREA), s / k, mode='wrap'), (N, N), interpolation=cv2.INTER_CUBIC))(m * PX)
F = np.hypot(*np.meshgrid(np.fft.rfftfreq(N, 1 / N), np.fft.fftfreq(N, 1 / N))).astype(np.float32)   # waves per tile
def noise(lo, hi, p=1.0):   # everything between two sizes in metres
    q = np.fft.rfft2(R.normal(size=(N, N)).astype(np.float32)); a = np.where(F > 0, 1 / np.maximum(F, 1) ** (1 + p), 0) * np.exp(-(F / (M / lo)) ** 2) * (1 - np.exp(-(F / (M / hi)) ** 2)); r = np.fft.irfft2(q * a, s=(N, N)).astype(np.float32); return r / r.std()
load = lambda n, g=1: cv2.imread(TEX + n + '.jpg', cv2.IMREAD_COLOR)[..., ::-1].astype(np.float32) / 255
def lay(n, metres, seed, kind='c'):   # a photographed surface laid four ways and mixed where its own height says, so that it never shows its edge
    a = load(n); k = max(1, round(M / metres)); s = N // k; a = cv2.resize(a, (s, s), interpolation=cv2.INTER_AREA if s < a.shape[0] else cv2.INTER_CUBIC); r = np.random.default_rng(seed); out = None
    for j in range(2):
        t = np.tile(np.roll(a, tuple(r.integers(0, s, 2)), (0, 1)), (k, k, 1))[:N, :N]
        if out is None: out = t
        else: w = masks[seed % len(masks)][..., None]; out = out * (1 - w) + t * w
    return out
masks = [1 / (1 + np.exp(-noise(.12, 1.6) * 6)) for _ in range(3)]
# ---- shape, in metres
nor = lay('brown_mud_03_nor', 2.0, 5) * 2 - 1; gx, gy = -nor[..., 0] / np.maximum(nor[..., 2], .3), nor[..., 1] / np.maximum(nor[..., 2], .3); fx = np.fft.rfftfreq(N, 1 / N)[None, :] * 2j * np.pi / M; fy = np.fft.fftfreq(N, 1 / N)[:, None] * 2j * np.pi / M; den = (np.abs(fx) ** 2 + np.abs(fy) ** 2); den[0, 0] = 1
scan = np.fft.irfft2((np.fft.rfft2(gx) * np.conj(fx) + np.fft.rfft2(gy) * np.conj(fy)) / den * (1 - np.exp(-(F / 6) ** 2)), s=(N, N)).astype(np.float32); scan = np.clip(scan / scan.std(), -3.5, 3.5)   # the photographed mud's own height, out of its slopes
lump = noise(.05, .32, .3); lump = np.log1p(np.exp(lump * 2.2 - .6)) / 2.2; big = noise(.35, 2.2, .8)
H = big * .020 + lump * .017 + scan * .0125 + noise(.012, .05, .2) * .0013
# boots. A sole is thirty centimetres long, pushes the mud down and a little up round itself, and the next one steps on it
def sole(hob):
    s = int(.46 * PX); y, x = (np.mgrid[0:s, 0:s] + .5) / PX - .23; ln = .148; t = np.clip((y + ln) / (2 * ln), 0, 1); half = np.interp(t, [0, .08, .22, .42, .62, .80, .94, 1], [.018, .032, .036, .030, .043, .048, .034, .012]) ; mid = np.interp(t, [0, .3, .6, 1], [0, .002, .006, .004]); q = np.maximum(np.abs(x - mid) / half, np.abs(y) / ln); e = np.where(np.abs(y) <= ln, (np.abs(x - mid) - half), np.hypot(np.maximum(np.abs(x - mid) - .014, 0), np.abs(y) - ln)); inn = 1 / (1 + np.exp(np.clip(e / .0035, -40, 40))); heel = (t < .30); arch = np.exp(-((t - .36) / .055) ** 2); d = -inn * (1 + .30 * heel - .42 * arch)
    if hob: nx, ny = .017, .021; k = np.exp(-(((x / nx + .5 * (np.floor(y / ny) % 2)) % 1 - .5) ** 2 * nx ** 2 + ((y / ny) % 1 - .5) ** 2 * ny ** 2) / .0034 ** 2); d -= inn * k * .24 * (t > .45); d -= inn * np.exp(-((e + .007) / .003) ** 2) * .25 * heel
    rim = np.exp(-np.maximum(e, 0) / .018) * (1 - inn) * .34; return d.astype(np.float32), rim.astype(np.float32), inn.astype(np.float32)
S = [sole(True), sole(False)]; c = S[0][0].shape[0]; trod = np.zeros((N, N), np.float32)
def stamp(x, y, a, flip, deep, k):
    d, rim, inn = S[k]; m = cv2.getRotationMatrix2D((c / 2, c / 2), np.degrees(a), 1); q = [cv2.warpAffine(v[:, ::-1] if flip else v, m, (c, c), flags=cv2.INTER_LINEAR) for v in (d, rim, inn)]; iy = (np.arange(c) + int(y * PX)) % N; ix = (np.arange(c) + int(x * PX)) % N; g = np.ix_(iy, ix); h = H[g]; lvl = (h * q[2]).sum() / max(1e-3, q[2].sum()); H[g] = h * (1 - .72 * q[2]) + lvl * .72 * q[2] + q[0] * deep + q[1] * deep; trod[g] = np.maximum(trod[g] * (1 - .3 * q[2]), q[2])
for i in range(118):   # a hundred and eighteen men, a few steps each, nearly all of them one way
    x, y = R.random(2) * M; a = R.normal(0, .22) + (np.pi if R.random() < .12 else 0); st = R.uniform(.62, .98); deep = R.uniform(.012, .034); k = int(R.random() < .3)
    for j in range(R.integers(2, 6)): s = 1 if j % 2 else -1; stamp((x + np.cos(a) * .085 * s) % M, (y + np.sin(a) * .085 * s) % M, -a + s * -.10 + R.normal(0, .06), s < 0, deep * R.uniform(.7, 1.25), k); x -= np.sin(a) * st * -1; y += np.cos(a) * st
H = blur(H, .0042) + scan * .0022 + noise(.008, .03, .1) * .0006   # weather since, and crumbs in the prints
# stones, half of each in the ground
stone = np.zeros((N, N), np.float32); tone = np.zeros((N, N), np.float32)
for i in range(1500):
    r = .0035 + .020 * R.random() ** 5; x, y = R.random(2) * M; w = int(r * PX * 1.7) + 2; yy, xx = np.mgrid[-w:w + 1, -w:w + 1] / PX; a = R.random() * 3.14; u, v = xx * np.cos(a) + yy * np.sin(a), (-xx * np.sin(a) + yy * np.cos(a)) * R.uniform(1.1, 1.8); q = np.clip(1 - (np.abs(u / r) ** 2.4 + np.abs(v / r) ** 2.4), 0, 1); g = np.ix_((np.arange(-w, w + 1) + int(y * PX)) % N, (np.arange(-w, w + 1) + int(x * PX)) % N); H[g] = np.maximum(H[g], H[g].mean() + (q ** .45) * r * .75 - r * .15 * 0 - (q <= 0) * 1); stone[g] = np.maximum(stone[g], (q > .03) * 1.0); tone[g] = np.where(q > .03, R.uniform(.5, 1.5), tone[g])
# ---- water: every hollow fills to its own level, and lies flat
base = blur(H, .30); line = base - .0125 - .006 * noise(.8, 4, .5); lab, n = label(blur(H, .010) < line); big_ = np.bincount(lab.ravel(), minlength=n + 1); lv = minimum(line, lab, np.arange(n + 1)) if n else np.zeros(1); lv = np.asarray(lv, np.float32); lv[big_ < (.05 * PX) ** 2] = -9; lv[0] = -9; L = lv[lab]; spread = blur((lab > 0).astype(np.float32), .004) > .02; water = np.clip((L - H) / .0012, 0, 1) * (L > -5); H = np.where(water > 0, np.maximum(H, L), H)
wet = np.clip(blur(water.astype(np.float32), .035) * 2.2 + blur(np.clip((base - H) / .020, 0, 1).astype(np.float32), .008) * .75 + trod * .20, 0, 1); hollow = np.clip(1 - (np.maximum(blur(H, .012) - H, 0) / .006 * .5 + np.maximum(blur(H, .045) - H, 0) / .016 * .55), .12, 1)
# ---- colour: the photographed mud, darker where it is wet, water nearly black for the sky to lie on
col = lay('brown_mud_03_diff', 2.0, 5) ** 2.2; burnt = lay('burned_ground_01_diff', 2.0, 7) ** 2.2; grit = lay('raked_dirt_diff', 2.0, 9) ** 2.2; lum = lambda a: (a @ np.array([.2126, .7152, .0722], np.float32))[..., None]
col = col * .80 + grit * .20; col = lum(col) + (col - lum(col)) * .85; straw = np.clip((burnt[..., :1] - burnt[..., 2:]) * 7 - .55, 0, 1) * (noise(.3, 2, .4)[..., None] > .5); col = col * (1 - straw * .7) + burnt * .55 * straw * .7
clay = np.clip(noise(.5, 3, .6) * .5, 0, 1)[..., None]; col = col * (1 - clay * .55) + (lum(col) * np.array([1.20, 1.12, 1.0], np.float32) * 1.35) * clay * .55; col = col * (1 - stone[..., None]) + stone[..., None] * tone[..., None] * np.array([.115, .108, .098], np.float32)
col *= (.42 + .58 * hollow)[..., None]; col = col * (1 - .52 * wet)[..., None]; w = np.clip(water, 0, 1)[..., None]; col = col * (1 - w) + (col * .28 + np.array([.010, .0088, .0070], np.float32)) * w
# ---- out. The mesh carries what is bigger than a hand; the picture of slopes carries the rest
coarse = blur(H, .040); d = H - coarse * .92; sx = (np.roll(d, -1, 1) - np.roll(d, 1, 1)) * PX / 2; sy = (np.roll(d, -1, 0) - np.roll(d, 1, 0)) * PX / 2; nn = np.stack([-sx, -sy, np.ones_like(sx)], -1); nn /= np.linalg.norm(nn, axis=-1, keepdims=True)
u8 = lambda a: (np.clip(a, 0, 1) * 255 + .5).astype(np.uint8); cv2.imwrite(f'{O}/mud_c.png', u8(np.clip(col, 0, 1) ** (1 / 2.2))[..., ::-1]); cv2.imwrite(f'{O}/mud_n.png', u8(nn * .5 + .5)[..., ::-1]); p = np.stack([(H + .08) / .18, hollow, water, wet], -1); cv2.imwrite(f'{O}/mud_p.png', u8(p)[..., [2, 1, 0, 3]]); np.save(f'{O}/mud_h.npy', H.astype(np.float32))
print('height %.3f to %.3f, spread %.3f; water %.1f%%, wet %.2f; colour %s' % (H.min(), H.max(), H.std(), 100 * water.mean(), wet.mean(), col.mean((0, 1)).round(3)))
# a look at it, lit by a low sun from the top with a grey sky: a quarter of it, as big as it comes
g = slice(0, N // 2); a = H - H.mean(); gx = (np.roll(a, -1, 1) - np.roll(a, 1, 1)) * PX / 2; gy = (np.roll(a, -1, 0) - np.roll(a, 1, 0)) * PX / 2; q = np.stack([-gx, -gy, np.ones_like(gx)], -1); q /= np.linalg.norm(q, axis=-1, keepdims=True); s = np.array([-.15, -.95, .30]); s /= np.linalg.norm(s); hv = s + np.array([0, .5, .85]); hv /= np.linalg.norm(hv); rough = np.where(water > .5, .06, .62 - .34 * wet); sp = np.clip(q @ hv, 0, 1) ** (2 / rough ** 2); im = col * (np.clip(q @ s, 0, 1)[..., None] * np.array([3.0, 2.5, 2.0]) + np.array([.95, 1.05, 1.2]) * hollow[..., None]) + (sp * .10 * (1 - rough))[..., None] * np.array([1.5, 1.35, 1.1]) + (water * .16)[..., None] * np.array([.95, 1, 1.1]); im = im[g, g] * 1.1; im = np.clip(im / (1 + im * .7), 0, 1) ** (1 / 2.2); cv2.imwrite(f'{O}/look.jpg', cv2.resize(u8(im), (1280, 1280), interpolation=cv2.INTER_AREA)[..., ::-1], [cv2.IMWRITE_JPEG_QUALITY, 88])
