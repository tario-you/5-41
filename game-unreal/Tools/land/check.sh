#!/bin/zsh
# check.sh [HOURS] : the country in Unreal against the country in the browser: same land, same dice, same plan, every number of every hour
G="${0:A:h:h:h}"; W=/tmp/541/541land; mkdir -p $W; node "$G/Tools/land/first.mjs" $W/js; clang++ -std=c++20 -O2 -o $W/play "$G/Tools/land/play.cpp" "$G/Source/FiveFortyOne/FFRealm.cpp" || exit 1
for s in 4242:7 99:12345 777001:31; do $W/play ${s%:*} ${s#*:} ${1:-400} > $W/ue-${s%:*}.txt & node "$G/Tools/land/play.mjs" $W/js ${s%:*} ${s#*:} ${1:-400} > $W/js-${s%:*}.txt & done; wait
python3 - $W <<'P'
import sys, json, math
W = sys.argv[1]; names = 'day h money debt infl pop hunger sleepless unrest health belief tension army killed starved passed unburied strike coup'.split()
for s in ('4242', '99', '777001'):
    A = [l.rstrip('\n') for l in open(f'{W}/js-{s}.txt')]; B = [l.rstrip('\n') for l in open(f'{W}/ue-{s}.txt')]; bad = 0; worst = 0; ev = {}
    if len(A) != len(B): print(s, 'lines', len(A), len(B))
    for i, (a, b) in enumerate(zip(A, B)):
        if i == 0:
            x, y = json.loads(a), json.loads(b); print(s, 'people, nations, seats, land, what is under it:', [p == q for p, q in zip(x, y)]); [print('  first game', p[:160], '\n  here      ', q[:160]) for p, q in zip(x, y) if p != q][:1]; continue
        (na, _, ea), (nb, _, eb) = a.partition('] '), b.partition('] '); x, y = json.loads(na.rstrip(']') + ']'), json.loads(nb.rstrip(']') + ']')
        for e in ea.split(','): ev[e] = ev.get(e, 0) + (e != '')
        d = [(k, p, q) for k, (p, q) in enumerate(zip(x, y)) if not math.isclose(p, q, rel_tol=1e-7, abs_tol=1e-7)]; worst = max([worst] + [abs(p - q) / max(1, abs(p)) for p, q in zip(x, y)])
        if (d or ea != eb) and bad < 2: print(s, 'line', i, 'differs:', [(names[k] if k < len(names) else k, p, q) for k, p, q in d[:5]], ea, '|', eb)
        bad += bool(d or ea != eb)
    print(s, len(A) - 1, 'lines,', bad, 'different; furthest apart', f'{worst:.1e};', 'what happened', {k: v for k, v in ev.items() if k})
P
