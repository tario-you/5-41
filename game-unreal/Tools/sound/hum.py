"""hum.py OUTDIR : Maud, humming to herself. Every period of it is cut out of the closed-mouth sounds (m, n) in her own recorded lines and laid along the melody at the pitch it needs, never far from the pitch it had.
The melody: the Coventry Carol, 16th century, a cradle song for children who are about to be killed. Hers is a sixth below the hymn books, home note A."""
import json, os, sys; from pathlib import Path; import numpy as np, soundfile as sf; sys.path.insert(0, str(Path(__file__).resolve().parent)); import organ as O; from scipy.signal import butter, sosfiltfilt, find_peaks
SR = 44100; FULL = Path(os.path.expanduser('~/.local/state/541-game/v1/full')); NAS = Path(os.environ.get('NASAL', '/tmp/541/541u/sound/hum/nasal.json')); R = np.random.default_rng(1534)
V = dict(shut=20, bright=75, even=.45, air=.010)   # how closed the mouth, which of her stretches is the measure, how far the rest come towards it, breath in the tone
A, Gs, B, C, D, E, Cs = 57, 56, 59, 60, 62, 64, 61
TUNE = [[(A, 1), (A, 1), (Gs, 1), (A, 2), (C, 1), (B, 2), (A, 1), (Gs, 3)], [(A, 1), (B, 1), (C, 1), (D, 1), (B, 2), (A, 5)], [(E, 1), (D, 2), (C, 1), (B, 2), (C, 1), (B, 2), (A, 1), (Gs, 3)], [(A, 1), (Gs, 1), (A, 1), (D, 1), (B, 2), (Cs, 4)]]
def pool():
    P = []; load = {}
    for d, f, a, b, hz, r in json.loads(NAS.read_text()):
        if d < .075 or r < V['shut']: continue   # only the ones with the mouth quite shut
        if f not in load: x, _ = sf.read(FULL / f); load[f] = x if x.ndim == 1 else x.mean(1)
        x = load[f]; T = SR / hz; i0, i1 = int((a + .008) * SR), int((b - .004) * SR); lowp = sosfiltfilt(butter(2, [90, hz * 1.5], 'bp', fs=SR, output='sos'), x[max(0, i0 - 4000):i1 + 4000])[min(i0, 4000):]; lowp = lowp[:i1 - i0]; pk, _ = find_peaks(lowp, distance=int(T * .7)); pk = pk + i0
        if len(pk) < 9: continue
        g = []
        for k in range(1, len(pk) - 1):
            t = (pk[k + 1] - pk[k - 1]) / 2
            if not .8 * T < t < 1.25 * T: continue
            h = int(t); s = x[pk[k] - h:pk[k] + h]
            if len(s) == 2 * h: g.append(s * np.hanning(2 * h))
        if len(g) < 7: continue
        rms = np.sqrt(np.mean([np.mean(s ** 2) for s in g])); P.append((hz, [s / max(rms * .6, np.sqrt(np.mean(s ** 2))) for s in g]))   # her level evens out; the small unevenness from period to period stays
    # one mouth: each stretch is brought towards what all of them have in common, so that nobody hears where one ends
    q = np.fft.rfftfreq(4096, 1 / SR); band = np.geomspace(150, 9000, 16); lev = np.array([[10 * np.log10(np.mean([np.mean(np.abs(np.fft.rfft(s, 4096))[(q >= a) & (q < b)] ** 2) for s in g]) + 1e-12) for a, b in zip(band[:-1], band[1:])] for _, g in P]); want = np.percentile(lev, V['bright'], 0); mid = np.sqrt(band[:-1] * band[1:]); N = []
    for (hz, g), l in zip(P, lev): eq = 10 ** (np.interp(np.log(np.maximum(q, 1)), np.log(mid), np.clip(V['even'] * (want - l), -16, 7)) / 20); N.append((hz, [np.fft.irfft(np.fft.rfft(s, 4096) * eq, 4096)[:len(s)] * np.hanning(len(s)) ** .1 for s in g]))
    return N
def breaths():   # air she took before she spoke, out of the same takes
    O_ = []
    for f in sorted(FULL.glob('kitchen_[13467]-*.wav')) + sorted(FULL.glob('audition_Maud-*.wav')):
        x, _ = sf.read(f); x = x if x.ndim == 1 else x.mean(1); n = 441; e = lambda y: 10 * np.log10(np.convolve(y ** 2, np.ones(n * 4) / (n * 4), 'same')[::n] + 1e-12); hi, lo = e(O.band(x, 1200, 9000)), e(O.band(x, 100, 700)); top = lo.max(); ok = (hi - lo > 1) & (hi > top - 48) & (hi < top - 20); i = 0
        while i < len(ok):
            j = i
            while j < len(ok) and ok[j]: j += 1
            if .22 < (j - i) * .01 < .75: O_.append((hi[i:j].mean() - top, x[i * n:j * n]))
            i = j + 1
    return [b for _, b in sorted(O_, key=lambda q: q[0])[len(O_) // 3:]]
def line(phrases, q=1.12, off=None):
    """pitch and loudness of the whole line, by hand: she leans on the first of three, slides rather than steps, begins a phrase a little under it, and lets the last note go"""
    f, a, air = [], [], []; t0 = .5; marks = []
    for p, ph in enumerate(phrases):
        L = sum(d for _, d in ph); at = 0.
        for i, (m, d) in enumerate(ph):
            slow = 1 + .10 * (at / L) ** 3 + R.normal(0, .015); s = d * q * slow; marks.append((t0, s, m, p, i, i == len(ph) - 1, at, L, i and ph[i - 1][0] == m)); t0 += s; at += d
        air.append(t0 - .05); t0 += .62 if p + 1 < len(phrases) else 1.2
    n = int((t0 + .6) * SR); t = np.arange(n) / SR; hz = np.zeros(n); amp = np.zeros(n); cents = np.zeros(n)
    for k, (s, d, m, p, i, last, at, L, same) in enumerate(marks):
        w = (t >= s - (.0 if i == 0 else .055)); hz[w] = m
        e = (t >= s) & (t < s + d); u = (t[e] - s) / d; swell = -3.5 + 4.5 * np.sin(np.pi * min(1, (at + .5) / L) ** .8); lean = 1.2 if round(at) % 3 == 0 else -.6; y = swell + lean - 1.8 * u ** 2 + R.normal(0, .5)
        if last: y = y - 20 * np.clip((u - .45) / .55, 0, 1) ** 1.7
        amp[e] = y; tt = t[e] - s
        if i == 0: cents[e] += -95 * np.exp(-tt / .10)
        if same: cents[e] += -38 * np.exp(-((tt - .01) / .055) ** 2); amp[e] -= 17 * np.exp(-((tt - .03) / .055) ** 2)
        if d > 1.6: cents[e] += np.clip((tt - .7) / 1.2, 0, 1) * R.uniform(9, 17) * np.sin(2 * np.pi * (5.1 + R.normal(0, .15)) * tt + R.uniform(0, 6))
        if last: cents[e] -= 28 * np.clip((u - .6) / .4, 0, 1) ** 1.5
        if last: amp[(t >= s + d)] = -80
    first = marks[0][0]; amp[t < first] = -80
    for p in range(1, len(phrases)): s = [x for x in marks if x[3] == p][0][0]; e = [x for x in marks if x[3] == p - 1][-1]; w = (t >= e[0] + e[1]) & (t < s); amp[w] = -80
    # a voice does not jump: 60 ms from one note to the next
    k = np.hanning(int(.13 * SR)); k /= k.sum(); hz[hz == 0] = marks[0][2]; glide = np.convolve(np.pad(hz, len(k), 'edge'), k, 'same')[len(k):-len(k)]; for_ = np.zeros(n)
    for p in range(len(phrases)): x = [m for m in marks if m[3] == p]; w = (t >= x[0][0] - .3) & (t < x[-1][0] + x[-1][1] + .3); z = np.where(t < x[0][0], x[0][2], hz); g = np.convolve(np.pad(z, len(k), 'edge'), k, 'same')[len(k):-len(k)]; for_[w] = g[w]
    glide = np.where(for_ > 0, for_, glide); drift = 9 * O.slow(n, .35, R) + 5 * O.slow(n, 2.2, R); lin = 10 ** (amp / 20); kk = np.hanning(int(.05 * SR)); kk /= kk.sum(); lin = np.convolve(lin, kk, 'same') * (1 + .035 * O.slow(n, 6, R)); F = 440 * 2 ** ((glide - 69 + (cents + drift) / 100) / 12); return F, lin, air, marks
def sing(P, F, amp):
    n = len(F); y = np.zeros(n + 4000); t = 0; last = None; cur = None; left = 0; i = 0; step = 1; old = None; mix = 1.; used = 0
    def pick(f):
        c = sorted(range(len(P)), key=lambda j: abs(12 * np.log2(P[j][0] / f)) + R.uniform(0, 1.1) + (3 if j == last else 0)); return c[0]
    while t < n - 1200:
        f = F[int(t)]; T = SR / f * (1 + R.normal(0, .0035))
        if amp[int(t)] < .002: t += T; cur = None; continue
        if cur is None or left <= 0 or abs(12 * np.log2(P[cur][0] / f)) > 3.2 and left < 40:
            new = pick(f); old = (cur, i, step) if cur is not None else None; mix = 0. if old else 1.; last = cur = new; i = int(R.integers(0, max(1, len(P[new][1]) // 3))); step = 1; left = int(R.uniform(.30, .65) * f); used += 1
        def lay(j, i_, g):
            s = P[j][1][i_]; h = len(s) // 2; a = int(t) - h
            if a > 0: y[a:a + len(s)] += s * g * amp[int(t)] * np.sqrt(P[j][0] / f)
        if old is not None and mix < 1: oj, oi, os_ = old; lay(oj, oi, np.cos(mix * np.pi / 2) ** 2); oi += os_; os_ = -os_ if oi in (0, len(P[oj][1]) - 1) else os_; oi = min(max(oi, 0), len(P[oj][1]) - 1); old = (oj, oi, os_); lay(cur, i, np.sin(mix * np.pi / 2) ** 2); mix += 1 / (.09 * f)
        else: lay(cur, i, 1.)
        i += step
        if i >= len(P[cur][1]) - 1 or i <= 0: i = min(max(i, 0), len(P[cur][1]) - 1); step = -step
        left -= 1; t += T
    return y[:n], used
def hum(phrases, q=1.12, seed=1):
    global R; R = np.random.default_rng(seed); P = pool(); F, amp, air, marks = line(phrases, q); y, used = sing(P, F, amp); br = breaths(); r = np.sqrt(np.mean(y[amp > .3] ** 2)); n = len(y)
    puff = O.band(R.standard_normal(n), 500, 5200); puff *= amp * r * V['air'] / puff.std(); y = y + puff
    for k, at in enumerate([marks[0][0] - .48] + air[:-1]):   # she breathes in before each phrase, through the nose
        if not br: break
        b = br[int(R.integers(len(br)))]; b = O.band(b, 500, 6500) * np.hanning(len(b)) ** .6; i = max(0, int(at * SR)); b = b[:n - i]; y[i:i + len(b)] += b / np.sqrt(np.mean(b ** 2)) * r * 10 ** (-27 / 20)
    y = O.band(y, 120, 9000); print('   stretches of her voice in the pool', len(P), '| laid', used, '| breaths to choose from', len(br)); return y, F, amp, marks
def room(y):   # her kitchen: small, plaster and a dresser full of plates
    x = np.stack([y, y], 1) * .7; r = np.random.default_rng(5); return O.place(np.concatenate([x, np.zeros((SR, 2))]), .7, .006, .42, 2600, -13, r, ((.0071, .20, -.5, 4200), (.0113, .16, .6, 3600), (.0190, .11, -.2, 3000)))
if __name__ == '__main__':
    out = Path(sys.argv[1]); out.mkdir(parents=True, exist_ok=True); import kit
    for name, ph, q, seed in (('cradle-two-bars', [[(A, 1), (A, 1), (Gs, 1), (A, 2), (C, 1.6)]], 1.18, 3), ('cradle-whole', TUNE, 1.10, 8)):
        y, F, amp, marks = hum(ph, q, seed); z = room(y); a, b = kit.weigh(z); z = z * 10 ** ((-25 - b) / 20); z *= min(1, .7 / np.abs(z).max()); f = int(.6 * SR); z[-f:] *= np.linspace(1, 0, f)[:, None]; sf.write(out / f'{name}.wav', z, SR, subtype='PCM_16'); np.save(out / f'{name}-pitch.npy', F[::441]); json.dump([[round(m[0], 3), round(m[1], 3), m[2]] for m in marks], open(out / f'{name}.json', 'w')); print(name, round(len(z) / SR, 1), 's, loudness %.1f' % kit.weigh(z)[1])
