# /// script
# dependencies = ["numpy","scipy"]
# ///
# scatter.py MESHDIR OUT.json : where everything lies. Script metres (x right, y up, z towards the tents) in, Unreal's own numbers out: {thing: [x, y, z, qx, qy, qz, qw, sx, sy, sz] ...}
import sys, json, numpy as np; from bisect import bisect_right
D, OUT = sys.argv[1:3]; R = np.random.default_rng(1917); A = {k: np.load(f'{D}/{k}.npz') for k in ('field', 'camp', 'works')}; L = {k: (a['Z'].tolist(), a['X'].tolist(), {c: a[c] for c in 'HVG'}) for k, a in A.items()}; pi = np.pi; out = {}
def zone(z): return 'field' if -97.6 < z < 0 else 'camp' if z >= 0 else 'works'
def h(x, z, c='H'):
    Z, X, a = L[zone(z)]; j = min(max(bisect_right(Z, z) - 1, 0), len(Z) - 2); i = min(max(bisect_right(X, x) - 1, 0), len(X) - 2); u = min(max((x - X[i]) / (X[i + 1] - X[i]), 0), 1); v = min(max((z - Z[j]) / (Z[j + 1] - Z[j]), 0), 1); a = a[c]; return float((a[j, i] * (1 - u) + a[j, i + 1] * u) * (1 - v) + (a[j + 1, i] * (1 - u) + a[j + 1, i + 1] * u) * v)
def up(x, z, d=.12): v = np.array([h(x - d, z) - h(x + d, z), 2 * d, h(x, z - d) - h(x, z + d)]); return v / np.linalg.norm(v)
def ry(a): c, s = np.cos(a), np.sin(a); return np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])
def rx(a): c, s = np.cos(a), np.sin(a); return np.array([[1, 0, 0], [0, c, -s], [0, s, c]])
def rz(a): c, s = np.cos(a), np.sin(a); return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])
def lean(n): v = np.cross([0, 1, 0], n); s = np.linalg.norm(v); c = n[1]; K = np.array([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]]); return np.eye(3) + K + K @ K / (1 + c) if s > 1e-6 else np.eye(3)
def put(k, x, y, z, M=np.eye(3), s=1.0):
    S_ = np.array([[1, 0, 0], [0, 0, 1], [0, 1, 0]]); m = S_ @ M @ S_; t = np.trace(m); s = np.broadcast_to(np.asarray(s, float), 3)
    if t > 0: r = np.sqrt(1 + t) * 2; q = [(m[2, 1] - m[1, 2]) / r, (m[0, 2] - m[2, 0]) / r, (m[1, 0] - m[0, 1]) / r, r / 4]
    else: i = int(np.argmax(np.diag(m))); j, l = (i + 1) % 3, (i + 2) % 3; r = np.sqrt(max(1e-9, 1 + m[i, i] - m[j, j] - m[l, l])) * 2; q = [0] * 4; q[i] = r / 4; q[j] = (m[j, i] + m[i, j]) / r; q[l] = (m[l, i] + m[i, l]) / r; q[3] = (m[l, j] - m[j, l]) / r
    out.setdefault(k, []).append([round(float(v), 4) for v in (x * 100, z * 100, y * 100, *q, s[0], s[2], s[1])])
def lie(k, x, z, s=1.0, sink=0.0, roll=0.0, tip=0.0, yaw=None): n = up(x, z); put(k, x, h(x, z) - sink, z, lean(n) @ ry(R.uniform(0, 2 * pi) if yaw is None else yaw) @ rz(roll) @ rx(tip), s)
pick = lambda *a: a[R.integers(len(a))]; dry = lambda x, z: h(x, z, 'V') < .3; U = R.uniform
holes = [tuple(map(float, l.split())) for l in open(sys.argv[3])] if len(sys.argv) > 3 else []
# ---- the boards out of the tents, two abreast, and the ones over our trench
for sx in (-.35, .35):
    z = 4.95 + (sx > 0) * .4
    while z < 60.2: put(pick('duck0', 'duck1', 'duck2'), sx + R.normal(0, .02), h(sx, z) + .052 + R.normal(0, .006), z, ry(pi / 2 + R.normal(0, .028)) @ rz(R.normal(0, .010)) @ rx(R.normal(0, .022))); z += U(1.88, 1.99)
x = -1.98
while x < 2.0: w = .20 if R.random() < .6 else .22; put(pick('plank5', 'plank5b') if 0 else 'plank5', x + w / 2, .262 + R.normal(0, .006), 1.30 + R.normal(0, .06), ry(pi / 2 + R.normal(0, .012)) @ rz(R.normal(0, .006)), (1.14, 1.25, .95)); x += w + U(.004, .022)
for x in (-1.6, 0, 1.6): put('beam2', x, .175, 1.3, ry(pi / 2), (1.32, 1, 1))
# ---- bags. Laid like bricks by tired men: longways, now and then one across, each course a little further in
def wall(x0, x1, z, y0, courses, face, gaps=(), torn=.05):
    for c in range(courses):
        x = x0 + (c % 2) * .27 + U(-.05, .05)
        while x < x1:
            across = R.random() < .10; w = .30 if across else .545
            if not any(a < x < b for a, b in gaps) and R.random() > torn + .10 * (c == courses - 1):
                sag = .020 * np.sin(x * .7 + z) + .014 * np.sin(x * 2.3); put(f'bag{R.integers(4)}', x + w / 2, y0 + c * .128 + sag + R.normal(0, .005), z + face * c * .045 + R.normal(0, .022), ry((pi / 2 if across else 0) + (pi if R.random() < .5 else 0) + R.normal(0, .07)) @ rz(R.normal(0, .035)) @ rx(R.normal(0, .06)), (U(.96, 1.05), U(.88, 1.04), U(.95, 1.08)))
            x += w * U(.96, 1.03)
wall(-46, 46, -.30, .20, 4, 1, gaps=((-2.35, 2.35),)); wall(-46, 46, -.62, .19, 2, 1, gaps=((-2.6, 2.6),), torn=.2); wall(-46, 46, 2.98, .22, 3, -1, gaps=((-2.35, 2.35),)); wall(-60, 60, -97.42, .17, 4, -1, torn=.07); wall(-60, 60, -97.10, .16, 2, -1, torn=.25); wall(-60, -5.7, -100.92, -.02, 3, 1); wall(-1.0, 60, -100.92, -.02, 3, 1)
for s in (-1, 1): [put(f'bag{R.integers(4)}', s * 2.45 + U(-.05, .05) + s * j * .05, .24 + c * .128, -.30 + j * .33, ry(pi / 2 + R.normal(0, .08))) for c in range(4) for j in range(2)]
for _ in range(46): z = pick(U(-1.6, -.8), U(-96.4, -95.0), U(-103, -101.4)); x = U(-26, 26); lie(f'bag{R.integers(4)}', x, z, sink=.045, roll=R.normal(0, .2)) if abs(x) > 2.4 or z < -5 else None
# ---- wire, in the two belts it always was in, with the same ways through
def wide_open(z, x): return any(abs(x - g) < 4.4 for g in ((-2.5, 9) if z > -60 else (-6, 3)))
for zc in (-37.4, -78.4):
    for row in range(3):
        x = -88 + row * 1.3
        while x < 88:
            if not wide_open(zc, x): z = zc + (row - 1) * .95 + U(-.2, .2); n = up(x, z, 1.2); put(f'wire{R.integers(2)}', x, h(x, z) - .02 + .55 * (row == 1), z, lean(n) @ ry(R.normal(0, .10) + pi * (R.random() < .5)) @ rx(U(0, 6.28) if 0 else R.normal(0, .10)), (U(.9, 1.1), U(.85, 1.12), U(.9, 1.1)))
            x += U(3.6, 4.2)
    for row in (-1.5, 0, 1.5):
        x = -88.0
        while x < 88:
            if not wide_open(zc, x): z = zc + row + U(-.2, .2); put('picket', x, h(x, z) + .02, z, rx(R.normal(0, .14)) @ rz(R.normal(0, .14)) @ ry(U(0, 6.28))); (R.random() < .72) and put('wirerun', x + 1.5, h(x + 1.5, z) + .02, z, ry(R.normal(0, .08)) @ rz(np.arctan2(h(x + 3, z) - h(x, z), 3)))
            x += U(2.9, 3.4)
for _ in range(60): z = pick(-37, -78) + R.normal(0, 4.5); x = U(-26, 26); lie('wirescrap', x, z, U(.8, 1.4))
# ---- trees that were
r = np.random.default_rng(77)
for i in range(150):
    near = i < 40; x = (r.random() * 2 - 1) * (40 if near else 150); z = -8 - r.random() * 84 if near else (-6 - r.random() * 90 if i < 105 else U(-165, -108) if i < 128 else U(8, 95))
    if abs(x) < (3.4 if z < 0 else 27) or (z < -100 and abs(x) < 18): continue
    put(f'trunk{pick(0, 1, 1, 2, 3, 4, 5, 5)}', x, h(x, z) - .02, z, rx(R.normal(0, .09)) @ rz(R.normal(0, .09)) @ ry(U(0, 6.28)), U(.85, 1.25))
for i in range(14): x = U(-30, 30); z = U(-90, -9); (abs(x) > 4.5) and lie(f'trunk{pick(0, 3, 5)}', x, z, U(.8, 1.0), sink=-.12, tip=pi / 2 + R.normal(0, .06))
# ---- broken wood, tins, hats, stones, earth
for i in range(330): x = R.normal(0, 13) if i % 2 else U(-34, 34); z = U(-96, -1.5); lie(pick('plank0', 'plank1', 'plank1', 'plank3', 'plank3', 'plank4', 'plank4', 'plank4', 'beam1'), x, z, U(.8, 1.15), sink=U(-.012, .02), roll=R.normal(0, .14), tip=R.normal(0, .10))
for i in range(22): x = pick(-1, 1) * U(2.2, 24); z = U(-94, -4); put(pick('beam0', 'beam1', 'plank0'), x, h(x, z) + .25, z, rx(R.normal(0, .5)) @ rz(pi / 2 + R.normal(0, .5)) @ ry(0))
for x, z, k in [(U(-18, 18), z, k) for k, n in (('duck1', 9), ('duck2', 7)) for z in U(-94, -4, n)]: lie(k, x, z, sink=-.03, roll=R.normal(0, .10), tip=R.normal(0, .10))
for hx, hz, hr, hd in holes:
    for j in range(int(9 + hr * 9)): a = U(0, 6.28); q = hr * (1 + abs(R.normal(0, .42))); x, z = hx + np.cos(a) * q, hz + np.sin(a) * q; (-97 < z < -.8) and lie(f'lump{R.integers(4)}', x, z, U(.05, .13) + .26 * R.random() ** 6, sink=.012)
for i in range(1500): x = R.normal(0, 9) if i % 3 else U(-46, 46); z = U(-97, -.9); lie(f'lump{R.integers(4)}', x, z, U(.025, .085) + .10 * R.random() ** 8, sink=.006)
for i in range(620): x = R.normal(0, 10); z = U(-97, 60); (z > 0 and abs(x) < 1.0) or (0 < z < 3.3) or lie(f'stone{R.integers(3)}', x, z, U(.025, .08) + .16 * R.random() ** 7, sink=.012)
for i in range(420): x = pick(-1, 1) * U(1.0, 7) ; z = U(3.6, 61); (abs(z - 64) < 3 and abs(x) < 3) or lie(f'lump{R.integers(4)}', x, z, U(.02, .07), sink=.006)
for k, n in (('hat0', 26), ('hat1', 12), ('tin0', 34), ('tin1', 34), ('case', 16), ('brass', 44), ('spade', 12)):
    for i in range(n): x = R.normal(0, 7); z = U(-96, -1.5); lie(k, x, z, 1, sink=.012 if k[0] in 'hb' else -.03 if k != 'spade' else -.03, roll=R.normal(0, .25) + (pi if k[:3] == 'hat' and R.random() < .4 else 0) if k[:3] in ('hat', 'bra') else 0, tip=pi / 2 + R.normal(0, .12) if k in ('tin0', 'tin1', 'case', 'spade') else 0)
for k, n in (('tin0', 10), ('tin1', 12), ('brass', 6), ('spade', 5), ('hat0', 7), ('plank1', 10), ('plank4', 14), ('beam1', 5), ('bag1', 8)):
    for i in range(n): x = pick(-1, 1) * U(1.3, 5.2); z = U(5, 60); lie(k, x, z, 1, sink=-.028 if k in ('tin0', 'tin1', 'spade') else .004 if k != 'bag1' else .03, tip=pi / 2 if k in ('tin0', 'tin1', 'spade') else 0)
# ---- what grew here
for i in range(900): z = U(-14, -1.2) if i % 3 == 0 else U(-95, 60); x = U(-40, 40); (abs(x) < 1.3 and z > 0) or (0 < z < 3.3) or h(x, z, 'G') > .35 or not dry(x, z) or (abs(x) < 6 and R.random() < .7) or lie(f'tuft{R.integers(3)}', x, z, U(.7, 1.35), sink=.015)
# ---- boards along the trench floors
for z0, y0, w in ((1.33, -2.03, 46), (-99.15, -1.73, 60)):
    x = -w
    while x < w: put(pick('duck0', 'duck1', 'duck2'), x, y0 + .035 + R.normal(0, .012), z0 + R.normal(0, .05), ry(R.normal(0, .03)) @ rz(R.normal(0, .02)) @ rx(R.normal(0, .03))); x += U(1.9, 2.05)
# ---- what holds the trench walls up: posts, then roofing iron or boards behind them, some of it fallen
def hold(z0, face, low, high, x0, x1, gaps=()):   # face: which way (in z) the wall looks
    open_ = lambda x, w=0: any(a - w < x < b + w for a, b in gaps); x = x0
    while x < x1:
        if not open_(x, .1): put('beam1', x + R.normal(0, .06), low - .10, z0 + face * (.13 + R.normal(0, .02)), rx(face * R.normal(.05, .03)) @ rz(pi / 2 + R.normal(0, .04)), (1.75 * (high - low) / 2.0, 1, 1)); 
        x += U(1.35, 1.75)
    x = x0
    while x < x1:
        w = 1.95; iron = R.random() < .55
        if not open_(x + w / 2, w / 2):
            if iron: [R.random() < .9 and put(f'corr{pick(0, 0, 1, 2)}', x + w / 2 + R.normal(0, .05), low + .02 + r_ * .66 + R.normal(0, .03), z0 + face * (.05 + .015 * r_ + R.normal(0, .008)), rx(-face * R.normal(.04, .02)) @ rz(R.normal(0, .025)), (1, 1.02, 1)) for r_ in range(int((high - low) / .66))]
            else: [R.random() < .86 and put(pick('plank0', 'plank5', 'plank2'), x + w / 2 + R.normal(0, .12), low + .10 + r_ * .235, z0 + face * (.055 + R.normal(0, .012)), rx(pi / 2 + R.normal(0, .05)) @ rz(0) @ np.eye(3), (U(1.0, 1.2) if r_ % 2 else .95, 1, 1.05)) for r_ in range(int((high - low) / .235))]
        x += w
hold(.12, 1, -2.08, .02, -34, 34, ((-2.2, 2.2),)); hold(2.55, -1, -2.08, .02, -34, 34, ((-2.2, 2.2),)); hold(-97.72, -1, -1.78, .05, -40, 40); hold(-100.55, 1, -1.78, .05, -40, 40, ((-5.4, -1.2),))
# ---- the yard before the works, and what came down off its front
for i in range(1500):
    q = R.random(); cx, sp, zz, dz = ((-6.4, 1.9, -111.1, .9), (4.6, 2.6, -111.2, .8), (0, 13.5, -111.0, 1.1), (0, 14, -106.5, 3.4))[0 if q < .34 else 1 if q < .55 else 2 if q < .84 else 3]; x = np.clip(R.normal(cx, sp), -15, 15); z = min(-103.0, max(-111.75, R.normal(zz, dz))); (abs(x + .4) < 1.2 and z < -109) or put(pick('brick0', 'brick0', 'brick0', 'brick1', 'brick1', 'brick1', 'brick2') if q < .84 else pick('brick0', 'brick1'), x, h(x, z) + (.42 * np.exp(-((x - cx) / sp) ** 2) * max(0, 1 - abs(z - zz) / 1.4) * U(0, 1) if q < .55 else 0) - .012, z, ry(U(0, 6.28)) @ rz(R.normal(0, .35)) @ rx(R.normal(0, .35)), U(.8, 1.15))
for i in range(16): x = pick(-1, 1) * U(2.5, 14); z = U(-111.3, -103.5); lie(pick('corr1', 'corr2', 'beam0', 'plank1', 'plank4', 'beam1'), x, z, 1, sink=-.02, tip=0 if i % 3 else R.normal(0, .1))
# ---- what stood here before, a long way off in the mist
for k, x, z, a in ((0, -58, -152, .3), (1, 44, -160, -.5), (2, -112, -118, .9), (0, 104, -98, 2.4), (2, 92, -26, -.8), (1, -128, -44, .6), (2, 60, -142, .2)): put(f'ruin{k}', x, h(x, z) - .35, z, ry(a) @ rz(.012), 1.0)
json.dump(out, open(OUT, 'w')); print({k: len(v) for k, v in sorted(out.items())}, sum(map(len, out.values())))
