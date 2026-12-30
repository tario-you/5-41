# cost.py LOG [least ms] [depth] : one -FFCost reading as a short tree: what every part of a frame takes of the card
import sys, re
least = float(sys.argv[2]) if len(sys.argv) > 2 else .35; deep = int(sys.argv[3]) if len(sys.argv) > 3 else 7; tot = 0
for l in open(sys.argv[1], errors='ignore'):
    if 'Frame Time ' in l: print(l.split('- ')[-1].strip())
    if '┃' not in l or ' ms' not in l: continue
    c = l.split('┃'); m = re.findall(r'([\d.]+) ms', c[2] if len(c) > 2 else ''); n = c[-2] if c[-1].strip() == '' else c[-1]
    if m and float(m[-1]) >= least:
        d = (len(n) - len(n.lstrip(' │├└─┊'))) // 2
        if d <= deep: print('%6.2f %s%s' % (float(m[-1]), '  ' * d, n.strip(' │├└─┊')[:80]))
