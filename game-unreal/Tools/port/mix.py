"""mix.py TAPE.txt OUT.wav SECONDS : the sound of a silent film, out of the tape the game wrote while it was filmed (AFFStage::Note). A folder instead of the tape: its sound.txt.
The tape is written after the desk (FFMix.cpp, Content/Data/mix.json) has decided: '?sfx' and its like are what a scene asked for, 'sfx loop hush stop cut music' what was really heard, at the level it was heard. So what is heard is not decided a second time here. How loud is: every level is worked out anew from what was asked and the table as it is now, so a film sounds like the newest table and need not be shot again for it.
The levels are the engine's own: a voice (one channel) goes half to each side, a sound at one side is turned there the way AudioMixerChannelMaps.cpp does it. Where the picture is cut (NN-Map.skip beside the take, movie-join.sh) the sound is laid along the cut film, not cut with it: nothing jumps, and what begins inside a cut begins at it.
One gain for every film (GAIN, in dB), so a quiet life stays quieter than the battle; a limiter only for what would clip. 48 kHz stereo."""
import collections, json, os, re, subprocess, sys, wave, zlib, numpy as np
from pathlib import Path
G = Path(__file__).resolve().parents[2]; tape = Path(sys.argv[1]); tape = tape / 'sound.txt' if tape.is_dir() else tape; out, sec = sys.argv[2], float(sys.argv[3]); GAIN = float(os.environ.get('GAIN', 2.5))
T = json.loads((G / 'Content/Data/mix.json').read_text('utf8')); SR = 44100; n = int(round(sec * SR)); M = np.zeros((n, 2), np.float32); R = np.random.default_rng(541); C = {}; none = collections.OrderedDict(); base = lambda k: re.sub(r'\d+$', '', k)
def load(k, t=0):
    if k not in C:
        f = G / 'Art' / ('voice' if k.startswith('V_') else 'sound') / (k + '.wav'); C[k] = None
        if f.exists():
            with wave.open(str(f)) as w: x = np.frombuffer(w.readframes(w.getnframes()), '<i2').astype(np.float32) / 32768; x = x.reshape(-1, w.getnchannels()); hz = w.getframerate()
            if x.shape[1] == 1: x = np.repeat(x * .5, 2, 1)
            C[k] = turned(x, hz / SR)
    if C[k] is None: none.setdefault(k, [0, t])[0] += 1
    return C[k]
def turned(x, by):   # faster or slower, and higher or lower with it
    if abs(by - 1) < 1e-4: return x
    at = np.arange(0, len(x) - 1, by); i = np.arange(len(x)); return np.stack([np.interp(at, i, x[:, c]) for c in (0, 1)], 1).astype(np.float32)
def aside(x, pan):   # two speakers at 270 and 90 degrees, a sound two metres off with its two channels a metre to either side of it
    if abs(pan) < .03: return x
    p = max(-1, min(1, pan)); az, off = np.degrees(np.arctan2(p, np.sqrt(1 - p * p))), np.degrees(np.arctan(.5)); A = []
    for a in (az - off, az + off): a = (a + 90) % 360; r = a / 180 if a <= 180 else (360 - a) / 180; A.append([1 - r, r])
    return x @ np.array(A, np.float32)
def put(x, t, v, end=None, fade=.05):   # once; end: broken off there
    i = int(t * SR); a = max(0, -i); e = len(x)
    if end is not None: e = min(e, int((end + fade - t) * SR))
    e = min(e, n - i)
    if e <= a: return
    y = x[a:e] * v
    if end is not None and (s := int((end - t) * SR)) < e: s = max(s, a); y[s - a:] *= np.linspace(1, 0, max(1, int(fade * SR)), dtype=np.float32)[:e - s, None] if e - s <= int(fade * SR) else 0
    M[i + a:i + e] += y
def run(k, t0, t1, v, over, sky=None):   # round and round, .8 s to come and `over` to go; sky: (times, levels) for what sings only by day or only at night
    x = load(k, t0)
    if x is None: return
    i0, i1 = int(t0 * SR), min(n, int((t1 + over) * SR)); at = zlib.crc32(f'{k}{t0:.2f}'.encode()) % min(len(x), 5 * SR) if k.startswith('loop_') else 0; p = i0; f, s = .8 * SR, int(t1 * SR)
    while p < i1:
        m = min(len(x) - at, i1 - p, SR); y = x[at:at + m]; g = v
        if p < i0 + f or p + m > s: q = np.arange(p, p + m, dtype=np.float32); g = (v * np.clip((q - i0) / f, 0, 1) * np.clip(1 - (q - s) / max(1, over * SR), 0, 1))[:, None]
        if sky: g = g * np.interp(np.arange(p, p + m) / SR, *sky).astype(np.float32)[:, None]
        M[p:p + m] += y * g; p += m; at = (at + m) % len(x)
def rows(f): return [(float(p[0]), p[1], p[2], float(p[3]), float(p[4]), float(p[5])) for p in (l.split('\t') for l in f.read_text('utf8').split('\n')) if len(p) >= 6]
E = rows(tape)
new = any(e[1][0] == '?' for e in E); E.sort(key=lambda e: e[0]); print('' if new else 'AN OLD TAPE: written before there was a desk, so every sound that was asked for is in it\n', end='')
ask = {'gun': 'shot_far'}; have = {f.stem for f in (G / 'Art/sound').glob('*.wav')}; have |= {base(k) for k in have}
for t, kind, k, *_ in E:   # what a scene asked for and nobody has a recording of never gets as far as being heard
    if kind[0] == '?' and k not in ('', '*') and ask.get(k, k) not in have: none.setdefault(k, [0, t])[0] += 1
where = os.environ.get('PLACE') or (re.findall(r'[A-Z][a-z]+', tape.stem if tape.stem != 'sound' else tape.parent.name) or [''])[-1]; H = T.get('places', {}).get(where)
OWN = H if H and any(e[1] == 'loop' and e[2][5:] in H['beds'] and e[2][5:] not in T['beds'] for e in E) else None   # what a place has for itself (12-29): only for a take whose program knew it already. The restaurant's guests were taken from the moments and the country's music and wind from the general rows, 3 and 17 dB under the game; the older takes of the country keep what they had
def level(j, E):   # what was asked for just before it, times the table's row
    t, kind, k, v = E[j][:4]; b = base(k).lower()
    if OWN and kind == 'loop' and k[5:] in OWN['beds']: return OWN['beds'][k[5:]][0]
    if OWN and kind == 'music' and k[6:] in OWN['music']: return OWN['music'][k[6:]][0]
    if kind == 'loop': n = k[5:]; m = T['moments'].get(n, [0])[0]; return m if m > 0 and n not in T['beds'] else T['beds'].get(n, v)
    if kind == 'music' and k: return T['music'].get(k[6:], [0])[0] or v
    if kind != 'sfx' or k.startswith('V_'): return v
    if b == 'boom_far' and not (j and E[j - 1][1] == '?sfx' and E[j - 1][2] == b): return T['far']['guns'][1]
    for q in E[max(0, j - 5):j][::-1]:
        a = base(q[2]).lower()
        if q[1] == '?sfx' and abs(q[0] - t) < .02 and (a == b or (a == 'gun' and b == 'shot_far')): r = T['sounds'].get(a) or T['sounds']['*']; r = next((r for r in r if q[3] >= r[0]), r[-1]); return q[3] * r[1] if r[3] and r[1] > 0 else v
    return v
if new: E = [(*e[:3], level(j, E), *e[4:]) for j, e in enumerate(E)]
def cuts(tape):   # as movie-join.sh reads them: FROM is a picture, TO the next whole one the film can begin at
    f = Path(os.path.realpath(tape.with_suffix('.mp4'))); s = f.with_suffix('.skip'); ask = lambda *a: subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v', *a, '-of', 'csv=p=0', str(f)], capture_output=True, text=True).stdout.split('\n')
    r = sorted(tuple(map(float, l.split()[:2])) for l in s.read_text('utf8').split('\n') if re.match(r'\d\S* \d', l)) if s.exists() and f.exists() else []
    if not r: return []
    a, b = ask('-show_entries', 'stream=r_frame_rate')[0].strip(',').split('/'); F = float(a) / float(b)
    return [(round(x * F) / F, round(min(float(q.split(',')[0]) for q in ask('-show_entries', 'packet=pts_time,flags', '-read_intervals', f'{max(0, y - .5)}%+1.5') if 'K' in q and float(q.split(',')[0]) >= y - .002) * F) / F) for x, y in r]
CUTS = cuts(tape); left = lambda t, c=CUTS: t - sum(min(t, z) - x for x, z in c if t > x)   # the second of the take -> the second of the cut film
if CUTS:   # a sound that begins inside a cut and has more than half of itself still to come after it is heard whole, from the cut on; any other one is gone with its picture
    def stays(e):
        c = next((z - e[0] for x, z in CUTS if x <= e[0] < z), None)
        if c is None or e[1] != 'sfx': return True
        x = load(e[2], e[0]); return x is not None and not e[2].startswith('V_') and c < len(x) / SR / e[5] / 2
    for x, z in CUTS:
        for e in E:
            if e[1] == 'sfx' and e[2].startswith('V_') and x - .05 < e[0] + len(load(e[2], e[0]) if load(e[2], e[0]) is not None else ()) / SR and e[0] < z: print(f'A LINE runs into the cut at {x:.2f} s: {e[2]} from {e[0]:.2f} s')
    E = [(left(e[0]), *e[1:]) for e in E if stays(e)]; sec = left(sec); n = int(round(sec * SR)); M = np.zeros((n, 2), np.float32)
def daylight():   # 0 dark, 1 day: off the tape, or, when it was written before the desk knew, off the colour of the film beside it (by day the fields are yellow, after dark blue; right at all 21 hours read off the clock in 11-Land)
    d = [(e[0], e[3]) for e in E if e[1] == 'day']
    if d: return [q[0] for q in d], [q[1] for q in d]
    f = tape.with_suffix('.mp4')
    if not f.exists(): return [0], [1]
    a = np.frombuffer(subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-threads', '2', '-hwaccel', 'videotoolbox', '-i', str(f), '-vf', 'fps=2,crop=iw*.36:ih*.5:iw*.30:ih*.2,scale=16:12:flags=area,format=rgb24', '-f', 'rawvideo', '-'], capture_output=True).stdout, np.uint8).reshape(-1, 576).reshape(-1, 192, 3).astype(float).mean(1)
    if len(a) < 12: return [0], [1]
    w = np.clip((a[:, 0] - a[:, 2]) / (a.sum(1) + 6) / .10, 0, 1); w = np.pad(w, 4, 'edge'); w = np.array([np.median(w[i:i + 9]) for i in range(len(w) - 8)]); w = np.convolve(np.pad(w, 3, 'edge'), np.ones(7) / 7, 'valid'); return [left(q / 2) for q in range(len(w))], list(w)
sky = {}
if H and any(H['beds'][b][2] for b in H['beds']): t_, d_ = daylight(); sky = {'loop_' + b: (t_, [max(.02, q if s > 0 else 1 - q) for q in d_]) for b, (_, _, s) in H['beds'].items() if s}
if H and new and not any(e[1] == 'loop' and e[2][5:] in H['beds'] and e[2] != 'loop_wind' for e in E):   # filmed before the desk knew this place: its beds and its music by the same rules as FFMix.cpp has now
    asked, want, live, bed, tune, end, again, made = {}, '', {}, None, '', 9e9, 9e9, []; row = lambda t, kind, k, v: made.append((t, kind, k, v, 0, 1))
    def under(t):
        global bed
        here = {b: q[0] for b, q in H['beds'].items() if want and want in q[1].split()}; b = max((k for k in asked if k in T['beds']), key=lambda k: asked[k], default=None) if not here and not tune else None
        for k in [k for k in live if k not in here]: live.pop(k); row(t, 'hush', 'loop_' + k, 3)
        if b != bed: bed and row(t, 'hush', 'loop_' + bed, 1.5); b and row(t, 'loop', 'loop_' + b, T['beds'][b]); bed = b
        for k in here:
            if k not in live: live[k] = 1; row(t, 'loop', 'loop_' + k, here[k])
    def song_(t, k):
        global tune, end, again
        m = H['music'].get(k) or [*T['music'].get(k, [0, 0]), 0]
        if tune and tune != k: row(t, 'music', '', 1.6); tune = ''
        again = 9e9
        if k and m[0] > 0 and not tune: tune = k; end = t + m[1]; row(t, 'music', 'music_' + k, m[0])
    for q in [e for e in E if e[1] in ('?loop', '?hush', '?music') and e[0] < sec] + [(sec, 'end', '', 0)]:
        while min(end if tune else 9e9, again) < q[0]:
            if tune and end <= again: t = end; row(t, 'music', '', 4); tune = ''; m = H['music'].get(want, [0, 0, 0]); again = t + m[2] if m[2] else 9e9
            else: t = again; song_(t, want)
            under(t)
        if q[1] == '?loop': asked[q[2][5:]] = q[3]
        elif q[1] == '?hush': [asked.pop(k) for k in list(asked) if q[2] in ('*', 'loop_' + k)]
        elif q[1] == '?music': want = q[2][6:]; song_(q[0], want)
        q[1] != 'end' and under(q[0])
    E = sorted([e for e in E if e[1] not in ('loop', 'hush', 'music')] + made, key=lambda e: e[0])
E = [e for e in E if e[1][0] != '?' and e[0] < sec]; group = lambda k: 'shell' if k in ('incoming', 'boom') else 'zip' if k.startswith('zip') else 'clock' if k in ('tick', 'tock') else k
ends = {j: (next((q[0] for q in E[j:] if q[1] == 'sfx' and q[2] == 'cymbal'), e[0] + 77.7), .3) for j, e in enumerate(E) if e[2] == 'anthem'}; last = {}   # (your one note ends the anthem, played or missed: FFNote.cpp says so to the engine, not to the tape)
# which sound each 'cut' (a voice) and each 'stop' (a group's newest) breaks off
for j, (t, kind, k, v, *_) in enumerate(E):
    if kind == 'sfx': last[k if k.startswith('V_') else group(base(k))] = j
    elif kind in ('cut', 'stop') and k in last: ends[last.pop(k)] = (t, .05 if kind == 'cut' else v)
TUNED = ('bell', 'organ', 'clocks', 'card_', 'hum_')   # what has a pitch keeps it (FFTuned in FFMix.cpp)
hz = lambda k, t: np.random.default_rng(zlib.crc32(f'{k}{t:.3f}'.encode())).uniform(.97, 1.03) if new and k != 'anthem' and not k.startswith(TUNED) else 1   # (the same bell is as high in the next scene as in its own)
on, band, song = {}, None, None; heard = 0; RINGS = ('bell', 'bell_far', 'bell_yard', 'bell_hill', 'bell_window'); over_ = np.zeros_like(M)
for j, (t, kind, k, v, pan, pitch) in enumerate(E):
    if kind == 'sfx':
        x = load(k, t)
        if x is None: continue
        heard += 1; end = ends.get(j, (None, .05))
        if k.startswith('V_'): put(x, t, T['voice'] if new else v, *end)
        else:
            y = aside(turned(x, pitch * hz(k, t)), pan)
            if base(k) in RINGS and end[0] is None and t + len(y) / SR > sec: M, over_ = over_, M; put(y, t, v); M, over_ = over_, M
            else: put(y, t, v, *end)
    elif kind == 'loop':
        if k in on: run(k, on[k][0], t, on[k][1], .7, sky.get(k))
        on[k] = (t, v)
    elif kind == 'hush':
        for q in [q for q in on if k in (q, '*')]: run(q, on[q][0], t, on.pop(q)[1], v if new else .7, sky.get(q))
    elif kind == 'music':
        if band: run(band[0], band[1], t, band[2], v if new and not k else 1.6)
        band = (k, t, v) if k else None
for q, (a, v) in on.items(): run(q, a, sec, v, 0, sky.get(q))
if band: run(band[0], band[1], sec, band[2], 0)
# A room is never without any sound: under everything lies the tone of one, at STILL dB. Without it 28-Office had 36 of its 194 s at nothing at all (12-29): it asks for machines, and those are a moment of 5 s, no bed
STILL = float(os.environ.get('STILL', -50)); x = load('loop_room')
if x is not None: run('loop_room', 0, sec, 10 ** ((STILL - GAIN) / 20) / max(1e-6, float(np.sqrt((x ** 2).mean()))), 0)
if n > 2205: M[-1323:] *= np.linspace(1, 0, 1323, dtype=np.float32)[:, None]
M += over_
# A bell rings on into the next scene: at eight changes the midnight bell was cut off after 1.3 to 1.7 of its 6.5 s, and then there was silence (the film heard through, 12-29)
was = sorted(f for f in tape.parent.glob('[0-9][0-9]-*.txt') if f.name < tape.name and f.with_suffix('.mp4').exists()) if re.match(r'\d\d-', tape.name) else []
if was and new:
    c = cuts(was[-1]); e_ = rows(was[-1]); far = left(float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', str(was[-1].with_suffix('.mp4'))], capture_output=True, text=True).stdout), c)
    for j, (t, kind, k, v, pan, pitch) in enumerate(e_):
        if kind == 'sfx' and base(k) in RINGS and not any(x <= t < z for x, z in c) and load(k, t) is not None: t = left(t, c); y = aside(turned(load(k, t), pitch * hz(k, t)), pan); put(y, t - far, level(j, e_)) if t + len(y) / SR > far else None
for x, z in CUTS[::-1]:   # back to the length of the take, for movie-join.sh cuts picture and sound at the same places: at both ends of a cut stands the same second, so the tenth it goes over in is one sound
    i, g = int(round(left(x) * SR)), int(round((z - x) * SR)); y = M[i:i + g]; M = np.concatenate([M[:i], y, np.zeros((g - len(y), 2), np.float32), M[i:]])
p = subprocess.Popen(['ffmpeg', '-hide_banner', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', 'pipe:0', '-af', f'volume={GAIN}dB,aresample=48000,alimiter=limit=0.82:attack=3:release=90:level=false:latency=true,ebur128=peak=true:framelog=quiet', '-ar', '48000', '-c:a', 'pcm_s16le', out], stdin=subprocess.PIPE, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE); err = p.communicate(M.tobytes())[1].decode('utf8', 'replace')
if p.returncode: sys.exit('ffmpeg: ' + err[-600:])
I, P = re.findall(r'I:\s+(-?[\d.]+|-inf) LUFS', err), re.findall(r'Peak:\s+(-?[\d.]+|-inf) dBFS', err); over = float(np.mean(np.abs(M).max(1) * 10 ** (GAIN / 20) > .82) * 100) if n else 0
print(f'{sec:.1f} s, {heard} sounds, {I[-1] if I else "?"} LUFS, peak {P[-1] if P else "?"} dB, limited {over:.2f}% of the time'); late = max((e[0] for e in E), default=0)
if sec - late > 60: print(f'the tape is silent from {late:.0f} s on')
for k, (c, t) in none.items(): print(f'NO RECORDING of {k}: {c} times, first at {t:.1f} s')
