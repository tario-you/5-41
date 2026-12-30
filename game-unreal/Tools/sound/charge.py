"""charge.py TAPE OUT.wav FROM TO [old] : a stretch of the charge as the game played it. TAPE is the list a test run writes (sound.txt: when, what, how loud, where), laid out with the sounds that are in Art/sound now (old: the computed ones),
picking among the versions of a sound as the game does. Says how loud the voices, the rest and the whole are, and whether anything goes over."""
import sys, os, re, numpy as np, soundfile as sf; from pathlib import Path; from kit import weigh, SR, db
T, OUT, A, B = sys.argv[1], sys.argv[2], float(sys.argv[3]), float(sys.argv[4]); OLD = 'old' in sys.argv; G = Path(__file__).resolve().parents[2] / 'Art'; D = G / ('sound-computed' if OLD else 'sound'); R = np.random.default_rng(5); C, L = {}, {}
def load(f):
    if f not in C: x, r = sf.read(f, always_2d=True); C[f] = np.repeat(x, 2, 1) if x.shape[1] == 1 else x
    return C[f]
def which(k):
    if k.startswith('V_'): return G / f'voice/{k}.wav'
    if (D / f'{k}.wav').exists() and not re.fullmatch(r'(.*?)\d', k): return D / f'{k}.wav'
    b = re.sub(r'\d$', '', k); n = 0
    while (D / f'{b}{n + 1}.wav').exists(): n += 1
    if not n: f = D / f'{b}.wav'; return f if f.exists() else None
    i = int(R.integers(1, n + 1)); i = i % n + 1 if n > 1 and L.get(b) == i else i; L[b] = i; return D / f'{b}{i}.wav'
N = int((B - A) * SR); bus = {k: np.zeros((N, 2)) for k in ('voice', 'sound', 'bed', 'music')}; loops, band = {}, None
def put(b, x, t):
    i = int((t - A) * SR); a = max(0, -i); e = min(N, i + len(x))
    if e > i + a: bus[b][i + a:e] += x[a:e - i]
def run(b, k, t0, t1, pts):
    x = load(k); n = int((min(t1, B) - max(t0, A)) * SR)
    if n > 0: s = max(t0, A); j = (int((s - t0) * SR) + np.arange(n)) % len(x); g = np.interp(s + np.arange(n) / SR, [p[0] for p in pts], [p[1] for p in pts]); put(b, x[j] * g[:, None], s)
E = [l.rstrip('\n').split('\t') for l in open(T)]; said = {}
for p in E:
    if p[1] == 'cut': said[p[2]] = float(p[0])
for p in E:
    t, kind, k, v, pn, pi = float(p[0]), p[1], p[2], *map(float, p[3:6])
    if t > B: break
    if kind == 'sfx':
        f = which(k)
        if not f or not f.exists(): print('no', k); continue
        x = load(f)
        if k.startswith('V_'):
            if k in said and said[k] > t: x = x[:int((said[k] - t) * SR)]
        else: j = np.arange(0, len(x) - 1, pi * R.uniform(.97, 1.03)); x = x[j.astype(int)]
        if abs(pn) >= .03: a = (max(-1, min(1, pn)) + 1) * np.pi / 4; x = x.mean(1, keepdims=True) * np.array([np.cos(a), np.sin(a)]) * 1.414
        put('voice' if k.startswith('V_') else 'sound', x * v, t)
    elif kind == 'loop': loops.setdefault(k, [t, [(t, 0), (t + .8, v)]]); loops[k][1] += [(t + .81, loops[k][1][-1][1]), (t + 1.5, v)]
    elif kind == 'hush':
        for q in [q for q in loops if k in (q, '*')]: s, c = loops.pop(q); f = which(q); f and run('bed', f, s, t + .7, c + [(t, c[-1][1]), (t + .7, 0)])
    elif kind == 'music':
        if band: run('music', D / f'{band[0]}.wav' if (D / f'{band[0]}.wav').exists() else G / f'sound/{band[0]}.wav', band[1], t + 1.6, [(band[1], 0), (band[1] + .8, .62), (max(t, band[1] + .8), .62), (t + 1.6, 0)])
        band = (k, t) if k else None
for q, (s, c) in loops.items(): f = which(q); f and run('bed', f, s, B, c)
if band: run('music', G / f'sound/{band[0]}.wav', band[1], B, [(band[1], 0), (band[1] + .8, .62)])
M = sum(bus.values()); m = [weigh(x) if np.abs(x).max() > 0 else (-99, -99) for x in (*bus.values(), M)]; pk = np.abs(M).max(); print(f'{"old" if OLD else "new"}: ' + ', '.join(f'{k} {a[1]:.1f}' for k, a in zip([*bus, 'all'], m)), f'LUFS; peak {20 * np.log10(pk):.1f} dB, over 0 dB {np.mean(np.abs(M).max(1) > 1) * 1000:.2f} thousandths of the time')
V = bus['voice']; W = int(.2 * SR); e = lambda x: 10 * np.log10(np.convolve((x ** 2).sum(1), np.ones(W) / W, 'same') + 1e-9); ev, er = e(V), e(M - V); on = ev > -32; print(f'   while somebody speaks the voice is {np.median(ev[on] - er[on]):.1f} dB over everything else (worst tenth {np.percentile(ev[on] - er[on], 10):.1f})' if on.any() else '   nobody speaks')
M = np.clip(M * min(1, .97 / pk), -1, 1); sf.write(OUT, M, SR, subtype='PCM_16')
