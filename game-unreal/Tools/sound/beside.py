# beside.py NAME [APP.app] : what hear.sh caught of the packed game, laid beside the movie. Each film: does its own wav play from its first sample to its last, how loud, does it leave anything behind, does it click where it ends.
# Each played scene: how loud beside the same shot in the movie (movie/short/sound.wav, cut.json), and how loud the music is there.   env PYTHONPATH=/tmp/541/541u/short/lib/p312 python3.12 beside.py one /tmp/541/541u/film/path12.app
import sys, re, json, pathlib, datetime, numpy as np, soundfile as sf
from scipy.signal import fftconvolve, resample_poly, butter, sosfilt
H = pathlib.Path(__file__).resolve(); G = H.parents[2]; M = G.parent / 'movie/short'; X = pathlib.Path('/tmp/541/541u/sound/game'); N = sys.argv[1]; R = 48000; MOV = pathlib.Path(sys.argv[2]) / 'Contents/UE/FiveFortyOne/Content/Movies' if len(sys.argv) > 2 else G / 'Content/Movies'
raw = np.fromfile(X / f'{N}.f32', np.float32); x = raw[:len(raw) // 2 * 2].reshape(-1, 2).astype(float); W = np.array([[float(v) for v in l.split()] for l in open(X / f'{N}.f32.when') if len(l.split()) == 2]); at = lambda t: float(np.interp(t, W[:, 1], W[:, 0]))
stood = [(float(a[0]), float(b[1] - a[1] - (b[0] - a[0]) / R)) for a, b in zip(W[:-1], W[1:]) if b[1] - a[1] - (b[0] - a[0]) / R > .3]   # where the Mac made the game stand still
dB = lambda v: 20 * np.log10(max(float(v), 1e-9)); rms = lambda y: float(np.sqrt((y ** 2).mean())) if len(y) else 0.; hp = butter(2, 60, 'hp', fs=R, output='sos'); K = lambda y: sosfilt(hp, y, axis=0)
ev = []
for l in open(X / f'{N}.txt', errors='replace'):
    m = re.match(r'\[(\d+)\.(\d+)\.(\d+)-(\d+)\.(\d+)\.(\d+):(\d+)\].*?: (.*)', l)
    if m and ('541| ' in m[8] or 'Underrun' in m[8]): *d, ms = map(int, m.groups()[:7]); ev.append((at(datetime.datetime(*d, ms * 1000, tzinfo=datetime.timezone.utc).timestamp()), m[8].replace('Display: ', '').replace('541| ', '').strip()))
C = {q['shot']: q for q in json.loads((M / 'cut.json').read_text())['shots']}; mv, r = sf.read(M / 'sound.wav'); assert r == R; mu = sf.read(M / 'sound-music.wav')[0]; rows = []; ends = []; w = R // 2; mono = x.mean(1)
def lies(p, a, b):   # where in the recording this half second lies, how much it is the same, how loud
    a = max(0, int(a)); y = mono[a:int(b)]
    if len(y) < len(p) or rms(p) < 2e-4: return None
    q = np.cumsum(np.r_[0, y ** 2]); e = np.sqrt(np.maximum(q[len(p):] - q[:-len(p)], 1e-14)); c = fftconvolve(y, p[::-1], 'valid') / (e * np.sqrt((p ** 2).sum())); c[e ** 2 < .02 * (p ** 2).sum()] = 0; k = int(c.argmax());   # (where next to nothing sounds, the agreement is a division by nothing and wins over the true place)
    return a + k, float(c[k]), dB(abs((y[k:k + len(p)] * p).sum() / (p ** 2).sum()))
for s, t in ev:
    m = re.match(r'film (\S+), ([\d.]+) s, sound ([\d.]+) s', t)
    if not m: continue
    n = m[1]; f = sf.read(MOV / f'{n}.wav')[0]; fm = f.mean(1); L = len(f); sl = sum(v for p, v in stood if s - R < p < s + L)
    if s + L > len(x): rows.append((s, n, 'the recording ends in it')); continue
    if rms(f) < 1e-4: rows.append((s, n, f'silent in the movie too; here {dB(rms(x[int(s + .2 * R):int(s + L - .1 * R)])):.0f} dB')); ends.append((n, s + L)); continue
    for far in (2.2, 15):   # (when the Mac makes the game wait, it is up to 11 s later than the log says, 12-29, 11:30 PM: then a wider look)
        z = [(i, *q) for i in range(0, L - w + 1, w) if (q := lies(fm[i:i + w], s - (.3 if far < 3 else 3) * R + i, s + far * R + i + w))]; good = [q for q in z if q[2] > .97]
        if good: break
    if not good: rows.append((s, n, f'its sound is not there ({len(z)} pieces, best {max(q[2] for q in z) if z else 0:.2f})')); continue
    o = [q[1] - q[0] for q in good]; g = float(np.median([q[3] for q in good])); a0 = lies(fm[:w // 5], o[0] - 2400, o[0] + 2400 + w // 5) if rms(fm[:w // 5]) > 2e-4 else None; z1 = lies(fm[-w // 5:], o[-1] + L - w // 5 - 2400, o[-1] + L + 2400) if rms(fm[-w // 5:]) > 2e-4 else None; e = int(o[-1] + L); ends.append((n, e))
    lost = [(round(good[i][0] / R, 1), round((o[i + 1] - o[i]) / R * 1000)) for i in range(len(o) - 1) if abs(o[i + 1] - o[i]) > 48]; st = lambda p: float(np.abs(np.diff(x[max(0, int(p) - 480):int(p) + 960], axis=0)).max()); inn = float(np.percentile(np.abs(np.diff(x[int(o[0]):e], axis=0)).max(1), 99.9))
    rows.append((s, n, f'from {(o[0] - s) / R:+.3f} s after the log, {len(good)} of {len(z)} half seconds the same, {g:+.1f} dB; first tenth {"silent" if a0 is None else f"{a0[1]:.2f}"}, last tenth {"silent" if z1 is None else f"{z1[1]:.2f}"}; held up at {lost if lost else "nothing"}; steepest step at its end {dB(st(e)):.0f} dB, inside {dB(inn):.0f}; .15 to .45 s after it {dB(rms(x[e + int(.15 * R):e + int(.45 * R)])):.0f} dB' + (f'; the Mac stood {sl:.1f} s' if sl else '')))
for i, (s, t) in enumerate(ev):   # the music under a scene one plays: from its first moment, as loud as a film, gone at the cut
    m = re.match(r'music (\S+), ([\d.]+) s', t)
    if not m: continue
    f = sf.read(MOV / f'{m[1]}.wav')[0].mean(1); e = next((a for a, v in ev[i + 1:] if re.match(r'film \S+(,|$)|scene |5:42', v)), len(x)); look = lambda far: [(k, *q) for k in range(0, len(f) - w + 1, w) if (q := lies(f[k:k + w], s - .3 * R + k, min(s + far * R + k + w, len(x)))) and q[1] > .8 and s + k + w < e - .3 * R]; z = look(1.5) or look(15); tail = f[int(max(0, e + .35 * R - s)):][:w]
    rows.append((s, 'music', f'{m[1]}: ' + (f'from {(z[0][1] - z[0][0] - s) / R:+.3f} s after the log, {len(z)} half seconds the same, {np.median([q[3] for q in z]):+.1f} dB' if z else 'NOT HEARD') + (f'; .35 s after the cut {dB(abs(float((mono[int(e + .35 * R):][:len(tail)] * tail[:len(mono[int(e + .35 * R):][:len(tail)])]).sum()) / (float((tail ** 2).sum()) + 1e-9))):.0f} dB of it left' if len(tail) == w and rms(tail) > 1e-4 else '; it was over before the cut')))
marks = [(s, t) for s, t in ev if re.match(r'(film \S+(,| over)|scene |the stage is up|the last game|short over|5:42|the clue|life )', t)]
for i, (s, t) in enumerate(marks):
    m = re.match(r'scene (\S+)', t)
    if m:
        e = next((a for a, v in marks[i + 1:] if re.match(r'film \S+(,|$)|scene |the stage|life', v)), len(x)); y = x[int(s):int(e)]; q = C.get(m[1]); T = f'{len(y) / R:.1f} s, {dB(rms(K(y))):.0f} dB, loudest {dB(np.abs(y).max() if len(y) else 0):.0f}; its first .3 s {dB(rms(K(x[int(s):int(s) + 14400]))):.0f}, last .3 s {dB(rms(K(x[int(e) - 14400:int(e)]))):.0f}'
        if q: a, b = int(q['at'] * R), int((q['at'] + q['secs']) * R); h = .5; T += f' | movie {q["secs"]:.1f} s, {dB(rms(K(mv[a:b])) * h):.0f} dB, loudest {dB(np.abs(mv[a:b]).max() * h):.0f}, music {dB(rms(K(mu[a:b])) * h):.0f}, the rest {dB(rms(K(mv[a:b] - mu[a:b])) * h):.0f}'
        rows.append((s, 'SCENE ' + m[1], T))
    elif re.match('the stage|the last game|5:42|life', t): rows.append((s, '=====', t))
print(f'{len(x) / R:.1f} s recorded, loudest {dB(np.abs(x).max()):.1f} dB; {sum("Underrun" in t for _, t in ev)} times the engine had nothing ready; the Mac made it stand {len(stood)} times, {sum(v for _, v in stood):.0f} s')
for s, n, t in sorted(rows, key=lambda v: v[0]): print(f'{s / R:7.1f}  {n:10} {t}')
