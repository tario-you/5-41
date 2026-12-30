# /// script
# requires-python = ">=3.11"
# dependencies = ["numpy", "pillow"]
# ///
"""gait.py IN.json OUT.json GAITS.json [PICTURE.png] : one recorded jog made into many men's. A planted foot stays planted in every one of them: the ground a foot covers and the ground the man covers are scaled together, and the legs are bent again to fit.
GAITS.json says how many metres a second each one covers when it is played at its own pace; whoever plays it at speed / that has no sliding feet."""
import sys, json, math, numpy as np
IN, OUT, TAB = sys.argv[1:4]; PIC = sys.argv[4] if len(sys.argv) > 4 else None; D = json.load(open(IN)); FPS = 30; rad = math.radians
def mul(a, b): ax, ay, az, aw = np.moveaxis(a, -1, 0); bx, by, bz, bw = np.moveaxis(b, -1, 0); return np.stack([aw * bx + ax * bw + ay * bz - az * by, aw * by - ax * bz + ay * bw + az * bx, aw * bz + ax * by - ay * bx + az * bw, aw * bw - ax * bx - ay * by - az * bz], -1)
def inv(q): return q * np.array([-1., -1, -1, 1])
def rot(q, v): u = q[..., :3]; return v + 2 * np.cross(u, np.cross(u, v) + q[..., 3:] * v)
def ax(a, v): a = np.asarray(a, float); s = np.sin(a / 2)[..., None]; return np.concatenate([np.broadcast_to(np.asarray(v, float), a.shape + (3,)) * s, np.cos(a / 2)[..., None]], -1)
def nrm(v): return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9)
def arc(a, b): a, b = nrm(a), nrm(b); q = np.concatenate([np.cross(a, b), 1 + (a * b).sum(-1, keepdims=True)], -1); return nrm(q)
X, Y, Z = (1, 0, 0), (0, 1, 0), (0, 0, 1)
def bump(t, at, up, down): return np.where(t < at, np.clip(1 - (at - t) / up, 0, 1), np.clip(1 - (t - at) / down, 0, 1)) ** 2 * (3 - 2 * np.where(t < at, np.clip(1 - (at - t) / up, 0, 1), np.clip(1 - (t - at) / down, 0, 1)))
# stride: how long his steps are; lift: how high his feet come; lean, crouch (cm), heavy: how much he sinks into each step; wide (cm); arms: down (+) or up; swing: how much his shoulders go; pace: how quick on his feet; loops of the jog; then what happens to him on the way
MEN = {
 'MM_Run_01': dict(stride=.86, lift=.72, lean=9, crouch=3, heavy=.5, wide=1.5, arms=8, pace=.80),                                                     # the plodder, everything he owns on his back
 'MM_Run_02': dict(stride=.74, lift=.62, lean=24, crouch=11, heavy=.2, wide=3, arms=-4, pace=.92, head=-10),                                         # bent double, as if it were raining sideways
 'MM_Run_03': dict(stride=.98, lift=.95, lean=5, crouch=0, heavy=.2, wide=0, arms=-10, pace=.76),                                                    # long legs, upright, first to be hit
 'MM_Run_04': dict(stride=.84, lift=.75, lean=11, crouch=4, heavy=.4, wide=1, arms=4, pace=.82, loops=3, look=[(1.1, 58, .35, .5), (3.2, -64, .4, .55)]),  # looks for somebody, left, then right
 'MM_Run_05': dict(stride=.88, lift=.70, lean=12, crouch=4, heavy=.5, wide=2, arms=10, pace=.80, loops=4, trip=[(3.4, 1.0)]),                          # catches his foot, nearly goes, doesn't
 'MM_Run_06': dict(stride=.80, lift=.66, lean=13, crouch=5, heavy=.3, wide=2, arms=0, pace=.86, loops=3, duck=[(2.0, 1.0), (3.9, .6)]),                # ducks at every bang
 'MM_Run_07': dict(stride=.70, lift=.60, lean=8, crouch=4, heavy=.6, wide=2, arms=14, pace=.84, limp=1.0),                                            # that leg was bad before the war
 'MM_Bare_01': dict(src='MF_Unarmed_Jog_Fwd', stride=.82, lift=.75, lean=11, crouch=3, heavy=.4, wide=2, arms=0, pace=.84),
 'MM_Bare_02': dict(src='MF_Unarmed_Jog_Fwd', stride=.90, lift=.85, lean=6, crouch=1, heavy=.3, wide=1, arms=0, pace=.82, loops=2, look=[(1.5, 62, .35, .5)])}
def make(d, k, m):
    src = m.get('src', 'MF_Rifle_Jog_Fwd'); v = d['runs'][src]; A = np.array(v['frames'], float); n0 = len(A) - 1; L = m.get('loops', 1); go = A[-1, 0, 1] - A[0, 0, 1]; A = A[:-1]; Pw, Qw = A[..., :3].copy(), A[..., 3:].copy(); Pw[..., 1] -= A[0, 0, 1] + go * np.arange(n0)[:, None] / n0; up = d['up']; N = len(up); I = {b.replace('Bip01-', '').replace('-', ''): i for i, b in enumerate(d['bones'])}
    # his own pace: the same steps spread over more frames, by a smooth curve through the loop
    dur = v['len'] * L / m['pace']; T = max(8, round(dur * FPS)); t = np.arange(T) / T * dur; ph = np.arange(T) / T * L * n0
    if m.get('limp'): steps = 3; ph = ph + m['limp'] * .85 * np.sin(2 * np.pi * steps * ph / n0 + .6)
    i0 = np.floor(ph).astype(int); f = (ph - i0)[:, None, None]; a, b = i0 % n0, (i0 + 1) % n0; qa, qb = Qw[a], Qw[b]; qb = np.where((qa * qb).sum(-1, keepdims=True) < 0, -qb, qb); P = Pw[a] * (1 - f) + Pw[b] * f; Q = nrm(qa * (1 - f) + qb * f)
    lp, lq = np.zeros_like(P), np.zeros_like(Q)
    for i in range(N): u = up[i]; lq[:, i] = Q[:, i] if u < 0 else mul(inv(Q[:, u]), Q[:, i]); lp[:, i] = P[:, i] if u < 0 else rot(inv(Q[:, u]), P[:, i] - P[:, u])
    look = sum((g * bump(t, at, u, w) for at, g, u, w in m.get('look', [])), np.zeros(T)); trip = sum((g * bump(t, at, .22, .85) for at, g in m.get('trip', [])), np.zeros(T)); back = sum((g * bump(t, at + .95, .4, .5) for at, g in m.get('trip', [])), np.zeros(T)); duck = sum((g * bump(t, at, .16, .75) for at, g in m.get('duck', [])), np.zeros(T))
    S = m['stride']; feet = {}; ahead = S * go / n0 * (ph - np.arange(T) / T * L * n0)   # hurrying one step and dawdling the next moves him about over the ground, not the ground under him
    for s in 'LR':
        fo = P[:, I[s + 'Foot']].copy(); z0 = fo[:, 2].min(); fo[:, 1] = fo[:, 1] * S + ahead; fo[:, 2] = z0 + (fo[:, 2] - z0) * m['lift']; fo[:, 0] += m['wide'] * (1 if fo[:, 0].mean() > 0 else -1); feet[s] = fo
    pe = I['Pelvis']; hz = P[:, pe, 2]; p = P[:, pe].copy(); p[:, 1] = p[:, 1] * S + ahead; p[:, 2] = hz.mean() + (hz - hz.mean()) * (1 + m['heavy']) * (.55 + .45 * S) - m['crouch'] - 13 * trip - 9 * duck; p[:, 1] += 7 * trip + 2 * duck; p[:, 0] += 5 * trip * np.sin(9 * t)
    if m.get('limp'): sink = np.exp(-((feet['L'][:, 2] - feet['L'][:, 2].min()) / 5) ** 2) * (np.abs(feet['L'][:, 1]) < 30); p[:, 2] -= 4.5 * m['limp'] * sink; p[:, 0] += 2.5 * m['limp'] * sink * np.sign(feet['L'][:, 0].mean())
    lean = m['lean'] + 27 * trip - 7 * back + 17 * duck; lp[:, pe] = np.where(np.arange(3) >= 0, rot(inv(Q[:, up[pe]]), p - P[:, up[pe]]), 0); lq[:, pe] = mul(inv(Q[:, up[pe]]), mul(ax(-np.radians(lean * .25), X), Q[:, pe])); swing = m.get('swing', 1.)
    def fk():
        for i in range(N):
            u = up[i]
            if u < 0: P[:, i], Q[:, i] = lp[:, i], lq[:, i]
            else: P[:, i] = P[:, u] + rot(Q[:, u], lp[:, i]); Q[:, i] = nrm(mul(Q[:, u], lq[:, i]))
    def turn(b, q): i = I[b]; w = mul(q, Q[:, i]); lq[:, i] = mul(inv(Q[:, up[i]]), w); fk()   # by so much, as the room sees it
    fk(); o = -np.radians(lean * .25)
    for b, w in (('Spine', .25), ('Spine1', .25), ('Spine2', .25)): turn(b, mul(ax(np.radians(look * .12), Z), ax(o * w / .25 , X)))
    turn('Neck', mul(ax(np.radians(look * .28), Z), ax(np.radians(lean * .40 + m.get('head', 0) * -.4 - 22 * duck), X))); turn('Head', mul(ax(np.radians(look * .36), Z), ax(np.radians(lean * .38 - m.get('head', 0) * .3 - 16 * duck + 6 * trip), X)))
    # both arms about the line through his shoulders, so what he carries stays between his hands
    c = nrm(P[:, I['LUpperArm']] - P[:, I['RUpperArm']]); g = np.radians(m['arms'] + 26 * trip - 20 * duck) * np.sign(c[:, 0]); mid = (P[:, I['LUpperArm']] + P[:, I['RUpperArm']]) / 2; q = np.concatenate([c * np.sin(-g / 2)[:, None], np.cos(g / 2)[:, None]], -1)
    for s in 'LR': turn(s + 'UpperArm', q)
    for s in 'LR':   # hip, knee, ankle: the foot is where it is, the rest follows
        th, ca, fo = (I[s + b] for b in ('Thigh', 'Calf', 'Foot')); A0, B0, C0 = P[:, th].copy(), P[:, ca].copy(), P[:, fo].copy(); qf = Qf = None; C1 = feet[s]; la, lb = np.linalg.norm(B0 - A0, axis=1), np.linalg.norm(C0 - B0, axis=1); w = C1 - A0; l = np.linalg.norm(w, axis=1); l1 = np.minimum(l, (la + lb) * .995); w = w / l[:, None]; C1 = A0 + w * l1[:, None]; pole = nrm(B0 - (A0 + C0) / 2 + np.array([0, 6, 0.])); pole = nrm(pole - w * (pole * w).sum(1, keepdims=True)); co = np.clip((la ** 2 + l1 ** 2 - lb ** 2) / (2 * la * l1), -1, 1); B1 = A0 + w * (la * co)[:, None] + pole * (la * np.sqrt(1 - co ** 2))[:, None]
        keep = orig[s]; r = arc(B0 - A0, B1 - A0); lq[:, th] = mul(inv(Q[:, up[th]]), mul(r, Q[:, th])); fk(); r = arc(P[:, fo] - P[:, ca], C1 - P[:, ca]); lq[:, ca] = mul(inv(Q[:, up[ca]]), mul(r, Q[:, ca])); fk(); lq[:, fo] = mul(inv(Q[:, up[fo]]), keep); fk()
    # what is left of a slide: a foot that is down, against the ground going by
    v_ = go * S / dur * L; slip = []; lo = []
    for s in 'LR': a = P[:, I[s + 'Toe0']]; dn = a[:, 2] < np.percentile(a[:, 2], 30); vy = np.gradient(np.concatenate([a[-1:, 1], a[:, 1], a[:1, 1]]))[1:-1] * FPS; slip.append(np.median(np.abs(vy[dn] + v_))); lo.append(a[:, 2].min())
    tr = {b: ([[round(float(x), 4) for x in r] for r in np.concatenate([lp[:, i], lp[:1, i]])], [[round(float(x), 5) for x in r] for r in np.concatenate([lq[:, i], lq[:1, i]])]) for i, b in enumerate(d['bones'])}
    return dict(n=T + 1, tracks=tr, **{'from': src}), v_ / 100, float(np.mean(slip)), min(lo), P
def feet_of(d, k, m): pass
R, tab, shots = {}, {}, {}
for n, d in D.items():
    R[n] = {}; tab[n] = {}
    for k, m in MEN.items():
        v = d['runs'][m.get('src', 'MF_Rifle_Jog_Fwd')]; n0 = len(v['frames']) - 1; I = {b.replace('Bip01-', '').replace('-', ''): i for i, b in enumerate(d['bones'])}; A = np.array(v['frames'], float)[:-1]; dur = v['len'] * m.get('loops', 1) / m['pace']; T = max(8, round(dur * FPS)); ph = np.arange(T) / T * m.get('loops', 1) * n0
        if m.get('limp'): ph = ph + m['limp'] * .85 * np.sin(2 * np.pi * 3 * ph / n0 + .6)
        i0 = np.floor(ph).astype(int); f = (ph - i0)[:, None]; orig = {}
        for s in 'LR': q0, q1 = A[i0 % n0, I[s + 'Foot'], 3:], A[(i0 + 1) % n0, I[s + 'Foot'], 3:]; q1 = np.where((q0 * q1).sum(-1, keepdims=True) < 0, -q1, q1); orig[s] = nrm(q0 * (1 - f) + q1 * f)
        o, sp, sl, lo, P = make(d, k, m); R[n][k] = o; tab[n][k] = round(sp, 3); shots.setdefault(n, {})[k] = P
        if n == list(D)[3 if len(D) > 3 else 0]: print(f'{k}  {sp:4.2f} m/s  {o["n"] / FPS:4.1f} s  planted foot slips {sl:4.1f} cm/s  lowest toe {lo:5.1f} cm')
json.dump(R, open(OUT, 'w')); json.dump(tab, open(TAB, 'w'), separators=(',', ':'))
if PIC:
    from PIL import Image, ImageDraw
    n = next(x for x in D if x.startswith('soldier')); I = {b.replace('Bip01-', '').replace('-', ''): i for i, b in enumerate(D[n]['bones'])}; C = [('Pelvis', 'Spine2'), ('Spine2', 'Neck'), ('Neck', 'Head')] + [(s + a, s + b) for s in 'LR' for a, b in (('Thigh', 'Calf'), ('Calf', 'Foot'), ('Foot', 'Toe0'), ('UpperArm', 'Forearm'), ('Forearm', 'Hand'))]; W, H = 150, 190; o = Image.new('RGB', (12 * W, len(MEN) * H), (24, 22, 20)); g = ImageDraw.Draw(o)
    for r, k in enumerate(MEN):
        P = shots[n][k]
        for c in range(12):
            q = P[int(c * len(P) / 12)]; at = lambda b: (c * W + 75 + q[I[b], 1] * .92, r * H + 180 - q[I[b], 2] * .92); g.line([(c * W, r * H + 180), (c * W + W, r * H + 180)], fill=(70, 60, 50))
            for a, b in C: g.line([at(a), at(b)], fill=(230, 120, 90) if a[0] == 'R' and a != 'Root' else (120, 170, 230) if a[0] == 'L' else (230, 225, 210), width=4)
            x, y = at('Head'); g.ellipse([x - 8, y - 20, x + 8, y - 2], outline=(230, 225, 210), width=3)
        g.text((4, r * H + 4), k + '  ' + str(tab[n][k]) + ' m/s', fill=(255, 220, 120))
    o.save(PIC)
