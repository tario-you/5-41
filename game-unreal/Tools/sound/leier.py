"""leier.py : Schubert, Der Leiermann (Winterreise no. 24, 1827), first verse, bars 1 to 30, set on the barrel of the organ on the rag cart. Notes after the free edition of OpenScore; the voice is a rank of its own, the hurdy-gurdy between its lines an octave higher."""
import numpy as np, organ as O
k = lambda n: {'C': 0, 'D': 2, 'E': 4, 'F': 5, 'G': 7, 'A': 9, 'B': 11}[n[0]] + n.count('#') - n.count('b') + 12 * (int(n[-1]) + 1)
SR = O.SR; E8 = .5
F3 = [('A4', .25), ('C5', .25), ('B4', .25), ('D5', .25), ('C5', .5), ('A4', .5), ('B4', .5), ('G#4', .5)]; F4 = [('A4', .5), ('C5', .25), ('', .25), ('E4 G#4 B4', 2)]
F6 = [('A4', .25), ('E5', .25), ('D5', .25), ('F5', .25), ('E5', .5), ('A4', .5), ('B4', .5), ('C5', .5)]; F7 = [('D4 G#4', .5), ('B4', .25), ('', .25), ('C4 E4', 2)]
V9 = [('A4', .5), ('E4', .5), ('A4', .5), ('B4', .5), ('C5', .5), ('A4', .5)]; V10 = [('E4', .5), ('A4', .5), ('G#4', .5), ('B4', .5), ('E4', 1)]; V17 = [('A4', .5), ('E5', .5), ('D5', .5), ('C5', .5), ('B4', .5), ('E4', .5)]; V18 = [('A4', .75), ('C5', .25), ('B4', .5), ('E4', .5), ('B4', 1)]
RIGHT = {3: F3, 4: F4, 5: F4, 6: F6, 7: F7, 8: F7, 11: F3, 12: F4, 13: [('E4 A4', 1)], 15: F3, 16: F4, 17: [('E4 A4', 1)], 19: F6, 20: F7, 23: F6, 24: F7, 27: [('A4', .25), ('F5', .25), ('E5', .25), ('G#5', .25), ('A5', .5), ('F5', .5), ('E5', .75), ('D5', .25)], 28: [('E4 C5', .75), ('D4 B4', .25), ('C4 A4', .5), ('B3 E4', .5), ('C4 A4', 1)], 29: F7, 30: F7}
VOICE = {9: V9, 10: V10, 13: V9, 14: V10, 17: V17, 18: V18, 21: V17, 22: V18, 25: [('A4', .5), ('B4', .5), ('C5', .5), ('D5', .5), ('E5', .75), ('D5', .25)], 26: [('C5', .5), ('B4', .5), ('A4', .5), ('E4', .5), ('A4', 1)]}
TENOR = {b: [('B3', 1), ('A3', 2)] for b in (7, 8, 20, 24, 29, 30)} | {17: [('A3', 2), ('G#3', 1)], 21: [('A3', 2), ('G#3', 1)], 18: [('A3', 1), ('G#3', 2)], 22: [('A3', 1), ('G#3', 2)], 19: [('A3', 3)], 23: [('A3', 1.5), ('C4', .5), ('B3', .5), ('A3', .5)]}
def barrel(a, b):   # the pins: (beat on, beat off, key, rank, dB)
    P = []
    def line(D, bar, ranks, gap):
        q = 3 * (bar - a)
        for c, d in D.get(bar, []):
            for x in c.split(): P.extend((q, q + d - min(gap, d * .22), k(x) + up, r, v) for r, up, v in ranks)
            q += d
    for bar in range(a, b + 1):
        q = 3 * (bar - a); P += [(q, q + 2.93, k('A2'), 'wood', -13.5), (q, q + 2.93, k('A2'), 'stop', -19), (q, q + 2.93, k('E3'), 'wood', -14.5), (q, q + 2.93, k('E3'), 'stop', -18)]
        if bar < 3: P.append((q - .16 if q else 0, q + .02 if q else .14, k('D#3'), 'wood', -13))
        line(RIGHT, bar, (('stop', 12, -9), ('open', 12, -12), ('sharp', 24, -21)), .10); line(VOICE, bar, (('stop', 0, -4.5), ('open', 12, -12), ('sharp', 12, -15.5)), .07); line(TENOR, bar, (('stop', 0, -9), ('wood', 0, -14)), .08)
    return P
def asleep(r, beat=1.42, a=3, b=30):
    """round and round without a seam: whoever turns it nods off, the wind sinks, the notes sink with it, he starts and hurries a little"""
    L = 3 * (b - a + 1); T = L * beat; n = int(T * SR); u = np.arange(n) / n; v = 1 + sum(g * np.sin(2 * np.pi * (c * u + r.random())) for g, c in ((.05, 5), (.04, 11), (.03, 23), (.02, 47)))
    for at in (.13, .305, .52, .61, .83):   # he nods
        d = (u - at - r.uniform(-.02, .02)) * T; v -= r.uniform(.42, .66) * np.exp(-(d / r.uniform(.8, 1.3)) ** 2); v += .16 * np.exp(-((d - 2.6) / 1.) ** 2)
    v = np.maximum(v, .2); v *= L * beat / (v.sum() / SR); q = np.cumsum(v) / SR / beat; pre = lambda w: np.fft.irfft(np.fft.rfft(w) / (1 + 1j * np.fft.rfftfreq(n, 1 / SR) / .45), n)   # the bellows follow the hand, late
    w = np.clip(pre(v), .2, 1.15) ** .8; w /= np.median(w); X = 3.; N2 = n + int(X * SR); t2 = np.arange(N2) / SR; at = lambda x: float(np.interp(x, q, np.arange(n) / SR)); P = [(max(0, at(x) + r.normal(0, .004)), at(y), m, rank, g) for x, y, m, rank, g in barrel(a, b)]
    wind = lambda z: np.interp(z % T, np.arange(n) / SR, w); crank = lambda z: (np.interp(z % T, np.arange(n) / SR, q) + L * np.floor(z / T)) * 2 / 3
    org = O.Organ(); x, _ = org.play(P, N2 / SR, wind, crank, near=.6); y = O.place(O.box(x), 1.5, .03, 1.1, 1500, -15, r, ((.06, .10, -.6, 2200), (.17, .07, .5, 1400)))[:N2]; f = org.works(P, N2 / SR, wind, crank, -43); o = y[:n].copy(); o[:N2 - n] += y[n:]; h = int(SR); c = np.linspace(0, np.pi / 2, h)[:, None]; g = f[:n].copy(); g[:h] = f[:h] * np.sin(c) + f[n:n + h] * np.cos(c); return o + g
