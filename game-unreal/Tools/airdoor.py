# /// script
# dependencies = ["numpy","scipy","pillow"]
# ///
# airdoor.py OUTDIR : the round door of the officers' shelter: a riveted frame, a dished door with eight ribs, twelve clamps, two hinges, a grille to speak through, a handwheel the notice hangs from. Its paint is worn where hands and clamps go and rusts below every rivet. Metres, its middle at 0, the wall at z 0, looking at +z. Ours, all of it
import sys, os
OUT = sys.argv[1]; here = os.path.dirname(os.path.abspath(__file__)); FONT = here + '/../Content/Fonts/Besley-Bold.ttf'; sys.argv = ['things.py', OUT, 'none']; exec(open(here + '/place/things.py').read().split("want = lambda")[0])
from PIL import Image, ImageDraw, ImageFont
E = 1.33; q = np.random.default_rng(32)
smooth = lambda x: np.clip(x, 0, 1) ** 2 * (3 - 2 * np.clip(x, 0, 1))
def plate(d, h, b=.012): return h * (1 - (1 - np.clip(-d / b, 0, 1)) ** 2) ** .5        # d: how far outside its edge. A plate h thick with a round edge b wide
def bar(x, y, L, W): return np.maximum(np.abs(x) - L / 2, np.abs(y) - W / 2)
def dome(x, y, r, h): return h * np.sqrt(np.clip(1 - (x * x + y * y) / (r * r), 0, 1))
rivets = []; bolts = []
for k in range(32): a = 2 * pi * (k + .5) / 32; rivets.append((1.215 * np.cos(a), 1.215 * np.sin(a), .021, .015))
for k in range(8):
    a = 2 * pi * (k + .5) / 8
    for t in np.arange(.30, .92, .088):
        for s in (-1, 1):
            x, y = t * np.cos(a) - s * .048 * np.sin(a), t * np.sin(a) + s * .048 * np.cos(a)
            if not (x < -.56 and abs(abs(y) - .42) < .095): rivets.append((x, y, .0125, .0085))   # (none under the straps)
for k in range(8): a = 2 * pi * k / 8; rivets.append((.158 * np.cos(a), .158 * np.sin(a), .0155, .012))
for s in (-1, 1): [rivets.append((x, s * .42, .0155, .011)) for x in (-.93, -.83, -.73, -.64)]
def shape(X, Y):
    r = np.hypot(X, Y); z = np.full_like(r, .004); z = np.maximum(z, plate(np.abs(r - 1.21) - .105, .085)); z = np.maximum(z, np.where(r < 1.09, plate(r - 1.087, .150, .02), 0)); inside = smooth((.955 - r) / .018); z = z - inside * .030; z += np.where(r < .95, .045 * (1 - (r / .95) ** 2), 0)
    for k in range(8):   # ribs, each on a flange of its own
        a = 2 * pi * (k + .5) / 8; u, v = X * np.cos(a) + Y * np.sin(a), -X * np.sin(a) + Y * np.cos(a); z += plate(bar(u - .565, v, .77, .130), .010, .005); z += plate(bar(u - .555, v, .74, .046 + .012 * np.clip((.9 - u) / .7, 0, 1)), .044 - .014 * np.clip((u - .3) / .6, 0, 1), .010)
    z = np.maximum(z, np.where(r < .24, .165 + plate(r - .200, .050, .016), 0)); z = np.maximum(z, np.where(r < .10, .215 + plate(r - .075, .030, .012), 0))
    for s in (-1, 1):   # the straps of the hinges
        w = .105 + .05 * np.clip((-X - .60) / .5, 0, 1); d = np.maximum(np.abs(Y - s * .42) - w / 2, np.maximum(-.600 - X * -1 - 0 * X, X + .585) * 1.0); d = np.maximum(np.abs(Y - s * .42) - w / 2, np.maximum(X + .585, -1.17 - X)); z = np.where(d < 0, np.maximum(z, .152 + plate(d, .026, .008)), z)
    for k in range(12):   # what holds it shut: a forged clamp from the door over on to the frame
        a = 2 * pi * k / 12
        if abs(np.sin(a)) < .6 and np.cos(a) < 0: continue
        u, v = X * np.cos(a) + Y * np.sin(a), -X * np.sin(a) + Y * np.cos(a); w = .040 - .013 * np.clip((u - 1.02) / .15, 0, 1); d = np.maximum(np.abs(v) - w, np.maximum(.985 - u, u - 1.172)); z = np.where(d < 0, np.maximum(z, .150 + plate(d, .048 - .016 * np.clip((u - 1.05) / .1, 0, 1), .014)), z); z = np.maximum(z, np.where(np.hypot(u - 1.018, v) < .030, .198 + dome(u - 1.018, v, .030, .020), 0))
    gx, gy = X, Y - .585; g = np.hypot(gx, gy); z = np.where(g < .125, np.maximum(z, .158 + plate(g - .122, .034, .010)), z); hole = np.zeros_like(z)   # the grille
    for i in range(-3, 4):
        for j in range(-3, 4):
            hx, hy = (i + .5 * (j % 2)) * .030, j * .026
            if np.hypot(hx, hy) < .082: hole = np.maximum(hole, smooth((.0098 - np.hypot(gx - hx, gy - hy)) / .0035))
    z = z - hole * .030
    for x0, y0, a, h in rivets: near = (np.abs(X - x0) < a) & (np.abs(Y - y0) < a); z[near] += dome(X[near] - x0, Y[near] - y0, a, h)
    return z, hole
# ---- the paint: drawn from the same shape, so that it is worn where it stands out and rusts where water runs
S = 2048; t = (np.arange(S) + .5) / S * 2 * E - E; X, Y = np.meshgrid(t, -t); Z, hole = shape(X, Y); px = 2 * E / S; r = np.hypot(X, Y); P3 = np.stack([X, Y, Z], -1)
out = np.clip((Z - gf(Z, 9)) / .006, -1, 1); fine = np.clip((Z - gf(Z, 3)) / .0022, -1, 1); low = np.clip((gf(Z, 22) - Z) / .02, 0, 1); n1, n2, n3 = noise(P3, .34, 5, 1), noise(P3 + 9, .055, 4, 2), noise(P3 + 21, .014, 3, 3)
brass = (np.hypot(X, Y - .585) < .124).astype(np.float32); hands = np.exp(-((np.hypot(X, Y) - .30) / .10) ** 2) * .55 + np.exp(-((r - 1.04) / .05) ** 2) * .30
chip = smooth((np.maximum(out, 0) * .95 + np.maximum(fine, 0) * .75 + n2 * .30 + n1 * .20 + hands - 1.22) / .20); under = smooth((np.maximum(out, 0) * .95 + np.maximum(fine, 0) * .75 + n2 * .30 + n1 * .20 + hands - .98) / .20)
src = np.zeros((S, S), np.float32)   # where water stands and gets under the paint: below rivets, under edges, out of the gap round the door
for x0, y0, a, h in rivets: d = np.hypot(X - x0, Y - (y0 - a * .8)); near = d < a * 1.5; src[near] += (1 - d[near] / (a * 1.5)) * q.uniform(.1, 1.0)
gap = np.exp(-((r - 1.098) / .010) ** 2); src += gap * np.clip(.6 + n1 * .5, 0, 1.2) * (Y < .5) + np.clip(-np.gradient(gf(Z, 1.2), axis=0) / px * .5, 0, 1) * .16
run = np.zeros_like(src); acc = np.zeros(S, np.float32); wob = noise(np.stack([X[0] * 1.0, X[0] * 0, X[0] * 0], -1), .05, 3, 5)
for i in range(S): acc = np.maximum(acc * .9905, src[i]); run[i] = acc   # it runs down
run = gf(run, (3, 1.3)) * np.clip(.75 + noise(np.stack([X * 9, Y * .5, X * 0], -1), .30, 3, 8) * .55, 0, 1.4); rust = np.clip(run * .95 + chip * .30 + smooth((low + n1 * .35 - .62) / .3) * .5, 0, 1)
paint = np.array([.066, .083, .069]) * (1 + .13 * n1[..., None] + .05 * n2[..., None]) * (1 - .10 * np.clip(-Y, 0, 1))[..., None]; lead = np.array([.215, .062, .032]) * (1 + .16 * n2[..., None]); steel = np.array([.29, .275, .255]) * (1 + .10 * n3[..., None]); rusty = np.stack([.150 + .05 * n2, .052 + .018 * n2, .017 + .004 * n2], -1) * (1 + .22 * n3[..., None])
im = Image.new('L', (S, S), 0); dr = ImageDraw.Draw(im); f = ImageFont.truetype(FONT, 118); w_ = dr.textlength('HOLDS 32', font=f); dr.text((S / 2 - w_ / 2, S * (.5 + .56 / (2 * E)) - 60), 'HOLDS 32', fill=255, font=f); word = np.asarray(im, np.float32) / 255 * np.clip(1.15 - .55 * np.clip(n2, 0, 2) - .3 * np.clip(n1, 0, 2), 0, 1) * .85
c = paint; c = c + (np.array([.62, .60, .53]) * (1 - .15 * np.clip(n2, 0, 1))[..., None] - c) * word[..., None]; c = c + (lead - c) * under[..., None]; c = c + (steel - c) * chip[..., None]; c = c + (rusty - c) * (rust * (1 - .55 * chip))[..., None]; bc = np.array([.46, .285, .085]) * (1 + .12 * n2[..., None]); green = smooth((low + n2 * .3 - .35) / .4)[..., None]; bc = bc + (np.array([.10, .115, .075]) - bc) * green * .7; c = c + (bc - c) * brass[..., None]
grime = np.clip(low * .75 + smooth((n1 - .7) / 1.2) * .22, 0, .85); c = c * (1 - .62 * grime)[..., None] * (1 - .92 * hole)[..., None]
rough = .47 + .07 * n2 + .05 * n3; rough = rough + (.62 - rough) * under; rough = rough + (.36 + .07 * n3 - rough) * chip; rough = rough + (.88 - rough) * rust * (1 - .5 * chip); rough = rough + (.31 + .10 * np.clip(n2, 0, 1) + .3 * green[..., 0] - rough) * brass; rough = rough + (.86 - rough) * grime * .7
metal = np.clip(chip * (1 - rust), 0, 1); metal = metal + ((1 - .6 * green[..., 0]) - metal) * brass; ao = np.clip(1 - np.clip((gf(Z, 14) - Z) / .030, 0, 1) * .75 - hole * .6, 0, 1)
d = n3 * .00010 + n2 * .00022 - under * .00020 - chip * .00012 + rust * (n3 * .00030 + .0002) + gf(q.normal(size=(S, S)), .9) * .00010; gx, gy = np.gradient(d, px, axis=1), np.gradient(d, px, axis=0); nm = np.stack([-gx, -gy, np.ones_like(gx)], -1); nm /= np.linalg.norm(nm, axis=-1, keepdims=True)
srgb = lambda v: np.where(v <= .0031308, v * 12.92, 1.055 * np.clip(v, 1e-6, 1) ** (1 / 2.4) - .055); w8 = lambda a, n: Image.fromarray((np.clip(a, 0, 1) * 255 + .5).astype(np.uint8)).save(f'{OUT}/{n}.png')
w8(srgb(np.clip(c, 0, 1)), 'airdoor_c'); w8(nm * .5 + .5, 'airdoor_n'); w8(np.stack([ao, np.clip(rough, .05, 1), np.clip(metal, 0, 1)], -1), 'airdoor_m')
# ---- the door itself, the same shape in iron
T = Heap(); N = 820; g = np.linspace(-E, E, N); X, Y = np.meshgrid(g, g); Z, _ = shape(X, Y); i = grid(N, N); mid = np.stack([X, Y], -1).reshape(-1, 2)[i].mean(1); i = i[np.hypot(mid[:, 0], mid[:, 1]) < 1.318]; p = np.stack([X, Y, Z], -1); f = np.cross(p.reshape(-1, 3)[i[:, 1]] - p.reshape(-1, 3)[i[:, 0]], p.reshape(-1, 3)[i[:, 2]] - p.reshape(-1, 3)[i[:, 0]]); i = i if f[:, 2].sum() > 0 else i[:, ::-1]
at = lambda p: np.stack([(p[..., 0] + E) / (2 * E), (E - p[..., 1]) / (2 * E)], -1); T.add(p, i, at(p), (0, 0, 0, 0), 0)
def take(o, m, T_=np.eye(3), to=(0, 0, 0), planar=False):
    for p, i, u, c in zip(o.p, o.i, o.u, o.c): p = np.asarray(p) @ np.asarray(T_).T + to; T.add(p, i - int(i.min()), at(p) if planar else u, (.15, .3, .5, 0), m)
for s in (-1, 1):   # the knuckles
    y = np.array([-.185, -.183, -.175, .175, .183, .185]); take(tube(np.stack([y * 0 - 1.225, y + s * .42, y * 0 + .165], -1), np.array([.046, .056, .062, .062, .056, .046]), 28), 0, planar=True); y = np.array([-.245, -.240, -.225, .225, .240, .245]); take(tube(np.stack([y * 0 - 1.225, y + s * .42, y * 0 + .165], -1), np.array([.012, .026, .031, .031, .026, .012]), 20), 1)
# the wheel: a rim, five bent spokes, a hub on its shaft
a = np.linspace(0, 2 * pi, 121); take(tube(np.stack([.300 * np.cos(a), .300 * np.sin(a), a * 0 + .318], -1), .0165 + .0008 * np.cos(a * 30), 14), 2)
for k in range(5): b = 2 * pi * k / 5 + .3; s = np.linspace(.03, .297, 24); an = b + .42 * ((s - .03) / .267) ** 1.6; take(tube(np.stack([s * np.cos(an), s * np.sin(an), .318 - .030 * np.sin((s - .03) / .267 * pi) * 0 - .022 * (1 - s / .3)], -1), .0118 - .003 * np.sin((s - .03) / .267 * pi), 12), 2)
z = np.array([.18, .205, .262, .268, .318, .330, .334]); take(tube(np.stack([z * 0, z * 0, z], -1), np.array([.030, .030, .028, .052, .052, .044, .030]), 26), 2); take(tube(np.array([[0, 0, .332], [0, 0, .346]]), .019, 6), 1)
T.save('airdoor', 38, .0001)
