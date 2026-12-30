# /// script
# dependencies = ["numpy","scipy"]
# ///
# shards.py OUTDIR : five pieces of broken window glass, a hand to two hands long, 5 mm thick, conchoidal along the break: shard0 to shard4. Metres, lying flat, the middle at 0
import sys, os
OUT = sys.argv[1]; here = os.path.dirname(os.path.abspath(__file__)); sys.argv = ['things.py', OUT, 'none']; exec(open(here + '/place/things.py').read().split("want = lambda")[0])
q = np.random.default_rng(71)
for k in range(5):
    n = [3, 4, 4, 5, 3][k]; L = [.24, .19, .30, .15, .36][k]; W_ = [.09, .13, .10, .12, .05][k]; a = np.sort(q.uniform(0, 2 * pi, n)) if k % 2 else np.arange(n) * 2 * pi / n + q.uniform(-.3, .3, n); C = np.stack([np.cos(a) * L, np.sin(a) * W_ * q.uniform(.7, 1.3, n)], -1); C -= C.mean(0)
    E_ = []
    for i in range(n):   # the edge between two corners: not straight, a snapped curve with a nick or two
        A, B = C[i], C[(i + 1) % n]; d = B - A; l = np.linalg.norm(d); nn = np.array([d[1], -d[0]]) / l; m = max(6, int(l / .012)); s = np.linspace(0, 1, m, endpoint=False); bow = q.uniform(-.07, .07) * l * np.sin(pi * s) + gf(q.normal(size=m), 1.2) * .0030 * np.sin(pi * s); E_.append(A + d * s[:, None] + nn * bow[:, None])
    P = np.concatenate(E_); m = len(P); t = .0025; o = Heap(); inn = P * (1 - .0032 / np.linalg.norm(P, axis=1, keepdims=True)); up = lambda p, y: np.stack([p[:, 0], np.full(len(p), y) if np.isscalar(y) else y, p[:, 1]], -1)
    for s in (1, -1): V = np.r_[[[0, s * t, 0]], up(inn, s * t)]; i = np.stack([np.zeros(m, int), np.arange(m) + 1, (np.arange(m) + 1) % m + 1], -1); o.add(V, i if s < 0 else i[:, ::-1], V[:, [0, 2]])
    for y0, y1, p0, p1 in ((t, 0, inn, P), (0, -t, P, inn)): V = np.r_[up(p0, y0), up(p1, y1)]; j = np.arange(m); jj = (j + 1) % m; i = np.r_[np.stack([j, jj, j + m], -1), np.stack([jj, jj + m, j + m], -1)]; o.add(V, i, V[:, [0, 2]], m=1)
    o.save(f'shard{k}', 20, .0001)
