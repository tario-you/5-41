#!/usr/bin/env python3
"""flash.py FILM... : pictures that stand alone. One to three pictures in which a part of the picture is something else than in the one before AND the one after them, though those two agree there: arms across the lens, a thing drawn in the wrong place.
A contact sheet misses them (12-29: arms across the lens in 14 and 13, one picture each, found by the town chat, missed by me). Known case: 12% of the picture, against under 1% in the pictures round it.
And a cut whose second picture is another than its first (28: a black sky for one picture).
It prints seconds, how many pictures, which share; then look at them: ffmpeg -ss T -i FILM -frames:v 1 -vf scale=480:-1,tile=4x2 OUT.jpg. Needs numpy (/tmp/541/fish/v/bin/python)."""
import sys, subprocess, numpy as np
W, H = 160, 90
def pictures(f):
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-threads', '3', '-i', f, '-vf', f'scale={W}:{H}:flags=area', '-pix_fmt', 'rgb24', '-f', 'rawvideo', '-'], stdout=subprocess.PIPE); n = W * H * 3
    while True:
        b = p.stdout.read(n)
        if len(b) < n: break
        yield np.frombuffer(b, np.uint8).reshape(H, W, 3).astype(np.int16)
def off(a, b): return np.abs(a - b).max(axis=2)
def look(f):
    P = list(pictures(f)); N = len(P); D = [np.zeros((H, W), np.int16)] + [off(P[i], P[i - 1]) for i in range(1, N)]; S = np.array([(d > 28).mean() for d in D]); out = []
    for k in (1, 2, 3):
        A = np.zeros(N)
        for i in range(1, N - k):
            if S[i] > .02 and S[i + k] > .02: A[i] = ((D[i] > 28) & (D[i + k] > 28) & (off(P[i - 1], P[i + k]) < 40)).mean()
        for i in np.nonzero(A > .02)[0]:
            r = np.concatenate([A[max(0, i - 8):i], A[i + 1:i + 9]]); 
            if A[i] > 3 * np.sort(r)[-2] and not any(abs(i - j) <= 3 for j, *_ in out): out.append((i, k, A[i], 'alone'))
    for i in range(1, N - 3):
        if S[i] > .5 and S[i + 1] > .08 and S[i + 2] < .35 * S[i + 1] and not any(j == i for j, *_ in out): out.append((i, 1, S[i + 1], 'first after a cut, then another'))
    return f"{f.split('/')[-1]} {N} pictures: " + ('; '.join(f'{i / 30:.2f} s ({k}, {a:.0%}, {w})' for i, k, a, w in sorted(out)) or 'none stands alone')
if __name__ == '__main__':
    for f in sys.argv[1:]: print(look(f), flush=True)
