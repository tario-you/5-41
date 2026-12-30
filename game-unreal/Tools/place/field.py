# /// script
# dependencies = ["numpy","opencv-python-headless","scipy"]
# ///
# field.py WORKDIR [step] : the ground of the opening, from the enemy's works to the tents, as pieces of one shape. Its height is FFLand.h's own (through ground.cpp), so boots land where they did;
# on top of it lies what a boot does not notice: trampled mud, crumbling sides of shell holes, water that lies level. Colours at the corners: R water, G burnt, B how wet, A trodden flat
import sys, os, json, struct, subprocess, numpy as np; from scipy.ndimage import map_coordinates, gaussian_filter as gf, label, binary_dilation
W = sys.argv[1]; K = float(sys.argv[2]) if len(sys.argv) > 2 else 1.0; O = W + '/mesh'; os.makedirs(O, exist_ok=True); S = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((np.asarray(x, np.float32) - a) / (b - a), 0, 1)); R = np.random.default_rng(1916)
def steps(marks):   # a line of places, close together where he looks closely
    o = [marks[0][0]]
    for (a, d), (b, e) in zip(marks, marks[1:]):
        while o[-1] < b - 1e-6: t = (o[-1] - a) / (b - a); o.append(o[-1] + (d + (e - d) * t) * K)
        o[-1] = b
    return np.array(o)
half = steps([(0, .045), (6, .045), (14, .07), (26, .14), (46, .32), (90, 1.1), (170, 4.5)]); X = np.r_[-half[:0:-1], half]
tile = np.load(W + '/mud/mud_h.npy'); n = tile.shape[0]; tile = (gf(tile, .066 * n / 8, mode='wrap') * .9).astype(np.float32); tile -= tile.mean()   # large soft forms: at .036 every clod of ten centimetres was a shape of its own, and on his screen the field was specks from edge to edge (12-28, 4:05 PM)
# the one way across: from the ladder (x -2.98), between the shell holes, through both gaps in the wire, to the gap in their wall. (z, x)
WAY = np.array([(.0, -2.98), (-3, -2.5), (-6.5, -.7), (-12, .05), (-18, .1), (-24.3, .35), (-28, -.3), (-31, .2), (-36.5, -.3), (-42.5, -.65), (-48.5, -1.75), (-60.5, -1.9), (-72.5, -1.75), (-78.5, -2.7), (-84.5, -3.0), (-97.7, -3.4)])
def trod(xx, zz):   # 1 on the way, 0 off it, with a ragged edge
    z = np.arange(-98, .6, .25); x = np.interp(z, WAY[::-1, 0], WAY[::-1, 1]); x = gf(np.pad(x, 24, mode='edge'), 5)[24:-24]; m = np.interp(zz, z, x) + noise(zz * 0 + 3, zz, 9, 2, 17) * .16; wide = 1.15 + noise(zz * 0 + 8, zz, 5, 2, 41) * .16 + noise(xx, zz, 1.1, 2, 53) * .15; return 1 - S(.78, 1.22, np.abs(xx - m) / wide)
def base(x, z):
    with open(W + f'/g{os.getpid()}.in', 'wb') as f: f.write(struct.pack('ii', len(x), len(z)) + x.tobytes() + z.tobytes())
    subprocess.run([W + '/gen/ground', W + f'/g{os.getpid()}.in', W + f'/g{os.getpid()}.out', W + f'/holes{os.getpid()}.txt'], check=True); a = np.fromfile(W + f'/g{os.getpid()}.out', np.float32).reshape(len(z), 2, len(x)); return a[:, 0], a[:, 1]
base(X[:2], X[:2]); holes = [tuple(map(float, l.split())) for l in open(W + f'/holes{os.getpid()}.txt')]
seed = R.normal(size=(1024, 1024)).astype(np.float32); seed = gf(seed, 1.1, mode='wrap'); seed /= seed.std()
def noise(x, z, size, o=4, off=0): return _n(x, z, 2.6 / size, o, off)
def _n(x, z, f, o, off):
    s = np.zeros(np.broadcast(x, z).shape, np.float32); a = 1.0; t = 0
    for i in range(o): s += a * map_coordinates(seed, [np.broadcast_to(z, s.shape) * f * 2.07 ** i + off + 71 * i, np.broadcast_to(x, s.shape) * f * 2.07 ** i + off * 1.7 + 133 * i], order=1, mode='grid-wrap'); t += a * a; a *= .52
    return s / t ** .5
far = [(sx * (47 + 110 * R.random() ** 1.4), -3 - R.random() * 100, 2 + R.random() * 4.5, .6 + R.random() * 1.3) for sx in (-1, 1) for _ in range(150)]
def pit(H, G, V, X, Z, x, z, r, d, own):   # one shell hole: ribs down its sides where the earth slid, a torn lip, burnt earth thrown out
    i0, i1 = np.searchsorted(X, [x - r * 2.6, x + r * 2.6]); j0, j1 = np.searchsorted(Z, [z - r * 2.6, z + r * 2.6])
    if i1 - i0 < 3 or j1 - j0 < 3: return
    s = np.ix_(range(j0, j1), range(i0, i1)); xx, zz = np.meshgrid(X[i0:i1], Z[j0:j1]); dx, dz = xx - x, zz - z; q = np.hypot(dx, dz) / r; a = np.arctan2(dz, dx); k = (x * 13.7 + z * 7.1) % 97
    h = H[s]
    if own: h = h + np.where(q < 1, -d * (1 - q * q), np.where(q < 1.6, d * .3 * np.sin((q - 1) / .6 * np.pi), 0)).astype(np.float32)
    rib = _n(np.cos(a) * 3.0 + k, np.sin(a) * 3.0 + q * .55, 1.0, 4, k); side = np.exp(-((q - .72) / .30) ** 2); lip = np.exp(-((q - 1.10) / .17) ** 2); ray = np.clip(_n(np.cos(a) * 5 + k, np.sin(a) * 5, 1.0, 2, k + 40), 0, 3) * np.exp(-np.maximum(q - 1.1, 0) / .45) * (q > 1.0)
    crumb = _n(xx, zz, 2.6 / .34, 3, k + 9); h = h + (rib * side * .085 + _n(xx, zz, 2.6 / 2.2, 2, k + 3) * np.exp(-((q - 1.15) / .32) ** 2) * .13 + np.abs(_n(xx, zz, 2.6 / 1.1, 2, k)) * lip * .060 - lip * .02 + crumb * (side * .014 + lip * .020) + ray * .028).astype(np.float32) * min(1.25, d)
    G[s] = np.maximum(G[s], np.clip(np.exp(-np.maximum(q - .5, 0) ** 2 * 1.5) * (.62 + .25 * rib) + ray * .18, 0, 1) * (q < 2.5)); H[s] = h
POOLS = []   # where the water stands and how high (x, z, how far round, level), for whoever falls in it: Content/Data/pools.json, read by FFLand.h
def fill(H, V, B, D, X, Z, x, z, r, d):   # its water, when every hole is dug (D: the ground dry). It lies level, no higher than where it would run out, and nowhere deeper than his knee, because boots go along the bottom (12-28: a hole beside a deeper one filled that to its own level too, 2.7 m, cut off like a wall, and he walked under it)
    i0, i1 = np.searchsorted(X, [x - r * 1.5, x + r * 1.5]); j0, j1 = np.searchsorted(Z, [z - r * 1.5, z + r * 1.5])
    if i1 - i0 < 3 or j1 - j0 < 3: return
    s = np.ix_(range(j0, j1), range(i0, i1)); xx, zz = np.meshgrid(X[i0:i1], Z[j0:j1]); q = np.hypot(xx - x, zz - z) / r; h = D[s]; low = np.unravel_index(np.argmin(np.where(q < 1, h, 99)), h.shape)
    if q[low] >= 1 or V[s][low] > .5: return
    for part in (1, .85, .7, .55, .42, .3, .2):
        lvl = float(h[low]) + min(.55 * d, .56) * part; lab, _ = label((h < lvl) & (q < 1.25)); me = lab == lab[low]
        if q[me].max() < 1.17 and lvl - h[me].min() < .58 and not ((V[s] > .5) & me).any(): break
    else: return
    POOLS.append([round(float(v), 3) for v in (x, z, r * 1.17, lvl)]); near = binary_dilation(me, iterations=2); V[s] = np.maximum(V[s], np.where(near, np.clip((lvl + .010 - h) / .012, 0, 1), 0)); B[s] = np.maximum(B[s], np.where(q < 1.4, np.exp(-np.maximum(h - lvl, 0) / .13), 0)); H[s] = np.where(me, lvl, H[s])
def glb(name, X, Z, H, cols, skip=None):
    nz, nx = H.shape; gx = np.gradient(H, X, axis=1); gz = np.gradient(H, Z, axis=0); N = np.stack([-gx, np.ones_like(H), -gz], -1); N /= np.linalg.norm(N, axis=-1, keepdims=True); xx, zz = np.meshgrid(X, Z); P = np.stack([xx, H, zz], -1).astype('<f4').reshape(-1, 3); N = N.astype('<f4').reshape(-1, 3); C = (np.clip(np.stack(cols, -1), 0, 1) * 255 + .5).astype(np.uint8).reshape(-1, 4); U = np.stack([xx / 8, zz / 8], -1).astype('<f4').reshape(-1, 2)
    i = (np.arange(nz - 1)[:, None] * nx + np.arange(nx - 1)[None]); keep = np.ones_like(i, bool) if skip is None else ~skip[:-1, :-1]; i = i[keep]; I = np.stack([i, i + nx, i + 1, i + 1, i + nx, i + nx + 1], -1).astype('<u4').ravel()
    glbraw(name, P, N, U, C, I, (H.min(), H.max()))
def glbraw(name, P, N, U, C, I, hh):
    parts = [P.tobytes(), N.tobytes(), U.tobytes(), C.tobytes(), I.tobytes()]; off = np.cumsum([0] + [len(p) for p in parts]); acc = [dict(bufferView=0, componentType=5126, count=len(P), type='VEC3', min=P.min(0).tolist(), max=P.max(0).tolist()), dict(bufferView=1, componentType=5126, count=len(P), type='VEC3'), dict(bufferView=2, componentType=5126, count=len(P), type='VEC2'), dict(bufferView=3, componentType=5121, normalized=True, count=len(P), type='VEC4'), dict(bufferView=4, componentType=5125, count=len(I), type='SCALAR')]
    j = json.dumps(dict(asset=dict(version='2.0'), scene=0, scenes=[dict(nodes=[0])], nodes=[dict(mesh=0, name=name)], meshes=[dict(name=name, primitives=[dict(attributes=dict(POSITION=0, NORMAL=1, TEXCOORD_0=2, COLOR_0=3), indices=4, material=0)])], materials=[dict(name='mud')], accessors=acc, bufferViews=[dict(buffer=0, byteOffset=int(off[k]), byteLength=len(p), target=34963 if k == 4 else 34962) for k, p in enumerate(parts)], buffers=[dict(byteLength=int(off[-1]))])).encode(); j += b' ' * (-len(j) % 4)
    with open(f'{O}/{name}.glb', 'wb') as f: f.write(struct.pack('<III', 0x46546C67, 2, 28 + len(j) + int(off[-1])) + struct.pack('<II', len(j), 0x4E4F534A) + j + struct.pack('<II', int(off[-1]), 0x004E4942)); [f.write(p) for p in parts]
    print(name, 'triangles', len(I) // 3, 'height %.2f to %.2f' % hh, flush=True)
def lay(X, Z, k): u, v = np.meshgrid(X / 8 * n, Z / 8 * n); return map_coordinates(tile, [v, u], order=1, mode='grid-wrap') * k
what = sys.argv[3:] or ['field', 'camp', 'works', 'far', 'cut']
if 'field' in what:   # from their boards to ours
    Z = steps([(-97.66, .05), (0.02, .05)]); F, _ = base(X, Z); H = F.copy(); G = np.zeros_like(H); V = np.zeros_like(H); B = np.zeros_like(H); xx, zz = np.meshgrid(X, Z); edge = np.minimum(S(-97.7, -96.3, zz), 1 - S(-1.1, -.05, zz)); way = trod(xx, zz); H += lay(X, Z, 1.0) * (.35 + .65 * edge) * (1 - .8 * way) + noise(xx, zz, 2.4, 2, 5) * .022 * edge * (1 - .6 * way) - way * .025
    for h in holes: pit(H, G, V, X, Z, *h, False)
    for h in far: pit(H, G, V, X, Z, *h, True)
    D = H.copy(); [fill(H, V, B, D, X, Z, *h) for h in holes + far]; json.dump(POOLS, open(O + '/pools.json', 'w'))
    low = np.clip((F.mean() - gf(F, 12)) / .5, 0, 1); B = np.clip(np.maximum(B, low * .7) + noise(xx, zz, 6, 3, 22) * .10, 0, 1); G = np.clip(G + np.clip(noise(xx, zz, 9, 4, 61) - .9, 0, 1) * .5, 0, 1); T = way; G *= 1 - .75 * way; B *= 1 - .6 * way; G = np.maximum(G, S(-94.6, -96.4, zz) * (1 - way))
    z_ = np.arange(-98, .6, .1); x_ = np.interp(np.arange(-98, .6, .25), WAY[::-1, 0], WAY[::-1, 1]); x_ = np.interp(z_, np.arange(-98, .6, .25), gf(np.pad(x_, 24, mode='edge'), 5)[24:-24]); np.savetxt(W + '/way.txt', np.c_[z_, x_], '%.2f')
    np.savez(O + '/field.npz', X=X, Z=Z, H=H.astype(np.float32), V=V.astype(np.float32), G=G.astype(np.float32)); cuts = np.linspace(0, len(Z) - 1, 9).astype(int); [glb(f'field{i}', X, Z[a:b + 1], H[a:b + 1], [V[a:b + 1], G[a:b + 1], B[a:b + 1], T[a:b + 1]]) for i, (a, b) in enumerate(zip(cuts, cuts[1:]))]
if 'camp' in what:   # behind our line: carts, tents, everybody's boots
    Z = steps([(2.60, .055), (66, .06), (99, .25), (170, 4)]); _, F = base(X, Z); H = F.copy(); xx, zz = np.meshgrid(X, Z); G = np.zeros_like(H); V = np.zeros_like(H); tent = S(1.7, 2.6, np.maximum(np.abs(xx) / .95, np.abs(zz - 64) / 1.15)); H += lay(X, Z, .85) * tent + noise(xx, zz, 2.2, 3, 5) * .016 * tent - (1 - tent) * .05
    for c, w in ((2.35, .17), (3.75, .17), (-2.5, .15), (-3.85, .15)): e = np.exp(-((xx - c - noise(zz * 0 + c, zz, 14, 2, 9) * .22) / w) ** 4); s = np.exp(-(((np.abs(xx - c - noise(zz * 0 + c, zz, 14, 2, 9) * .22)) - w * 1.6) / .09) ** 2); H += (-e * .075 + s * .035) * S(4, 7, zz) * (1 - S(57, 60, zz)); V = np.maximum(V, 0)
    walk = np.exp(-(xx / .85) ** 8) * S(3.2, 4, zz) * (1 - S(60.4, 61.2, zz)); H = H * (1 - walk) + (F - .035 + lay(X, Z, .35)) * walk; flat = gf(H, (9, 0)) - .030; pool = np.clip((gf(H, (16, 8)) - .036 - H) / .012, 0, 1) * (1 - walk) * tent; B = np.clip(.35 + noise(xx, zz, 5, 3, 22) * .22 + walk * .3, 0, 1); T = np.exp(-(np.abs(xx) / 4.8) ** 4)
    np.savez(O + '/camp.npz', X=X, Z=Z, H=H.astype(np.float32), V=V.astype(np.float32), G=G.astype(np.float32)); cuts = [0] + [int(np.searchsorted(Z, c)) for c in (18, 34, 50, 66)] + [len(Z) - 1]; [glb(f'camp{i}', X, Z[a:b + 1], H[a:b + 1], [V[a:b + 1], G[a:b + 1], B[a:b + 1], T[a:b + 1]]) for i, (a, b) in enumerate(zip(cuts, cuts[1:]))]
if 'works' in what:   # behind their line, round the works
    # the walls' foot is at 0: the mud comes up to it and goes on under it. It lay 3.5 to 9.5 cm lower, and under the wall the bright country behind showed (12-28, 8:20 PM)
    Z = steps([(-190, 4), (-136, .3), (-112, .08), (-100.62, .06)]); xx, zz = np.meshgrid(X, Z); out_ = np.hypot(np.maximum(np.abs(xx) - 13.0, 0), np.maximum(np.maximum(zz + 112, -132 - zz), 0)); in_ = np.minimum(np.minimum(13.0 - np.abs(xx), -112 - zz), zz + 132); inside = S(.02, .20, in_); H = -.035 + (lay(X, Z, .8) + noise(xx, zz, 2.6, 3, 5) * .02 + np.clip(noise(xx, zz, 16, 3, 31), 0, 3) * .10 * S(9, 24, np.abs(xx))) * (1 - inside) - inside * .06; H = H + (np.maximum(H, .012) - H) * (1 - S(0, .28, out_)) * (1 - inside); G = np.clip(.18 + noise(xx, zz, 5, 4, 61) * .22 + np.exp(-((zz + 110) / 5) ** 2) * .3, 0, 1); V = np.zeros_like(H); B = np.clip(.4 + noise(xx, zz, 5, 3, 22) * .22, 0, 1); T = np.exp(-(np.abs(xx) / 5) ** 4); np.savez(O + '/works.npz', X=X, Z=Z, H=H.astype(np.float32), V=V.astype(np.float32), G=G.astype(np.float32)); glb('works0', X, Z, H.astype(np.float32), [V, G, B, T], skip=(inside > .995))
if 'far' in what:   # what is behind the mist
    a = steps([(-620, 9), (-150, 5), (150, 5), (620, 9)]); xx, zz = np.meshgrid(a, a - 20); r = np.hypot(np.maximum(np.abs(xx) - 150, 0), np.maximum(np.abs(zz + 10) - 150, 0)); H = -1.6 + S(0, 130, r) * 3.0 + S(40, 520, r) * (6 + noise(xx, zz, 260, 4, 3) * 9) + noise(xx, zz, 40, 3, 8) * .8 * S(0, 60, r) - 4.5 * (1 - S(2, 18, r)); one = np.ones_like(H); glb('far0', a, a - 20, H.astype(np.float32), [one * 0, one * .15, one * .35, one * 0])
if 'cut' in what:   # the two trenches, dug: a wall of earth each side and a wet floor, the whole width of the country. Where there are boards the earth keeps behind them
    for name, za, zb, d, wide, top in (('cut0', .03, 2.62, -2.1, 15.2, (.22, .25)), ('cut1', -97.74, -100.63, -1.8, 30.4, (.22, -.02))):
        x = steps([(-170, 3.0), (-60, .5), (-30, .09), (30, .09), (60, .5), (170, 3.0)]); sg = np.sign(zb - za); prof = np.array([[0, top[0]], [0, top[0] - .12], [0, d * .25], [0, d * .5], [0, d * .75], [0, d + .10], [.10, d]] + [[t, d] for t in np.linspace(.18, abs(zb - za) - .18, 30)] + [[abs(zb - za) - .10, d], [abs(zb - za), d + .10], [abs(zb - za), d * .75], [abs(zb - za), d * .5], [abs(zb - za), d * .25], [abs(zb - za), top[1] - .10], [abs(zb - za), top[1]]]); m = len(prof); xx = np.repeat(x[None], m, 0); s_ = np.repeat(prof[:, :1], len(x), 1); y = np.repeat(prof[:, 1:], len(x), 1); out = S(wide, wide + 1.5, np.abs(xx)); mid = np.abs(zb - za) / 2; wall = np.where(s_ < mid, 1, -1) * ((s_ < .05) | (s_ > abs(zb - za) - .05)); fl = (~((s_ < .05) | (s_ > abs(zb - za) - .05))).astype(np.float32)
        n1 = noise(xx, y * 1.0 + 40 * (s_ > mid), 1.6, 4, 12); n2 = noise(xx, s_ * 1.0 + 9, .7, 4, 30); s2 = s_ + wall * ((np.abs(n1) * .20 + (y - d) / (0 - d) * -.28) * out + (.012 * n1 - .04) * (1 - out)); y2 = y + fl * (n2 * .035 - .02) + out * n1 * .04 * (y > -.2); V = ((y2 < d - .012) & (fl > 0)).astype(np.float32); y2 = np.where(V > 0, d - .012, y2)
        if name == 'cut1':   # its back edge is the yard's own edge, height for height: a slit of three centimetres there showed the bright far plain
            e_ = np.full((1, len(x)), -100.62); hy = (-.035 + lay(x, np.array([-100.62]), .8) + noise(x[None], e_, 2.6, 3, 5) * .02 + np.clip(noise(x[None], e_, 16, 3, 31), 0, 3) * .10 * S(9, 24, np.abs(x))[None]) - .004; y2[-1] = hy[0]
            z_ = za + sg * s2; up = ((xx > -5.24) & (xx < -1.40)).astype(np.float32); z_ = np.where((up > 0) & (s_ > abs(zb - za) - .05), -100.52 - np.linspace(0, .20, m)[:, None], z_); s2 = (z_ - za) * sg
            y3 = np.interp(-z_, [98.62, 100.5, 100.9], [-1.83, 0, 0]) + noise(xx, z_, .9, 3, 77) * .022 * (1 - S(100.0, 100.5, -z_)) + hy * S(99.9, 100.5, -z_); go = (up > 0) & (z_ < -98.62); y2 = np.where(go, np.where(s_ > abs(zb - za) - .05, hy, y3), y2); V = np.where(go | ((xx > -5.75) & (xx < -.90) & (z_ < -98.35)), 0, V).astype(np.float32)   # no water at its foot either: a corner under water beside one that is not, and its whole side was drawn as water
        P = np.stack([xx, y2, za + sg * s2], -1).astype('<f4')
        du = np.gradient(P, axis=1); dv = np.gradient(P, axis=0); N = np.cross(du, dv); N /= np.linalg.norm(N, axis=-1, keepdims=True) + 1e-9; N *= -sg; nz, nx = xx.shape; i = (np.arange(nz - 1)[:, None] * nx + np.arange(nx - 1)[None]); keep = np.ones_like(i, bool)
        i = i[keep]; I = np.stack([i, i + nx, i + 1, i + 1, i + nx, i + nx + 1], -1).reshape(-1, 3); I = I if sg > 0 else I[:, ::-1]; glbraw(name, P.reshape(-1, 3), N.astype('<f4').reshape(-1, 3), np.stack([P[..., 0] / 8, P[..., 2] / 8], -1).astype('<f4').reshape(-1, 2), (np.clip(np.stack([V, V * 0 + .1, .55 + .4 * fl, V * 0 + .5], -1), 0, 1) * 255).astype(np.uint8).reshape(-1, 4), I.astype('<u4').ravel(), (y2.min(), y2.max()))
