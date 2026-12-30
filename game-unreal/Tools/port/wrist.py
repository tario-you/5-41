# wrist.py short.json [SHOT...] : how far each hand of the short is bent off its forearm, from the arm of FFFigure.cpp (Stretch): shoulder, two bones, elbow down. "that's not natural at all" (Tario, 12-29, 8:00 PM): 28 degrees at most.
import json, sys, numpy as np
U = lambda v: np.array(v, float) / np.linalg.norm(v)
SH = {0: np.array([19.9, -15.6, -21.3]), 1: np.array([-20.9, -14.4, -21.9])}   # his left, his right shoulder, from between his eyes (faces/film/tell, s06)
LA, LB, PALM, POLE = 28., 25., 9., np.array([0, -.35, -1.])
def arm(side, to, f, n, pole=POLE):
    f = U(f); n = np.array(n, float); n = U(n - f * (n @ f)); W = np.array(to, float) - f * PALM * .72 - n * 2.2; S = SH[side].copy(); d = W - S; far = np.linalg.norm(d) - (LA + LB) * .84
    if far > 0: S += U(d) * min(far, 7); d = W - S
    L = np.clip(np.linalg.norm(d), abs(LA - LB) + .5, LA + LB - .15); d = U(d); W = S + d * L; p = U(pole - d * (pole @ d)); c = np.clip((LA * LA + L * L - LB * LB) / (2 * LA * L), -1, 1); E = S + d * LA * c + p * LA * np.sqrt(1 - c * c); D = U(W - E); return np.degrees(np.arccos(np.clip(D @ f, -1, 1))), D, E, W
if __name__ == '__main__':
    J = json.load(open(sys.argv[1]))['shots']
    for k, s in J.items():
        if sys.argv[2:] and k not in sys.argv[2:]: continue
        for r in s.get('reach', []):
            K = np.array(r['keys'], float); K = K[K[:, 0] <= s['secs']]; A = [arm(r['side'], q[1:4], q[4:7], q[7:10]) for q in K]; a = np.array([x[0] for x in A]); print(f"{k:4s} hand {r['side']}: bent {a.min():.0f} to {a.max():.0f} degrees off the forearm;", ' '.join('%.1fs:%.0f' % (K[i, 0], a[i]) for i in range(0, len(K), max(1, len(K) // 8))), '| forearm points', A[len(A) * 3 // 4][1].round(2), 'fingers', U(K[len(A) * 3 // 4][4:7]).round(2))
