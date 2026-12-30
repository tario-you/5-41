"""calm-poses.py IN OUT : who sits, waits or leans is still. These poses were eight pictures at four a second: a nod of a degree with a corner in it every two seconds, under everything a scene says ("he still like jitters his head around", 12-29, 7:40 PM). Now: one slow breath over 4.6 s, half as large, a pure wave with no corner."""
import json, sys, numpy as np
J = json.load(open(sys.argv[1])); P = J['poses']; N, SEC = 30, 4.6; QS = [i * 4 for i in range(17)] + [74]
CALM = {'sit': .5, 'sitsleep': .5, 'hold': .5, 'queue': .5, 'old': .5, 'desk': .5, 'crouch': .5, 'crouch0': .5, 'kneel': 1, 'idle': .5, 'idle0': .5}
for k, amp in CALM.items():
    p = P[k]; X = np.array(p['frames'], float); n = len(X)
    for q in QS:
        if q + 4 <= X.shape[1]:
            for i in range(1, n): X[i, q:q + 4] *= -1 if X[i, q:q + 4] @ X[i - 1, q:q + 4] < 0 else 1
    seam = np.abs(X[0] - X[-1]).max(); step = np.abs(np.diff(X, axis=0)).max(); F = np.fft.rfft(X, axis=0) / n; t = np.arange(N) / N; Y = F[0].real[None] + amp * 2 * np.real(F[1][None] * np.exp(2j * np.pi * t)[:, None])
    for q in QS:
        if q + 4 <= Y.shape[1]: Y[:, q:q + 4] /= np.linalg.norm(Y[:, q:q + 4], axis=1, keepdims=True)
    a = lambda A, j: np.degrees(2 * np.arccos(np.clip(np.abs((A[:, j * 4:j * 4 + 4] * A[:1, j * 4:j * 4 + 4]).sum(1)), 0, 1))).max()
    print(f"{k:9s} {n} at {p['fps']}: seam {seam:.4f} step {step:.4f} | back {a(X,1):.2f} -> {a(Y,1):.2f} deg, head {a(X,2):.2f} -> {a(Y,2):.2f}, hand {a(X,12):.2f} -> {a(Y,12):.2f}"); p['frames'] = Y.round(5).tolist(); p['fps'] = round(N / SEC, 4)
json.dump(J, open(sys.argv[2], 'w'), separators=(',', ':'))
