# heaps.py : (run by rubble.py, which made the pieces) the heaps. Every piece is dropped on the ones under it: big ones first, then bricks, then crumbs. Out: {map: {thing: [x y z q q q q s s s] in Unreal's numbers}}, and a skin of dust and mud under each heap as a shape of its own
G_ = .025
def quat(M):
    S_ = np.array([[1, 0, 0], [0, 0, 1], [0, 1, 0]]); m = S_ @ M @ S_; t = np.trace(m)
    if t > 0: r = np.sqrt(1 + t) * 2; return [(m[2, 1] - m[1, 2]) / r, (m[0, 2] - m[2, 0]) / r, (m[1, 0] - m[0, 1]) / r, r / 4]
    i = int(np.argmax(np.diag(m))); j, l = (i + 1) % 3, (i + 2) % 3; r = np.sqrt(max(1e-9, 1 + m[i, i] - m[j, j] - m[l, l])) * 2; q = [0] * 4; q[i] = r / 4; q[j] = (m[j, i] + m[i, j]) / r; q[l] = (m[l, i] + m[i, l]) / r; q[3] = (m[l, j] - m[j, l]) / r; return q
def up2(n): v = np.cross([0, 1, 0], n); c = n[1]; K = np.array([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]]); return np.eye(3) + K + K @ K / (1 + c)
class Pile:
    def __init__(s, x0, x1, z0, z1, floor, seed): s.x0, s.z0 = x0, z0; s.X = np.arange(x0, x1, G_); s.Z = np.arange(z0, z1, G_); s.xx, s.zz = np.meshgrid(s.X, s.Z, indexing='ij'); s.H = np.array(floor(s.xx, s.zz), float); s.q = np.random.default_rng(seed); s.out = {}; s.n = 0; s.no = 0; s.low = 0
    def at(s, x, z): return int(np.clip((x - s.x0) / G_, 0, len(s.X) - 1)), int(np.clip((z - s.z0) / G_, 0, len(s.Z) - 1))
    def lay(s, k, x, z, top=9., tip=.35, scale=1.0, nest=.12, side=.3, M=None, bed=0.0, hold=.42, keepin=None):
        P = S[k]; q = s.q; c = (P.max(0) + P.min(0)) / 2; M0 = M
        if M is None:
            M = rot(y=q.uniform(0, 6.28)) @ (rot(x=pi / 2 * q.choice([1, -1])) if q.random() < side else rot(x=pi if q.random() < .5 else 0)); r = max(2, int(np.hypot(*np.ptp(P, 0)[[0, 2]]) / 2.6 / G_)); i, j = s.at(x, z); a = s.H[max(i - r, 0):i + r + 1, max(j - r, 0):j + r + 1]; b = uniform_filter(a, max(3, r)); gx, gz = np.gradient(b); g = np.array([-np.mean(gx) / G_, 1, -np.mean(gz) / G_]); g[[0, 2]] = np.clip(g[[0, 2]], -.9, .9); M = rot(x=q.normal(0, tip), z=q.normal(0, tip)) @ up2(g / np.linalg.norm(g)) @ M
        V = (P - c) * scale @ M.T; I = np.round((V[:, 0] + x - s.x0) / G_).astype(int); J = np.round((V[:, 2] + z - s.z0) / G_).astype(int); ok = (I >= 0) & (J >= 0) & (I < len(s.X)) & (J < len(s.Z))
        if ok.mean() < .98: s.no += 1; return False
        if keepin and not keepin(V[:, 0] + x, V[:, 2] + z): s.no += 1; return False
        V, I, J = V[ok], I[ok], J[ok]; f = I * len(s.Z) + J; w, inv = np.unique(f, return_inverse=True); lo = np.full(len(w), 9.); hi = np.full(len(w), -9.); np.minimum.at(lo, inv, V[:, 1]); np.maximum.at(hi, inv, V[:, 1]); y = np.quantile(s.H.ravel()[w] - lo, 1 - nest) - bed
        if y + hi.max() > (top(x, z) if callable(top) else top): s.no += 1; return False
        if M0 is None and np.mean(y + lo - s.H.ravel()[w] < .035) < hold: s.no += 1; return False   # nothing stays balanced on a point: no little towers
        H = s.H.ravel(); H[w] = np.maximum(H[w], y + hi); s.H = H.reshape(s.H.shape); o = np.array([x, y, z]) - M @ c * scale; s.out.setdefault(k, []).append([round(float(v), 4) for v in (o[0] * 100, o[2] * 100, o[1] * 100, *quat(M), scale, scale, scale)]); s.n += 1; return True
    def rain(s, kinds, n, where, tries=7, **kw):
        for _ in range(n):
            for _ in range(tries):
                x, z = where(s.q)
                if s.lay(kinds[s.q.integers(len(kinds))], x, z, scale=float(s.q.uniform(.92, 1.06)), **kw): break
def skinmesh(name, xs, zs, f, y0):   # what lies between the pieces: dust, crumbs of mortar and trodden mud
    xx, zz = np.meshgrid(xs, zs, indexing='ij'); y = f(xx, zz); y = y + .012 * noise(np.stack([xx, y, zz], -1), .16, 4, 3) * np.clip((y - y0) / .03, 0, 1); p = np.stack([xx, y, zz], -1); i = grid(len(xs), len(zs)); k = y.ravel()[i].max(1) > y0 - .012; c = np.array([xs.mean(), 0, zs.mean()]); o = Heap(); o.add(p - c, i[k], np.stack([xx, zz], -1) / 1.3, (0, .5, 0, 0)); o.save(name, 80, 1e-6); return c
gauss = lambda x, z, cx, cz, sx, sz: np.exp(-((x - cx) / sx) ** 2 - ((z - cz) / sz) ** 2)
def hole(oz, floor, seed, name):
    # the hole in the front wall: from x -10 to -6.4, at z = oz. Low where everybody has gone through, high against what still stands
    def heap(x, z): d = z - oz; w = .17 * gauss(x, d, -8.2, .15, 1.9, 1.35) + .30 * gauss(x, d, -6.25, .55, 1.05, .95) + .27 * gauss(x, d, -10.35, .60, .95, .9) + .15 * gauss(x, d, -7.0, -.95, .9, .8) + .13 * gauss(x, d, -9.6, -.9, .8, .75); return w * (1 + .30 * noise(np.stack([x, x * 0, d], -1), .8, 3, seed % 5)) - .055
    wall = lambda x, z: (abs(z - oz) < .30) & ((x < -9.92) | (x > -6.48)); shelf = lambda x, z: (abs(x + 5) < 1.3 and z < oz - 2.4) or (x < -11.7 and z < oz - 3.3); P = Pile(-13.2, -2.6, oz - 4.6, oz + 4.8, lambda x, z: np.maximum(floor(x, z), heap(x, z)), seed); top = lambda x, z: float(heap(np.array([x]), np.array([z]))[0]) + .325 + .10 * (abs(x + 8.2) > .9) - .10 * (abs(x + 8.2) < .8)
    def near(sx, sz, dz=.15, sides=False):
        def f(q):
            while True:
                x = (q.choice([-6.3, -10.3, -7.3, -9.2], p=[.38, .34, .14, .14]) + q.normal(0, sx)) if sides else -8.2 + q.normal(0, sx * 1.9); z = oz + dz + q.normal(0, sz)
                if not wall(x, z) and not shelf(x, z) and -12.6 < x < -3.2 and abs(z - oz) < 4.3: return x, z
        return f
    def far(q):
        while True:
            a = q.uniform(0, 6.28); d = 1.6 + 2.6 * q.random() ** 1.3; x = -8.2 + np.cos(a) * d * 1.25; z = oz + np.sin(a) * d
            if not wall(x, z) and not shelf(x, z) and -12.8 < x < -3.0: return x, z
    big = lambda k, x, d, M, **kw: P.lay(k, x, oz + d, M=M, **kw)
    big('brick3', -6.05, .95, rot(y=.5) @ rot(x=1.25), bed=.16); big('brick3', -10.65, .85, rot(y=2.2) @ rot(x=-1.2, z=.2), bed=.18); big('brick3', -7.0, -1.15, rot(y=1.1) @ rot(x=1.45), bed=.12); big('girder', -9.3, 1.75, rot(y=.42) @ rot(z=.10), nest=.05, bed=.03); big('frame', -5.0, 1.55, rot(y=-.5) @ rot(x=.12, z=.16), nest=.04)
    P.rain(['brick7', 'brick9', 'brick3'], 7, near(.55, .55, .35, True), top=top, bed=.08, side=.55); P.rain(['brick2', 'brick9', 'brick7'], 22, near(.75, .75, .2, True), top=top, bed=.035, side=.5); P.rain(['brick8', 'brick2', 'brick8'], 40, near(1.0, .95), top=top, bed=.015, side=.5); big('rod', -10.1, 1.2, rot(y=2.0) @ rot(z=.5), nest=.03, bed=.10); big('rod', -6.9, .6, rot(y=-.7) @ rot(z=.35), nest=.03, bed=.08)
    P.rain(['brick0', 'brick4', 'brick1', 'brick5', 'brick0', 'brick1'], 300, near(.95, .85, .2, True), top=top, tip=.42, side=.35); P.rain(['brick0', 'brick4', 'brick1', 'brick5', 'brick6'], 260, near(1.05, 1.05), top=top, tip=.30, side=.3); P.rain(['brick6', 'brick1', 'brick5'], 170, near(1.1, 1.05), top=top, tip=.4); P.rain(['crumb0', 'crumb1', 'crumb2'], 190, near(1.05, 1.1), top=top, tip=.10, side=0, nest=.35); P.rain(['brick0', 'brick1', 'brick5', 'brick6', 'brick4', 'brick8'], 130, far, tip=.10, side=.25, nest=.2); P.rain(['crumb0', 'crumb1', 'crumb2'], 60, far, tip=.03, side=0, nest=.4)
    c = skinmesh(name, np.arange(-12.4, -4.0, .06), np.arange(oz - 3.4, oz + 3.4, .06), lambda x, z: np.where((np.abs(z - oz) < .16) & ((x < -10.0) | (x > -6.4)), -.2, heap(x, z)), -.05); P.out[name] = [[round(float(v), 3) for v in (c[0] * 100, c[2] * 100, 0, 0, 0, 0, 1, 1, 1, 1)]]
    w = (abs(P.xx + 8.2) < .5) & (abs(P.zz - oz) < 1.2); print(name, 'pieces', P.n, 'refused', P.no, 'highest', round(float(P.H.max()), 2), 'in the way through', round(float(np.quantile(P.H[w], .5)), 2), 'and at most', round(float(P.H[w].max()), 2), {k: len(v) for k, v in P.out.items()}); np.save(f'{OUT}/{name}-top.npy', P.H); return P.out
made = {}
if REST:
    sc = json.load(open(REST[0])); A = np.load(REST[1]); gx, gz, gh = A['X'], A['Z'], A['H']
    def ground(x, z): i = np.clip(np.searchsorted(gx, x) - 1, 0, len(gx) - 2); j = np.clip(np.searchsorted(gz, z) - 1, 0, len(gz) - 2); u = np.clip((x - gx[i]) / (gx[i + 1] - gx[i]), 0, 1); v = np.clip((z - gz[j]) / (gz[j + 1] - gz[j]), 0, 1); g = (gh[j, i] * (1 - u) + gh[j, i + 1] * u) * (1 - v) + (gh[j + 1, i] * (1 - u) + gh[j + 1, i + 1] * u) * v; return np.where(z < -112, 0.0, g)
    made['Set'] = hole(-112.0, ground, 5410, 'mound0'); yard = {k: [v for v in L if not (-1290 < v[0] < -300 and v[1] < -10730)] for k, L in sc.items() if k.startswith('brick')}; print('the yard keeps', {k: len(v) for k, v in yard.items()}); [made['Set'].setdefault(k, []).extend(v) for k, v in yard.items()]
made['Works'] = hole(0.0, lambda x, z: x * 0, 5411, 'mound1')
# ---- the ceiling and the wall that come down in the doorway of the factory. The doorway is 1.6 wide and 2.5 high, in a wall at x = -4, and the heap leans out of it on both sides
def timber(k):   # one of the broken timbers of things.py, as it lies in its file
    b = open(f'{OUT}/../out1/{k}.glb', 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; v = json.loads(b[20:20 + n])['bufferViews']; g = lambda q, t, c: np.frombuffer(b[28 + n + v[q]['byteOffset']:28 + n + v[q]['byteOffset'] + v[q]['byteLength']], t).reshape(-1, c); p = g(0, '<f4', 3).copy(); WHOLE[k] = [p, g(4, '<u4', 3).copy(), g(2, '<f4', 2).copy(), g(3, 'u1', 4) / 255.0]; S[k] = p
def cavein(seed=77):
    [timber(k) for k in ('beam0', 'beam1', 'beam2', 'plank0')]
    for k in range(3): o = flat(crumbs(k, 3)); WHOLE[f'crumb{k}'] = [np.concatenate(v) for v in (o.p, o.i, o.u, o.c)]
    # it slid out of the doorway to both sides, further into the corridor, and there it lies from wall to wall
    def cone(x, z): r = np.hypot((x + 4.1) / np.where(x < -4.1, 2.10, 1.42), (z + 10.55 + .25 * np.sin(x * 2.1)) / 1.95); n_ = noise(np.stack([x, x * 0, z], -1), .85, 3, 4); t = np.clip(1 - r * (1 + .10 * n_), 0, 1); e = np.clip(t / .16, 0, 1); return 2.32 * t ** .66 * (e * e * (3 - 2 * e)) * (1 + .09 * n_) - .05   # it runs out flat at the foot
    P = Pile(-7.6, -1.0, -13.6, -7.6, lambda x, z: np.maximum(0, cone(x, z)), seed); top = lambda x, z: float(cone(np.array([x]), np.array([z]))[0]) + .46
    walls = lambda x, z: not (((x < -4.0) & ((z > -9.10) | (z < -11.92))).any() or ((x > -2.68) & (abs(z + 10) < .56)).any())
    def all_over(q):   # as many on the foot as on the top
        while True:
            a = q.uniform(0, 6.28); d = 1.10 * q.random() ** .46; x = -4.1 + np.cos(a) * d * (2.10 if np.cos(a) < 0 else 1.42); z = -10.55 + np.sin(a) * d * 1.95
            if walls(np.array([x]), np.array([z])): return x, z
    on = lambda sx, sz: lambda q: (-4.2 + q.normal(0, sx), -10.6 + q.normal(0, sz)); K = dict(top=top, keepin=walls, hold=.22)
    P.rain(['brick3', 'brick7', 'brick9'], 16, on(.95, .7), bed=.16, side=.6, **K); P.rain(['brick2', 'brick7', 'brick8', 'brick9'], 60, all_over, bed=.06, side=.5, tries=12, **K); P.lay('girder', -5.15, -10.35, M=rot(y=.25) @ rot(z=.72), nest=.10, bed=.10); P.lay('rod', -5.4, -11.1, M=rot(y=.6) @ rot(z=.6), nest=.05, bed=.12)
    for k, x, z, y_, t in (('beam0', -5.2, -11.15, -.3, .70), ('beam1', -5.1, -9.85, .45, .62), ('beam2', -3.35, -10.1, pi + .3, .80), ('plank0', -5.5, -10.75, .9, .45), ('plank0', -4.9, -10.0, -.6, .50)): P.lay(k, x, z, M=rot(y=y_) @ rot(z=t), nest=.14, bed=.08)
    P.rain(['brick8', 'brick2', 'brick8'], 60, all_over, bed=.03, side=.5, tries=14, **K); P.rain(['brick0', 'brick4', 'brick1', 'brick5', 'brick6', 'brick1'], 1300, all_over, tries=30, tip=.28, side=.35, nest=.32, bed=.012, **{**K, 'hold': .10}); P.rain(['crumb0', 'crumb1', 'crumb2'], 420, all_over, tries=20, tip=.05, side=0, nest=.45, **{**K, 'hold': .10}); print('cave-in: pieces', P.n, 'highest', round(float(P.H.max()), 2)); return P, cone
P, cone = cavein(); made['cave'] = dict(P.out); xs, zs = np.arange(-6.4, -2.5, .04), np.arange(-12.7, -8.4, .04); c = skinmesh('mound2', xs, zs, cone, 0); made['cave']['mound2'] = [[round(float(v), 3) for v in (c[0] * 100, c[2] * 100, 0, 0, 0, 0, 1, 1, 1, 1)]]
o = Heap(); q = np.random.default_rng(3); S_ = np.array([[1, 0, 0], [0, 0, 1], [0, 1, 0]])
for k, L in P.out.items():
    p, i, u, cc = WHOLE[k]; m = 0 if k[:5] in ('brick', 'crumb') else 2 if k in ('girder', 'rod') else 3
    for v in L:
        x, y, z, w = v[3:7]; M = np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)], [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)], [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]]); c_ = cc.copy(); c_[:, 1] = (c_[:, 1] + q.random()) % 1 if m == 0 else c_[:, 1]; o.add(p * v[7] @ (S_ @ M @ S_).T + np.array([v[0], v[2], v[1]]) / 100, i, u, c_, m)
xx, zz = np.meshgrid(xs, zs, indexing='ij'); y = cone(xx, zz); y = y + (.030 * noise(np.stack([xx, y, zz], -1), .30, 4, 3) + .012 * noise(np.stack([xx, y, zz], -1), .10, 3, 8)) * np.clip(y / .05, 0, 1); i = grid(len(xs), len(zs)); i = i[(y.ravel()[i].max(1) > -.012) & ~((xx.ravel()[i].min(1) < -4.0) & ((zz.ravel()[i].max(1) > -9.04) | (zz.ravel()[i].min(1) < -11.98)))]; r_ = np.hypot(xx + 4.1, zz + 10.55); far_ = np.hypot(r_, 2.3 - y) / np.maximum(r_, .05); o.add(np.stack([xx, y, zz], -1), i, np.stack([(xx + 4.1) * far_, (zz + 10.55) * far_], -1) / 1.3, (0, .5, 0, 0), 1); os.makedirs(OUT + '/cave', exist_ok=True); o.save('cave/cave', 42, 1e-6)
json.dump(made, open(HEAPS, 'w')); print({k: sum(map(len, v.values())) for k, v in made.items()})
