#!/bin/zsh
# long.sh [NIGHTS] : the chess in Unreal against the chess in the browser, night by night
G="${0:A:h:h:h}"; W=/tmp/541/541land; mkdir -p $W; node "$G/Tools/land/first.mjs" $W/js; clang++ -std=c++20 -O2 -o $W/long "$G/Tools/land/long.cpp" "$G/Source/FiveFortyOne/FFLong.cpp" "$G/Source/FiveFortyOne/FFRealm.cpp" || exit 1
for s in 4242:7 99:12345 777001:31 5:5; do $W/long ${s%:*} ${s#*:} ${1:-60} > $W/long-ue-${s%:*}.txt & node "$G/Tools/land/long.mjs" $W/js ${s%:*} ${s#*:} ${1:-60} > $W/long-js-${s%:*}.txt & wait; done
python3 - $W <<'P'
import sys, json
for s in ('4242', '99', '777001', '5'):
    A, B = ([json.loads(l) for l in open(f'{sys.argv[1]}/long-{k}-{s}.txt')] for k in ('js', 'ue')); n = next((i for i, (a, b) in enumerate(zip(A, B)) if a != b), None); print(s, len(A), len(B), 'nights;', 'the same throughout' if n is None and len(A) == len(B) else f'differs from night {n}'); w = sum(len(a[5]) - (A[i - 1] and len(A[i - 1][5])) for i, a in enumerate(A) if i)
    print('   worlds', len(A[-1][5]), 'taken', len(A[-1][3]), 'lost', len(A[-1][4]), 'moves', A[-1][2], '| overnight:', sorted({x for a in A for x in a[-1] if x and x[0].islower()})[:8]); 
    if n is not None: [print('  ', k, [q for q in zip(a, b) if q[0] != q[1]][:3] if False else '', str(a)[:700], '\n      ', str(b)[:700]) for k, (a, b) in enumerate(zip(A, B)) if k == n]
P
