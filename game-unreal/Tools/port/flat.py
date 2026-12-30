"""flat.py TAKES [SCENE...] : are the new lines played as well as the ones Tario has heard and not hated? Every chosen take beside the tent and the ward (the yardstick, 12-27): how far the voice travels, its pace, whether it is played as the brief asks, whether it is still the same person.
Then the lines to do over, with the reason: FLAT (travels less than the yardstick's lowest tenth, and the brief does not ask for that), CUT (no end of its own, or the sound is on at full strength at its very first or last moment), CLIPPED (samples stuck at the top), WORDS, SLOW or FAST, SOMEBODY ELSE.
The last line is their names with commas between, for: perform.sh TAKES --lines THAT --seed 200"""
import json, re, sys
from pathlib import Path
import numpy as np, soundfile as sf
HERE, D, WANT = Path(__file__).resolve().parent, Path(sys.argv[1]), sys.argv[2:]; S, C = json.loads((HERE / 'scenes.json').read_text('utf8')), json.loads((D / 'choice.json').read_text('utf8'))
at = lambda v, p: float(np.percentile(v, p)) if len(v) else 0.; pace = lambda p: len(p['text'].split()) / max(.3, p['secs']); quiet = lambda p: re.search('whisper|flat|numb|dead tired|deadpan|hollow|dying|under (his|her) breath|monoton|mechanical|recording', p['how'].lower())
rows = {k: p for k, p in C.items() if k.split('/')[0] in S}; yard = [p for k, p in rows.items() if k.split('/')[0] in ('tent', 'ward')]; heard = [p['range'] for p in yard if p['range'] and not quiet(p) and len(p['text'].split()) > 3]; LOW = min(6.9, at(heard, 10))   # 6.9 was the lowest tenth of what he had heard by 12-28; done over, the yardstick itself gets better, and lines that were fine would not be any more
def edge(k, p):
    y, r = sf.read(D / 'full' / f"{k.replace('/', '_')}-{p['take']}.wav"); top = np.abs(y).max() + 1e-6; e = lambda x: float(np.sqrt((x ** 2).mean())) / top; n = int(.02 * r)
    return e(y[:n]), e(y[-n:]), int((np.abs(y) > .999 * top).sum())
def why(k, p):
    a, z, stuck = edge(k, p); n = len(p['text'].split()); w = []
    if n > 3 and not quiet(p) and p['range'] < LOW: w.append(f"FLAT {p['range']}")
    if not p['whole'] or z > .12 or a > .25: w.append(f'CUT {a:.2f} {z:.2f}')
    if stuck > 12: w.append(f'CLIPPED {stuck}')
    if p['same'] <= (.93 if n > 2 else .72): w.append(f"WORDS {p['same']:.2f} heard: {p['said'][:70]}")
    if n > 4 and pace(p) < .8: w.append(f'SLOW {pace(p):.1f}')
    if n > 4 and pace(p) > 4.2: w.append(f'FAST {pace(p):.1f}')
    if p['own'] < .25 or p['off'] > 6: w.append(f"SOMEBODY ELSE {p['own']:.2f} {p['off']}")
    if p['want'] - p['feel'] > .22: w.append(f"FEELING {p['feel']:.2f} of {p['want']:.2f}")
    return w
def line(name, P): print(f"{name:12}{len(P):4} lines  travels {at([p['range'] for p in P if p['range']], 25):4.1f} {at([p['range'] for p in P if p['range']], 50):4.1f} {at([p['range'] for p in P if p['range']], 75):4.1f} semitones  {at([pace(p) for p in P], 25):3.1f} {at([pace(p) for p in P], 50):3.1f} {at([pace(p) for p in P], 75):3.1f} words a second  off the brief {at([abs(p['feel'] - p['want']) for p in P], 50):.2f}  himself {at([p['own'] for p in P], 50):.2f}")
line('tent + ward', yard); todo = []
for s in WANT or [s for s in S if any(k.startswith(s + '/') for k in rows)]: line(s, [p for k, p in rows.items() if k.split('/')[0] == s]) if any(k.startswith(s + '/') for k in rows) else print(s, 'nothing yet')
for k, p in rows.items():
    if WANT and k.split('/')[0] not in WANT: continue
    if w := why(k, p): todo.append(k); print(f"{k:11} {p['who']:15} {'; '.join(w)}  | {p['text'][:80]}")
who = {}
for k, p in rows.items():
    if not WANT or k.split('/')[0] in WANT: who.setdefault(p['who'], []).append((k in todo, p))
print('weakest people:', ', '.join(f"{w} {sum(b for b, _ in v)} of {len(v)}" for w, v in sorted(who.items(), key=lambda x: -sum(b for b, _ in x[1]) / len(x[1])) if sum(b for b, _ in v) / len(v) > .25))
print(f'{len(todo)} of {sum(map(len, who.values()))} to do over, flat is under {LOW:.1f}'); print(','.join(todo))
