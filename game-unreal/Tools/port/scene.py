#!/usr/bin/env -S uv run --quiet --script
# /// script
# requires-python = ">=3.12,<3.13"
# dependencies = ["soundfile", "scipy", "numpy"]
# ///
"""scene.py OUT SCENE FILE.wav --scenes LIST [--alone N,N] [--take tN=K] : one whole scene to listen to, from the first word to the last, as sound alone.
An exchange that was performed in one go (duet.json, `right`) goes in as one piece with the breath and the pauses the two of them left in it; every other line is its best single take (choice.json). Between the pieces stands the wait the scene asks for (`gaps`, seconds before each line). Nothing is squeezed; the whole is moved once to a level that can be heard. --alone: these exchanges from single lines all the same. FILE.txt says what was taken from where"""
import json, sys, numpy as np, soundfile as sf
from math import gcd
from pathlib import Path
from scipy.signal import butter, resample_poly, sosfiltfilt
OUT, NAME, FILE = Path(sys.argv[1]), sys.argv[2], Path(sys.argv[3]); arg = lambda k, d='': sys.argv[sys.argv.index(k) + 1] if k in sys.argv else d; SR = 44100
S = json.loads(Path(arg('--scenes')).read_text('utf8'))[NAME]; read = lambda n: json.loads((OUT / n).read_text('utf8')) if (OUT / n).exists() else {}
DUET, PICK = read('duet.json'), read('choice.json'); alone = {int(x) for x in arg('--alone').split(',') if x}; forced = {int(a[1:]): int(b) for a, b in (q.split('=') for q in arg('--take').split(',') if q)}; low = butter(2, 60, 'high', fs=SR, output='sos')
def wav(k):
    y, sr = sf.read(OUT / f'full/{k}.wav', dtype='float32'); y = y.mean(1) if y.ndim > 1 else y; d = gcd(sr, SR); y = resample_poly(y, SR // d, sr // d) if sr != SR else y; y = sosfiltfilt(low, y).astype(np.float32)
    e = np.sqrt(np.convolve(y ** 2, np.ones(441) / 441, 'same')); on = np.where(e > max(e.max() * .004, 2e-4))[0]; a, b = max(0, on[0] - int(.12 * SR)), min(len(y), on[-1] + int(.35 * SR)); y = y[a:b].copy()   # the breath before and after stays; only the dead air goes
    n = min(len(y) // 2, int(.02 * SR)); y[:n] *= np.linspace(0, 1, n); y[-n:] *= np.linspace(1, 0, n); return y
L, G, T = S['lines'], S['gaps'], {i: (g, I) for g, I in enumerate(S.get('together', [])) for i in I}; at, said, parts, marks, i, miss = 0.0, [], [], [], 0, []
loud = lambda y: float(np.sqrt(np.mean(np.sort(y ** 2)[-max(1, len(y) // 3):])))
while i < len(L):
    g, I = T.get(i, (None, None)); D = DUET.get(f'{NAME}/t{g}', []) if g is not None and g not in alone else []; best = next((t for t in D if t['take'] == forced[g]), None) if g in forced else next((t for t in D if t['right']), None)
    if best and I[0] == i: y = wav(f'{NAME}_t{g}-{best["take"]}'); src, last, n = f'together t{g} take {best["take"]}', I[-1], len(I)
    else:
        p = PICK.get(f'{NAME}/{i}')
        if not p: miss.append(i); i += 1; continue
        y = wav(f'{NAME}_{i}-{p["take"]}'); src, last, n = f'alone take {p["take"]} of {p["of"]}, words {p["same"]}', i, 1
    at += G[i]; parts.append((at, y)); marks.append((at, y, i, last, best['cut'] if n > 1 and 'cut' in best else None)); said.append(f'{int(at // 60)}:{at % 60:04.1f}  {i}-{last}  {len(y) / SR:.1f} s  level {loud(y):.3f}  {src}  | ' + ' / '.join(f'{L[j][0]}: {L[j][1]}' for j in range(i, last + 1))); at += len(y) / SR; i = last + 1
if not parts: sys.exit('no takes yet')
Y = np.zeros(int((at + 1.5) * SR), np.float32)
for a, y in parts: k = int(a * SR); Y[k:k + len(y)] += y
def when(i, end=False):   # where a line begins or ends in the whole: inside an exchange duet.py's cuts say it
    for a, y, i0, i1, cut in marks:
        if i0 <= i <= i1: c = (cut[i - i0][1 if end else 0] - cut[0][0]) if cut else (len(y) / SR if end else 0); return a + c
iron = butter(2, 520, 'low', fs=SR, output='sos'); ref = float(np.median([loud(y) for _, y in parts])); BED = Path(__file__).resolve().parents[2] / 'Art/sound'
for what, how, x, z, db in S.get('behind', []) if '--dry' not in sys.argv else []:   # what is heard through the closed gate: a sound out of Art/sound from one line to another, or somebody's line, dull and far down
    if how == 'loop':
        y, sr = sf.read(next(q for q in (BED / f'{what}.wav', Path(arg('--bed', '.')) / f'{what}.wav') if q.exists()), dtype='float32'); y = y.mean(1) if y.ndim > 1 else y; d = gcd(sr, SR); y = resample_poly(y, SR // d, sr // d); t0, t1 = max(0, when(x) - .3), when(z); n = int((t1 - t0) * SR); y = np.resize(y, n).copy(); q = min(n // 3, int(.25 * SR)); y[-q:] *= np.linspace(1, 0, q); y[:q] *= np.linspace(0, 1, q)
    else:
        p = PICK.get(what)
        if not p: miss.append(what); continue
        y = wav(f"{what.replace('/', '_')}-{p['take']}"); t0 = max(0, when(x) + z if z >= 0 else when(x) + z)
    y = sosfiltfilt(iron, y).astype(np.float32); y *= ref * 10 ** (db / 20) / max(1e-6, loud(y)); k = int(t0 * SR); Y = np.pad(Y, (0, max(0, k + len(y) - len(Y)))); Y[k:k + len(y)] += y; said.append(f'{int(t0 // 60)}:{t0 % 60:04.1f}  behind the gate: {what}, {len(y) / SR:.1f} s, {db} dB under the voices')
Y *= 10 ** (-1.5 / 20) / max(1e-6, float(np.abs(Y).max())); sf.write(FILE, Y, SR, subtype='PCM_16')
tail = f'{len(Y) / SR:.1f} s, {sum("together" in s for s in said)} exchanges in one go, {sum("alone" in s for s in said)} lines alone, missing {miss or "none"}'; FILE.with_suffix('.txt').write_text('\n'.join(said + [tail]) + '\n', 'utf8'); print(tail)
