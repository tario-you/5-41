# /// script
# dependencies = ["numpy","opencv-python-headless","scipy"]
# ///
# sky.py OUT.hdr [preview.jpg] : one cold dawn made of three skies the first game already has (Poly Haven, CC0). A low lid of cloud, a gap under it where the sun is, mist on the horizon.
# Unreal looks a panorama up as u = .5 + atan2(x, -y) / 2pi: whoever runs at the enemy looks at u = .5; the sun stands at u .4764, nine degrees up
import sys, cv2, numpy as np; from scipy.ndimage import gaussian_filter, map_coordinates
H = '/'.join(__file__.split('/')[:-4]) + '/sleep-of-nations/public/assets/hdr/'; W_, H_ = 4096, 2048; SU, SE = .4764, 9.0
def load(n): return cv2.imread(H + n + '.hdr', cv2.IMREAD_UNCHANGED)[..., ::-1].astype(np.float32)
lum = lambda a: a @ np.array([.2126, .7152, .0722], np.float32)
v, u = np.mgrid[0:H_, 0:W_].astype(np.float32); u = (u + .5) / W_; v = (v + .5) / H_; el = 90 - 180 * v; az = ((u - SU + .5) % 1 - .5) * 360   # degrees from the sun
def take(a, turn, lift=0, squash=1.0):   # look a panorama up somewhere else: turned, and stretched upwards from the horizon
    h, w = a.shape[:2]; e = np.clip((el - lift) / squash, -90, 90); x = ((u + turn) % 1) * w - .5; y = (90 - e) / 180 * h - .5; return np.stack([map_coordinates(a[..., c], [y, x], order=1, mode='grid-wrap') for c in range(3)], -1)
def grey(a, k, tint): l = lum(a)[..., None]; return (l + (a - l) * k) * np.array(tint, np.float32)
over = take(load('kloofendal_overcast_puresky'), .582 - SU + .06, 0, 1.0); over = grey(over, .55, (.95, 1.0, 1.06)); over /= lum(over)[el > 0].mean()
def fbm(px, py, o, seed, size=512):   # clouds lie in a flat layer, so they crowd together towards the horizon
    n = gaussian_filter(np.random.default_rng(seed).normal(size=(size, size)).astype(np.float32), .8, mode='wrap'); n /= n.std(); s, a, t = 0, 1, 0
    for i in range(o): s = s + a * map_coordinates(n, [(py * 2.03 ** i + 37 * i) % size, (px * 2.03 ** i + 91 * i) % size], order=1, mode='grid-wrap'); t += a * a; a *= .56
    return s / t ** .5
q = np.radians(np.clip(el, .4, 90)); far = np.cos(q) / (np.sin(q) + .055); PX, PY = far * np.sin(np.radians(az)), far * np.cos(np.radians(az)); wx, wy = fbm(PX * 1.1, PY * 1.1, 3, 7), fbm(PX * 1.1 + 50, PY * 1.1, 3, 8)
thick = fbm(PX * 2.3 + wx * .55, PY * 1.5 + wy * .55, 7, 541); thick = 1 / (1 + np.exp(-(thick - .10) * 1.7)); thick = thick * (1 - np.exp(-np.clip(el, 0, 90) / 3.0)) + .5 * np.exp(-np.clip(el, 0, 90) / 3.0)   # 0 thin, 1 thick; smooth where it is too far to tell
over = over ** 1.35 * (1.62 - 1.24 * thick)[..., None] * (1 + (thick - .5)[..., None] * np.array([-.05, 0, .07], np.float32))
sunset = take(load('industrial_sunset_02_puresky'), .600 - SU, SE - 2.0, 1.0); sunset = np.minimum(sunset, 14.0); sunset = grey(sunset, .42, (1.0, .985, .97)); sunset /= lum(sunset)[(el > 0) & (el < 60)].mean()
waste = take(load('wasteland_clouds_puresky'), .600 - SU, SE - 8.0, 1.0); waste = np.minimum(waste, 14.0); waste = grey(waste, .30, (1.02, .99, .95)); waste /= lum(waste)[(el > 0) & (el < 60)].mean()
d = np.degrees(np.arccos(np.clip(np.sin(np.radians(el)) * np.sin(np.radians(SE)) + np.cos(np.radians(el)) * np.cos(np.radians(SE)) * np.cos(np.radians(az)), -1, 1)))   # from the sun
S = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
gap = (1 - S(6, 30, el)) * (1 - S(35, 110, np.abs(az))) ; gap = np.clip(gap * (.55 + .9 * S(.7, 1.5, lum(gaussian_filter(over, (40, 40, 0))))), 0, 1)[..., None]
sky = over * .92 * (1 - gap * .85) + (waste * .55 + sunset * .55) * gap * .85 + sunset * .16
thin = (1.55 - 1.25 * thick)[..., None]; near = (np.exp(-(d / 8) ** 1.1)[..., None] * np.array([1.0, .78, .52], np.float32) * 2.1 + np.exp(-(d / 30) ** 1.4)[..., None] * np.array([1.0, .86, .70], np.float32) * .55) * thin; disc = np.exp(-(d / 1.3) ** 2.4)[..., None] * np.array([1.0, .84, .62], np.float32) * 9 * np.clip(thin, .25, 1)
sky = sky * (.72 + .28 * S(0, 40, el))[..., None] * (1 - .30 * S(20, 140, np.abs(az)))[..., None] + near + disc
hz = np.exp(-np.clip(el, 0, 90) / 5.5)[..., None]; mist = np.array([.80, .84, .90], np.float32) * .80 * (.62 + .38 * np.cos(np.radians(az)))[..., None] + near * .95; sky = sky * (1 - hz * .82) + mist * hz * .82   # everything low is behind miles of wet air
below = np.where(el < 0)[0].min(); row = gaussian_filter(sky[below - 6:below].mean(0, keepdims=True), (0, 60, 0), mode='wrap'); k = S(0, -40, el)[..., None]; sky = np.where((el < 0)[..., None], row * (1 - k) + np.array([.10, .095, .088], np.float32) * k, sky)   # under it: mud, what the light from below should be
r = np.random.default_rng(541); g = gaussian_filter(r.normal(size=(H_, W_)).astype(np.float32), (1.4, 2.4), mode='wrap'); g /= g.std(); f = gaussian_filter(r.normal(size=(H_, W_)).astype(np.float32), (4, 9), mode='wrap'); f /= f.std(); sky *= (1 + (.018 * g + .026 * f) * S(3, 16, el))[..., None]   # a photograph has something in it at every size
# 12-28, 4:16 PM: seen small, the clouds were grey cotton and nothing stood out against them. So: large soft shapes only, and behind the horizon one plain pale band, on which every man, stump and wall is a dark shape
up_ = (el > 0)[..., None]; soft = gaussian_filter(np.where(up_, sky, sky[below - 1:below]), (H_ / 60, H_ / 28, 0), mode=('nearest', 'wrap', 'nearest')); sky = np.where(up_, soft + (sky - soft) * (.34 + .36 * S(16, 45, el))[..., None], sky)
band = gaussian_filter(sky[(np.abs(el[:, 0] if el.ndim > 1 else el) - 4).argmin()][None], (0, W_ / 22, 0), mode='wrap'); lu = lum(band)[..., None]; band = (lu * .7 + band * .3) * np.array([1.0, 1.0, 1.0], np.float32) * 1.42; k = ((1 - S(4.0, 13, el)) * (el > 0))[..., None]; sky = sky * (1 - k * .94) + band * k * .94; sky = np.where(up_, sky * (1 - .34 * S(9, 34, el))[..., None], sky); k2 = S(0, -40, el)[..., None]; sky = np.where(up_, sky, band * (1 - k2) + np.array([.10, .095, .088], np.float32) * k2)
w = np.cos(np.radians(el)) * (el > 0); m = (lum(sky) * w * np.sin(np.radians(np.clip(el, 0, 90)))).sum() / (w * np.sin(np.radians(np.clip(el, 0, 90)))).sum(); sky /= m   # light falling on flat ground from the whole of it: pi exactly
sky = np.clip(sky, 0, 60); cv2.imwrite(sys.argv[1], sky[..., ::-1].astype(np.float32)); print('mean', m, 'sun peak', sky.max(), 'forward horizon', sky[int(H_ * .49), W_ // 2].round(2), 'behind', sky[int(H_ * .47), 20].round(2), 'top', sky[60].mean(0).round(2))
if len(sys.argv) > 2:
    def film(x): x = x * .34; x = np.clip((x * (2.51 * x + .03)) / (x * (2.43 * x + .59) + .14), 0, 1); return (x ** (1 / 2.2) * 255).astype(np.uint8)
    pan = cv2.resize(film(sky), (2000, 1000), interpolation=cv2.INTER_AREA)[250:560]
    def eye(yaw, pitch, fov=100, w=1280, h=720):   # what a lens sees of it
        t = np.tan(np.radians(fov / 2)); X, Y = np.meshgrid(np.linspace(-t, t, w), np.linspace(-t * h / w, t * h / w, h)); q = np.stack([X, -np.ones_like(X), -Y], -1); p = np.radians(pitch); q = np.stack([q[..., 0], q[..., 1] * np.cos(p) - q[..., 2] * -np.sin(p) * -1, q[..., 2] * np.cos(p) + -q[..., 1] * np.sin(p)], -1); q /= np.linalg.norm(q, axis=-1, keepdims=True); a = np.radians(yaw); x, y = q[..., 0] * np.cos(a) - q[..., 1] * np.sin(a), q[..., 0] * np.sin(a) + q[..., 1] * np.cos(a); U = (.5 + np.arctan2(x, -y) / 2 / np.pi) % 1 * W_ - .5; V = np.arccos(q[..., 2]) / np.pi * H_ - .5; return film(np.stack([map_coordinates(sky[..., c], [V, U], order=1, mode='grid-wrap') for c in range(3)], -1))
    cv2.imwrite(sys.argv[2], np.vstack([cv2.resize(pan, (1280, 198)), eye(0, 12)])[..., ::-1], [cv2.IMWRITE_JPEG_QUALITY, 90])
