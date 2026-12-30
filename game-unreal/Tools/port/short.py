# /// script
# requires-python = ">=3.11"
# dependencies = ["numpy"]
# ///
"""short.py : the five faces of the short without words, written down by hand: what the face does, where the eyes go, where the light and the lens are. -> Content/Data/short.json (FFKin.cpp Face4 plays it: -FFShort=s04 and so on).
Angles are seen from the lens: right is right in the picture when it stands before the face. Lengths in centimetres from between the eyes: right, towards the lens, up."""
import json, base64, os, sys, numpy as np
G = os.path.abspath(os.path.dirname(os.path.abspath(__file__)) + '/../..'); FPS = 30
AC = 'Jaw Shut Funnel Purse SmileL SmileR WideL WideR FrownL FrownR UpL UpR Low Teeth InL InR OutL OutR DownL DownR Knit BlinkL BlinkR WidenL WidenR SquintL SquintR CheekL CheekR Nose Chin Dimple Aside Pitch Yaw Roll'.split()
def curve(K, t, hard=False):   # from key to key, softly; eyes jump: hard
    K = sorted(K); T = np.array([k[0] for k in K], float); V = np.array([k[1] for k in K], float); i = np.clip(np.searchsorted(T, t, 'right') - 1, 0, len(T) - 1); j = np.minimum(i + 1, len(T) - 1); d = np.maximum(T[j] - T[i], 1e-6); q = np.clip((t - T[i]) / d, 0, 1)
    if hard: q = np.clip((t - (T[j] - .045)) / .045, 0, 1)   # still, and there in 45 thousandths
    return V[i] + (V[j] - V[i]) * q * q * (3 - 2 * q)
def noise(t, f, seed): r = np.random.RandomState(seed); n = int(t[-1] * f) + 4; v = r.uniform(-1, 1, n); x = t * f; i = x.astype(int); q = x - i; q = q * q * (3 - 2 * q); return v[i] * (1 - q) + v[i + 1] * q
exec(open(os.path.dirname(os.path.abspath(__file__)) + '/short-move.py', encoding='utf8').read())
def act(secs, face, eyes, head, blinks=(), seed=1, how={}):
    """face: channel (or 'Smile' for both sides, 'Smile:.8' the right one so much of the left) -> keys; eyes: [(t, right deg, up deg)]; head: [(t, right, up, roll)]"""
    n = int((secs + .6) * FPS); t = np.arange(n) / FPS; X = np.zeros((n, len(AC)))
    for c, K in face.items():
        c, _, k = c.partition(':'); k = float(k or 1); v = curve(K, t)
        if c in AC: X[:, AC.index(c)] += v
        else: X[:, AC.index(c + 'L')] += v; X[:, AC.index(c + 'R')] += v * k
    for b in blinks:
        b, w = b if isinstance(b, tuple) else (b, .22); s = np.interp(t, [b, b + w * .32, b + w * .45, b + w], [0, 1, 1, 0]) if w < .6 else mj((t - b) / .42) - mj((t - b - w + .6) / .6); 
        for c in ('BlinkL', 'BlinkR'): i = AC.index(c); X[:, i] = np.maximum(X[:, i], s)
    O, gz, H, ha, J = bear(secs, eyes, head, seed, **how); assert len(O) == n; D = np.pi / 180; ey, ep = -gz[:, 0] * D, gz[:, 1] * D
    for x, A, _ in J:   # a big look goes with a blink, where none is asked for
        if A >= 13 and not any(abs((b[0] if isinstance(b, tuple) else b) - x) < .45 for b in blinks): s = .9 * np.interp(t, [x - .03, x + .045, x + .075, x + .21], [0, 1, 1, 0]); X[:, 21] = np.maximum(X[:, 21], s); X[:, 22] = np.maximum(X[:, 22], s)
    X[:, 0] += .03 * ha
    # eyes go up in a head as far as the lids go with them, 8 degrees and at most 14, and the rest waits for the head; and with a blink they dip. Without it there was only white in his eyes for a third of a second (s23, 6.6 s)
    e = O[:, 25]; e = np.where(e > 8, 8 + 6 * np.tanh((e - 8) / 6), e); e = e - np.maximum(X[:, 21], X[:, 22]) * np.maximum(0, e + 6) * .8; O[:, 25] = e
    X[:, 33] = np.clip(-e * D / .42, -1, 1)   # for the lids, which go down with the eyes; the head itself is borne by "bear"
    if (np.abs(O[:, 24]) > 33.9).any() or (O[:, 25] < -29.9).any(): print('  the eyes would have to go further than eyes go', np.abs(O[:, 24]).max().round(), O[:, 25].min().round())
    B = np.clip(X, 0, 1) * 255; B[:, 32:] = X[:, 32:] * 127 + 128; M = np.tile(np.array([0, 128, 0, 0, 0], np.uint8), (n, 1)); b = lambda a: base64.b64encode(a.astype(np.uint8).tobytes()).decode()
    return O, dict(who='short', n=n, m=b(M), x=b(B.round()), f=[], e=[]), [round(float(v), 4) for v in np.stack([ey, ep], -1).ravel()]
S, L = {}, {}
def glide(cam, secs):   # the lens goes one smooth way through its keys, and on past the end: the program joins keys by straight lines, so at every key it changed its speed from one picture to the next (a2 at 3.3 s: 5.4 px between 2.7 and 2.0), and it stood still for the last two pictures
    K = np.array(cam, float); t = K[:, 0]; Y = K[:, 1:]; h = np.diff(t); d = np.diff(Y, axis=0) / h[:, None]; m = np.zeros_like(Y); m[0], m[-1] = d[0], d[-1]
    if len(K) == 2: return [cam[0], [round(float(v), 4) for v in K[1] + (K[1] - K[0]) * .5 / h[0]]]
    for i in range(1, len(K) - 1): w1, w2 = 2 * h[i] + h[i - 1], h[i] + 2 * h[i - 1]; ok = d[i - 1] * d[i] > 0; m[i] = np.where(ok, (w1 + w2) / (w1 / np.where(ok, d[i - 1], 1) + w2 / np.where(ok, d[i], 1)), 0)
    m[0] = 0 if len(K) > 3 else m[0]; T = np.arange(0, secs + .5, 1 / 30); out = []
    for x in T:
        i = min(max(int(np.searchsorted(t, x, 'right')) - 1, 0), len(h) - 1); u = (x - t[i]) / h[i]
        if u > 1: y = Y[-1] + m[-1] * (x - t[-1])
        else: y = (2 * u ** 3 - 3 * u ** 2 + 1) * Y[i] + (u ** 3 - 2 * u ** 2 + u) * h[i] * m[i] + (3 * u ** 2 - 2 * u ** 3) * Y[i + 1] + (u ** 3 - u ** 2) * h[i] * m[i + 1]
        out.append([round(float(x), 4)] + [round(float(v), 4) for v in y])
    return out
def shot(n, secs, body, name, toward, cam, lights, face, eyes, head, blinks=(), seed=1, reach=None, how={}, pose='kneel', others=(), **more):
    O, L[n], look = act(secs, face, eyes, head, blinks, seed, how); S[n] = dict(body=body, name=name, pose=pose, face=[toward[0], 0, toward[1]], secs=secs, cam=glide(cam, secs), lights=lights, look=look, bear=[round(float(v), 2) for v in O.ravel()], **more)
    for i, q in enumerate(others): O2, L[f'{n}_{i}'], _ = act(secs, q['face'], q['eyes'], q['head'], q.get('blinks', ()), q.get('seed', seed + 7 * i + 7), q.get('how', {})); S[n].setdefault('with', []).append(dict(body=q['body'], name=f'Short{n}{i}', pose=q.get('pose', pose), at=q['at'], turn=q.get('turn', 0), line=f'{n}_{i}', bear=[round(float(v), 2) for v in O2.ravel()], **({'off': q['off']} if 'off' in q else {})))
    if reach: S[n]['reach'] = reach(O) if callable(reach) else reach
FIRE = [1, .50, .19]; ODILE = dict(body='workwoman_Female_Adult_07', name='ShortOdile'); ANSEL = dict(body='soldier_Military_Male_04', off='kit', name='ShortAnsel')
DUG = [dict(mesh='Cube', at=[-10, -95, z], size=[420, 5, 21], mat='M_Fir', rot=[0, r, 0]) for z, r in ((-62, .4), (-39, -.5), (-16, .3), (7, -.2), (30, .5), (53, -.4))] + [dict(mesh='Cube', at=[-10, -104, 0], size=[460, 8, 300], mat='M_Earth'), dict(mesh='Cube', at=[-46, -84, 0], size=[15, 15, 300], mat='M_Fir'), dict(mesh='Cube', at=[0, -20, 78], size=[460, 200, 14], mat='M_Fir')]
exec(open(os.path.dirname(os.path.abspath(__file__)) + '/short-shots.py', encoding='utf8').read())
json.dump(dict(shots=S, lines=L), open(sys.argv[1] if len(sys.argv) > 1 else G + '/Content/Data/short.json', 'w'), separators=(',', ':')); print({k: v['secs'] for k, v in S.items()})
