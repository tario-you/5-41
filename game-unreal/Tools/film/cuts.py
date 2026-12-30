#!/usr/bin/env python3
"""cuts.py LOG... : from the JERK lines (FFHero with the logging of 12-29): at each jump of the lens over half a metre or over ten degrees, how far the NEXT picture turns away again. A clean cut stays where it lands."""
import re, sys
for f in sys.argv[1:]:
    J = []
    for l in open(f, encoding='utf8', errors='replace'):
        m = re.search(r'JERK T ([\d.]+) dpitch ([-\d.]+) dz ([-\d.]+) dyaw ([-\d.]+) .*Pitch ([-\d.]+) Want ([-\d.]+).*Fov ([\d.]+)', l)
        if m: J.append(tuple(map(float, m.groups())))
    T = {round(j[0] * 30): j for j in J}; n = bad = 0; prev = -9
    for j in J:
        k = round(j[0] * 30)
        if j[0] < 1 or (abs(j[2]) < 25 and abs(j[1]) + abs(j[3]) < 9) or k == prev + 1: continue
        prev = k; n += 1; a = T.get(k + 1); off = (abs(a[1]) + abs(a[3])) if a else 0; bad += off > 2
        print(f"  {j[0]:7.2f} s  jumps {j[1]:+6.1f} up {j[3]:+7.1f} round, lens {j[6]:.0f}; next picture turns {off:.1f} more{'   WRONG' if off > 2 else ''}")
    print(f"{f.split('/')[-2]}: {n} cuts, {bad} with a wrong first picture")
