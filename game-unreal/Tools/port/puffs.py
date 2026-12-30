# blender -b --factory-startup --python puffs.py -- OUT.png : sixteen different puffs of smoke on one sheet. Red and green say which way the surface faces, blue how thick it is at the edge, alpha how much is there
import bpy, sys, numpy as np
out = sys.argv[sys.argv.index('--') + 1]; N = 256; rng = np.random.default_rng(541); yy, xx = np.mgrid[0:N, 0:N]; u = (xx + .5) / N * 2 - 1; v = (yy + .5) / N * 2 - 1
def noise(f, seed):
    g = np.random.default_rng(seed).random((f + 3, f + 3)); a = (u + 1) / 2 * f; b = (v + 1) / 2 * f; i = a.astype(int); j = b.astype(int); s = a - i; t = b - j; s = s * s * s * (s * (s * 6 - 15) + 10); t = t * t * t * (t * (t * 6 - 15) + 10); return (g[j, i] * (1 - s) + g[j, i + 1] * s) * (1 - t) + (g[j + 1, i] * (1 - s) + g[j + 1, i + 1] * s) * t
sheet = np.zeros((N * 4, N * 4, 4), np.float32)
for c in range(16):
    # a heap of round billows, the way real smoke is built, then broken up
    H = np.zeros((N, N)); D = np.zeros((N, N)); k = 34
    for q in range(k):
        a = rng.random() * 6.28; r = .56 * rng.random() ** .65; s = .15 + .27 * rng.random() * (1 - r * .8); x, y = np.cos(a) * r, np.sin(a) * r; z = rng.random() * .25; w = 1 - ((u - x) ** 2 + (v - y) ** 2) / s ** 2; b = np.sqrt(np.clip(w, 0, None)) * s + z * (w > 0); H = np.maximum(H, b); D = np.maximum(D, np.clip(w * 1.5, 0, 1) ** .8)
    n = sum(noise(f, 1000 * c + f) * a for f, a in ((5, .5), (11, .26), (23, .15), (47, .09))); rr = np.sqrt(u * u + v * v); edge = np.clip((.97 - rr) / .34, 0, 1); edge = edge * edge * (3 - 2 * edge)
    for q in range(3): H = (H + np.roll(H, 1, 0) + np.roll(H, -1, 0) + np.roll(H, 1, 1) + np.roll(H, -1, 1)) / 5; D = (D + np.roll(D, 1, 0) + np.roll(D, -1, 0) + np.roll(D, 1, 1) + np.roll(D, -1, 1)) / 5
    A = np.clip(D * edge * (.35 + 1.5 * n) - .16, 0, 1) ** 1.1; Z = H * .9 + n * .16; gy, gx = np.gradient(Z, 2 / N); m = np.sqrt(gx * gx + gy * gy + 1.1); T = np.clip(A * (.25 + H * 1.5), 0, 1)
    cell = np.dstack([-gx / m * .5 + .5, -gy / m * .5 + .5, T, A]).astype(np.float32); sheet[(c // 4) * N:(c // 4 + 1) * N, (c % 4) * N:(c % 4 + 1) * N] = cell
im = bpy.data.images.new('p', N * 4, N * 4, alpha=True, float_buffer=False); im.colorspace_settings.name = 'Non-Color'; im.alpha_mode = 'CHANNEL_PACKED'; im.pixels.foreach_set(sheet.ravel()); im.filepath_raw = out; im.file_format = 'PNG'; im.save(); print('PUFFS', sheet[..., 3].mean().round(3), sheet[..., 3].max())
# spatter for the ground: big drops, small drops, and the long ones that were moving
N = 512; yy, xx = np.mgrid[0:N, 0:N]; u = (xx + .5) / N * 2 - 1; v = (yy + .5) / N * 2 - 1; S = np.zeros((N * 2, N * 2, 4), np.float32)
for c in range(4):
    F = np.zeros((N, N))
    for q in range(150):
        a = rng.random() * 6.28; r = rng.random() ** (1.7 if q > 22 else 5) * .92; s = (.17 if q < 12 else .02 + .035 * rng.random()) * (1.1 - r); x, y = np.cos(a) * r, np.sin(a) * r; L = 1 + (3.5 * r if q > 22 else .4); dx, dy = u - x, v - y; p = dx * np.cos(a) + dy * np.sin(a); t = -dx * np.sin(a) + dy * np.cos(a); F += np.exp(-((p / (s * L)) ** 2 + (t / s) ** 2) * 1.4)
    n = noise(9, 77 + c) * .5 + noise(31, 99 + c) * .3 + noise(63, 12 + c) * .2; A = np.clip((F * (.6 + .8 * n) - .30) * 3.4, 0, 1); T = np.clip(F * .5 * (.5 + n), 0, 1); gy, gx = np.gradient(np.minimum(F, 1.4), 2 / N); m = np.sqrt(gx ** 2 + gy ** 2 + 60); S[(c // 2) * N:(c // 2 + 1) * N, (c % 2) * N:(c % 2 + 1) * N] = np.dstack([-gx / m * .5 + .5, -gy / m * .5 + .5, T, A])
im = bpy.data.images.new('s', N * 2, N * 2, alpha=True); im.colorspace_settings.name = 'Non-Color'; im.alpha_mode = 'CHANNEL_PACKED'; im.pixels.foreach_set(S.ravel()); im.filepath_raw = out.replace('puffs', 'spatter'); im.file_format = 'PNG'; im.save(); print('SPATTER', S[..., 3].mean().round(3))
