# lay.py PLATE.raw OUT.raw I0 : lays the real hand (hand.py) over the river pictures, lit by the same flame; 1280x720 rgb, 30 a second
import numpy as np, sys, math
W, H = 1280, 720; D = sys.argv[4] if len(sys.argv) > 4 else '.'; F = np.load(D + '/s_fire.npy').astype(np.float64); N = np.load(D + '/s_night.npy').astype(np.float64); y0, y1, x0, x1 = 170, 720, 440, 790
def nz(x, s): f = lambda k: (math.sin((k + s * 57.3) * 127.1) * 43758.5453) % 1; i = math.floor(x); q = x - i; q = q * q * (3 - 2 * q); return (f(i) * (1 - q) + f(i + 1) * q) * 2 - 1
gx, gy = np.meshgrid(np.arange(x0, x1) + .5, np.arange(y0, y1) + .5); vig = 1 - .20 * ((gx * 2 / W - 1) ** 2 + (gy * 2 / H - 1) ** 2)
def show(c): c = c * 4.2 * vig[..., None]; c = (c * (2.51 * c + .03)) / (c * (2.43 * c + .59) + .14); return np.clip(c, 0, 1) ** (1 / 2.2) * 255
def move(a, k, dy): # the picture closes in a little (k), and he breathes (dy, in dots)
    u = (gx - 640) / k + 640 - .5; v = (gy - 360 - dy) / k + 360 - .5; i, j = np.floor(u).astype(int), np.floor(v).astype(int); p, q = (u - i)[..., None], (v - j)[..., None]; g = lambda jj, ii: a[np.clip(jj, 0, H - 1), np.clip(ii, 0, W - 1)]; return (g(j, i) * (1 - p) + g(j, i + 1) * p) * (1 - q) + (g(j + 1, i) * (1 - p) + g(j + 1, i + 1) * p) * q
# in the dark a hole between thumb and finger looks like an eye: there the hand is closed
Cl = N.copy(); fr = Cl[..., 3] < .6; sn = np.zeros_like(fr); sn[0] = sn[:, 0] = sn[:, -1] = True; sn &= fr
while True:
    g2 = sn.copy(); g2[1:] |= sn[:-1]; g2[:-1] |= sn[1:]; g2[:, 1:] |= sn[:, :-1]; g2[:, :-1] |= sn[:, 1:]; g2 &= fr
    if (g2 == sn).all(): break
    sn = g2
hole = fr & ~sn; hole[1:] |= hole[:-1]; hole[:-1] |= hole[1:]; hole[:, 1:] |= hole[:, :-1]; hole[:, :-1] |= hole[:, 1:]; Cl[hole] = np.array([.0009, .0013, .0019, 1]); FC = F.copy(); FC[hole, 3] = 1
R = np.random.default_rng(5); fi, fo = open(sys.argv[1], 'rb'), open(sys.argv[2], 'wb'); n = int(sys.argv[3]); OUT, S = 4.63, 8.0; f0 = math.tan(math.radians(16)); Tx, Ty = -.0096 / 2.8138, None
while True:
    b = fi.read(W * H * 3)
    if len(b) < W * H * 3: break
    t = n / 30; P = np.frombuffer(b, np.uint8).reshape(H, W, 3).copy(); f = math.tan(math.radians(32 - .35 * t / S) / 2); k = f0 / f; dy = -.0020 * math.sin(t * 1.3659) / 2.81 * 640 / f0; u = t - .75; lit = 0 if u < 0 else min(1, u * 9) * (max(0, 1 - (t - OUT) * 9) if t > OUT else 1); fl = (1 + 2.6 * math.exp(-max(0, u) * 5)) * (1 + .10 * nz(t * 9, 1) + .05 * nz(t * 23, 2))
    g_ = min(1, max(0, (t - OUT - .12) / 1.35)); sink = 470 * (1 - (1 - g_) ** 4 * (1 + 4 * g_)) ; A, B = move(FC if t > OUT + .09 else F, k, dy + sink), move(Cl if t > OUT + .09 else N, k, dy + sink); al = np.clip(A[..., 3:], 0, 1) * (1.0 if u >= -1e-6 else 0.0);   # before the flame nobody sees it: the match itself shows the hand. And when it is out, the arm goes down once
    c = A[..., :3] * (lit * min(fl, 2.4) * 3.6) + B[..., :3] * (.75 - .15 * min(1, lit)); w_ = np.clip((gx - 530) / 150, 0, 1); w_ = w_ * w_ * (3 - 2 * w_); w_ = np.where(gy > 560, w_, 1); c = c * (.04 + .96 * w_)[..., None]   # the upper arm goes off into his own shadow
    q = P[y0:y1, x0:x1].astype(np.float64); s = show(c / np.maximum(al, .02)); q = q * (1 - al) + (s + (R.random(s.shape[:2]) + R.random(s.shape[:2]) - 1)[..., None] * 2.6) * al
    # the smoke after it, and the last red of the wood
    if t > OUT:
        e = math.sin(-.045); ty = -.1432 / 2.8138; v = (ty - math.tan(-.045)) ; ax = 640 + Tx * 640 / f; ay = 360 - v * 640 / f + dy; em = 0 if g_ > .12 else math.exp(-(t - OUT) * 3.2); q += np.exp(-((gx - ax) ** 2 + (gy - ay) ** 2) / 5.0)[..., None] * np.array([255, 70, 14]) * em
        sm = np.zeros(gx.shape)
        for te in np.arange(OUT + .03, min(t, OUT + 1.7), .022):
            g = t - te; r = 1.2 + 3.6 * g; X = ax + (7 * math.sin(te * 4.4 - g * 3.4) + 12 * math.sin(te * 1.9 + 1 - g * 2.1)) * min(1, g * .9) + 9 * g; Y = ay - 3 - 95 * g; sm += math.exp(-g * 1.0) * math.exp(-(te - OUT) * 1.3) * np.exp(-((gx - X) ** 2 + (gy - Y) ** 2) / (2 * r * r)) / r
        q = q + (np.array([104, 112, 128]) - q) * np.clip(sm * .22, 0, .42)[..., None]
    P[y0:y1, x0:x1] = np.clip(q + .5, 0, 255).astype(np.uint8); fo.write(P.tobytes()); n += 1
