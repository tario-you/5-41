"""chess.py OUTDIR : the game by post. Bach, Canon a 2 cancrizans from the Musical Offering (1747), on the theme a king gave him: one line, played by one from the front and by the other from the back.
H. S. has it forwards, E. T. backwards; a bar is a card. The canon has 18 bars and H. S. writes 18 cards; Emil's last one never comes. Alone each bar is a remark. Only when both are heard at once is it a piece.
Two stops of one organ, the one on the cart that carries the cards: his low, Emil's high. Each in his own room; at the draw, in one."""
import json, re, sys; from pathlib import Path; import numpy as np, soundfile as sf; sys.path.insert(0, str(Path(__file__).resolve().parent)); import organ as O; SR = 44100
ONE = "c2 ees g aes b,! r4 g'4~ g fis2 f!4~ f e!2 ees4~ ees d des c b! g c f ees2 d c ees g8 f g c g ees d ees f g aes b! c ees, f g aes d, ees f g f ees d ees f g aes bes aes g f g8 aes bes c des bes aes g a! b! c d! ees c b a b! c d ees f d g, d' c d ees f ees d c b! c4 g ees c"
TWO = "c4 ees g c b!8 c d ees f ees d c d g, d' f ees d c b! a! b c ees d c b a g aes bes des c bes aes g f8 g aes bes aes g f ees d ees f g f ees d aes' g f ees c' b! aes g f ees d ees g c g f g ees2 c d ees f4 c g b! c des d! ees~ ees e!2 f4~ f fis2 g4~ g r4 b,!2 aes' g ees c"
# (the copy these were read from, in the French Wikipedia, has a d for the f in bar 7 of the second; the first has it right, and one is the other backwards)
def read(s, first=60):   # LilyPond's relative notes -> (beat, length, key); ties joined
    st = dict(c=0, d=1, e=2, f=3, g=4, a=5, b=6); semi = [0, 2, 4, 5, 7, 9, 11]; last = 7 * 5; dur = 4; q = 0.; out = []; tie = False
    for w in s.split():
        m = re.fullmatch(r"([a-gr])(es|s|is)?([,']*)!?(\d)?(~)?", w); n, acc, oc, d, t = m.groups(); dur = int(d) if d else dur; L = 4 / dur
        if n != 'r':
            k = st[n] + 7 * (last // 7); k += 7 * round((last - k) / 7) if abs(last - k) > 3 else 0; k += 7 * (oc.count("'") - oc.count(',')); last = k; key = 12 * (k // 7) + semi[k % 7] + {None: 0, 'es': -1, 's': -1, 'is': 1}[acc]
            if tie: b, l, y = out[-1]; assert y == key, (w, y, key); out[-1] = (b, l + L, y)
            else: out.append((q, L, key))
            tie = bool(t)
        q += L
    return out, q
RANKS = {'hs': (('wood', 0, 0.), ('stop', 0, -7.), ('wood', -12, -9.)), 'et': (('open', 12, 0.), ('stop', 12, -4.), ('sharp', 24, -22.))}   # two stops of the rag cart's organ, which carries the cards: the low wooden pipes are the Colonel, the high tin ones Emil
def play(who, notes, clock, n, r, vel=.62):
    """clock(beat) -> seconds. The Colonel leans on the first of the bar and is in no hurry; Emil is careful, lets go a little early, and is never loud"""
    N = []
    for q, L, key in notes:
        t = clock(q) + (r.normal(.008, .006) if who == 'hs' else r.normal(-.003, .005)); e = clock(q + L); e -= min((e - t) * .16, .07) if who == 'hs' else min((e - t) * .26, .12); N += [(max(.02, t), e, key + up, rank, g + (.8 if q % 4 == 0 else 0)) for rank, up, g in RANKS[who]]
    o = O.Organ(1747 + (who == 'et')); secs = n / SR; wind = lambda t: np.ones(len(t)); crank = lambda t: t * .62 + .05 * np.sin(t * .9); x, _ = o.play(N, secs, wind, crank, near=.3); w = o.works(N, secs, lambda t: np.zeros(len(t)), crank, -46); return O.box(x).mean(1) + w.mean(1)
def room(x, pan, which):
    r = np.random.default_rng(7 + which); s = np.stack([x * np.sqrt((1 - pan) / 2), x * np.sqrt((1 + pan) / 2)], 1) * 1.2; a = [(1.0, .010, .62, 1900, -14, ((.012, .18, -.6, 2600), (.023, .12, .3, 2000))), (1.0, .007, .40, 3200, -13, ((.008, .20, .6, 4200), (.015, .15, -.2, 3400))), (1.8, .016, 1.35, 3000, -10, ((.019, .16, -.6, 3600), (.031, .13, .6, 3000)))][which]; return O.place(s, a[0], a[1], a[2], a[3], a[4], r, a[5])
def cards(A, B, k): return [[(q - 4 * j, L, m) for q, L, m in X if 4 * j <= q < 4 * j + 4] for j in range(k) for X in (A, B)]
def bar(who, X, j, r, q_):   # one card
    c = [(q - 4 * j, min(L, 4 - (q - 4 * j) + .6), k) for q, L, k in X if 4 * j <= q < 4 * j + 4]; e = max(q + L for q, L, _ in c); n = int((.1 + e * q_ + 2.2) * SR); y = room(play(who, c, lambda q: .1 + q * q_ * (1.03 if who == 'hs' else 1.), n, r), -.35 if who == 'hs' else .35, 0 if who == 'hs' else 1)[:n]; return y, e * q_
def out_(kit, f, y, loud):
    a, b = kit.weigh(y); y = y * 10 ** ((loud - b) / 20); y = kit.limit(y, -3) if np.abs(y).max() > .7 else y; m = int(.5 * SR); y[-m:] *= np.linspace(1, 0, m)[:, None] ** 1.5; sf.write(f, y, SR, subtype='PCM_16'); return round(len(y) / SR, 1)
if __name__ == '__main__':
    out = Path(sys.argv[1]); out.mkdir(parents=True, exist_ok=True); import kit; A, la = read(ONE); B, lb = read(TWO); rev = sorted((lb - q - L, L, k) for q, L, k in B); same = sum(a == b for a, b in zip(A, rev)); print('bars', la / 4, lb / 4, '| backwards the one is the other in', same, 'of', len(A)); assert same == len(A)
    A, B = [[(q, L, k - 3) for q, L, k in X] for X in (A, B)]; r = np.random.default_rng(1872); q_ = 60 / 80; hs, et = [], []
    for who, X, k, to in (('hs', A, 18, hs), ('et', B, 17, et)):
        for j in range(k): y, e = bar(who, X, j, r, q_); to.append((y, e)); out_(kit, out / f'card_{who}_{"abcdefghijklmnopqr"[j]}.wav', y.copy(), -24)   # (letters, because Sound() takes numbers at the end for versions)
    slow = lambda q: .4 + q_ * (q + .55 * np.clip(q - 66, 0, 9) ** 2 / 12 + .06 * np.sin(q / 72 * np.pi * 4)); n = int((slow(72) + 4.5) * SR); mix = np.zeros((n + 3 * SR, 2))
    for who, X, d in (('hs', A, 0), ('et', B, 1)):   # the draw: they begin a little apart and find each other
        y = room(play(who, X, lambda q: slow(q) + d * .05 * max(0, 1 - q / 14), n, r), -.3 if who == 'hs' else .3, 2); mix[:len(y)] += y[:len(mix)] * (.75 if who == 'et' else 1)
    print('the draw', out_(kit, out / 'card_draw.wav', mix[:n].copy(), -22), 's')
    P = []; t = 0.   # to hear: four cards each, then the draw
    for j in range(4):
        for (y, e), wait in ((hs[j], 1.2), (et[j], 1.6)): P.append((y / np.abs(y).max() * .5, t)); t += .1 + e + wait
    demo = np.zeros((int((t + 1) * SR) + n, 2)); [demo.__setitem__(slice(int(at * SR), int(at * SR) + len(y)), demo[int(at * SR):int(at * SR) + len(y)] + y) for y, at in P]; i = int((t + .6) * SR); d = mix[:n]; demo[i:i + n] += d / np.abs(d).max() * .62; print('to hear', out_(kit, out / 'chess-organ.wav', demo, -21), 's, the draw from', round(t + .6, 1))
    json.dump(dict(both=[[round(slow(q), 3), round(L * q_, 3), k] for q, L, k in sorted([(q, L, k) for q, L, k in A] + [(q, L, k + 12) for q, L, k in B])]), open(out / 'draw.json', 'w'))
