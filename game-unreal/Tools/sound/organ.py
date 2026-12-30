"""organ.py : the barrel organ on the rag cart. Built pipe by pipe, no recording in it: stopped wooden pipes in the bass, a stopped and an open rank above, a small sharp one on top; one pair of bellows, one crank, an old box.
What makes it a thing and not a tone: every pipe is a little out in its own way and speaks with its own spit; the wind sinks when many pipes drink from it and trembles with the crank; and when the crank stops, the wind runs out."""
import numpy as np
SR = 44100
def noise(n, rng): return rng.standard_normal(n)
def band(x, lo, hi, sr=SR, p=2):
    F = np.fft.rfftfreq(len(x), 1 / sr); H = 1 / np.sqrt(1 + (lo / np.maximum(F, 1e-3)) ** (2 * p)) / np.sqrt(1 + (F / hi) ** (2 * p)); return np.fft.irfft(np.fft.rfft(x, axis=0) * (H if x.ndim == 1 else H[:, None]), len(x), axis=0)
def slow(n, hz, rng):   # a wandering line, about one in size
    k = max(4, int(n / SR * hz * 2) + 4); return np.interp(np.arange(n) / n * (k - 3), np.arange(k), np.convolve(rng.standard_normal(k + 2), [.25, .5, .25], 'valid') * 1.6)
# strength of each partial: a stopped wooden pipe has nearly only the odd ones, an open one all of them, a narrow one many
RANK = {'wood': (0, -34, -13, -40, -27, -46, -36), 'stop': (0, -30, -16, -36, -25, -44, -33, -48, -40), 'open': (0, -11, -20, -27, -35, -41, -46), 'sharp': (0, -5, -10, -14, -19, -23, -28, -33, -38)}
class Organ:
    def __init__(s, seed=1828):
        s.g = np.random.default_rng(seed); s.pipe = {}
    def of(s, rank, m):   # the pipe that has always stood there
        k = (rank, m)
        if k not in s.pipe:
            r = np.random.default_rng(hash((rank, m, 7)) & 0xffff if 0 else (sum(map(ord, rank)) * 131 + m * 17)); s.pipe[k] = dict(cents=r.normal(0, 3.4), gain=r.normal(0, 1.1), late=r.uniform(.6, 1.5), spit=r.uniform(.5, 1.6), part=r.normal(0, 2.2, 12), phase=r.uniform(0, 6.28, 12), pan=r.uniform(-.3, .3))
        return s.pipe[k]
    def play(s, notes, secs, wind, crank, turn=1.9, near=1.):
        """notes: (on, off, midi, rank, dB). wind(t) 0..1 the pressure in the bellows, crank(t) how far it has been turned (revolutions)"""
        n = int(secs * SR); t = np.arange(n) / SR; rng = s.g; drink = np.zeros(n)
        for a, b, m, rank, v in notes: drink[int(a * SR):min(n, int(b * SR))] += (1.6 if rank == 'wood' else 1 if rank in ('stop', 'open') else .5)
        k = np.ones(int(.05 * SR)); F = np.fft.rfftfreq(n, 1 / SR); drink = np.fft.irfft(np.fft.rfft(drink) / (1 + 1j * F / 3.), n); W = wind(t); c = crank(t)
        P = W * (1 - .010 * np.maximum(drink, 0) + .014 * np.sin(2 * np.pi * 2 * c) + .006 * np.sin(2 * np.pi * c + 1) + .006 * slow(n, 1.3, rng))
        P = np.maximum(P, 0); pitch = np.where(P > .02, 1 + .055 * np.log(np.maximum(P, .02)), 1 + .055 * np.log(.02)); amp = np.clip((P - .10) / .9, 0, 1.2) ** 1.25   # a pipe goes flat and dull as the wind leaves it, and falls silent before it is all gone
        out = np.zeros((n, 2))
        for a, b, m, rank, v in notes:
            q = s.of(rank, m); i0, i1 = int(a * SR), min(n, int((b + .16) * SR)); L = i1 - i0
            if L < 200: continue
            f0 = 440 * 2 ** ((m - 69 + q['cents'] / 100) / 12); tt = np.arange(L) / SR; pi = pitch[i0:i1]; ph = 2 * np.pi * np.cumsum(f0 * pi * (1 + .0007 * slow(L, 9, rng))) / SR; dur = b - a; rise = (.020 + 5.5 / f0) * q['late']; y = np.zeros(L); A = amp[i0:i1]
            for h, d in enumerate(RANK[rank], 1):
                if f0 * h > 15000: break
                g = 10 ** ((d + (q['part'][h - 1] if h > 1 else 0)) / 20); e = 1 - np.exp(-(tt / (rise * (1. if h == 1 else .55))) ** 1.6)
                if h > 1: e *= 1 + 1.3 * q['spit'] * np.exp(-tt / .035)   # the upper ones are there first
                y += g * e * np.sin(h * ph + q['phase'][h - 1]) * (1 + .03 * slow(L, 14, rng)) * A ** (1 + .35 * (h - 1))
            br = noise(L, rng); br = band(br, f0 * 1.2, min(9000, f0 * 6)); br /= br.std() + 1e-9; y += br * (.012 * A + .13 * q['spit'] * np.exp(-((tt - .012) / .016) ** 2) * A[0:1])
            off = np.clip((tt - dur) / (.018 + 3 / f0), 0, 8); y *= np.exp(-off * 1.2) * np.where(tt > dur + .15, np.clip((dur + .16 - tt) / .01, 0, 1), 1)
            y *= 10 ** ((v + q['gain']) / 20); p = q['pan'] * near; out[i0:i1, 0] += y * np.sqrt((1 - p) / 2); out[i0:i1, 1] += y * np.sqrt((1 + p) / 2)
        return out, P
    def works(s, notes, secs, wind, crank, dB=-40):   # leather, pins and the crank: only for somebody who stands beside it
        n = int(secs * SR); rng = s.g; t = np.arange(n) / SR; c = crank(t); sp = np.gradient(c, 1 / SR); o = np.zeros((n, 2)); hiss = band(noise(n, rng), 350, 3200) * .5 * wind(t) * (1 + .35 * np.sin(2 * np.pi * 2 * c)); o += hiss[:, None] * .055
        for a, b, m, rank, v in notes:
            for x, g in ((a, 1.), (b, .6)):
                i = int((x - .012) * SR); L = int(.03 * SR)
                if 0 < i < n - L: o[i:i + L] += (band(noise(L, rng), 180, 1600) * np.exp(-np.arange(L) / SR / .005) * g * rng.uniform(.3, .8) * .22)[:, None]
        k = 0
        for r in np.arange(.35, c.max(), 1.):   # wood on iron, once in every turn
            i = int(np.searchsorted(c, r)); L = int(.17 * SR)
            if i < n - L and sp[i] > .1: tt = np.arange(L) / SR; f = 410 + 60 * np.sin(np.pi * tt / .17) + rng.normal(0, 14); o[i:i + L] += (np.sin(2 * np.pi * np.cumsum(f) / SR) * band(noise(L, rng), 20, 900) * np.sin(np.pi * tt / .17) ** 2 * .10 * rng.uniform(.4, 1.1))[:, None]
        return o * 10 ** (dB / 20) * 10
def box(x):   # the case: a few boards that answer
    F = np.fft.rfftfreq(len(x), 1 / SR); H = np.ones(len(F))
    for f, q, d in ((240, 5, 3.), (430, 6, 4.), (780, 6, -3.), (1150, 5, 3.5), (2300, 3, 2.5), (3600, 3, -4)): H *= 1 + (10 ** (d / 20) - 1) / (1 + (q * (F / f - f / np.maximum(F, 1))) ** 2)
    return np.fft.irfft(np.fft.rfft(x, axis=0) * (H / np.sqrt(1 + (F / 9000) ** 4))[:, None], len(x), axis=0)
def place(x, secs, first, rt, dull, wet, rng, taps=()):
    """a room that is made, not measured: single walls first, then the rest closing in, duller and duller"""
    n = int(secs * SR); t = np.arange(n) / SR; h = np.zeros((n, 2))
    for c in (0, 1):
        for lo, hi, k in ((60, 250, 1.), (250, 700, .95), (700, 1800, .8), (1800, 4500, .5), (4500, 11000, .28)): z = band(noise(n, rng), lo, min(hi, dull * 2)); h[:, c] += z / (z.std() + 1e-9) * np.exp(-6.9 * t / (rt * k)) * np.sqrt(hi - lo) / 60 * (k if hi > dull else 1)
    h *= (np.clip((t - first) / .012, 0, 1) ** 2)[:, None]; h /= np.sqrt((h ** 2).sum()); N = len(x) + n; y = np.fft.irfft(np.fft.rfft(x, N, axis=0) * np.fft.rfft(h, N, axis=0), N, axis=0) * 10 ** (wet / 20) * np.sqrt(2); y[:len(x)] += x
    for d, g, p, cut in taps: i = int(d * SR); z = band(x.mean(1), 90, cut); y[i:i + len(z), 0] += z * g * np.sqrt((1 - p) / 2) * 1.41; y[i:i + len(z), 1] += z * g * np.sqrt((1 + p) / 2) * 1.41
    return y
def far(x, metres, rng):
    """over open ground at night: what the air takes, what the wind brings and takes away again"""
    n = len(x); F = np.fft.rfftfreq(n, 1 / SR); air = 10 ** (-(metres / 100) * (.12 * (F / 500) ** 1.1 + .28 * (F / 2000) ** 2) / 20); air = np.maximum(air, 1e-5) / np.sqrt(1 + (110 / np.maximum(F, 1)) ** 4); y = np.fft.irfft(np.fft.rfft(x, axis=0) * air[:, None], n, axis=0)
    hi = band(y, 700, 20000); lo = y - hi; a = 10 ** ((2.6 * slow(n, .16, rng) + 1.2 * slow(n, .9, rng)) / 20); b = 10 ** ((3.8 * slow(n, .22, rng) + 1.6 * slow(n, 1.6, rng)) / 20); m = lo * a[:, None] + hi * (a * b)[:, None]
    mono = m.mean(1); d = int(.011 * SR); return np.stack([mono + .35 * np.roll(mono, d) * .7, .92 * mono + .35 * np.roll(mono, int(.017 * SR)) * .7], 1)
