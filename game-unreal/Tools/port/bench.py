# /// script
# requires-python = ">=3.11"
# dependencies = ["numpy", "pillow"]
# ///
"""bench.py IN.json OUT.json [PICTURE.png] [desk] : somebody standing about, put to work at a belt in front of him: leaning over it, both hands on it, three ways (sets a fuse; passes them along; tightens). His feet stay where they are. With "desk": sitting at one, three ways (writes; asleep on his arms; one paper after another from the left pile to the right)."""
import sys, json, math, numpy as np
D = json.load(open(sys.argv[1])); FPS = 30; DESK = 'desk' in sys.argv; TOP, SEAT = 79., 46.
def mul(a, b): ax, ay, az, aw = np.moveaxis(a, -1, 0); bx, by, bz, bw = np.moveaxis(b, -1, 0); return np.stack([aw * bx + ax * bw + ay * bz - az * by, aw * by - ax * bz + ay * bw + az * bx, aw * bz + ax * by - ay * bx + az * bw, aw * bw - ax * bx - ay * by - az * bz], -1)
def inv(q): return q * np.array([-1., -1, -1, 1])
def rot(q, v): u = q[..., :3]; return v + 2 * np.cross(u, np.cross(u, v) + q[..., 3:] * v)
def ax(a, v): a = np.asarray(a, float); s = np.sin(a / 2)[..., None]; return np.concatenate([np.broadcast_to(np.asarray(v, float), a.shape + (3,)) * s, np.cos(a / 2)[..., None]], -1)
def nrm(v): return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9)
def arc(a, b): a, b = nrm(a), nrm(b); return nrm(np.concatenate([np.cross(a, b), 1 + (a * b).sum(-1, keepdims=True)], -1))
X, Z = (1, 0, 0), (0, 0, 1); ss = lambda x: (lambda t: t * t * (3 - 2 * t))(np.clip(x, 0, 1))
# (his thighs hang from the lowest joint of the spine: that one stays)
# seconds; how far he bends; how he turns; where his hands are over the belt (out to the side, forward, up; centimetres), left and right
def way(k, w):
    s = np.sin(w); c = np.cos(w); o = np.ones_like(w); go = ss(.5 - .8 * c)
    if k == '1': return 26 + 3 * s, 7 * (go - .5), np.stack([15 * o, 52 + 2 * s, 107 + 1.5 * c], -1), np.stack([8 + 22 * go, 56 - 8 * go, 109 + 9 * np.sin(np.pi * go)], -1), 20
    if k == '2': return 22 + 2 * c, 26 * (go - .5), np.stack([20 - 26 * (go - .5) * 1, 52 * o, 108 + 6 * np.sin(np.pi * go)], -1), np.stack([20 + 26 * (go - .5), 52 * o, 108 + 6 * np.sin(np.pi * go)], -1), 14
    return 30 + 2 * np.sin(w), 4 * s, np.stack([13 * o, 50 * o, 106 * o], -1), np.stack([12 + 7 * np.cos(3 * w), 56 + 7 * np.sin(3 * w), 110 + 1.5 * np.sin(6 * w)], -1), 26
def sits(k, w):
    s = np.sin(w); c = np.cos(w); o = np.ones_like(w); go = ss(.5 - .8 * c)
    if k == '1': return 27 + 1.5 * s, 3 * s, np.stack([17 * o, 34 * o, (TOP + 3) * o], -1), np.stack([9 + 5 * ((w / math.pi * 1.5) % 1), 36 + .8 * np.sin(12 * w), TOP + 4 + .5 * np.sin(9 * w)], -1), 9   # writes, line after line
    if k == '2': return 50 + 1.2 * s, 3 * o, np.stack([-4 * o, 38 * o, (TOP + 4) * o], -1), np.stack([-8 * o, 31 * o, (TOP + 7) * o], -1), 34 + 1.2 * s   # asleep, on his arms
    return 18 + 3 * go, 16 * (go - .5), np.stack([20 - 8 * go, 36 * o, TOP + 3 + 5 * np.sin(np.pi * go)], -1), np.stack([22 - 20 * (1 - go), 38 * o, TOP + 3 + 7 * np.sin(np.pi * go)], -1), 5
SEC = {'1': 6.0, '2': 4.4, '3': 3.6} if DESK else {'1': 2.4, '2': 3.2, '3': 4.0}; out, shots = {}, []
for n, d in D.items():
    out[n] = {}; up = d['up']; N = len(up); I = {b.replace('Bip01-', '').replace('Bip01', '').replace('-', '').replace(' ', '').replace('_', ''): i for i, b in enumerate(d['bones'])}; A = np.array(d['pose'], float)
    for k, sec in SEC.items():
        T = round(sec * FPS); w = np.arange(T) / T * 2 * math.pi; P = np.repeat(A[None, :, :3], T, 0); Q = np.repeat(A[None, :, 3:], T, 0); lp, lq = np.zeros_like(P), np.zeros_like(Q); L_ = P[:, I['LUpperArm'], 0].mean() > P[:, I['RUpperArm'], 0].mean(); tall = P[0, I['Head'], 2] / 158
        for i in range(N): u = up[i]; lq[:, i] = Q[:, i] if u < 0 else mul(inv(Q[:, u]), Q[:, i]); lp[:, i] = P[:, i] if u < 0 else rot(inv(Q[:, u]), P[:, i] - P[:, u])
        def fk():
            for i in range(N):
                u = up[i]
                if u < 0: P[:, i], Q[:, i] = lp[:, i], lq[:, i]
                else: P[:, i] = P[:, u] + rot(Q[:, u], lp[:, i]); Q[:, i] = nrm(mul(Q[:, u], lq[:, i]))
        def turn(b, q): i = I[b]; v = mul(q, Q[:, i]); lq[:, i] = mul(inv(Q[:, up[i]]), v); fk()
        lean, tw, Lh, Rh, nod = sits(k, w) if DESK else way(k, w)
        if DESK:   # down onto the chair: the hips to the height of the seat, thighs forward, shins down, feet flat a little apart
            ro = I['Pelvis']; hip = P[0, I['LThigh'], 2]; lp[:, ro] += (rot(inv(Q[:, up[ro]]), np.broadcast_to(np.array([0, 0, SEAT + 7 - hip]), (T, 3))) if up[ro] >= 0 else np.array([0, 0, SEAT + 7 - hip])); fk()
            for s in 'LR':
                sg = 1 if P[0, I[s + 'Thigh'], 0] > 0 else -1; th, ca, fo = I[s + 'Thigh'], I[s + 'Calf'], I[s + 'Foot']; F0 = Q[:, fo].copy(); q0 = P[:, ca] - P[:, th]; lt = np.linalg.norm(q0, axis=1)[:, None]; lc = np.linalg.norm(P[0, fo] - P[0, ca]); drop = np.clip((A[fo, 2] + lc - P[:, th, 2:3]) / lt, -.6, .3)
                turn(s + 'Thigh', arc(q0, np.concatenate([np.full((T, 1), sg * .14), np.sqrt(1 - drop ** 2), drop], 1))); turn(s + 'Calf', arc(P[:, fo] - P[:, ca], np.broadcast_to(np.array([0, -.10, -1.]), (T, 3)))); lq[:, fo] = mul(inv(Q[:, ca]), F0); fk()
        for b, f in (('Spine1', .55), ('Spine2', .45)): turn(b, mul(ax(np.radians(tw * f), Z), ax(-np.radians(lean * f), X)))
        turn('Neck', ax(-np.radians(np.full(T, nod * .4)), X)); turn('Head', ax(-np.radians(nod * .4 + 2 * np.sin(w)), X))
        for s, H in (('L', Lh), ('R', Rh)):
            sg = (1 if s == 'L' else -1) * (1 if L_ else -1); C1 = H * np.array([sg, 1, 1.]); C1[:, 2] *= 1 if DESK else .55 + .45 * tall; ua, fa, ha = I[s + 'UpperArm'], I[s + 'Forearm'], I[s + 'Hand']; A0, B0, C0 = P[:, ua].copy(), P[:, fa].copy(), P[:, ha].copy(); la, lb = np.linalg.norm(B0 - A0, axis=1), np.linalg.norm(C0 - B0, axis=1); v = C1 - A0; l = np.linalg.norm(v, axis=1); l1 = np.minimum(l, (la + lb) * .97); v = v / l[:, None]; C1 = A0 + v * l1[:, None]
            pole = np.array([sg * .75, -.35, -1.]); pole = nrm(pole - v * (pole * v).sum(1, keepdims=True)); co = np.clip((la ** 2 + l1 ** 2 - lb ** 2) / (2 * la * l1), -1, 1); B1 = A0 + v * (la * co)[:, None] + pole * (la * np.sqrt(1 - co ** 2))[:, None]
            turn(s + 'UpperArm', arc(B0 - A0, B1 - A0)); turn(s + 'Forearm', arc(P[:, ha] - P[:, fa], C1 - P[:, fa])); fi = next(i for b, i in I.items() if b.startswith(s + 'Finger2') or b.startswith(s + 'Finger1')); turn(s + 'Hand', arc(P[:, fi] - P[:, ha], np.broadcast_to(np.array([-sg * .9, .45, -.12] if DESK and k == '2' else [-sg * .25, .9, -.35] if DESK else [-sg * .25, .75, -.6]), (T, 3))))
        reach = np.abs(P[:, I['LHand']] - Lh * np.array([1 if L_ else -1, 1, 1.])).max(); feet = np.abs(P[:, I['LFoot']] - A[I['LFoot'], :3]).max()
        out[n][k] = dict(n=T + 1, tracks={b: ([[round(float(x), 4) for x in r] for r in np.concatenate([lp[:, i], lp[:1, i]])], [[round(float(x), 5) for x in r] for r in np.concatenate([lq[:, i], lq[:1, i]])]) for i, b in enumerate(d['bones'])}); print(n, k, 'hand off by %.1f cm, foot by %.2f' % (reach, feet)); shots.append((n, k, P.copy(), up))
json.dump(out, open(sys.argv[2], 'w'))
if len(sys.argv) > 3:   # from the side and from in front, four moments of each way, for one man and one woman
    from PIL import Image, ImageDraw
    pick = [s for s in shots if s[0] in ('worker_Construction_Male_04', 'workwoman_Female_Adult_04', 'clerk_Male_Adult_02', 'clerk_Business_Female_04')]; im = Image.new('RGB', (8 * 150, len(pick) * 210), 'white'); g = ImageDraw.Draw(im)
    for r, (n, k, P, up) in enumerate(pick):
        for c in range(8):
            p = P[(c % 4) * len(P) // 4]; a = 1 if c < 4 else 0; q = [(75 + c * 150 + v[a] * .95 * (1 if a else 1) - (25 if a else 0), r * 210 + 195 - v[2] * 1.0) for v in p]
            for i, u in enumerate(up):
                if u > 0: g.line([q[u], q[i]], fill=(20, 20, 20), width=2)
            g.line([(c * 150 + 90 if a else c * 150 + 10, r * 210 + (195 - TOP if DESK else 95)), (c * 150 + 145, r * 210 + (195 - TOP if DESK else 95))], fill=(200, 60, 30), width=2)
        g.text((4, r * 210 + 4), n[:14] + ' ' + k, fill=(0, 0, 0))
    im.save(sys.argv[3])
