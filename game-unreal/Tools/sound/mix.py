"""mix.py TAPE [--from S] [--to S] [--wav DIR] : what a run of the game sounds like, second by second, as it was asked for and as the desk (Content/Data/mix.json, FFMix.cpp) lets it through. Nothing is played: it is laid out into two files and ffmpeg's ebur128 reads them.
A tape of the new game holds both: '?sfx' lines are what was asked, 'sfx' lines what was heard. An old tape holds only what was asked, and the desk is worked through here."""
import argparse, json, re, subprocess, sys, numpy as np, soundfile as sf; from pathlib import Path
G = Path(__file__).resolve().parents[2]; A = argparse.ArgumentParser(); A.add_argument('tape'); A.add_argument('--from', dest='a', type=float, default=0); A.add_argument('--to', dest='b', type=float, default=1e9); A.add_argument('--wav', default='/tmp/541/541u/sound'); A.add_argument('--rows', action='store_true'); A.add_argument('--novoice', action='store_true'); A.add_argument('--list', action='store_true'); A.add_argument('--cut', action='store_true'); A.add_argument('--unarmed', action='store_true', help='without his own rifle: the robot fires every second and a half'); A = A.parse_args()
M = json.loads((G / 'Content/Data/mix.json').read_text()); SR = 44100; D = G / 'Art/sound'; C = {}
base = lambda k: re.sub(r'\d+$', '', k)
def load(k):
    if k not in C:
        f = G / f'Art/voice/{k}.wav' if k.startswith('V_') else D / f'{k}.wav'
        if not f.exists(): f = D / f'{k}1.wav'
        if not f.exists(): C[k] = None; return None
        x, _ = sf.read(f, always_2d=True); C[k] = np.repeat(x * .5, 2, 1) if x.shape[1] == 1 else x   # (the engine gives one channel half to each side)
    return C[k]
def secs(k): x = load(k); return 0 if x is None else len(x) / SR

class Desk:   # the same as FFMix.cpp, word for word
    def __init__(s): s.on = {}; s.last = {}; s.said = []; s.loops = {}; s.bed = None; s.band = None; s.quiet = -9.; s.mom = {}; s.far = {}; s.out = []; s.R = np.random.default_rng(5)
    def talk(s, t): return sum(e > t for e in s.said)
    def tick(s, t):
        for k in [k for k, v in s.on.items() if v[0] <= t]: s.quiet = max(s.quiet, s.on.pop(k)[0])
        s.said = [e for e in s.said if e > t or (s.__setattr__('quiet', max(s.quiet, e)) or False)]
        if s.talk(t):
            for k in [k for k, v in s.on.items() if v[1] == 1 and v[0] > t + .2]: s.stop(t, k)
        for k in [k for k, e in s.mom.items() if e <= t]: s.mom.pop(k); s.on.pop('~' + k, None); s.quiet = t; s.out.append((t, 'hush', 'loop_' + k, 1.5, 0, 1))
        for k, e in s.far.items():
            if t >= e: n, v, lo, hi = M['far'][k]; s.far[k] = t + s.R.uniform(lo, hi) if s.sfx(t, n, v, s.R.uniform(-1, 1), 1, True) else t + 1
        if s.band and t >= s.band[1]: s.out.append((t, 'music', '', 4, 0, 1)); s.band = None; s.under(t)
    def stop(s, t, k): s.on.pop(k); s.out.append((t, 'stop', k, .2, 0, 1)); s.quiet = t
    def sfx(s, t, n, v, pan=0, pitch=1, far=False):
        k = base(n); rows = M['sounds'].get(k) or M['sounds']['*']; r = next((r for r in rows if v >= r[0]), rows[-1]); vol = v if far else v * r[1]; rank = r[3]
        if not rank or vol <= 0: return False
        if not far and t - s.last.get(k, -99) < r[2] and not (k == 'boom' and t - s.last.get('incoming', -99) < min(2, t - s.last.get(k, -99))): return False   # (one that was heard coming is heard, and only that one)
        g = 'shell' if k in ('incoming', 'boom') else 'zip' if k.startswith('zip') else 'clock' if k in ('tick', 'tock') else k; live = {q for q in s.on if q != g}
        if rank == 1 and (s.talk(t) or live or t - s.quiet < M['rest']): return False
        while len(live) + s.talk(t) >= M['most'] and g not in s.on:
            low = [q for q in live if s.on[q][1] < rank and q[0] != '~']
            if not low: break
            q = min(low, key=lambda q: s.on[q][1]); s.stop(t, q); live.discard(q)
        if len(live) + s.talk(t) >= M['most'] and g not in s.on and rank < 3: return False
        s.last[k] = t; e = t + M['heard'].get(k, 1) / pitch; s.on[g] = [max(e, s.on.get(g, [0])[0]), max(rank, s.on.get(g, [0, 0])[1])]; s.out.append((t, 'sfx', n, vol, pan, pitch, g)); return True
    def under(s, t):   # the loudest asked for of the beds, alone
        b = max((k for k in s.loops if k in M['beds']), key=lambda k: s.loops[k], default=None) if not s.band else None
        if b != s.bed:
            if s.bed: s.out.append((t, 'hush', 'loop_' + s.bed, 1.5, 0, 1))
            if b: s.out.append((t, 'loop', 'loop_' + b, M['beds'][b], 0, 1))
            s.bed = b
    def loop(s, t, k, v):
        was = s.loops.get(k, 0); s.loops[k] = v
        if k in M['far']: s.far.setdefault(k, t + s.R.uniform(2, 5))
        if k in M['moments'] and v > was * 1.3 and k not in s.mom:
            l, d = M['moments'][k]
            if l > 0 and len(s.on) + s.talk(t) < M['most']: s.mom[k] = t + d; s.on['~' + k] = [t + d + 9, 2]; s.out.append((t, 'loop', 'loop_' + k, l, 0, 1))
        s.under(t)
    def hush(s, t, k):
        for q in list(s.loops) if k in ('*', '') else [k]:
            s.loops.pop(q, None); s.far.pop(q, None)
            if q in s.mom: s.mom[q] = t
        s.under(t)
    def music(s, t, k):
        l, d = M['music'].get(k, [0, 0]) if k else (0, 0)
        if s.band and not (k and l > 0 and s.band[0] == k): s.out.append((t, 'music', '', 1.6, 0, 1)); s.band = None
        if k and l > 0 and not s.band: s.band = (k, t + d); s.out.append((t, 'music', 'music_' + k, l, 0, 1))
        s.under(t)

raw = [l.rstrip('\n').split('\t') for l in open(A.tape)]; raw = [(float(p[0]), p[1], p[2], *map(float, p[3:6])) for p in raw]; both = any(p[1][0] == '?' for p in raw); end = min(A.b, max(p[0] for p in raw) + 2)
if A.cut:   # as if the lines of Content/Data/cut.json were not said
    S = json.loads((G / 'Tools/port/scenes.json').read_text()); K = json.loads((Path.home() / '.local/state/541-game/v1/kept.json').read_text()); CUT = set(json.loads((G / 'Content/Data/cut.json').read_text())); gone = {v.split('.')[0] for v, t in K.items() for s, i in [t.split('-')[0].rsplit('_', 1)] if int(i) < len(S[s]['lines']) and S[s]['lines'][int(i)][1] in CUT}
raw = [p for p in raw if not (A.novoice and p[2].startswith('V_'))]
asked = [(p[0], p[1].lstrip('?'), *p[2:]) for p in raw if p[1][0] == '?' or p[2].startswith('V_')] if both else raw
if both: raw = [p for p in raw if not (A.cut and p[1][0] != '?' and p[2] in gone) and not (A.unarmed and p[1] == 'sfx' and (re.match(r'shot\d|bolt|dry', p[2]) or p[2].startswith('whoosh') and p[3] < .16))]; heard = [(p[0], p[1], p[2], M['voice'], *p[4:]) if p[2].startswith('V_') and p[1] == 'sfx' else p for p in raw if p[1][0] != '?']
else:
    d = Desk(); t = 0.; raw = [p for p in raw if not (A.cut and p[2] in gone)]
    for p in sorted(raw, key=lambda p: p[0]):
        while t < p[0]: d.tick(t); t += 1 / 30
        kind, n, v = p[1:4]
        if n.startswith('V_'):
            if kind == 'sfx': d.said.append(p[0] + secs(n)); d.out.append((p[0], 'sfx', n, M['voice'], 0, 1, 'voice'))
            else: d.said = d.said[:-1]; d.out.append(p)
        elif kind == 'sfx': d.sfx(p[0], 'gun' if n.startswith('shot_far') and abs(v - .3) < 5e-4 else n, v, p[4], p[5])
        elif kind == 'loop': d.loop(p[0], n[5:], v)
        elif kind == 'hush': d.hush(p[0], n[5:] if n != '*' else '*')
        elif kind == 'music': d.music(p[0], n[6:])
    heard = d.out
def lay(E, name):
    N = int((end - A.a) * SR); o = np.zeros((N, 2)); say, on, band, at = {}, {}, None, []
    def put(x, t):
        i = int((t - A.a) * SR); a = max(0, -i); e = min(N, i + len(x))
        if e > i + a: o[i + a:e] += x[a:e - i]
    def run(k, t0, t1, v, out): x = load(k); n = int((min(t1 + out, end) - t0) * SR); g = np.interp(np.arange(max(n, 0)) / SR, [0, .8, max(.81, t1 - t0), max(.82, t1 - t0 + out)], [0, v, v, 0]); x is not None and n > 0 and put(x[np.arange(n) % len(x)] * g[:, None], t0)
    cut = {}; [cut.setdefault((p[2]), []).append(p[0]) for p in E if p[1] in ('cut', 'stop')]
    for p in sorted(E, key=lambda p: p[0]):
        t, kind, k, v, pn, pi = p[:6]
        if t > end: break
        if kind == 'sfx':
            x = load('shot_far1' if k == 'gun' else k)
            if x is None: continue
            if not k.startswith('V_'): x = x[np.arange(0, len(x) - 1, pi).astype(int)]
            q = p[6] if len(p) > 6 else k; c = [z for z in cut.get(k, []) + cut.get(q, []) if z > t]
            if c and c[0] - t < len(x) / SR: n = int((c[0] - t + .2) * SR); x = x[:n] * np.interp(np.arange(min(n, len(x))), [0, max(1, n - int(.2 * SR)), n], [1, 1, 0])[:, None]
            if abs(pn) >= .03: a = (max(-1, min(1, pn)) + 1) * np.pi / 4; x = x.mean(1, keepdims=True) * np.array([np.cos(a), np.sin(a)]) * 1.414
            put(x * v, t); h = M['heard'].get(base(k), 1) if not k.startswith('V_') else len(x) / SR; at.append((t, t + min(h, len(x) / SR), 'gun' if k == 'gun' or (k.startswith('shot_far') and abs(v - .3) < 5e-4) else 'shell' if base(k) in ('boom', 'incoming') else 'zip' if k.startswith('zip') else 'clock' if base(k) in ('tick', 'tock') else k if k.startswith('V_') else base(k)))
        elif kind == 'loop':
            if k in on: a, w = on.pop(k); run(k, a, t, w, .7)
            on[k] = (t, v)
        elif kind == 'hush':
            for q in [q for q in on if k in (q, '*', '')]: a, w = on.pop(q); run(q, a, t, w, v if E is heard else .7); q in ('loop_machines', 'loop_murmur', 'loop_men', 'loop_guns') and at.append((a, t, q))
        elif kind == 'music':
            if band: run(band[0], band[1], t, band[2], v if E is heard else 1.6)
            band = (k, t, v) if k else None
    for q, (a, w) in on.items(): run(q, a, end, w, .1); q in ('loop_machines', 'loop_murmur', 'loop_men', 'loop_guns') and at.append((a, end, q))
    if band: run(band[0], band[1], end, band[2], .1)
    if E is heard: run('loop_room', A.a, end, M.get('still', 0), .1)   # under everything, and not on the tape
    f = f'{A.wav}/{Path(A.tape).parent.name}-{name}.wav'; sf.write(f, np.clip(o, -1, 1), SR, subtype='PCM_16'); L = subprocess.run(['ffmpeg', '-nostdin', '-hide_banner', '-i', f, '-af', 'ebur128', '-f', 'null', '-'], capture_output=True, text=True).stderr
    m = [(float(a), max(-90., float(b) if b != 'nan' else -90.)) for a, b in re.findall(r't:\s*([\d.]+)\s.*?M:\s*(-?[\d.]+|-inf|nan)', L)]; I = re.findall(r'I:\s+(-?[\d.]+) LUFS', L); s = {}
    for a, b in m: s[int(a)] = max(s.get(int(a), -90), b)
    T = np.arange(A.a, end, .1); n = np.array([len({k for a, b, k in at if a <= x < b}) for x in T]); v = np.array(list(s.values())); print(f'{name:7} whole {I[-1]:>6} LUFS | middle second {np.median(v):6.1f} | nearly silent (under -42) {np.mean(v < -42) * 100:3.0f}% of {len(v)} s | loud (over -25) {np.mean(v > -25) * 100:3.0f}% | sounds {sum(p[1] == "sfx" for p in E)} | at once: middle {int(np.median(n))}, most {n.max()}, over two {np.mean(n > 2) * 100:.0f}% | peak {20 * np.log10(np.abs(o).max() + 1e-9):.1f} dB'); return s, {k: int(max(n[k * 10:k * 10 + 10], default=0)) for k in s}
print(Path(A.tape).parent.name, f'{end - A.a:.0f} s', '(both from the run)' if both else '(the desk worked through here)'); (a, na), (b, nb) = lay(asked, 'before'), lay(heard, 'after')
if A.rows: print('second: loudness (sounds at once), before -> after'); r = [f'{int(k + A.a):3}: {a[k]:4.0f} ({na[k]}) -> {b.get(k, -90):4.0f} ({nb.get(k, 0)})' for k in a]; [print('   '.join(r[i:i + 5])) for i in range(0, len(r), 5)]
if A.list: [print(f'{p[0]:7.2f} {p[1]:5} {p[2]:14} {p[3]:.3f}') for p in sorted(heard, key=lambda p: p[0]) if p[0] >= A.a and p[2] != 'gun' and not p[2].startswith('V_')]
