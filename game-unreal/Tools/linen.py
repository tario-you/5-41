# /// script
# dependencies = ["numpy","scipy","pillow"]
# ///
# linen.py OUTDIR : what the richest man there is sleeps under, drawn from numbers and seamless: silk damask (ogees, a pomegranate in each, gold on ivory) and plain white linen. One picture is one metre of cloth. _c colour, _n normal, _m shade, roughness, metal
import sys, os, numpy as np; from scipy.ndimage import gaussian_filter as gf, distance_transform_edt as edt; from PIL import Image
O = sys.argv[1]; os.makedirs(O, exist_ok=True); N = 2048; pi = np.pi; Y, X = np.mgrid[0:N, 0:N] / N
def soft(size, seed, o=4):   # clouds that join up at the edges
    s = 0; a = 1.; r = np.random.default_rng(seed); t = 0
    for k in range(o): q = gf(r.normal(size=(N // 4, N // 4)), size * N / 4 / 2 ** k, mode='wrap'); s = s + a * q / q.std(); t += a * a; a *= .55
    s = np.asarray(Image.fromarray((s / t ** .5).astype(np.float32)).resize((N, N), Image.BICUBIC)); return s
def out(name, col, h, rough, ao, metal, px):   # h in millimetres; px: how many millimetres one dot is
    g0 = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) / (2 * px); g1 = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) / (2 * px); n = np.stack([-g0, -g1, np.ones_like(h)], -1); n /= np.linalg.norm(n, axis=-1, keepdims=True); save = lambda a, k: Image.fromarray((np.clip(a, 0, 1) * 255 + .5).astype(np.uint8)).save(f'{O}/{name}_{k}.png')
    save(np.clip(col, 0, 1) ** (1 / 2.2), 'c'); save(n * .5 + .5, 'n'); save(np.stack([ao, rough, metal], -1), 'm'); print(name, 'colour', col.mean((0, 1)).round(2), 'rough', round(float(rough.mean()), 2), flush=True)
mm = 1000 / N
# ---- the damask. A half-drop repeat, 250 across and 500 along
def figure():
    u = (X * 4) % 1; v = (Y * 2) % 1; F = np.zeros((N, N)); E = np.zeros((N, N))
    for du, dv in ((0, 0), (.5, .5), (-.5, .5), (.5, -.5), (-.5, -.5), (1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (-1, -1), (1, -1), (-1, 1)):
        x = np.abs(u - .5 - du) * 250; y = (v - .5 - dv) * 500   # millimetres from the heart of one motif, y towards the foot; both halves alike
        # the ogee round it, two stems with a wave between them
        w = 118 * np.cos(np.clip(y / 250, -1, 1) * pi / 2) ** .92; d = np.abs(x - w) / np.sqrt(1 + (185 / 250) ** 2 * np.sin(np.clip(y / 250, -1, 1) * pi / 2) ** 2); on = np.abs(y) < 250; F = np.maximum(F, on * (d < 3.4)); F = np.maximum(F, on * (np.abs(d - 7.6) < 1.1))
        for k in range(-5, 6):   # leaves on the stems
            yy = k * 41. + 14; wx = 118 * np.cos(yy / 250 * pi / 2) ** .92 if abs(yy) < 248 else 0; sl = -np.sign(yy) * .9 * min(1, abs(yy) / 160)
            for sd in (-1, 1): ang = np.arctan2(-1, sd * .75) + sl * .35; q0, q1 = x - wx, y - yy; a = q0 * np.cos(ang) + q1 * np.sin(ang); b = -q0 * np.sin(ang) + q1 * np.cos(ang); t = np.clip(a / 27, 0, 1); lf = (a > 0) & (a < 27) & (np.abs(b) < 6.8 * np.sin(pi * t ** .75)); F = np.maximum(F, lf & (np.abs(b) > .55))
        # the pomegranate: a body with seeds in a net, a crown, a collar of leaves
        r = np.hypot(x / 34, (y + 6) / 43); body = r < 1; core = np.hypot(x / 21, (y + 2) / 29); net = (np.abs(((x + y * .8) / 7.4) % 1 - .5) < .36) & (np.abs(((x - y * .8) / 7.4) % 1 - .5) < .36); F = np.maximum(F, body & (core > 1.10)); F = np.maximum(F, (core < 1) & net); F = np.where(body & (core >= 1) & (core <= 1.10), 0, F)
        for an, L, wd, y0 in ((0, 38, 7, -44), (.42, 34, 7, -42), (.80, 27, 6, -38)): q0, q1 = x, -(y - y0); a = q0 * np.sin(an) + q1 * np.cos(an); b = q0 * np.cos(an) - q1 * np.sin(an); t = np.clip(a / L, 0, 1); F = np.maximum(F, (a > 2) & (a < L) & (np.abs(b) < wd * np.sin(pi * t ** .6)) & (np.abs(b) > .6))
        for an, L, wd, x0, y0 in ((2.15, 62, 13, 10, 34), (1.62, 60, 12, 26, 14), (1.05, 54, 11, 28, -14), (2.75, 60, 11, 3, 40), (.55, 44, 8, 20, -36)):
            q0, q1 = x - x0, -(y - y0); a = q0 * np.sin(an) + q1 * np.cos(an); b = q0 * np.cos(an) - q1 * np.sin(an) + .0065 * a * a * np.sign(1.6 - an); t = np.clip(a / L, 0, 1); edge = wd * np.sin(pi * t ** .7) * (1 + .16 * np.sin(a / 2.6)); leaf = (a > 0) & (a < L) & (np.abs(b) < edge); vein = (np.abs(b) < .8) | (np.abs(((a - np.abs(b) * 1.1) / 7.5) % 1 - .5) > .43); F = np.maximum(F, leaf & ~vein)
        F = np.maximum(F, (x < 1.8) & (y > 40) & (y < 205)); 
        for yy, rr in ((84, 9), (112, 7.4), (136, 6), (156, 4.6), (172, 3.4)): F = np.maximum(F, np.hypot(x - rr * .9, y - yy) < rr * .62)
    return F.astype(np.float64)
F = figure(); f = gf(F, 1.1, mode='wrap'); warp = np.sin(X * N / 4 * 2 * pi) ; weft = np.sin(Y * N / 4 * 2 * pi); sat = np.sin((X * N / 6 + Y * N / 2.4) * 2 * pi); age = soft(.16, 3); slub = gf(np.random.default_rng(5).normal(size=(N, N)), (.8, 26), mode='wrap'); slub /= slub.std()
ivory, gold = np.array([.62, .535, .385]), np.array([.60, .40, .135]); g = gf(F, .8, mode='wrap')[..., None]; col = ivory * (1 - g) + gold * g; col = col * (1 + .045 * age + .035 * slub * (1 - f) + .05 * sat * f)[..., None]; line = np.exp(-(edt(F < .5) / 2.2) ** 2) * (F < .5); col = col * (1 - .32 * line)[..., None]
h = .22 * gf(F, 1.8, mode='wrap') + .018 * (warp * weft) * (1 - f) + .022 * sat * f + .02 * slub * (1 - f) + .10 * soft(.05, 8); out('damask', col, h, np.clip(.50 * (1 - f) + .33 * f + .03 * slub * (1 - f) + .03 * age, .2, .9), 1 - .30 * line, .22 * f, mm)
# ---- the linen: threads of uneven thickness over and under each other, pressed creases that have nearly gone
r = np.random.default_rng(11); M = 512; tx = 1 + .32 * gf(r.normal(size=(M,)), .6, mode='wrap') / .5; ty = 1 + .32 * gf(r.normal(size=(M,)), .6, mode='wrap') / .5; cx = np.abs(np.sin(X * M * pi)) * np.interp(X * M, np.arange(M), tx); cy = np.abs(np.sin(Y * M * pi)) * np.interp(Y * M, np.arange(M), ty); over = ((np.floor(X * M) + np.floor(Y * M)) % 2); th = np.where(over > 0, cx, cy) * .5 + .25 * (cx + cy) * .5
crease = np.exp(-(np.abs((X * 2) % 1 - .5) * 500 / 3.) ** 2) + np.exp(-(np.abs((Y * 2) % 1 - .5) * 500 / 3.) ** 2); wr = soft(.045, 21); wr2 = 1 - np.abs(soft(.030, 22, 3)); wash = soft(.22, 23)
h = .055 * th + .16 * crease + .34 * wr + .16 * np.clip(wr2, 0, 1) ** 3; col = np.array([.715, .680, .600]) * (1 + .030 * wash + .10 * (th - th.mean()) - .03 * crease)[..., None]; out('linen', col, h, np.clip(.80 + .05 * (th - th.mean()) + .02 * wash, 0, 1), np.clip(1 - .25 * (1 - th / th.max()), 0, 1), th * 0, mm)
