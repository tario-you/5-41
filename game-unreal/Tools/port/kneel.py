# /// script
# requires-python = ">=3.11"
# dependencies = ["numpy", "pillow"]
# ///
"""kneel.py IN.json OUT.json [PICTURE.png] : the man who stands and aims, down on one knee: everything above his hips is as it was, his right knee is on the ground and his left foot flat in front of it. IN: gaits.py out with GAITS_SRC=MF_Rifle_Idle_ADS; OUT goes back in with gaits.py in"""
import sys, json, math, numpy as np
D = json.load(open(sys.argv[1])); SRC = 'MF_Rifle_Idle_ADS'
def mul(a, b): ax, ay, az, aw = np.moveaxis(a, -1, 0); bx, by, bz, bw = np.moveaxis(b, -1, 0); return np.stack([aw * bx + ax * bw + ay * bz - az * by, aw * by - ax * bz + ay * bw + az * bx, aw * bz + ax * by - ay * bx + az * bw, aw * bw - ax * bx - ay * by - az * bz], -1)
def inv(q): return q * np.array([-1., -1, -1, 1])
def rot(q, v): u = q[..., :3]; return v + 2 * np.cross(u, np.cross(u, v) + q[..., 3:] * v)
def nrm(v): return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9)
def arc(a, b): a, b = nrm(a), nrm(b); return nrm(np.concatenate([np.cross(a, b), 1 + (a * b).sum(-1, keepdims=True)], -1))
R, shots = {}, {}
for n, d in D.items():
    A = np.array(d['runs'][SRC]['frames'], float); T, N = A.shape[:2]; P, Q = A[..., :3].copy(), A[..., 3:].copy(); up = d['up']; I = {b.replace('Bip01-', '').replace('Bip01 ', '').replace('Bip01', '').replace('-', '').replace(' ', ''): i for i, b in enumerate(d['bones'])}
    lp, lq = np.zeros_like(P), np.zeros_like(Q)
    for i in range(N): u = up[i]; lq[:, i] = Q[:, i] if u < 0 else mul(inv(Q[:, u]), Q[:, i]); lp[:, i] = P[:, i] if u < 0 else rot(inv(Q[:, u]), P[:, i] - P[:, u])
    def fk():
        for i in range(N):
            u = up[i]
            if u < 0: P[:, i], Q[:, i] = lp[:, i], lq[:, i]
            else: P[:, i] = P[:, u] + rot(Q[:, u], lp[:, i]); Q[:, i] = nrm(mul(Q[:, u], lq[:, i]))
    def aim(b, c, to):   # turn bone b until its child c lies in that direction
        i = I[b]; q = arc(P[:, I[c]] - P[:, i], to); lq[:, i] = mul(inv(Q[:, up[i]]), mul(q, Q[:, i])); fk()
    f = P[:, I['LHand']] - P[:, I['RHand']]; f = f.mean(0) * [1, 1, 0]; f = f / np.linalg.norm(f); lft = np.array([-f[1], f[0], 0.]); lft = lft if ((P[:, I['LThigh']] - P[:, I['RThigh']]).mean(0) @ lft) > 0 else -lft; z = np.array([0, 0, 1.]); foot0 = {s: (P[:, I[s + 'Foot']].copy(), Q[:, I[s + 'Foot']].copy()) for s in 'LR'}
    la = np.linalg.norm(P[0, I['RCalf']] - P[0, I['RThigh']]); lb = np.linalg.norm(P[0, I['RFoot']] - P[0, I['RCalf']]); hz = P[:, I['RThigh'], 2]; drop = hz.mean() - (6.5 + la * math.cos(math.radians(11))); pe = I['Pelvis']
    tgt = P[:, pe] - z * drop - f * 2; u = up[pe]; lp[:, pe] = tgt if u < 0 else rot(inv(Q[:, u]), tgt - P[:, u]); fk()
    # the right knee under him and a little behind, the shin along the ground, the toes dug in
    a = math.radians(11); aim('RThigh', 'RCalf', np.broadcast_to(-z * math.cos(a) - f * math.sin(a) - lft * .10, (T, 3))); aim('RCalf', 'RFoot', np.broadcast_to(-f + z * .16 - lft * .06, (T, 3))); i = I['RFoot']; t = P[:, I['RToe0']] - P[:, i]; q = arc(t, np.broadcast_to(-z * .55 - f * .55 + 0 * z, (T, 3))); lq[:, i] = mul(inv(Q[:, up[i]]), mul(q, Q[:, i])); fk()
    # the left foot flat in front, the knee over it
    hip = P[:, I['LThigh']].copy(); c1 = P[:, pe] * [1, 1, 0] + f * 37 + lft * 11 + z * foot0['L'][0][:, 2:3]; w = c1 - hip; dd = np.linalg.norm(w, axis=1, keepdims=True); dd = np.minimum(dd, la + lb - .5); w = nrm(w); x = (la ** 2 - lb ** 2 + dd ** 2) / (2 * dd); h = np.sqrt(np.maximum(la ** 2 - x ** 2, 0)); pole = f * 1. + z * .35 + lft * .12; pole = nrm(pole - w * (w * pole).sum(-1, keepdims=True)); knee = hip + w * x + pole * h
    aim('LThigh', 'LCalf', knee - hip); aim('LCalf', 'LFoot', c1 - P[:, I['LCalf']]); i = I['LFoot']; toe = rot(foot0['L'][1], rot(inv(foot0['L'][1]), np.broadcast_to(f, (T, 3)))); flat = foot0['L'][1]; t0 = np.array(A[:, I['LToe0'], :3] - A[:, I['LFoot'], :3]) * [1, 1, 0]; q = arc(t0, np.broadcast_to(f + lft * .12, (T, 3))); lq[:, i] = mul(inv(Q[:, up[i]]), mul(q, flat)); fk()
    low = min(P[:, I[b], 2].min() for b in ('LToe0', 'RToe0', 'LFoot', 'RFoot', 'RCalf'))
    if low < 1: lp[:, pe] = lp[:, pe] + rot(inv(Q[:, up[pe]]) if up[pe] >= 0 else np.broadcast_to([0, 0, 0, 1.], (T, 4)), np.broadcast_to(z * (1 - low), (T, 3))); fk()
    tr = {b: ([[round(float(v), 4) for v in r] for r in lp[:, k]], [[round(float(v), 5) for v in r] for r in lq[:, k]]) for k, b in enumerate(d['bones'])}; R[n] = {'MM_Kneel': dict(n=T, tracks=tr, **{'from': SRC})}; shots[n] = (P.copy(), I, f, lft)
    print(f'{n}: {T} frames, his hips {drop:.0f} cm lower, eyes at {P[:, I["Head"], 2].mean():.0f} cm, lowest {low:.1f}')
json.dump(R, open(sys.argv[2], 'w'))
if len(sys.argv) > 3:
    from PIL import Image, ImageDraw
    C = [('Pelvis', 'Spine2'), ('Spine2', 'Neck'), ('Neck', 'Head')] + [(s + a, s + b) for s in 'LR' for a, b in (('Thigh', 'Calf'), ('Calf', 'Foot'), ('Foot', 'Toe0'), ('UpperArm', 'Forearm'), ('Forearm', 'Hand'))]; o = Image.new('RGB', (260 * len(shots), 420), (24, 22, 20)); g = ImageDraw.Draw(o)
    for k, (n, (P, I, f, l)) in enumerate(shots.items()):
        for r, ax in enumerate((f, l)):
            at = lambda b: (k * 260 + 130 + float((P[0, I[b]] - P[0, I['Pelvis']] * [1, 1, 0]) @ ax) * 1.25, r * 210 + 200 - P[0, I[b], 2] * 1.25); g.line([(k * 260, r * 210 + 200), (k * 260 + 260, r * 210 + 200)], fill=(70, 60, 50))
            for a, b in C: g.line([at(a), at(b)], fill=(230, 120, 90) if a[0] == 'R' else (120, 170, 230) if a[0] == 'L' else (230, 225, 210), width=5)
        g.text((k * 260 + 6, 4), n[:36], fill=(255, 220, 120))
    o.save(sys.argv[3])
