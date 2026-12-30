# blender -b --factory-startup --python dress.py -- OUT [draft] Gant Aske ... : a scan made into somebody. Reads who they are in Art/cast.json and paints it into copies of the scan's own pictures: age (lines, bags, folds, spots), grey, coal, snow, another cloth;
# makes what goes on the head. Draws a picture of the result with the processor alone (OUT/NAME.png, NAME_f.png). "draft": small pictures, nothing kept for Unreal. (12-28, 7:15 AM: no scan is over sixty, and Mrs Aske is 81)
import bpy, sys, os, json, struct, math, time, subprocess, numpy as np
from mathutils import Vector
H = os.path.dirname(os.path.abspath(__file__)); ART = H + '/../../Art/'; FIG = H + '/../../../sleep-of-nations/public/assets/fig/'; ARG = sys.argv[sys.argv.index('--') + 1:]; OUT = ARG[0].rstrip('/') + '/'; os.makedirs(OUT, exist_ok=True); DRAFT = 'draft' in ARG; WHO = json.load(open(ART + 'cast.json')); NAMES = [a for a in ARG[1:] if a != 'draft'] or list(WHO); S = 2048
sm = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1)); lin = lambda c: np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4); srgb = lambda c: np.where(c <= .0031308, c * 12.92, 1.055 * np.maximum(c, 1e-6) ** (1 / 2.4) - .055); mix = lambda a, b, t: a + (b - a) * t; lum = lambda c: c[..., 0] * .3 + c[..., 1] * .6 + c[..., 2] * .1
def pic(f, n=0):   # bottom row first, as Blender and the pictures' own coordinates have it
    a = subprocess.run(['ffmpeg', '-v', 'error', '-i', f, *(['-vf', f'scale={n}:{n}:flags=area'] if n else []), '-f', 'rawvideo', '-pix_fmt', 'rgba', '-'], capture_output=True).stdout; w = int(round((len(a) / 4) ** .5)); return np.frombuffer(a, np.uint8).reshape(w, w, 4)[::-1].astype(np.float32) / 255
def keep(f, a): b = (np.clip(a[::-1], 0, 1) * 255 + .5).astype(np.uint8); subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgba' if a.shape[-1] == 4 else 'rgb24', '-s', f'{a.shape[1]}x{a.shape[0]}', '-i', '-', '-compression_level', '2', f], input=b.tobytes(), check=True)
def noise(P, f, seed, octaves=3):   # smooth, in the room and not in the picture, so that it has no seams
    r = np.random.default_rng(seed); o = np.zeros(P.shape[:-1], np.float32); a = 1.
    for k in range(octaves):
        g = r.random((32, 32, 32)).astype(np.float32); q = P * f * 2 ** k + r.random(3) * 32; i = np.floor(q).astype(int); t = q - i; t = t * t * (3 - 2 * t); v = 0
        for dx in (0, 1):
            for dy in (0, 1):
                for dz in (0, 1): v = v + g[(i[..., 0] + dx) % 32, (i[..., 1] + dy) % 32, (i[..., 2] + dz) % 32] * np.where(dx, t[..., 0], 1 - t[..., 0]) * np.where(dy, t[..., 1], 1 - t[..., 1]) * np.where(dz, t[..., 2], 1 - t[..., 2])
        o += a * v; a *= .5
    return o / (2 - .5 ** (octaves - 1))
def raster(U, A, n):   # every spot of the picture: where on the body it is
    o = np.zeros((n, n, A.shape[-1]), np.float32); hit = np.zeros((n, n), bool)
    for t in range(len(U)):
        p = U[t] * n - .5; x0, y0 = np.maximum(np.floor(p.min(0)).astype(int) - 1, 0); x1, y1 = np.minimum(np.ceil(p.max(0)).astype(int) + 2, n)
        if x1 <= x0 or y1 <= y0: continue
        d = (p[1, 0] - p[0, 0]) * (p[2, 1] - p[0, 1]) - (p[2, 0] - p[0, 0]) * (p[1, 1] - p[0, 1])
        if abs(d) < 1e-9: continue
        X, Y = np.meshgrid(np.arange(x0, x1), np.arange(y0, y1)); b = ((X - p[0, 0]) * (p[2, 1] - p[0, 1]) - (p[2, 0] - p[0, 0]) * (Y - p[0, 1])) / d; c = ((p[1, 0] - p[0, 0]) * (Y - p[0, 1]) - (X - p[0, 0]) * (p[1, 1] - p[0, 1])) / d; e = 1.5 / max(1, abs(d) ** .5); m = (b >= -e) & (c >= -e) & (b + c <= 1 + e); inn = (b >= 0) & (c >= 0) & (b + c <= 1); m &= inn | ~hit[y0:y1, x0:x1]
        if m.any(): b, c = b[m][:, None], c[m][:, None]; o[y0:y1, x0:x1][m] = A[t, 0] * (1 - b - c) + A[t, 1] * b + A[t, 2] * c; hit[y0:y1, x0:x1] |= inn & m
    return o, hit | (np.abs(o).sum(-1) > 0)
# ---- the lines of a face, in units of half the distance between the eyes: x out from the nose, z up from the eyes; how wide and deep in millimetres
def lines(r):
    L = []; j = lambda s: r.normal(0, s)
    for k, z in enumerate((1.02, 1.36, 1.72, 2.08)): c = j(.05); L.append(([(x, z + .10 * math.cos(x * 1.5 + c) + j(.010)) for x in np.linspace(-1.55 + abs(j(.2)), 1.55 - abs(j(.2)), 14)], 1.7, .46 - .05 * k))
    for s in (-1, 1):
        L.append(([(s * (.20 + j(.02)), .28), (s * .24, .62), (s * (.18 + j(.03)), 1.0)], 1.4, .60))
        for a in (.62, .30, .02, -.28, -.58): n = .62 + r.random() * .5; L.append(([(s * (1.62 + q * n * math.cos(a)), -.06 + .28 * a + q * n * math.sin(a) - .12 * q * q) for q in np.linspace(0, 1, 6)], 1.1, .46))
        L.append(([(s * (.98 + .80 * math.cos(q)), -.10 + .60 * math.sin(q)) for q in np.linspace(math.pi * 1.08, math.pi * 1.92, 11)], 1.5, .55)); L.append(([(s * (1.0 + 1.0 * math.cos(q)), -.16 + .92 * math.sin(q)) for q in np.linspace(math.pi * 1.10, math.pi * 1.80, 11)], 1.8, .42))
        L.append(([(s * .50, -1.02), (s * .72, -1.30), (s * .98, -1.70), (s * 1.12, -2.12), (s * 1.12, -2.50)], 2.4, 1.25)); L.append(([(s * .90, -2.12), (s * 1.00, -2.42), (s * .98, -2.86)], 2.0, .85))
        L.append(([(s * 1.45, -1.05), (s * 1.62, -1.55), (s * 1.60, -2.15)], 2.2, .50)); L.append(([(s * 1.85, -.75), (s * 2.0, -1.4), (s * 1.95, -2.0)], 1.8, .38))
        L.append(([(s * .62, -.62), (s * .30, -.30), (s * .10, .10)], 1.0, .22))
    for x in np.linspace(-.72, .72, 11): L.append(([(x + j(.02), -1.62 - .05 * abs(x)), (x * .94 + j(.02), -1.93)], .8, .34)); L.append(([(x * .9 + j(.02), -2.38), (x * .96, -2.62)], .8, .22))
    L.append(([(x, -2.86 - .10 * math.cos(x * 2.2)) for x in np.linspace(-.6, .6, 8)], 2.0, .55))
    for k, z in enumerate((-4.35, -4.95, -5.55)): L.append(([(x, z + .16 * math.cos(x * 1.1) + j(.03)) for x in np.linspace(-1.5, 1.5, 12)], 2.6, .34))
    for s in (-1, 1): L.append(([(s * .55, -4.0), (s * .50, -5.0), (s * .38, -6.0)], 4.0, .26))
    return L
def near(X, Z, pts):   # how far to that line, and how far along it
    best = np.full(X.shape, 9e9, np.float32); al = np.zeros(X.shape, np.float32); n = len(pts) - 1
    for i in range(n): (x0, z0), (x1, z1) = pts[i], pts[i + 1]; dx, dz = x1 - x0, z1 - z0; t = np.clip(((X - x0) * dx + (Z - z0) * dz) / (dx * dx + dz * dz + 1e-9), 0, 1); d = np.hypot(X - x0 - t * dx, Z - z0 - t * dz); m = d < best; best[m] = d[m]; al[m] = ((i + t) / n)[m]
    return best, al
# ---- what goes over it
def scan(name):
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.fbx(filepath=f'{ART}people/{name}.fbx', use_anim=False); o = next(q for q in bpy.data.objects if q.type == 'MESH'); a = next(q for q in bpy.data.objects if q.type == 'ARMATURE'); me = o.data
    if me.shape_keys: o.shape_key_clear()
    n = len(me.vertices); V = np.empty(n * 3, np.float32); me.vertices.foreach_get('co', V); M = np.array(o.matrix_world); V = V.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3]; me.calc_loop_triangles(); T = np.array([t.vertices for t in me.loop_triangles]); Li = np.array([t.loops for t in me.loop_triangles]); mt = np.array([t.material_index for t in me.loop_triangles]); uv = np.empty(len(me.loops) * 2, np.float32); me.uv_layers[0].data.foreach_get('uv', uv); uv = uv.reshape(-1, 2)[Li]; slot = [m.name.split('.')[0] for m in me.materials]
    N = np.zeros_like(V); g = np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]]); [np.add.at(N, T[:, c], g) for c in range(3)]; N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-12); bone = {b.name.replace('Bip01 ', ''): np.array(a.matrix_world @ b.head_local) for b in a.data.bones}; return o, V, N, T, uv, np.array([slot[i] == 'hair' for i in mt]), bone
def acc(name): b = open(f'{FIG}acc_{name}1.bin', 'rb').read(); n, ni = np.frombuffer(b, np.uint32, 2); P = np.frombuffer(b, np.float32, int(3 * n), 8).reshape(-1, 3); I = np.frombuffer(b, np.uint32, int(ni), 8 + int(20 * n)).reshape(-1, 3).astype(int); return np.stack([P[:, 0], -P[:, 2], P[:, 1]], 1), I
def fit(P, V):   # a hat was made for a middling head: as wide and as deep as this one, and down onto it
    rim = P[:, 2] < P[:, 2].min() + .02; h = V[(V[:, 2] > P[:, 2].min() - .004) & (V[:, 2] < P[:, 2].min() + .03)]; c = (h.max(0) + h.min(0)) / 2; q = P[rim & (P[:, 1] > -.09)]; w = np.ptp(h[:, 0]) + .010; w0 = np.ptp(q[:, 0]); P = P.copy(); k = np.clip(w / (w0 - .012), .92, 1.10); P[:, 0] = P[:, 0] * k + c[0]; P[:, 1] = P[:, 1] * k + (c[1] - .008) * .6; return P
def sheet(nx, ny, wrap): I = [];  [I.extend([(i * nx + j, i * nx + (j + 1) % nx, (i + 1) * nx + (j + 1) % nx), (i * nx + j, (i + 1) * nx + (j + 1) % nx, (i + 1) * nx + j)]) for i in range(ny - 1) for j in range(nx if wrap else nx - 1)]; return np.array(I)
def kerchief(V, seed):   # over the hair, round the face, tied under the chin, and down the neck behind
    r = np.random.default_rng(seed); C = np.array([0, .005, 1.635]); D = V[V[:, 2] > 1.44] - C; R = np.linalg.norm(D, axis=1); D = D / R[:, None]; R = np.minimum(R, .128); NT, NS = 120, 64; t = np.arange(NT) / NT * 2 * np.pi; up = np.cos(t); ed = np.stack([np.sin(t) * .80, -np.ones(NT), np.where(up > 0, up * .98, up * 1.02)], 1); ed /= np.linalg.norm(ed, axis=1, keepdims=True); bk = np.array([0, .86, -.50]); P = np.zeros((NS, NT, 3)); u = np.linspace(0, 1, NS) ** .92
    for i in range(NS):
        d = ed * (1 - u[i]) + bk * u[i] * 1.25; d /= np.linalg.norm(d, axis=1, keepdims=True); c = d @ D.T; w = c > math.cos(.085); q = np.where(w, R[None], 0).max(1); q[q < .05] = .08; low = d[:, 2] < -.30; q = np.where(low, np.minimum(q, .112), q); q = np.maximum(q, sm(.50, .85, d[:, 1]) * sm(-.10, -.45, d[:, 2]) * .185); P[i] = d; P[i] *= q[:, None]
    q = np.linalg.norm(P, axis=2); d = P / q[..., None]; o = q.copy()
    for _ in range(14): b = (np.roll(q, 1, 1) + np.roll(q, -1, 1)) / 2; b[1:-1] = (b[1:-1] + (q[:-2] + q[2:]) / 2) / 2; q = np.maximum(b, o - .0015)
    a = t[None]; s = u[:, None]; fold = .0032 * np.sin(a * 9 + 6 * s + r.uniform(0, 6)) * sm(.05, .5, s) + .0045 * np.sin(a * 4 - 5 * s + r.uniform(0, 6)) * sm(.1, .6, s) + .002 * np.sin(a * 17 + 9 * s); q = q + .0075 + fold + .003 * np.exp(-(s / .03) ** 2); P = C + d * q[..., None]; I = [sheet(NT, NS, True)]; Q = [P.reshape(-1, 3)]; n = NT * NS
    ch = P[0, NT // 2] + np.array([0, -.002, -.004]); A, B = np.meshgrid(np.arange(20) / 20 * 2 * np.pi, np.linspace(0, np.pi, 12)); w = np.sin(B); X = np.stack([ch[0] + .015 * w * np.cos(A) * (1 + .16 * np.sin(4 * A + 1)), ch[1] + .010 * w * np.sin(A), ch[2] + .010 * np.cos(B) * (1 + .1 * np.cos(3 * A))], -1); Q.append(X.reshape(-1, 3)); I.append(sheet(20, 12, True) + n); n += 240
    for g, ln, tw in ((1, .075, .5), (-1, .062, -.4)):   # two corners of it, thin, each lying its own way
        u, v = np.meshgrid(np.linspace(-1, 1, 9), np.linspace(0, 1, 14)); wd = .008 + .020 * v * (1 - v ** 3); X = np.stack([ch[0] + g * (.006 + .034 * v) + u * wd * math.cos(tw), ch[1] - .004 - .010 * np.sin(v * 3) - .003 * np.cos(u * 4 + v * 3) + u * wd * math.sin(tw) * .4, ch[2] - .004 - ln * v - .006 * u * g], -1); q_ = sheet(9, 14, False); Q.append(X.reshape(-1, 3)); I.append(q_ + n); n += 126
    return np.concatenate(Q), np.concatenate(I)
def muffler(V, seed):   # twice round the neck
    r = np.random.default_rng(seed); Q = V[(V[:, 2] > 1.42) & (V[:, 2] < 1.56) & (np.hypot(V[:, 0], V[:, 1] - .02) < .14)]; NA, NH = 96, 28; th = np.arange(NA) / NA * 2 * np.pi; Y = np.linspace(1.435, 1.548, NH); c = np.array([0, .018]); a = np.arctan2(Q[:, 0], -(Q[:, 1] - c[1])); d = np.hypot(Q[:, 0], Q[:, 1] - c[1]); R = np.zeros((NH, NA))
    for j in range(NA): m = np.abs((a - th[j] + np.pi) % (2 * np.pi) - np.pi) < .2; qz, qd = Q[m][:, 2], d[m]; R[:, j] = [qd[np.abs(qz - y) < .02].max() if (np.abs(qz - y) < .02).any() else .07 for y in Y]
    R = np.clip(R, .058, .098)
    for _ in range(12): R[:, :] = np.maximum(R * .995, (np.roll(R, 1, 1) + np.roll(R, -1, 1) + 2 * R) / 4)
    u = np.linspace(0, 1, NH)[:, None]; coil = np.abs(np.sin(u * np.pi * 2 + .35 * np.sin(th[None] + .8))) ** .55; R = R + .006 + .021 * coil + .0028 * np.sin(th[None] * 7 + u * 5 + r.uniform(0, 6)) + .0016 * np.sin(th[None] * 13 - u * 9); Z = Y[:, None] + .012 * np.cos(th)[None] * -1 + .006 * np.sin(2 * th + 1)[None]; P = np.stack([c[0] + R * np.sin(th)[None], c[1] - R * np.cos(th)[None], np.broadcast_to(Z, R.shape)], -1).reshape(-1, 3); return P, sheet(NA, NH, True)
def tube(C, r, n=10, flat=1.):   # a wire along these points
    C = np.asarray(C, float); T = np.gradient(C, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); A = np.cross(T, [0, 0, 1.]); w = np.linalg.norm(A, axis=1) < .1; A[w] = np.cross(T[w], [0, 1., 0]); A /= np.linalg.norm(A, axis=1, keepdims=True); B_ = np.cross(T, A); a = np.arange(n) / n * 2 * np.pi; P = C[:, None] + r * (A[:, None] * np.cos(a)[None, :, None] + flat * B_[:, None] * np.sin(a)[None, :, None]); return P.reshape(-1, 3), sheet(n, len(C), True)
def join(L): o = 0; P = []; I = []; [(P.append(p), I.append(i + sum(len(q) for q in P[:-1]))) for p, i in L]; return np.concatenate(P), np.concatenate(I)
def disc(c, ax, r, h, n=24): ax = np.asarray(ax, float) / np.linalg.norm(ax); c = np.asarray(c, float); a = np.cross(ax, [0, 0, 1.]); a /= np.linalg.norm(a); b = np.cross(ax, a); t = np.arange(n) / n * 2 * np.pi; R = a[None] * np.cos(t)[:, None] + b[None] * np.sin(t)[:, None]; P = np.concatenate([c + ax * z + R * q for z, q in ((0, 1e-4), (0, r * .92), (h * .3, r), (h, r), (h * 1.05, r * .8), (h * 1.05, 1e-4))]); return P, sheet(n, 6, True)
def glasses(B, V):   # round wire ones, on the nose and over the ears
    e = B['LEye']; r = .0205; y = min(B['MNose'][1] + .012, V[(np.abs(V[:, 0]) < .012) & (np.abs(V[:, 2] - e[2]) < .008)][:, 1].min()) - .004; L = []; t = np.linspace(0, 2 * np.pi, 40); q = V[(np.abs(V[:, 2] - e[2]) < .012) & (np.abs(V[:, 1] + .01) < .025)]; far = min(.082, np.abs(q[:, 0]).max() + .002) if len(q) else .076
    for s in (-1, 1): L.append(tube(np.stack([s * (e[0] + .002) + r * np.cos(t), np.full(40, y) + .010 * (np.cos(t) * s > .5) * 0, e[2] - .004 + r * np.sin(t)], 1), .00085, 6)); q = np.linspace(0, 1, 16); L.append(tube(np.stack([s * (e[0] + .002 + r + (far - e[0] - .002 - r) * np.minimum(1, q * 2.2) ** .7), y + q * (.012 - y), e[2] + .002 - .012 * np.maximum(0, q - .86) * 8], 1), .0008, 6))
    q = np.linspace(-1, 1, 12); L.append(tube(np.stack([q * (e[0] + .002 - r), np.full(12, y - .002), e[2] + .002 + .004 * (1 - q * q)], 1), .0009, 6)); return join(L)
def headset(V):   # the band over the hair, one ear covered, and the horn she talks into
    a = np.linspace(-.08, np.pi + .08, 40); H_ = V[V[:, 2] > 1.55]; band = []
    for t in a: d = np.array([np.cos(t), 0, np.sin(t)]); Q = H_ - [0, .005, 1.635]; c = (Q @ d) / np.linalg.norm(Q, axis=1); band.append([0, .005, 1.635] + d * (min(.150, np.linalg.norm(Q, axis=1)[c > .985].max(initial=.09)) + .004))
    band = np.array(band); band[1:-1] = (band[:-2] + band[2:] + 2 * band[1:-1]) / 4; ear = band[0]; L = [tube(band, .0022, 8, 3.2), disc(ear - [.004, 0, .004], (1, 0, 0), .030, .020), disc(band[-1] - [-.004, 0, .004], (-1, 0, 0), .014, .008)]; q = np.linspace(0, 1, 18)[:, None]; m = np.array([.030, -.150, 1.548]); L.append(tube(ear * (1 - q) ** 2 + 2 * q * (1 - q) * np.array([.105, -.09, 1.545]) + m * q * q, .0022, 8)); L.append(disc(m, (.25, 1, .25), .016, .022)); return join(L)
def skirt(V, seed):   # from the waist to the ankles, gathered
    r = np.random.default_rng(seed); NA, NH = 144, 40; th = np.arange(NA) / NA * 2 * np.pi; z = np.linspace(1.03, .10, NH); Q = V[(V[:, 2] > .1) & (V[:, 2] < 1.06) & (np.abs(V[:, 0]) < .30)]; R = np.zeros((NH, NA)); c = Q[(Q[:, 2] > .95)][:, 1].mean(); a = np.arctan2(Q[:, 0], -(Q[:, 1] - c)); d = np.hypot(Q[:, 0], Q[:, 1] - c)
    for i in range(NH): b = np.abs(Q[:, 2] - z[i]) < .03; R[i] = [d[b & (np.abs((a - t + np.pi) % (2 * np.pi) - np.pi) < .3)].max(initial=.09) for t in th]
    for i in range(1, NH): R[i] = np.maximum(R[i], R[i - 1] + (.0042 if i < 14 else .0022))
    for _ in range(30): R = np.maximum(R * .998, (np.roll(R, 1, 1) + np.roll(R, -1, 1) + 2 * R) / 4)
    u = np.linspace(0, 1, NH)[:, None]; t = th[None]; R = R + .003 + .007 * np.minimum(1, u * 6) + u ** .8 * (.011 * np.sin(t * 13 + 1.5 * np.sin(t * 2 + 1)) + .007 * np.sin(t * 21 + 2 * u + r.uniform(0, 6)) + .008 * np.sin(t * 5 + r.uniform(0, 6))); return np.stack([R * np.sin(t), c - R * np.cos(t), np.broadcast_to(z[:, None], R.shape)], -1).reshape(-1, 3), sheet(NA, NH, True)
def mesh(name, P, I, mat, thick=0):
    me = bpy.data.meshes.new(name); me.from_pydata((P).tolist(), [], I.tolist()); u = me.uv_layers.new(name='uv'); n = np.zeros_like(P); g = np.cross(P[I[:, 1]] - P[I[:, 0]], P[I[:, 2]] - P[I[:, 0]]); [np.add.at(n, I[:, c], g) for c in range(3)]; ax = np.abs(g).argmax(1); q = P[I]; W = np.stack([np.where(ax[:, None] == 0, q[..., 1], q[..., 0]), np.where(ax[:, None] == 2, q[..., 1], q[..., 2])], -1) * 4; u.data.foreach_set('uv', W.reshape(-1).astype(np.float32)); me.polygons.foreach_set('use_smooth', np.ones(len(I), bool)); me.materials.append(mat); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o)
    if thick: m = o.modifiers.new('t', 'SOLIDIFY'); m.thickness = thick; m.offset = -1
    return o
def paint(name, k):
    t0 = time.time(); r = np.random.default_rng(k.get('seed', 1)); body = k['body']; o, V, N, T, uv, hairy, B = scan(body); f = lambda q: next(p for p in (f'{ART}people/{body}_{q}2.png', f'{ART}people/{body}_{q}.png') if os.path.exists(p)); n0 = S if DRAFT else 4096
    c4, K4, n4 = pic(f('colour'), n0 if DRAFT else 0), pic(f('mask'), S), pic(f('normal'), n0 if DRAFT else 0); c = lin(pic(f('colour'), S)[..., :3]); alpha = c4[..., 3]; F, hit = raster(uv[~hairy], np.concatenate([V[T[~hairy]], N[T[~hairy]]], -1), S); P, Nn = F[..., :3], F[..., 3:]; Nn = Nn / np.maximum(np.linalg.norm(Nn, axis=-1, keepdims=True), 1e-6); _, hh = raster(uv[hairy], V[T[hairy]], S) if hairy.any() else (0, np.zeros((S, S), bool))
    if k.get('kerchief'): alpha = np.where((np.repeat(np.repeat(hh & ~hit, alpha.shape[0] // S, 0), alpha.shape[0] // S, 1)), 0, alpha)   # what is under it stays under it
    hh &= ~hit; cloth = K4[..., 0]; skin = np.clip(K4[..., 2] * 1.2, 0, 1) * (1 - cloth); head = hit & (np.arange(S)[None] / S > .5); L = lum(c); painted = head & (cloth < .5) & (skin < .4) & (P[..., 2] > 1.50) & (np.abs(P).sum(-1) > 0); teeth = head & (P[..., 1] > B['MNose'][1] + .015) & (np.abs(P[..., 0]) < .03) & (P[..., 2] < B['MUpperLip'][2] + .012) & (P[..., 2] > 1.52) & (Nn[..., 1] > -.2)
    ball = K4[..., :3].sum(-1) < .25; ball &= head; painted &= ~ball & ~teeth; e = (B['LEye'][0] - B['REye'][0]) / 2; ez = (B['LEye'][2] + B['REye'][2]) / 2; X, Z = P[..., 0] / e, (P[..., 2] - ez) / e; front = sm(.02, .45, -Nn[..., 1]); face = head & (skin > .3) & ~ball & ~teeth; mul = np.ones((S, S, 3), np.float32); add = np.zeros((S, S, 3), np.float32); h = np.zeros((S, S), np.float32); age = k.get('age', 0); hand = hit & ~head & (skin > .4)
    toward = lambda col, a: (mul.__imul__(1 - a[..., None]), add.__imul__(1 - a[..., None]), add.__iadd__(np.asarray(col, np.float32) * a[..., None] if np.ndim(col) == 1 else col * a[..., None]))
    if age:
        m = face; x, z, fr = X[m], Z[m], front[m]; g = np.zeros(x.shape, np.float32); dark = np.zeros(x.shape, np.float32); wob = (noise(P[m], 110, 7, 2) - .5) * .12; mm = 1 / (e * 1000)
        for pts, w, d in lines(r):
            q, al = near(x + wob * .6, z + wob, pts); w = w * mm * (.75 + .25 * age); lo = q < w * 5; s = q / w; tp = np.sin(np.pi * np.clip(al, .04, .96)) ** .5; gv = np.exp(-s * s) * lo * tp; g += (-gv + .42 * np.exp(-((s - 2.1) / 1.2) ** 2) * lo * tp) * d * .001 * fr; dark = np.maximum(dark, gv * min(1, d / .7) * fr)
        for sd in (-1, 1):   # what has come down: under the eyes, beside the mouth, along the jaw; and what has gone in
            xs = x * sd; bag = np.exp(-(((xs - .95) / .62) ** 2 + ((z + .52) / .26) ** 2) * 1.6); jowl = np.exp(-(((xs - 1.42) / .50) ** 2 + ((z + 2.95) / .50) ** 2) * 1.3); hollow = np.exp(-(((xs - 1.75) / .42) ** 2 + ((z + 1.55) / .70) ** 2)); temple = np.exp(-(((xs - 2.25) / .45) ** 2 + ((z - .75) / .65) ** 2)); lid = np.exp(-(((xs - 1.1) / .75) ** 2 + ((z - .42) / .20) ** 2)); g += (.0011 * bag + .0016 * jowl - .0016 * hollow - .0013 * temple + .0009 * lid) * fr; dark = np.maximum(dark, .20 * bag * (z < -.45) + .22 * hollow + .16 * temple)
        cr = noise(P[m] * [1, 1, .55], 420, 11, 2) - .5; g += cr * .00030; h[m] = g * age ** .9; a = (dark * .62 * age)[..., None]; mul[m] *= 1 - a * np.array([.80, 1.0, 1.04]); o_ = mul[m] * c[m]; l = lum(o_)[..., None]; pale = mix(o_, l * np.array([1.16, .97, .82]), .42 * age); blot = (noise(P[m], 55, 13, 3) - .5)[..., None]; pale *= 1 + blot * np.array([.16, .34, .36]) * age; red = (np.exp(-((x / .55) ** 2 + ((z + .95) / .50) ** 2)) * .8 + np.exp(-(((np.abs(x) - 1.35) / .55) ** 2 + ((z + .85) / .42) ** 2)) * .55)[..., None]; pale *= 1 + red * age * np.array([.10, -.12, -.10]); mul[m] = pale / np.maximum(c[m], 1e-4)
        lip = m & (np.abs(X) < 1.0) & (np.abs(Z + 2.16) < .36); q = c[lip]; t = np.clip((q[:, 0] / np.maximum(q[:, 1], 1e-4) - 2.1) / 1.2, 0, 1)[:, None] * .75 * age; tone = np.median(c[m & (np.abs(X) < 1.2) & (Z < -2.7) & (Z > -3.2)], 0); mul[lip] = mix(mul[lip], tone * .92 / np.maximum(q, 1e-4), t)
        sp = np.concatenate([P[m][r.integers(0, m.sum(), int(70 * age))], P[hand][r.integers(0, max(1, hand.sum()), int(60 * age))] if hand.any() else np.zeros((0, 3))]); both = m | hand; Q = P[both]; dm = np.zeros(len(Q), np.float32)
        for q in sp: s0 = r.uniform(.0012, .0036); dd = np.linalg.norm((Q - q) * [1, 1, r.uniform(.7, 1.3)], axis=1); dm = np.maximum(dm, sm(1.25, .7, dd / s0) * r.uniform(.25, .75))
        mul[both] *= 1 - dm[:, None] * np.array([.34, .48, .56])
        if hand.any(): v = np.abs(noise(P[hand] * [1, 1, .6], 70, 19, 2) - .5); ve = np.exp(-(v / .020) ** 2); h[hand] += (ve * .0007 + (noise(P[hand], 500, 23, 2) - .5) * .0005) * age; mul[hand] *= 1 - (ve * .20 * age)[..., None] * np.array([1.0, .75, .45]); mul[hand] *= mix(1, .90, age)
    if k.get('grey'):
        gr = k['grey']; strand = lambda q: np.clip(q / max(1e-3, np.median(q)), .35, 2.2)[..., None] ** .75
        for reg, base in ((painted, .30), (hh, .36)):
            if reg.sum() > 50: toward(np.zeros((S, S, 3), np.float32), np.zeros((S, S), np.float32)); w = strand(L[reg]) * base * np.array([1.0, .97, .91]); a = gr * sm(1.9, 1.1, L[reg] / max(1e-3, np.median(L[face])))  * np.clip(.55 + 1.1 * noise(P[reg] if reg is painted else np.stack([*np.nonzero(reg), np.zeros(reg.sum())], -1) / 700., 30, 29, 2), 0, 1); mul[reg] = mix(mul[reg], w / np.maximum(c[reg], 1e-4), a[..., None])
        brow = face & (Z > .22) & (Z < .86) & (np.abs(X) > .25) & (np.abs(X) < 1.95); t = np.clip(1 - L[brow] / (np.median(L[face]) * .72), 0, 1)[:, None]; mul[brow] = mix(mul[brow], np.array([.34, .32, .29]) / np.maximum(c[brow], 1e-4), np.clip(t * 2.2, 0, 1) * gr)
    if k.get('hairdark'): z_ = hh | painted; mul[z_] *= k['hairdark']
    for key, zone in (('top', P[..., 2] >= k.get('waist', .98)), ('legs', P[..., 2] < k.get('waist', .98))):
        if key in k: z_ = hit & ~head & (cloth > .5) & zone if key == 'legs' else hit & (cloth > .5) & zone; med = max(.006, np.median(L[z_])) if z_.any() else 1; gold = (c[z_][:, 0] > c[z_][:, 2] * 1.9) & (L[z_] > med * 3); mul[z_] = np.where(gold[:, None], 1, (np.array(k[key]) * np.clip(L[z_] / med, .25, 2.6)[:, None]) / np.maximum(c[z_], 1e-4))
    if k.get('shirt'): z_ = hit & (cloth > .3) & (P[..., 2] > k.get('shirt_z', 1.14)) & (P[..., 2] < 1.53) & (Nn[..., 1] < -.2) & (np.abs(P[..., 0]) < np.clip((P[..., 2] - k.get('shirt_z', 1.14)) * .22 + .006, 0, .062)); med = max(.006, np.median(L[z_])); mul[z_] = (np.array(k['shirt']) * np.clip(L[z_] / med, .45, 1.6)[:, None]) / np.maximum(c[z_], 1e-4)
    if k.get('hairpaint') and hairy.any():   # the scalp under loose hair is the hair's own colour, or it shows through at the parting
        dk = np.median(c[painted], 0) if painted.sum() > 500 else np.median(c[hh], 0); up_ = head & (P[..., 2] > ez + 2.0 * e) & (Nn[..., 2] > .05) & (P[..., 1] > B['MNose'][1] + .035); mul[up_] = (dk * (.8 + .4 * noise(P[up_], 300, 31, 2))[:, None]) / np.maximum(c[up_], 1e-4)
    if k.get('cold'): cd = k['cold']; q = face; red = np.exp(-((X[q] / .5) ** 2 + ((Z[q] + 1.05) / .45) ** 2)) + .75 * np.exp(-(((np.abs(X[q]) - 1.35) / .6) ** 2 + ((Z[q] + .8) / .5) ** 2)) + .9 * (np.abs(X[q]) > 2.2); mul[q] *= 1 + np.clip(red, 0, 1)[:, None] * cd * np.array([.12, -.30, -.24])
    if k.get('soot'):
        s = k['soot']; every = hit | hh; Q = np.where(hit[..., None], P, 0)[every]; n1 = noise(Q, 22, 37, 3); n2 = noise(Q, 130, 41, 2); ring = np.exp(-(((np.abs(X[every]) - 1.0) / .62) ** 2 + ((Z[every] + .02) / .42) ** 2) * 1.2) * head[every]; lipz = np.exp(-((X[every] / .8) ** 2 + ((Z[every] + 2.15) / .30) ** 2)) * head[every]; sk = skin[every] > .4; a = np.where(sk, np.clip(.62 + .62 * (n1 - .5) + .45 * (n2 - .5), 0, .93) * (1 - .62 * ring) * (1 - .45 * lipz), np.clip(.35 + .9 * (n1 - .25) + .3 * (n2 - .5), 0, .88)) * s; crease = np.clip(-h[every] / .0005, 0, 1); a = np.clip(a + crease * .45 * s, 0, .95); a[ball[every] | teeth[every]] = 0; mul[every] *= 1 - a[:, None]; add[every] = add[every] * (1 - a[:, None]) + np.array([.0135, .0125, .0125]) * a[:, None]
    if k.get('snow'):
        w = k['snow']; up_ = np.where(P[..., 2] > 1.15, sm(.30, .80, Nn[..., 2]) * sm(.29, .17, np.abs(P[..., 0])), sm(.35, .85, -Nn[..., 1]) * sm(.42, .55, P[..., 2]) * sm(.98, .85, P[..., 2]) * .8); n1 = noise(P, 60, 43, 3); a = sm(.60, .86, up_ * .75 + n1 * .62 * w + .10 * w - .12) * hit * ((cloth > .3) | painted); mul *= 1 - a[..., None]; add += np.array([.66, .72, .80]) * a[..., None]; h += a * .0022; fine = hit * (cloth > .3) * sm(.70, .80, noise(P, 420, 47, 1)) * sm(-.2, .5, Nn[..., 2]) * .75 * w * (P[..., 2] > 1.0); mul *= 1 - fine[..., None]; add += np.array([.5, .55, .62]) * fine[..., None]
    out = c * mul + add; dp = lambda ax: np.maximum(np.linalg.norm(np.roll(P, -1, ax) - np.roll(P, 1, ax), axis=-1), 1e-5); dx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) / dp(1); dy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) / dp(0); ok = hit & np.roll(hit, 1, 0) & np.roll(hit, -1, 0) & np.roll(hit, 1, 1) & np.roll(hit, -1, 1); dx, dy = np.clip(dx * ok, -1.6, 1.6), np.clip(dy * ok, -1.6, 1.6)
    if not DRAFT: up2 = lambda a: np.repeat(np.repeat(a, 2, 0), 2, 1); out4 = lin(c4[..., :3]) * up2(mul.astype(np.float32)) + up2(add); dx, dy = up2(dx), up2(dy)
    else: out4 = out
    nx, ny = n4[..., 0] * 2 - 1 - dx, (n4[..., 1] * 2 - 1) + dy; nz = np.maximum(n4[..., 2] * 2 - 1, .2); q = np.sqrt(nx * nx + ny * ny + nz * nz); Nm = np.stack([nx / q * .5 + .5, ny / q * .5 + .5, nz / q * .5 + .5], -1); col = np.concatenate([srgb(np.clip(out4, 0, 1)), alpha[..., None]], -1)
    M2 = K4.copy(); hr_ = np.clip((painted | hh).astype(np.float32), 0, 1); M2[..., 0] *= 1 - hr_; M2[..., 1] = np.maximum(M2[..., 1], .94 * hr_); M2[..., 2] *= 1 - hr_; keep(f'{OUT}T_{name}_mask.png', M2)   # painted hair is dry: it kept the gloss of the skin under it and shone like patent leather (12-28, 8:05 AM)
    keep(f'{OUT}T_{name}_colour.png', col); keep(f'{OUT}T_{name}_normal.png', Nm); things = []
    if k.get('hat'): p, i = acc(k['hat']); things.append(('Hat', fit(p, V), i, k.get('hatcol', [.03, .03, .03]), 0))
    if k.get('kerchief'): p, i = kerchief(V, k.get('seed', 1)); things.append(('Kerchief', p, i, k.get('kercol', [.1, .1, .1]), .0016))
    if k.get('skirt'): p, i = skirt(V, k.get('seed', 1)); things.append(('Skirt', p, i, k.get('skirtcol', [.02, .02, .022]), .0016))
    if k.get('glasses'): p, i = glasses(B, V); things.append(('Glasses', p, i, [.030, .026, .018], 0))
    if k.get('headset'): p, i = headset(V); things.append(('Glasses', p, i, [.012, .012, .013], 0))
    if k.get('scarf'): p, i = muffler(V, k.get('seed', 1)); things.append(('Scarf', p, i, k.get('scarfcol', [.1, .02, .02]), 0))
    print('LINE', name, body, 'lines' if age else '', 'skin', int(face.sum()), 'hair painted', int(painted.sum()), 'loose', int(hh.sum()), 'hands', int(hand.sum()), [(q[0], len(q[1])) for q in things], f'{time.time() - t0:.0f} s', flush=True); return o, V, things, B
def draw(name, o, V, things):
    ic = bpy.data.images.load(f'{OUT}T_{name}_colour.png'); inn = bpy.data.images.load(f'{OUT}T_{name}_normal.png'); inn.colorspace_settings.name = 'Non-Color'
    for m in o.data.materials:
        m.use_nodes = True; t = m.node_tree; t.nodes.clear(); L = t.links; A = lambda q: t.nodes.new('ShaderNode' + q); x = A('TexImage'); x.image = ic; b = A('BsdfPrincipled'); b.inputs['Roughness'].default_value = .55; e = A('OutputMaterial'); L.new(x.outputs[0], b.inputs['Base Color'])
        if m.name.startswith('hair'): tr = A('BsdfTransparent'); mx = A('MixShader'); L.new(x.outputs[1], mx.inputs[0]); L.new(tr.outputs[0], mx.inputs[1]); L.new(b.outputs[0], mx.inputs[2]); L.new(mx.outputs[0], e.inputs[0])
        else: y = A('TexImage'); y.image = inn; s = A('SeparateColor'); g = A('Math'); g.operation = 'SUBTRACT'; g.inputs[0].default_value = 1; j = A('CombineColor'); q = A('NormalMap'); L.new(y.outputs[0], s.inputs[0]); L.new(s.outputs[0], j.inputs[0]); L.new(s.outputs[1], g.inputs[1]); L.new(g.outputs[0], j.inputs[1]); L.new(s.outputs[2], j.inputs[2]); L.new(j.outputs[0], q.inputs['Color']); L.new(q.outputs[0], b.inputs['Normal']); L.new(b.outputs[0], e.inputs[0])
    for nme, P, I, col, th in things: m = bpy.data.materials.new(nme); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (*col, 1); b.inputs['Roughness'].default_value = .9; mesh(nme, P, I, m, th)
    s = bpy.context.scene; s.render.engine = 'CYCLES'; s.cycles.device = 'CPU'; s.cycles.samples = 24; s.cycles.use_denoising = False; s.cycles.max_bounces = 3; s.cycles.transparent_max_bounces = 8; s.view_settings.view_transform = 'Standard'; w = bpy.data.worlds.new('w'); s.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.45, .50, .60, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .35
    q = bpy.data.lights.new('k', 'SUN'); q.energy = 3.2; q.angle = .15; q.color = (1, .93, .84); l = bpy.data.objects.new('k', q); l.rotation_euler = (math.radians(48), 0, math.radians(-58)); s.collection.objects.link(l); cd = bpy.data.cameras.new('c'); co = bpy.data.objects.new('c', cd); s.collection.objects.link(co); s.camera = co; cd.type = 'ORTHO'; s.render.image_settings.file_format = 'PNG'
    for suf, sc, rx, ry, at, a in (('', 1.86, 260, 520, (0, 0, .90), 0), ('_f', .36, 520, 520, (0, -.02, 1.63), 20)): a = math.radians(a); cd.ortho_scale = sc; s.render.resolution_x, s.render.resolution_y = rx, ry; co.location = (at[0] + math.sin(a) * 4, at[1] - math.cos(a) * 4, at[2]); co.rotation_euler = (math.radians(90), 0, a); s.render.filepath = f'{OUT}{name}{suf}.png'; bpy.ops.render.render(write_still=True)
def ship(name, things):   # each thing by itself, in the same measure as the bodies, so that it lands where it was made
    json.dump({q[0]: q[3] for q in things}, open(f'{OUT}{name}.json', 'w'))
    for nme, P, I, col, th in things:
        bpy.ops.wm.read_factory_settings(use_empty=True); bpy.context.scene.unit_settings.scale_length = .01; m = bpy.data.materials.new('cloth'); o = mesh(nme, P * 100, I, m, th * 100); bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o
        if len(I) > 9000: d = o.modifiers.new('d', 'DECIMATE'); d.ratio = 9000 / len(I)
        bpy.ops.export_scene.fbx(filepath=f'{OUT}{name}_{nme}.fbx', use_selection=True, object_types={'MESH'}, bake_anim=False, mesh_smooth_type='FACE', use_mesh_modifiers=True, path_mode='STRIP')
for a in NAMES:
    try:
        q = paint(a, WHO[a]); draw(a, *q[:3])
        if not DRAFT: ship(a, q[2])
    except Exception: import traceback; print('LINE BROKE', a, traceback.format_exc()[-900:].replace('\n', ' / '))
