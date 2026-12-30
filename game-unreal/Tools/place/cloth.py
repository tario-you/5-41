# /// script
# dependencies = ["numpy","opencv-python-headless","scipy"]
# ///
# cloth.py OUTDIR [wool] [floor] [straw] [canvas] [wood] : what his tent is made of, painted here. wool: a quarter of a metre of army blanket, fibre by fibre. floor: his whole groundsheet, 2.66 by 3.40 m, the flap at the bottom edge. straw. canvas: the tent's cloth again, its seams running down the slope and no streaks in it
import sys, os, cv2, numpy as np; from scipy.ndimage import gaussian_filter as gf
O = sys.argv[1]; os.makedirs(O, exist_ok=True); do = sys.argv[2:] or ['wool', 'floor', 'straw', 'canvas', 'wood']; pi = np.pi
S = lambda a, b, v: (lambda t: t * t * (3 - 2 * t))(np.clip((v - a) / (b - a), 0, 1)); u8 = lambda a: (np.clip(a, 0, 1) * 255 + .5).astype(np.uint8); per = lambda d: (d + .5) % 1 - .5
def field(h, w, mh, mw, seed):   # noise by size in metres, meeting itself at the edges
    R = np.random.default_rng(seed); fx, fy = np.meshgrid(np.fft.rfftfreq(w, 1 / w) / mw, np.fft.fftfreq(h, 1 / h) / mh)
    def noise(lo, hi, p=1.0, sx=1, sy=1): f = np.hypot(fx * sx, fy * sy); q = np.fft.rfft2(R.normal(size=(h, w))) * np.where(f > 0, 1 / np.maximum(f, .3) ** (1 + p), 0) * np.exp(-(f * lo) ** 2) * (1 - np.exp(-(f * hi) ** 2)); r = np.fft.irfft2(q, s=(h, w)); return ((r - r.mean()) / r.std()).astype(np.float32)
    return R, noise
def normal(H, px): gx = (np.roll(H, -1, 1) - np.roll(H, 1, 1)) * px / 2; gy = (np.roll(H, -1, 0) - np.roll(H, 1, 0)) * px / 2; n = np.stack([-gx, -gy, np.ones_like(gx)], -1); return n / np.linalg.norm(n, axis=-1, keepdims=True)
def out(name, col, n, a=None): c = u8(np.clip(col, 0, 1) ** (1 / 2.2))[..., ::-1]; cv2.imwrite(f'{O}/{name}_c.png', c if a is None else np.dstack([c, u8(a)])); cv2.imwrite(f'{O}/{name}_n.png', u8(n * .5 + .5)[..., ::-1])
def look(name, col, n, k=2.6, w=900): s = np.array([.55, -.55, .60]); s /= np.linalg.norm(s); q = u8(np.clip(col * (np.clip(n @ s, 0, 1) * k)[..., None], 0, 1) ** (1 / 2.2)); cv2.imwrite(f'{O}/{name}.jpg', cv2.resize(q, (w, int(w * q.shape[0] / q.shape[1])), interpolation=cv2.INTER_AREA)[..., ::-1])
if 'wool' in do:
    N, M = 2048, .25; px = N / M; R, noise = field(N, N, M, M, 77); y, x = np.mgrid[0:N, 0:N].astype(np.float32) / N; wob = noise(.004, .05, .8)
    K = 96; a = np.sin(2 * pi * (x * K + y * K) + wob * .9); b = np.sin(2 * pi * (x * K - y * K * 0 + y * K * 2) + wob * .7); twill = gf(np.maximum(a, .55 * b), 3, mode='wrap'); H = twill * .00016 + noise(.002, .02, .4) * .00012 + noise(.012, .12, .8) * .00020; tone = np.zeros((N, N), np.float32); lay = np.zeros((N, N), np.float32)
    for size, count, amp, wid in ((.020, 9000, .55, 2), (.013, 26000, .75, 1), (.007, 34000, 1.0, 1)):   # the nap: short hairs lying every way, the last ones on top
        t = np.zeros((N, N), np.float32); h = np.zeros((N, N), np.float32); c = R.random((count, 2)) * N; an = R.random(count) * 2 * pi; cu = R.normal(size=count) * 1.5; L = size * px * R.uniform(.5, 1.3, count); v = R.normal(size=count)
        for i in range(count):
            q = np.linspace(-.5, .5, 7); th = an[i] + cu[i] * q; pts = c[i] + np.cumsum(np.stack([np.cos(th), np.sin(th)], -1), 0) * L[i] / 7; P_ = (pts * 16).astype(np.int32)
            for ox in ((0,) if 60 < c[i][0] < N - 60 else (-N, 0, N)):
                for oy in ((0,) if 60 < c[i][1] < N - 60 else (-N, 0, N)): Q = P_ + [ox * 16, oy * 16]; cv2.polylines(t, [Q], False, float(v[i]), wid, cv2.LINE_AA, 4); cv2.polylines(h, [Q], False, float(.6 + .4 * abs(v[i])), wid, cv2.LINE_AA, 4)
        tone = tone * (1 - .5 * np.clip(h, 0, 1)) + t * amp; lay = np.maximum(lay * .8, h * amp)
    H += gf(lay, .8, mode='wrap') * .00030; col = np.array([.215, .200, .172], np.float32) * (1 + .22 * tone + .10 * twill + .07 * noise(.01, .12, .7))[..., None]; dark = S(1.7, 2.6, tone)[..., None]; lite = S(1.6, 2.6, -tone)[..., None]; col = col * (1 - .6 * dark) + np.array([.055, .060, .085]) * .6 * dark; col = col * (1 - .5 * lite) + np.array([.50, .46, .38]) * .5 * lite; n = normal(H, px); out('wool', np.clip(col, .02, 1), n); look('wool', col, n)
if 'straw' in do:
    h, w = 1024, 256; R, noise = field(h, w, .20, .02, 5); y, x = np.mgrid[0:h, 0:w].astype(np.float32); x /= w; y /= h; rib = noise(.0004, .004, .2, 1, 40); node = sum(np.exp(-((per(y - c)) / .006) ** 2) for c in (.27, .71)); H = rib * .00006 - node * .0002; col = np.array([.56, .43, .20], np.float32) * (1 + .13 * rib + .12 * noise(.02, .2, .6, 1, .15))[..., None] * (1 - .45 * node)[..., None]; k = S(.5, 2., noise(.004, .05, .5, 1, .3))[..., None]; col = col * (1 - .55 * k) + np.array([.20, .15, .09]) * .55 * k; n = normal(H, w / .02); out('straw', col, n); look('straw', col, n, 2, 256)
if 'floor' in do:
    mw, mh = 2.66, 3.40; w, h = 2048, 2560; px = w / mw; R, noise = field(h, w, mh, mw, 1916); Y, X = np.mgrid[0:h, 0:w].astype(np.float32); X = X / w * mw - mw / 2; Y = mh / 2 - Y / h * mh   # Y: + the head of the tent, - the flap
    grain = np.sin(X * 2 * pi / .0026) * .5 + np.sin(Y * 2 * pi / .0026) * .5; H = noise(.05, .6, 1) * .0009 + noise(.006, .05, .6) * .00022; crease = np.zeros((h, w), np.float32)
    for c in np.arange(-1.14, 1.2, .38): d = X - c + .006 * noise(.1, .8, 1); crease = np.maximum(crease, np.exp(-(d / .005) ** 2) * (.55 + .3 * noise(.1, .6, .8)))
    for c in np.arange(-1.52, 1.6, .38): d = Y - c + .006 * noise(.1, .8, 1); crease = np.maximum(crease, np.exp(-(d / .005) ** 2) * (.55 + .3 * noise(.1, .6, .8)))   # it lay folded in a store for years
    crease = np.clip(crease, 0, 1); H += crease * .0012; rub = np.clip(crease * 1.1 + .35 * S(.6, 2.2, noise(.01, .2, .4)), 0, 1)
    walk = np.exp(-((X + .02 - .10 * np.sin(Y * 1.6)) / .36) ** 2); near = S(.35, -1.55, Y); mud = np.clip(near * (.42 + .5 * walk) + .20 * walk * S(1.5, -.8, Y) + .15 * noise(.08, .8, .8) + .12 * noise(.01, .08, .4) - .36, 0, 1.2); tread = np.zeros((h, w), np.float32); film = np.zeros((h, w), np.float32)
    def boot(cx, cy, an, side, k, bare=False):   # one sole, 29 cm: what it pressed out and what it left
        r = int(.19 * px); ix, iy = int((cx + mw / 2) * px), int((mh / 2 - cy) * px); y0, y1, x0, x1 = max(iy - r, 0), min(iy + r, h), max(ix - r, 0), min(ix + r, w)
        if y1 - y0 < 8 or x1 - x0 < 8: return
        q = np.s_[y0:y1, x0:x1]; dx, dy = X[q] - cx, Y[q] - cy; u, v = dx * np.cos(an) + dy * np.sin(an), -dx * np.sin(an) + dy * np.cos(an); u = u * side; wd = np.interp(v, [-.145, -.11, -.05, 0, .06, .11, .145], [.022, .034, .030, .029, .046, .042, .018]); mid = np.interp(v, [-.145, 0, .06, .145], [.0, .004, .0, -.006]); e = np.abs(u - mid) - wd; body = S(.004, -.003, e) * (np.abs(v) < .146); arch = np.exp(-((v + .035) / .022) ** 2)
        if bare: body = body * (1 - .8 * arch * (u > -.004)); body = body * (1 - .9 * S(.006, .0, np.abs(v - .098))); body = gf(body, 2)
        else:
            body = body * (1 - .85 * arch); nail = np.zeros_like(u)
            for vv in np.arange(-.13, .14, .021):
                if -.062 < vv < -.008: continue
                for uu in (-.026, -.009, .009, .026): nail = np.maximum(nail, np.exp(-((u - mid - uu * (1 if vv > 0 else .8)) ** 2 + (v - vv) ** 2) / .0036 ** 2))
            tread[q] = np.maximum(tread[q], nail * body * k)
        edge = np.exp(-(e / .006) ** 2) * (np.abs(v) < .15) * (1 - arch * .8); film[q] = np.maximum(film[q] * (1 - .5 * body * k), (body * (.60 + .16 * np.clip(noise0[q], -1.5, 1)) + edge * .22) * k)
    noise0 = noise(.008, .08, .5); step = R
    for lane, dirn, x0_ in ((0, 1, .02), (1, -1, -.10), (2, 1, .10)):   # in with the mud of the field on them, out again with less
        yy = -1.62 + .13 * lane; sd = 1
        while yy < 1.0: boot(x0_ + sd * .095 + step.normal() * .022 - .10 * S(.0, 1., yy) * (lane == 1), yy + step.normal() * .02, step.normal() * .13 + (0 if dirn > 0 else pi), sd, float(np.clip(1.05 - .36 * (yy + 1.62) + step.normal() * .1, .12, 1))); yy += .33 + step.normal() * .03; sd = -sd
    for i in range(16): boot(step.uniform(-.5, .42), step.uniform(-.7, 1.1), step.uniform(0, 2 * pi), 1 if i % 2 else -1, step.uniform(.18, .5))
    for i in range(9): boot(step.uniform(-.05, .44), step.uniform(-.2, .9), step.normal() * .5 + (pi if i % 3 else pi / 2), 1 if i % 2 else -1, step.uniform(.22, .42), True)
    crumbs = S(1.55, 2.3, noise(.003, .012, .1)) * S(-.6, 1.4, noise(.1, .8, .7) + near * 1.6); mud = np.clip(np.maximum(mud * (1 - .5 * np.clip(film, 0, 1)), film * 1.35) + crumbs * .22, 0, 1); mud = S(.08, .66, mud); wet = np.clip(S(-1.02, -1.52, Y + .10 * noise(.1, .7, .8)) + .55 * S(-.55, -1.2, Y + .16 * noise(.08, .4, .6)) * S(.8, 1.8, noise(.05, .35, .6)), 0, 1)   # wet: an arm's length in from the flap, a drip or two further
    crack = S(.10, .0, np.abs(noise(.012, .05, .4))) * S(.5, 1, mud) * (1 - wet); H += mud * .0016 + gf(mud, 1.2) * .0006 + mud * noise(.004, .04, .5) * .0006 + gf(crumbs, 1.5) * .0011 - tread * .0016 * mud - crack * .0005 + grain * .00005 * (1 - mud)
    sheet = np.array([.112, .108, .076], np.float32) * (1 + .10 * noise(.05, .8, .7) + .05 * grain + .06 * noise(.004, .03, .3))[..., None]; sheet = sheet * (1 - .55 * rub[..., None]) + np.array([.24, .215, .155]) * .55 * rub[..., None]; dust = np.clip(.30 + .16 * noise(.02, .5, .5) + .35 * walk, 0, 1)[..., None]; sheet = sheet * (1 - .38 * dust) + np.array([.27, .225, .165]) * .38 * dust
    dry = np.array([.262, .205, .142], np.float32) * (1 + .13 * noise(.01, .2, .6) + .07 * noise(.003, .02, .2) - .25 * tread - .30 * crack)[..., None]; damp = np.array([.088, .064, .043], np.float32) * (1 + .12 * noise(.01, .2, .6))[..., None]; m3, w3 = mud[..., None], wet[..., None]; col = sheet * (1 - .45 * w3) * (1 - m3) + (dry * (1 - w3) + damp * w3) * m3
    pool = S(1.0, 2.0, noise(.04, .25, .8)) * S(-1.25, -1.6, Y); rough = np.clip(.93 - .06 * rub * (1 - mud) + .04 * mud - wet * (.42 + .10 * mud * 0) - pool * .30, .16, .97); n = normal(H * (1 - .8 * pool), px); out('floor', col, n, rough); look('floor', col, n, 2.6, 800)
if 'canvas' in do:
    N, M = 2048, 1.85; px = N / M; R, noise = field(N, N, M, M, 1915); y, x = np.mgrid[0:N, 0:N].astype(np.float32) / N; T = 560; soft = noise(.02, .3, .2)
    wx, wy = np.sin(x * T * 2 * pi + soft * .5), np.sin(y * T * 2 * pi + soft * .4); weave = np.maximum(wx, wy); slub = .5 * (noise(.001, .012, .1, .25, 2.2) + noise(.001, .012, .1, 2.2, .25)); H = weave * .00012 + slub * .00005 + noise(.05, .7, 1) * .0014 + noise(.02, .2, .7) * .0004; col = np.array([.315, .275, .185], np.float32) * (1 + .04 * weave + .045 * slub + .06 * noise(.05, .9, .7))[..., None]; thin = 1 + .075 * slub + .06 * weave + .05 * noise(.05, .5, .7)
    for c in (.13, .63):   # the widths of cloth, sewn flat over one another, running down the slope
        d = per(y - c + .0012 * np.sin(x * 14 * pi)) * M; b = 1 - S(.0105, .0125, np.abs(d)); H += b * .0011 + np.exp(-((np.abs(d) - .012) / .0016) ** 2) * .0006 - np.exp(-((np.abs(d) - .0085) / .0013) ** 2) * .0007; thin *= 1 - .50 * b; col *= (1 - .12 * b - .20 * np.exp(-((np.abs(d) - .0125) / .003) ** 2))[..., None]
        for s in (-1, 1): st = np.exp(-((d - s * .0085) / .0009) ** 2) * (np.sin(x * 330 * 2 * pi + s) > -.35); H += st * .0006; col = col * (1 - .6 * st[..., None]) + np.array([.46, .42, .32]) * .6 * st[..., None]
        H += noise(.014, .07, .5, .5, 2.2) * np.exp(-(d / .050) ** 2) * .00055
    for i in range(12):   # rain that came through and dried
        cx, cy, r = R.random(), R.random(), R.uniform(.05, .22) / M; d = np.hypot(per(x - cx) * R.uniform(.55, .8), per(y - cy)) + noise(.03, .4, .8) * .010; k = R.uniform(.04, .13); ring = np.exp(-(np.clip(d - r, 0, 1) / .0025) ** 2 - (np.clip(r - d, 0, 1) / .016) ** 2) * .9 + (d < r) * .22; col = col * (1 - (ring * k)[..., None] * np.array([.8, 1, 1.25])); thin *= 1 - ring * k * .5
    mil = gf(S(1.5, 2.6, noise(.003, .012, .1)), .8, mode='wrap') * S(.5, 1.8, noise(.2, 1.1, .8)); col = col * (1 - .55 * mil[..., None]) + np.array([.045, .046, .036]) * .55 * mil[..., None]; thin *= 1 - .4 * mil; dirt = S(.5, 2.4, noise(.08, 1.0, .6)); col = col * (1 - .28 * dirt[..., None]) + np.array([.13, .105, .072]) * .28 * dirt[..., None]; thin *= 1 - .22 * dirt
    H, thin, col = H.T, thin.T, col.transpose(1, 0, 2); n = normal(H, px); out('canvas2', col, n, np.clip(thin * .72, 0, 1)); look('canvas2', col, n)   # turned: the seams run down, on the door as well
if 'wood' in do:   # one deal board, 1.2 by .3 m, its grain along it: weathered, handled, a few knots. Tinted, it is poles, crates and chessmen
    h, w = 1024, 2048; mw, mh = 1.2, .30; R, noise = field(h, w, mh, mw, 64); y, x = np.mgrid[0:h, 0:w].astype(np.float32); x = x / w * mw; y = y / h * mh; pr = lambda d, m: (d + m / 2) % m - m / 2; v = .0075 * noise(.05, .6, 1, 4, .8) + .0008 * noise(.02, .2, .8, 5, .8); knot = np.zeros((h, w), np.float32); c = np.zeros((h, w), np.float32)
    for i in range(7): kx, ky, kr = R.random() * mw, R.random() * mh, R.uniform(.004, .010); dx, dy = pr(x - kx, mw), pr(y - ky, mh); q = np.hypot(dx * .55, dy); c += np.tanh(dy / kr * 1.5) * kr * 1.5 * np.exp(-(q / (kr * 2.6)) ** 2); knot = np.maximum(knot, 1 - S(kr * .55, kr * .95, np.hypot(dx * .8, dy) + .0012 * noise(.004, .02, .5)))
    f = (y + v + c); ring = .5 + .5 * np.sin(2 * pi * f / .0075 + 2.2 * np.sin(2 * pi * f / .06) + .8 * noise(.03, .3, .6, 4, .6)); ring = ring ** 2.2; fib = noise(.0006, .008, .1, 28, 1); crack = S(1.9, 2.8, noise(.0010, .02, .3, 22, 1)) * S(0, 1.5, noise(.05, .6, .7)); H = -ring * .00016 + fib * .00005 - crack * .0007 - knot * .0002; col = np.array([.415, .315, .200], np.float32) * (1 - .30 * ring + .07 * fib + .06 * noise(.04, .6, .8))[..., None]; g = np.clip(.42 + .20 * noise(.03, .5, .7, 2.5, 1), 0, .8)[..., None]; col = col * (1 - g) + np.array([.27, .245, .205]) * (1 - .2 * ring[..., None]) * g; k3 = knot[..., None]; col = col * (1 - .75 * k3) + np.array([.105, .062, .034]) * .75 * k3; col *= (1 - .75 * crack)[..., None]; st = S(.9, 2.4, noise(.01, .15, .6))[..., None]; col = col * (1 - .35 * st) + np.array([.11, .085, .06]) * .35 * st; n = normal(H, w / mw); out('wood', np.clip(col, .01, 1), n); look('wood', col, n, 2.4)
