#!/usr/bin/env python3
"""hands.py LOG... : from the HAND lines (hands-ed.sh): stretches of one to three pictures in which a hand stands inside the picture though it was not there before nor after, and jumps of a hand of more than 25 cm from one picture to the next inside the picture."""
import re, sys, math
for f in sys.argv[1:]:
    P = []
    for l in open(f, encoding='utf8', errors='replace'):
        m = re.search(r'HAND ([\d.]+) fov ([\d.]+) L (\S+) (\S+) (\S+) R (\S+) (\S+) (\S+) reach (\d) lean (\S+)', l)
        if m: P.append(list(map(float, m.groups())))
    def seen(p, i):
        x, y, z = p[2 + i:5 + i]; h = math.tan(math.radians(p[1] / 2)); return x > 5 and abs(z) < x * h and abs(y) < x * h * 16 / 9
    out = []; F = {}
    for p in P: F[round(p[0] * 30)] = p
    K = sorted(F)
    for i, n in (0, 'left'), (3, 'right'):
        run = []
        for k in K + [K[-1] + 99] if K else []:
            on = k in F and seen(F[k], i)
            if on and (not run or run[-1] == k - 1): run.append(k); continue
            if run and len(run) <= 3: a = F[run[0]]; out.append(f"{run[0] / 30:.2f} s {n} in the picture for {len(run)} (at {a[2 + i]:.0f} {a[3 + i]:.0f} {a[4 + i]:.0f}, lean {a[9]:.2f})")
            run = [k] if on else []
        for k in K:
            if k + 1 in F and (seen(F[k], i) or seen(F[k + 1], i)):
                d = math.dist(F[k][2 + i:5 + i], F[k + 1][2 + i:5 + i])
                if d > 25: out.append(f"{(k + 1) / 30:.2f} s {n} jumps {d:.0f} cm")
    print(f"{f.split('/')[-2]}: {len(P)} pictures with arms; " + ('; '.join(sorted(out, key=lambda s: float(s.split()[0]))[:40]) or 'nothing stands alone'))
