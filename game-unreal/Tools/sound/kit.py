"""kit.py : what make.py works with. Real recordings in, one finished wav out; every recording that goes into a sound is written down as it is opened (USED), so Notes/sound.md cannot forget one.
Nothing here makes a tone or a hiss of its own: the only thing computed is where a recording is cut, how fast it runs, how loud it is and what is filtered off it."""
import glob, hashlib, json, os, re, struct, subprocess, sys
from pathlib import Path
import numpy as np, soundfile as sf
from scipy.signal import butter, fftconvolve, resample_poly, sosfilt, sosfiltfilt
from scipy.ndimage import maximum_filter1d, uniform_filter1d
from fractions import Fraction
SR = 44100; G = Path(__file__).resolve().parents[2]; OUT = G / 'Art/sound'; TMP = Path(os.environ.get('SOUND_TMP', '/tmp/541/541u/sound/kept')); TMP.mkdir(parents=True, exist_ok=True)
AP = Path('/Applications/iMovie.app/Contents/Resources'); UE = Path('/Users/Shared/Epic Games/UE_5.9'); USED = {}; NOW = [None]; R = np.random.default_rng(541)

def begin(name): NOW[0] = name; USED[name] = {}; return name
def find(n):
    """'i:Thunder Clap' iLife, 'm:Thunder and Rain' iMovie, 'u:MortarFirePlayer01' Unreal's own, 'v:Stranger|Mind out!' a recorded voice line of ours."""
    k, s = n.split(':', 1)
    if k == 'i': return next((AP / 'iLife Sound Effects').rglob(s + '.caf'))
    if k == 'm': return AP / 'iMovie Sound Effects' / (s + '.mp3')
    if k == 'v':
        h = 2166136261
        for b in s.encode(): h = (h ^ b) * 16777619 & 0xffffffff
        return G / f'Art/voice/V_{h:08x}.wav'
    for d in ('Engine/Plugins/Runtime/NetworkPredictionExtras/Content/Audio', 'Templates/TemplateResources/Standard'):
        for f in (UE / d).rglob(s + '.uasset'): return f
    raise FileNotFoundError(n)

def src(n, a=0, b=None):
    """A recording from a to b seconds, stereo, loudest sample at 1."""
    f = find(n); USED.setdefault(NOW[0], {})[n] = str(f); c = TMP / (re.sub(r'\W+', '_', n) + '.npy')
    if not c.exists():
        g = f
        if f.suffix == '.uasset': b_ = f.read_bytes(); i = b_.index(b'RIFF'); g = c.with_suffix('.wav'); g.write_bytes(b_[i:i + 8 + struct.unpack('<I', b_[i + 4:i + 8])[0]])
        raw = subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-i', str(g), '-ac', '2', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout; np.save(c, np.frombuffer(raw, np.float32).reshape(-1, 2))
    x = np.load(c, mmap_mode='r')[int(a * SR):None if b is None else int(b * SR)].astype(np.float64); return x / (np.abs(x).max() + 1e-9)

db = lambda d: 10 ** (d / 20)
def sec(x): return len(x) / SR
def hp(x, f, o=2): return sosfilt(butter(o, f, 'hp', fs=SR, output='sos'), x, axis=0)
def lp(x, f, o=2): return sosfilt(butter(o, min(f, SR * .49), 'lp', fs=SR, output='sos'), x, axis=0)
def bell(x, f, g, q=1.):   # a broad lift or dip of g dB at f
    A = 10 ** (g / 40); w = 2 * np.pi * f / SR; al = np.sin(w) / (2 * q); b = [1 + al * A, -2 * np.cos(w), 1 - al * A]; a = [1 + al / A, -2 * np.cos(w), 1 - al / A]; return sosfilt(np.array([[v / a[0] for v in b] + [1, a[1] / a[0], a[2] / a[0]]]), x, axis=0)
def speed(x, k):   # played k times as fast: higher and shorter, as with tape
    f = Fraction(1 / k).limit_denominator(60); return resample_poly(x, f.numerator, f.denominator, axis=0)
def glide(x, ks):   # the speed moves through ks as it goes, for things that pass
    k = np.interp(np.linspace(0, 1, int(len(x) / np.mean(ks))), np.linspace(0, 1, len(ks)), ks); p = np.cumsum(k); p = p[p < len(x) - 2]; x = lp(x, SR * .47 / max(1, max(ks))); return np.stack([np.interp(p, np.arange(len(x)), x[:, c]) for c in range(2)], 1)
def env(x, *pts):   # (seconds, dB) points; straight lines in dB, as rooms and fields decay
    t = np.arange(len(x)) / SR; return x * db(np.interp(t, [p[0] for p in pts], [p[1] for p in pts]))[:, None]
def fade(x, i=.002, o=.02):
    x = x.copy(); a, b = min(len(x), max(1, int(i * SR))), min(len(x), max(1, int(o * SR))); x[:a] *= (.5 - .5 * np.cos(np.linspace(0, np.pi, a)))[:, None]; x[-b:] *= (.5 + .5 * np.cos(np.linspace(0, np.pi, b)))[:, None]; return x
def pan(x, p):   # -1 left, 1 right; what is in the recording's own width stays
    a = (p + 1) * np.pi / 4; return x * np.array([np.cos(a), np.sin(a)]) * 1.414
def narrow(x, w): m = x.mean(1, keepdims=True); return m + (x - m) * w
def lay(n, *parts):   # (sound, at seconds, dB) laid over each other in n seconds
    o = np.zeros((int(n * SR), 2))
    for x, t, g in parts:
        i = int(t * SR); e = min(len(o), i + len(x))
        if e > i >= 0: o[i:e] += x[:e - i] * db(g)
    return o
def unit(x): return x / (np.abs(x).max() + 1e-9)
def hit(x, lead=.0015):   # starts where the blow starts
    m = np.abs(x).max(1); i = int(np.argmax(m > m.max() * .12)); return x[max(0, i - int(lead * SR)):]
def drive(x, d):   # a microphone too close: the top of the wave leans over, softly
    y = np.tanh(x * d + .12) - np.tanh(.12); return hp(y / np.tanh(d), 18, 1)
def smear(x, n, f0, f1, wet_from):   # comes back off a field: through the dying part of a real explosion in the open, never through made-up noise
    t = unit(wet_from)[:int(n * SR)]; e = np.sqrt(uniform_filter1d((t ** 2).mean(1), int(.05 * SR))) + 1e-4; t = t / e[:, None]; t = env(t, (0, -40), (.04, -6), (n * .25, 0), (n, -50)); t = lp(hp(t, f0), f1); t /= np.sqrt((t ** 2).sum(0)).max(); return np.stack([fftconvolve(x[:, c], t[:, c]) for c in range(2)], 1)
def grains(from_, n, count, when, size=(.02, .09), rate=(.7, 1.5), cut=(900, 7000), low=180):
    """Falling earth, tearing cloth, small stones: little blows taken out of a long recording and let fall again by chance. when(u) turns a chance from 0 to 1 into a time."""
    x = from_; m = np.abs(x).max(1); h = int(.012 * SR); pk = maximum_filter1d(m, h * 2 + 1); at = np.where((m == pk) & (m > np.percentile(pk, 60)))[0]; at = at[(at > h) & (at < len(x) - int(.2 * SR))]; o = np.zeros((int(n * SR), 2))
    for _ in range(count):
        i = at[R.integers(len(at))]; s = R.uniform(*size); g = fade(speed(x[i - h // 3:i + int(s * SR)], R.uniform(*rate)), .001, s * .6); g = g / (np.abs(g).max() + 1e-9) * db(R.uniform(-22, 0)); g = pan(narrow(lp(g, R.uniform(*cut)), .4), R.uniform(-.9, .9)); j = int(when(R.random()) * SR); e = min(len(o), j + len(g))
        if e > j >= 0: o[j:e] += g[:e - j]
    return hp(o, low)
def bed(from_, n, piece=(5, 9), x_=1.6, rate=(1, 1), even=True):
    """An endless stretch of a recording: pieces of it taken anywhere, each let into the next over x_ seconds, and the last into the first, so it never says the same thing in the same order and has no seam."""
    N = int(n * SR); o = np.zeros((N, 2)); t = 0.; cuts = []
    while t < n - 1e-6: s = min(R.uniform(*piece), n - t); s = n - t if n - t - s < piece[0] * .6 else s; cuts.append((t, s)); t += s
    last = -9.
    for t, s in cuts:
        k = R.uniform(*rate); L = (s + x_) * k * 1.02 + .02; top = max(0, sec(from_) - L)
        for _ in range(12):
            a = R.uniform(0, top)
            if abs(a - last) > top * .2: break
        last = a; p = from_[int(a * SR):int((a + L) * SR)]; p = speed(p, k) if abs(k - 1) > .004 else p; p = p[:int((s + x_) * SR)]
        if even: p = p / (np.sqrt((p ** 2).mean()) + 1e-9)
        f = min(int(x_ * SR), len(p) // 2); u = np.linspace(0, np.pi / 2, f)[:, None]; p = p.copy(); p[:f] *= np.sin(u); p[-f:] *= np.cos(u); j = (int(t * SR) + np.arange(len(p))) % N; np.add.at(o, j, p)
    return o
def wrap(n, *parts):   # as lay, but what runs over the end comes in again at the start
    N = int(n * SR); o = np.zeros((N, 2))
    for x, t, g in parts: np.add.at(o, (int(t * SR) + np.arange(len(x))) % N, x * db(g))
    return o
def ring(f, x, *a, k=2):   # a filter for a loop: runs round once first, so its end already knows its beginning
    n = len(x); return f(np.concatenate([x[-min(n, k * SR):], x]), *a)[-n:]

def weigh(x):   # loudness as ears weigh it (BS.1770): the loudest 0.4 s, and the whole
    y = sosfilt(np.array([[1.53512485958697, -2.69169618940638, 1.19839281085285, 1, -1.69065929318241, .73248077421585], [1, -2, 1, 1, -1.99004745483398, .99007225036621]]), resample_poly(x, 160, 147, axis=0), axis=0); w = int(.4 * 48000); p = (y ** 2).sum(1); p = np.pad(p, (0, max(0, w - len(p)))); c = np.cumsum(np.concatenate([[0], p])); m = (c[w:] - c[:-w])[::480] / w; L = -.691 + 10 * np.log10(m + 1e-12); g = m[L > -70] if (L > -70).any() else m; rel = -.691 + 10 * np.log10(g.mean() + 1e-12) - 10; return float(L.max()), float(-.691 + 10 * np.log10(g[-.691 + 10 * np.log10(g + 1e-12) > rel].mean() + 1e-12))
def limit(x, top):   # nothing over top dB; it sees a peak 2 ms before it comes and lets go in 60
    c = db(top); m = np.abs(resample_poly(x, 2, 1, axis=0)).max(1); m = np.maximum(m[::2], m[1::2])[:len(x)]; g = np.minimum(1, c / (m + 1e-12)); w = int(.002 * SR); g = -maximum_filter1d(-g, 2 * w + 1); r = np.exp(-1 / (.06 * SR))
    if g.min() < 1:
        o = np.empty_like(g); v = 1.
        for i, q in enumerate(g): v = q if q < v else 1 - (1 - v) * r if 1 - (1 - v) * r < q else q; o[i] = v
        g = uniform_filter1d(o, w)
    y = x * g[:, None]; return y * min(1, c / (np.abs(y).max() + 1e-12))
# the battle stands back from the voices: weighed in the engine's own mix (engine.sh, voice against rest)
TRIM = {'shot': -2, 'shot_far': -5, 'boom': -3, 'loop_guns': -4, 'roar': -3, 'loop_murmur': -3, 'loop_men': -3}
def give(name, x, m=None, whole=None, top=-3., i=.001, o=.05, loop=False):
    """Writes Art/sound/NAME.wav: m, the loudest 0.4 s, or whole, all of it, in LUFS; never over top dB."""
    k = TRIM.get(name.rstrip('0123456789'), 0); m, whole, top = m if m is None else m + k, whole if whole is None else whole + k, top + k
    x = x if loop else fade(x, i, o); a, b = weigh(x); x = limit(x * db((m - a) if m is not None else (whole - b)), top); a, b = weigh(x); x = x + (R.random(x.shape) - R.random(x.shape)) / 32768; OUT.mkdir(exist_ok=True); sf.write(OUT / f'{name}.wav', x, SR, subtype='PCM_16'); print(f'{name:14}{sec(x):6.2f}s  peak {20 * np.log10(np.abs(x).max()):6.1f}  loudest {a:6.1f}  whole {b:6.1f}', flush=True); return x
