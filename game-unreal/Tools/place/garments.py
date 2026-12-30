# /// script
# dependencies = ["numpy","opencv-python-headless","scipy"]
# ///
# garments.py OUTDIR : the washing as cloth, made here from the cuts the line was hung with: how it falls from its pegs, what wringing left, seams that drew up, hems still damp. wash_KIND_c (colour near white; A the cut), wash_KIND_n
import sys, os, cv2, numpy as np; from scipy.ndimage import gaussian_filter as gf, map_coordinates
O = sys.argv[1]; os.makedirs(O, exist_ok=True); PX = 1000.; S = lambda a, b, v: (lambda t: t * t * (3 - 2 * t))(np.clip((v - a) / (b - a), 0, 1)); u8 = lambda a: (np.clip(a, 0, 1) * 255 + .5).astype(np.uint8)
CUT = dict(shirt=([[.24, 0], [.5, .02], [.76, 0], [.755, .50], [.90, .60], [.89, .97], [.75, .98], [.725, .75], [.66, .70], [.57, .72], [.5, .755], [.43, .72], [.34, .70], [.275, .75], [.25, .98], [.11, .97], [.10, .60], [.245, .50]], [.27, .5, .73]),
 tunic=([[.38, .01], [.44, .055], [.56, .055], [.62, .01], [.74, .035], [.86, .11], [.955, .62], [.83, .655], [.745, .30], [.75, .985], [.505, .99], [.505, .97], [.25, .985], [.255, .30], [.17, .655], [.045, .62], [.14, .11], [.26, .035]], [.29, .71]),
 legs=([[.17, 0], [.83, 0], [.90, .5], [.93, .985], [.60, 1], [.515, .36], [.485, .36], [.40, 1], [.07, .985], [.10, .5]], [.2, .5, .8]),
 johns=([[.40, .005], [.46, .03], [.54, .03], [.60, .005], [.72, .025], [.83, .07], [.965, .40], [.87, .425], [.72, .20], [.715, .48], [.77, .985], [.575, .99], [.51, .56], [.49, .56], [.425, .99], [.23, .985], [.285, .48], [.28, .20], [.13, .425], [.035, .40], [.17, .07], [.28, .025]], [.31, .69]),
 bib=([[.27, 0], [.36, 0], [.40, .15], [.60, .15], [.64, 0], [.73, 0], [.74, .20], [.84, .34], [.90, .985], [.58, 1], [.515, .58], [.485, .58], [.42, 1], [.10, .985], [.16, .34], [.26, .20]], [.31, .69]),
 socks=([[.05, 0], [.38, 0], [.37, .58], [.44, .80], [.36, .97], [.16, .92], [.06, .66]], [.2, .76], [[.60, .02], [.93, .02], [.92, .60], [.99, .82], [.91, .99], [.71, .94], [.61, .68]]))
# where cloth is sewn: lines; pockets x y w h; buttons down the front x y0 dy n; thick: how heavy the cloth is (heavy folds wide)
SEW = dict(shirt=([[[.485, .02], [.485, .74]], [[.53, .02], [.53, .74]], [[.245, .50], [.34, .70]], [[.755, .50], [.66, .70]], [[.105, .91], [.25, .92]], [[.895, .91], [.75, .92]]], [], (.507, .09, .125, 5), .7),
 tunic=([[[.475, .055], [.475, .98]], [[.255, .30], [.26, .035]], [[.745, .30], [.74, .035]], [[.05, .57], [.18, .605]], [[.95, .57], [.82, .605]]], [(.30, .26, .13, .14), (.57, .26, .13, .14), (.285, .63, .17, .20), (.55, .63, .17, .20)], (.495, .13, .155, 5), 1.25),
 legs=([[[.16, .055], [.84, .055]], [[.5, .055], [.5, .36]], [[.21, .06], [.27, .22]], [[.79, .06], [.73, .22]], [[.08, .94], [.41, .955]], [[.60, .955], [.93, .94]]], [], (.487, .03, .07, 4), 1.2),
 johns=([[[.485, .03], [.485, .55]], [[.525, .03], [.525, .55]], [[.28, .20], [.285, .04]], [[.72, .20], [.715, .04]], [[.24, .93], [.425, .935]], [[.575, .935], [.76, .93]], [[.05, .375], [.145, .40]], [[.95, .375], [.855, .40]]], [], (.505, .06, .065, 8), .8),
 bib=([[[.16, .35], [.84, .35]], [[.5, .35], [.5, .58]], [[.11, .95], [.43, .965]], [[.57, .965], [.89, .95]]], [(.42, .19, .16, .09), (.22, .42, .15, .10), (.63, .42, .15, .10)], None, 1.1),
 socks=([[[.05, .07], [.38, .07]], [[.60, .09], [.93, .09]], [[.07, .60], [.36, .66]], [[.62, .62], [.91, .68]]], [], None, .8))
def make(name, kind, w, h, seed, tex):
    cut = CUT[kind]; sew, pock, butt, thick = SEW[kind]; R = np.random.default_rng(seed); W, H_ = int(w * PX), int(h * PX); y, x = np.mgrid[0:H_, 0:W].astype(np.float32) / PX; n1, n0 = 2 * W, 2 * H_; fx, fy = np.meshgrid(np.fft.rfftfreq(n1, 1 / PX), np.fft.fftfreq(n0, 1 / PX))
    def noise(lo, hi, p=1., sx=1, sy=1): f = np.hypot(fx * sx, fy * sy); q = np.fft.rfft2(R.normal(size=(n0, n1))) * np.where(f > 0, 1 / np.maximum(f, .3) ** (1 + p), 0) * np.exp(-(f * lo) ** 2) * (1 - np.exp(-(f * hi) ** 2)); r = np.fft.irfft2(q, s=(n0, n1))[:H_, :W]; return ((r - r.mean()) / r.std()).astype(np.float32)
    # the cut: corners go round, edges do not stay straight
    m = np.zeros((H_, W), np.float32); [cv2.fillPoly(m, [np.round(np.array(p) * [W - 1, H_ - 1]).astype(np.int32)], 1.) for p in [cut[0]] + list(cut[2:])]
    dx, dy = noise(.03, .5, .8) * .0034, noise(.03, .5, .8) * .0034; top = S(0, .06, y); m = cv2.remap(m, ((x + dx * top) * PX).astype(np.float32), ((y + dy * top) * PX).astype(np.float32), cv2.INTER_LINEAR); m = gf(m, 6); m = (m > .5).astype(np.uint8)
    sd = (cv2.distanceTransform(m, cv2.DIST_L2, 5) - cv2.distanceTransform(1 - m, cv2.DIST_L2, 5)) / PX; ins = sd > 0
    Z = np.zeros_like(x); wx = x + noise(.05, .4, 1.) * .010   # folds do not run straight
    for i, p in enumerate(cut[1]):   # drawn in at the pegs
        for j in range(int(7 / thick ** .5) + 1):
            x0 = p * w + R.uniform(-.012, .012); a = R.uniform(-1, 1); x1 = x0 + a * w * R.uniform(.10, .30); L = h * R.uniform(.22, .75); u = np.clip(y / L, 0, 1.3); c = x0 + (x1 - x0) * u ** .85 + .012 * np.sin(u * 4 + j); wd = (.0045 + .020 * u) * thick * R.uniform(.7, 1.4); d = (wx - c) / wd; Z += R.choice([1, 1, -1]) * R.uniform(.5, 1.) * .0085 * thick ** .5 * np.exp(-np.abs(d) ** 1.5) * S(0, .10, u) * (1 - S(.55, 1.25, u))
    fall = S(.05, .9, y / h); Z += (np.sin(wx / R.uniform(.105, .135) * 2 * np.pi / thick ** .5 + noise(.12, .8, 1.) * .9) * .0075 + np.sin(wx / .061 * 2 * np.pi / thick ** .5 + noise(.10, .8, 1.) * 1.4) * .0026) * fall * thick ** .4
    Z += noise(.05, .35, 1.2, 1.5, .6) * .0032
    for i in range(int(150 * w * h / thick)):   # what the wringing left: short sharp creases, one side steeper
        cx, cy = R.uniform(0, w), R.uniform(0, h); t = R.normal(np.pi / 2, .75); L = R.uniform(.025, .13) * thick ** .3; q = (x - cx) * np.cos(t) + (y - cy) * np.sin(t); v = -(x - cx) * np.sin(t) + (y - cy) * np.cos(t) + q * q * R.uniform(-2, 2); wd = R.uniform(.004, .011) * thick; Z += R.choice([1, -1]) * R.uniform(.35, 1.) * .0024 * np.exp(-(q / L) ** 2) * np.where(v > 0, np.exp(-v / wd), np.exp(v / (wd * .45)))
    Z += noise(.012, .09, .6) * .00055 * (1.2 - .4 * thick) + noise(.0012, .012, .2, .3, 3) * .00010 + noise(.0012, .012, .2, 3, .3) * .00010
    dark = np.ones_like(x); worn = np.zeros_like(x)
    def line(d, along, k=1.):   # a flat felled seam, its stitches, and the cloth drawn up beside it
        nonlocal Z, dark, worn
        Z += k * (.0010 * (1 - S(.004, .0055, np.abs(d))) - .0008 * np.exp(-((np.abs(d) - .0035) / .0010) ** 2)) + k * .0011 * noise(.008, .03, .3) * np.exp(-(d / .022) ** 2); dark *= 1 - k * (.20 * np.exp(-((np.abs(d) - .006) / .0022) ** 2) + .13 * np.exp(-((np.abs(d) - .0035) / .0010) ** 2) * (np.sin(along * 1400) > -.3)); worn += k * .5 * (1 - S(.003, .006, np.abs(d)))
    for (ax, ay), (bx, by) in sew:
        a, b = np.array([ax * w, ay * h]), np.array([bx * w, by * h]); L = np.hypot(*(b - a)); t = (b - a) / L; q = (x - a[0]) * t[0] + (y - a[1]) * t[1]; v = -(x - a[0]) * t[1] + (y - a[1]) * t[0]; f = S(-.004, .004, q) * S(-.004, .004, L - q); line(np.where(f > .5, v, 9.), q)
    for a, b, c, d in pock:
        X, Y = (x - (a + c / 2) * w), (y - (b + d / 2) * h); e = np.maximum(np.abs(X) - c * w / 2, np.abs(Y) - d * h / 2); Z += .0016 * (e < 0) + .0006 * noise(.03, .2, .8) * (e < 0); line(e + .003, X + Y, .8); fl = Y + d * h * .22; line(np.where(e < 0, fl, 9.), X, .7); Z += .0012 * ((e < 0) & (fl < 0))
    line(np.where(ins, sd - .010, 9.), x + y, .7); Z += .0008 * (sd < .010)   # the hem all round
    if butt:
        bx, by, dy_, n = butt
        for i in range(n):
            r = np.hypot(x - bx * w, y - (by + i * dy_) * h); Z += .0022 * (1 - S(.0058, .0070, r)) - .0010 * (1 - S(.0025, .0040, r)); k = 1 - S(.0062, .0070, r); worn += k * .8; dark *= (1 - .30 * np.exp(-((r - .0082) / .0018) ** 2)) * (1 - .55 * k) ** (1 if kind == 'tunic' else .0); Z += np.exp(-(r / .022) ** 2) * noise(.008, .03, .4) * .0010
    Z = gf(Z, .8); deep = np.clip((Z - gf(Z, 14)) / .0035, -1.2, 1.2) * .5 + np.clip((Z - gf(Z, 45)) / .008, -1.2, 1.2) * .5
    col = np.array([.93, .92, .90], np.float32) * (1 + .25 * deep + .055 * noise(.06, .7, .8) + .035 * noise(.0012, .010, .1, .3, 3) + .035 * noise(.0012, .010, .1, 3, .3) + .07 * np.clip(noise(.004, .05, .5) - .8, 0, 2) * 0)[..., None]
    fade = S(.2, 2., noise(.08, .6, .7)); col *= (1 - .14 * fade[..., None] * np.array([.8, 1, 1.2])) * dark[..., None]; col += (.10 * worn)[..., None] * (1 - col)   # an old stain that will not come out, and the edges worn pale
    wet = S(-.03, .05, y - h * (.80 + .05 * R.random()) + noise(.03, .35, .9) * .035); rim = np.exp(-((wet - .5) / .22) ** 2); col *= (1 - .33 * wet - .05 * rim)[..., None]   # it has not dried yet
    gx = (np.roll(Z, -1, 1) - np.roll(Z, 1, 1)) * PX / 2; gy = (np.roll(Z, -1, 0) - np.roll(Z, 1, 0)) * PX / 2; n = np.stack([-gx, -gy, np.ones_like(gx)], -1); n /= np.linalg.norm(n, axis=-1, keepdims=True)
    al = np.clip(sd * PX * .5 + .5, 0, 1); TW, TH = tex; rs = lambda a: cv2.resize(a.astype(np.float32), (TW, TH), interpolation=cv2.INTER_AREA if TW <= W else cv2.INTER_CUBIC); C = u8(np.clip(rs(col), 0, 1) ** (1 / 2.2)); n = rs(n); n /= np.linalg.norm(n, axis=-1, keepdims=True)
    cv2.imwrite(f'{O}/wash_{name}_c.png', np.dstack([C[..., ::-1], u8(rs(al))])); cv2.imwrite(f'{O}/wash_{name}_n.png', u8(n * .5 + .5)[..., ::-1])
    return col, np.stack([-gx, -gy, np.ones_like(gx)], -1) / np.sqrt(gx ** 2 + gy ** 2 + 1)[..., None], al, float(np.degrees(np.arctan(np.percentile(np.hypot(gx, gy)[ins], 90))))
# as they hang, left to right; the colour each has after too many washes is wash.py's
HANG = [('shirt', 'shirt', .82, 1.02, 3, (1024, 1024)), ('tunic', 'tunic', 1.0, .98, 5, (1024, 1024)), ('legs', 'legs', .62, 1.12, 7, (512, 1024)), ('socks', 'socks', .26, .36, 11, (256, 512)), ('johns', 'johns', .92, 1.62, 13, (1024, 2048)), ('bib', 'bib', .66, 1.42, 17, (512, 1024)), ('shirt2', 'shirt', .74, .92, 19, (1024, 1024))]
if __name__ == '__main__':
    exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'washcolours.py')).read()); sky = np.array([.62, .63, .66]); L = np.array([-.55, -.45, .70]); L /= np.linalg.norm(L); row = []
    for a in HANG:
        c, n, al, sl = make(*a); print(a[0], 'steepest tenth of it over', round(sl), 'degrees'); lit = np.clip(n @ L, 0, 1)[..., None] * np.array([1.0, .96, .88]) * .75 + (.5 - .5 * n[..., 1:2]) * .55 + .12; p = c * np.array(TINT[a[0]]) * lit * 1.5; p = p * al[..., None] + sky * .55 * (1 - al[..., None]); im = np.full((1700, c.shape[1] + 40, 3), sky * .55); im[30:30 + c.shape[0], 20:20 + c.shape[1]] = p; row.append(im)
    cv2.imwrite(O + '/wash.jpg', u8(np.clip(np.hstack(row), 0, 1) ** (1 / 2.2))[..., ::-1], [1, 90])
