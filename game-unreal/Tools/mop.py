# /// script
# dependencies = ["numpy","scipy"]
# ///
# mop.py OUTDIR : a cleaner's mop, wet, in two parts, the stick with its clamp and the cords, which stay on the floor while the stick leans: an ash handle, an iron clamp with a wing nut, two hundred cotton cords in twenty-four locks. Metres, y up, the floor at 0, the handle straight up from the middle. Ours, all of it
import sys, os
OUT = sys.argv[1]; here = os.path.dirname(os.path.abspath(__file__)); sys.argv = ['things.py', OUT, 'none']; exec(open(here + '/place/things.py').read().split("want = lambda")[0])
q = np.random.default_rng(64); T = Heap()
def take(o, m, T_=np.eye(3), at=(0, 0, 0)): [T.add(np.asarray(p) @ np.asarray(T_).T + at, i - int(i.min()), u, c, m) for p, i, u, c in zip(o.p, o.i, o.u, o.c)]
# the handle: turned ash, thicker in the middle than at its ends, polished where hands go
y = np.linspace(.205, 1.40, 60); r = .0138 + .0012 * np.sin((y - .2) / 1.2 * pi) - np.where(y > 1.385, (y - 1.385) * .5, 0); take(tube(np.stack([.0012 * np.sin(y * 5), y, .0010 * np.cos(y * 4)], -1), r, 20, vs=1.0), 0)
# the clamp: a socket, two jaws across it, a bolt and its nut
y = np.array([.172, .174, .215, .245, .247]); take(tube(np.stack([y * 0, y, y * 0], -1), np.array([.0205, .0215, .0190, .0172, .0165]), 22), 1)
for s in (-1, 1): take(box(.150, .034, .006, .0022, .006), 1, rot(x=s * .10), (0, .166, s * .0165))
take(tube(np.array([[.0, .166, -.034], [0, .166, .034]]), .0042, 10), 1); take(tube(np.array([[.0, .166, .021], [0, .166, .029]]), .0085, 6), 1); [take(box(.024, .010, .003, .0012, .004), 1, rot(z=s * .5), (s * .015, .166 + .006, .026)) for s in (-1, 1)]
T.save('mop_stick', 60, .001); T = Heap()
# the cords: they leave the clamp in a row, come down together and part on the floor, lock by lock, the upper ones over the lower
N = 24; n = 0
for k in range(N):
    a0 = 2 * pi * (k + q.uniform(-.28, .28)) / N; far = q.uniform(.20, .335) if k % 3 else q.uniform(.12, .19); curl = q.uniform(-1, 1) * .75; lay = (k * 7 % N) / N; s = np.linspace(0, 1, 34); x0 = np.array([.060 * np.cos(a0), .158, .012 * np.sign(np.sin(a0) + .01)])
    rr = np.interp(s, [0, .12, .28, .42, .56, .78, 1], [.0, .012, .036, .075, .125, far * .80, far]); rr = gf(rr, 1.6); yy = np.interp(s, [0, .12, .28, .42, .56, .78, 1], [.158, .118, .066, .030, .016 + .016 * lay, .009 + .010 * lay, .007 + .004 * lay]); yy = gf(yy, 1.6); yy[0] = .158; an = a0 + curl * s ** 2.2 + .16 * np.sin(s * q.uniform(6, 10) + q.uniform(0, 6)) * s
    G = np.stack([x0[0] * (1 - s) ** 3 + rr * np.cos(an), yy, x0[2] * (1 - s) ** 2 + rr * np.sin(an)], -1); tg = np.gradient(G, axis=0); tg /= np.linalg.norm(tg, axis=1, keepdims=True); sd = np.cross(tg, [0, 1, 0]); sd /= np.linalg.norm(sd, axis=1, keepdims=True) + 1e-9; up = np.cross(sd, tg)
    m = int(q.integers(8, 11))
    for j in range(m):
        b = 2 * pi * j / m + q.uniform(-.3, .3); w = .0062 + .0110 * s + .016 * np.maximum(s - .75, 0) * q.uniform(.2, 2.4); tw = b + s * q.uniform(2.0, 4.4) * (1 if k % 2 else -1); L = q.uniform(.86, 1.0); C = G + sd * (np.cos(tw) * w * 1.5)[:, None] + up * (np.sin(tw) * w * .72)[:, None]; C += noise(C * 1.0 + k * 3 + j, .05, 2, j)[..., None] * [.0022, .0008, .0022]; C[:, 1] = np.maximum(C[:, 1], .0044 + .0016 * (j % 3)); e = int(34 * L); take(tube(C[:e], .0042 * (1 - .22 * np.clip((s[:e] - .9) / .1, 0, 1)) * q.uniform(.9, 1.12), 7, c=(.2, 0, j / m, 0), vs=3.0), 0); n += 1
print(n, 'cords'); T.save('mop_cords', 60, .03)
