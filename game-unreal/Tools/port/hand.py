"""hand.py OUT.json [LOOK.png] : what somebody writes with a pen, stroke by stroke, so that the game can write it before one's eyes (Ink in FFMedic.cpp). numpy, and pillow for the picture.
The letters are drawn here, one line each as a pen goes (GLYPHS: x to the right, y up, a small letter 1 high); every one comes out a little different, and each hand has its own slant, size, shake and width.
hand.json beside this: page -> lines of [hand, x, y, words, upside down or not], in a thousandth of the page's width. OUT: page -> lines of {hand, secs, end, s}; a stroke is [t0, t1, x, y, x, y...], t in seconds from the line's beginning."""
import json, numpy as np, sys
GLYPHS = {k: ([[float(v) for v in s.split()] for s in g.split('|')], w) for k, (g, w) in {
'a': ('.75 .85 .45 1 .12 .75 .05 .35 .25 .02 .55 .15 .75 .6 .78 .95 .74 .4 .82 .05 1 .12', .95), 'b': ('.15 2 .1 1 .1 .1 .4 0 .7 .3 .68 .75 .4 .95 .12 .7', .85), 'c': ('.7 .82 .45 1 .12 .75 .06 .35 .3 .02 .62 .1 .8 .25', .8), 'd': ('.72 .8 .42 .98 .1 .7 .06 .3 .28 .02 .58 .2 .76 .9 .82 2.05 .77 1 .76 .15 .95 .08', .95),
'e': ('.1 .5 .5 .6 .68 .8 .45 1 .14 .75 .08 .35 .32 .02 .65 .12 .82 .3', .82), 'f': ('.75 1.9 .55 2.08 .35 1.7 .3 .9 .28 -.1 .2 -.8|.05 .95 .65 1', .66), 'g': ('.72 .82 .42 1 .1 .72 .08 .35 .3 .05 .6 .25 .75 .95 .72 -.2 .6 -.85 .3 -1 .08 -.7 .5 -.2 .95 .1', .92), 'h': ('.2 2.05 .12 1 .08 0 .14 .5 .4 .95 .64 .85 .66 .4 .7 .05 .9 .12', .9),
'i': ('.15 .9 .12 .4 .2 .03 .4 .12|.2 1.4 .23 1.47', .42), 'j': ('.25 .95 .22 0 .12 -.8 -.12 -.95 -.22 -.7|.28 1.4 .3 1.46', .4), 'k': ('.2 2.05 .12 1 .08 0|.62 .95 .15 .45 .4 .35 .72 .02 .85 .1', .82), 'l': ('.1 .3 .35 1.4 .38 2 .22 2 .14 1.2 .16 .2 .3 .02 .48 .14', .46),
'm': ('.08 .95 .1 .5 .06 0 .15 .6 .36 .96 .5 .8 .48 0 .56 .6 .78 .96 .92 .8 .9 .2 .98 .02 1.14 .12', 1.15), 'n': ('.08 .95 .1 .5 .06 0 .15 .6 .42 .96 .6 .8 .58 .2 .66 .02 .85 .12', .85), 'o': ('.45 1 .12 .78 .06 .35 .3 0 .62 .2 .7 .65 .48 .98 .4 .86 .85 .9', .82), 'p': ('.12 .95 .1 .2 .04 -.95 .1 .3 .2 .8 .48 .98 .7 .7 .6 .2 .3 .03 .12 .2', .8),
'q': ('.72 .82 .42 1 .1 .72 .08 .35 .3 .05 .6 .25 .75 .95 .7 -.9 .9 -.6', .9), 'r': ('.1 .95 .12 .4 .08 0 .16 .6 .4 .95 .6 .88', .6), 's': ('.6 .85 .4 1 .16 .85 .25 .58 .55 .4 .55 .12 .3 0 .05 .12', .66), 't': ('.3 1.6 .24 .7 .26 .1 .45 0 .62 .12|.02 1.08 .58 1.12', .6), 'u': ('.1 .95 .08 .35 .25 .02 .55 .25 .66 .95 .64 .3 .72 .02 .9 .12', .9),
'v': ('.06 .95 .3 .02 .6 .85 .78 .92', .74), 'w': ('.06 .95 .15 .1 .3 .05 .5 .8 .6 .1 .76 .05 .98 .85 1.12 .9', 1.08), 'x': ('.08 .95 .6 .02|.62 .95 .05 .02', .7), 'y': ('.1 .95 .1 .4 .3 .1 .55 .3 .68 .95 .62 -.1 .45 -.85 .15 -.95 .02 -.65 .5 -.15 .85 .1', .84), 'z': ('.08 .9 .6 .92 .06 .04 .68 .06', .74),
'A': ('0 0 .35 1.2 .6 1.9 .75 .9 .9 0|.2 .7 .85 .75', 1.), 'B': ('.15 1.85 .12 0|.1 1.8 .6 1.85 .75 1.45 .5 1.02 .15 .98 .65 .9 .85 .45 .55 .02 .1 .02', .98), 'C': ('1 1.6 .7 1.9 .25 1.6 .06 .9 .25 .2 .65 0 1 .3', 1.06), 'D': ('.18 1.85 .14 0|.05 1.85 .7 1.7 1.02 1 .75 .2 .1 0', 1.12), 'E': ('.85 1.85 .2 1.82 .15 1 .14 .02 .85 .05|.15 .98 .7 1', .92),
'F': ('.9 1.85 .2 1.82 .15 1 .12 0|.15 1 .7 1.02', .92), 'G': ('1 1.55 .7 1.88 .25 1.6 .06 .9 .25 .15 .65 .02 .98 .35 1 .85 .6 .82', 1.12), 'H': ('.15 1.88 .12 0|.95 1.88 .92 0|.12 .98 .95 1', 1.1), 'I': ('.2 1.88 .16 0', .42), 'J': ('.6 1.88 .55 .4 .35 0 .05 .2', .75), 'K': ('.15 1.88 .12 0|.85 1.85 .15 .85 .9 0', .95), 'L': ('.18 1.88 .14 .05 .8 .04', .86),
'M': ('.08 0 .2 1.85 .6 .6 1 1.85 1.12 0', 1.25), 'N': ('.1 0 .15 1.85 .9 .05 .95 1.88', 1.1), 'O': ('.6 1.9 .15 1.5 .06 .8 .35 .05 .8 .15 1.05 .9 .85 1.7 .5 1.88', 1.16), 'P': ('.15 1.85 .12 0|.08 1.82 .65 1.85 .85 1.4 .6 .95 .15 .92', .9), 'Q': ('.6 1.9 .15 1.5 .06 .8 .35 .05 .8 .15 1.05 .9 .85 1.7 .5 1.88|.6 .45 1.1 -.15', 1.16), 'R': ('.15 1.85 .12 0|.08 1.82 .65 1.85 .85 1.4 .6 .95 .2 .92 .5 .6 .95 0', .98),
'S': ('.85 1.6 .55 1.9 .15 1.6 .3 1.1 .7 .85 .8 .35 .45 0 .05 .3', .92), 'T': ('.5 1.85 .46 0|0 1.8 1 1.9', .92), 'U': ('.1 1.88 .1 .5 .45 0 .85 .45 .92 1.88', 1.02), 'V': ('.05 1.88 .45 0 .95 1.9', .95), 'W': ('.05 1.88 .35 0 .7 1.4 1 0 1.4 1.9', 1.42), 'Y': ('.05 1.88 .45 1 .95 1.9|.45 1 .42 0', .95),
'0': ('.4 1.55 .1 1.1 .1 .4 .38 0 .66 .5 .64 1.15 .4 1.55', .8), '1': ('.1 1.2 .35 1.55 .32 0', .52), '2': ('.08 1.2 .35 1.55 .65 1.2 .4 .6 .05 .03 .7 .05', .78), '3': ('.1 1.4 .4 1.55 .62 1.2 .3 .85 .66 .5 .4 0 .05 .2', .76), '4': ('.4 1.55 .05 .6 .7 .62|.5 1.1 .48 -.05', .78), '5': ('.62 1.5 .18 1.5 .12 .9 .5 .95 .66 .45 .35 0 .05 .15', .76), '6': ('.55 1.55 .2 1 .08 .4 .35 0 .62 .35 .4 .75 .12 .5', .74),
'7': ('.05 1.5 .65 1.52 .3 0', .72), '8': ('.55 1.35 .3 1.55 .12 1.2 .55 .6 .5 .1 .2 .05 .1 .45 .55 1.1 .55 1.35', .72), '9': ('.6 1.2 .35 1.5 .1 1.15 .3 .8 .6 1.1 .58 .5 .45 0', .74), '.': ('.12 .0 .2 .09 .22 .0 .13 .02', .46), ',': ('.16 .1 .05 -.28', .42), ':': ('.12 .15 .16 .18|.14 .8 .18 .83', .36), ';': ('.14 .1 .05 -.25|.14 .8 .18 .83', .36), '’': ('.15 2 .07 1.65', .26), '?': ('.08 1.5 .35 1.85 .7 1.5 .4 1 .36 .6|.34 .08 .38 .12', .8), '!': ('.16 1.85 .14 .55|.13 .06 .16 .1', .36), '-': ('.05 .6 .5 .62', .56), '—': ('.02 .6 1 .64', 1.06), '(': ('.35 2 .1 1 .3 -.3', .42), ')': ('.08 2 .33 1 .1 -.3', .42), '&': ('.8 .1 .2 1.5 .45 1.8 .55 1.4 .1 .5 .35 0 .75 .7', .9)}.items()}
HANDS = dict(asha=dict(size=.0122, slant=.22, shake=.8, tight=.88, speed=1.), ines=dict(size=.0140, slant=-.03, shake=.6, tight=1.02, speed=.85), maud=dict(size=.0118, slant=.12, shake=.9, tight=.95, speed=.8), chalk=dict(size=.165, slant=.06, shake=.9, tight=1.02, speed=.5), chalk2=dict(size=.128, slant=.10, shake=2.0, tight=1.1, speed=.3))   # chalk: Ansel's 5.52 on a forehead; chalk2: 6.11, by a man who cannot see it and has no strength left (what Emil writes on paper is place's hand.py)
def smooth(p, n=5):
    q = np.vstack([2 * p[0] - p[1], p, 2 * p[-1] - p[-2]]); t = np.linspace(0, 1, n, endpoint=False)[:, None]; out = []
    for i in range(1, len(q) - 2): a, b, c, d = q[i - 1:i + 3]; out.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t ** 2 + (3 * b - a - 3 * c + d) * t ** 3))
    return np.vstack(out + [p[-1:]])
def write(hand, x, y, text, r):
    H = HANDS[hand]; Z, K = H['size'], H['shake']; t, out = 0., []
    for word in text.split(' '):
        lean = H['slant'] + r.normal(0, .03) * K; drop = r.normal(0, .05) * K
        for c in word:
            L, w = GLYPHS[c]; k = Z * (1 + r.normal(0, .05) * K); wide = 1 + r.normal(0, .06) * K; drop += r.normal(0, .03) * K
            for g in L:
                p = np.array(g).reshape(-1, 2); p = p + r.normal(0, .028 * K, p.shape); p = smooth(p) if len(p) > 2 else p; n = float(np.hypot(*np.diff(p, axis=0).T).sum()) * .045 / H['speed'] + .01; X, Y = x + (p[:, 0] * wide + p[:, 1] * lean) * k, y - (p[:, 1] + drop) * k; out.append([round(t, 3), round(t + n, 3)] + [round(float(v) * 1000, 2) for q in zip(X, Y) for v in q]); t += n + .02 / H['speed']
            x += w * k * wide * H['tight']
        x += Z * .72; t += .05 / H['speed']
    return out, t, x
if __name__ == '__main__':
    PAGES = json.load(open(__file__.replace('hand.py', 'hand.json'), encoding='utf8')); r = np.random.default_rng(541); O = {}
    for n, L in PAGES.items():
        O[n] = []
        for l in L:
            s, t, x = write(l[0], l[1] / 1000, l[2] / 1000, l[3], r)
            if len(l) > 4 and l[4]: X = [v for q in s for v in q[2::2]]; Y = [v for q in s for v in q[3::2]]; cx, cy = min(X) + max(X), min(Y) + max(Y); s = [q[:2] + [round((cx if i % 2 == 0 else cy) - v, 2) for i, v in enumerate(q[2:])] for q in s]   # written upside down
            O[n].append(dict(hand=l[0], text=l[3], secs=round(t, 2), end=round(x * 1000), s=s)); x > .97 and print('TOO LONG', n, round(x, 2), l[3])
    json.dump(O, open(sys.argv[1], 'w', encoding='utf8'), separators=(',', ':'), ensure_ascii=False); print({n: (len(L), round(sum(l['secs'] for l in L))) for n, L in O.items()}, sum(len(l['s']) for L in O.values() for l in L), 'strokes')
    if len(sys.argv) > 2:
        from PIL import Image, ImageDraw
        Q = 2; W = 1000 * Q; H = 1000 * Q; T = Image.new('RGB', (W * len(O), H), (226, 216, 190)); d = ImageDraw.Draw(T)
        for i, (n, L) in enumerate(O.items()):
            [d.line((i * W + 20, (78 + 42 * k) * Q, i * W + W - 20, (78 + 42 * k) * Q), fill=(190, 196, 196), width=Q) for k in range(22)]; d.line((i * W + 110 * Q, 0, i * W + 110 * Q, H), fill=(214, 160, 150), width=Q)
            for l in L: [d.line([(i * W + s[j] * Q, s[j + 1] * Q) for j in range(2, len(s), 2)], fill=(34, 38, 84) if l['hand'] != 'ines' else (40, 36, 34), width=3, joint='curve') for s in l['s']]
        T.save(sys.argv[2])
