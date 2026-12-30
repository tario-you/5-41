# /// script
# requires-python = ">=3.11"
# dependencies = ["numpy", "pillow"]
# ///
"""climb.py IN.json OUT.json [PICTURE.png] : MM_Climb, over the top. He leans into the boards with his rifle before him and goes up them two feet at a time: each foot finds a hold at knee height, takes his weight and is pushed down past his hip while the other comes up. One round is .56 s and 70 cm of height; whoever plays it lifts him by that (2.6 rounds for the 1.8 m of our trench).
IN: gaits.py out with GAITS_SRC=MF_Rifle_Jog_Fwd; OUT goes back in with gaits.py in"""
import sys, json, math, numpy as np
D = json.load(open(sys.argv[1])); SRC = 'MF_Rifle_Jog_Fwd'; T = 18; RISE = 70.; LEAN = math.radians(24)   # 18 frames, the last one the first again
def mul(a, b): ax, ay, az, aw = np.moveaxis(a, -1, 0); bx, by, bz, bw = np.moveaxis(b, -1, 0); return np.stack([aw * bx + ax * bw + ay * bz - az * by, aw * by - ax * bz + ay * bw + az * bx, aw * bz + ax * by - ay * bx + az * bw, aw * bw - ax * bx - ay * by - az * bz], -1)
def inv(q): return q * np.array([-1., -1, -1, 1])
def rot(q, v): u = q[..., :3]; return v + 2 * np.cross(u, np.cross(u, v) + q[..., 3:] * v)
def nrm(v): return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9)
def arc(a, b): a, b = nrm(a), nrm(b); return nrm(np.concatenate([np.cross(a, b), 1 + (a * b).sum(-1, keepdims=True)], -1))
R, shots = {}, {}
for n, d in D.items():
    raw = np.array(d['runs'][SRC]['frames'], float); A = np.repeat(raw[len(raw) // 3][None], T, 0)   # one moment of the run for the arms and the rifle: they carry it, they do not pump
    P, Q = A[..., :3].copy(), A[..., 3:].copy(); up = d['up']; I = {b.replace('Bip01-', '').replace('Bip01 ', '').replace('Bip01', '').replace('-', '').replace(' ', ''): i for i, b in enumerate(d['bones'])}
    lp, lq = np.zeros_like(P), np.zeros_like(Q)
    for i in range(P.shape[1]): u = up[i]; lq[:, i] = Q[:, i] if u < 0 else mul(inv(Q[:, u]), Q[:, i]); lp[:, i] = P[:, i] if u < 0 else rot(inv(Q[:, u]), P[:, i] - P[:, u])
    def fk():
        for i in range(P.shape[1]):
            u = up[i]
            if u < 0: P[:, i], Q[:, i] = lp[:, i], lq[:, i]
            else: P[:, i] = P[:, u] + rot(Q[:, u], lp[:, i]); Q[:, i] = nrm(mul(Q[:, u], lq[:, i]))
    def turn(b, q): i = I[b]; lq[:, i] = mul(inv(Q[:, up[i]]) if up[i] >= 0 else np.broadcast_to([0, 0, 0, 1.], (T, 4)), mul(q, Q[:, i])); fk()
    def aim(b, c, to): turn(b, arc(P[:, I[c]] - P[:, I[b]], np.broadcast_to(to, (T, 3))))
    z = np.array([0, 0, 1.]); e = (P[0, I['LThigh']] - P[0, I['RThigh']]) * [1, 1, 0]; lft = e / np.linalg.norm(e); toes = (P[0, I['LToe0']] - P[0, I['LFoot']]) * [1, 1, 0]; f = np.cross(lft, z); f = f if f @ np.array([0, 1., 0]) > 0 else -f   # they all look along +y
    ph = np.arange(T) / (T - 1); pe = I['Pelvis']; hipz = raw[:, I['LThigh'], 2].mean(); la = np.linalg.norm(P[0, I['LCalf']] - P[0, I['LThigh']]); lb = np.linalg.norm(P[0, I['LFoot']] - P[0, I['LCalf']])
    # his hips stay where they are and the wall goes down past them; a little in and out, side to side over the foot that carries
    mid = (P[:, I['LThigh']] + P[:, I['RThigh']]) / 2; go = -mid * [1, 1, 0] - f * 14 + lft * (2.6 * np.cos(2 * math.pi * ph))[:, None] + z * (hipz - 6 - mid[:, 2] + 2.0 * np.cos(4 * math.pi * ph))[:, None]; u = up[pe]; lp[:, pe] = lp[:, pe] + (go if u < 0 else rot(inv(Q[:, u]), go)); fk()
    sw = 5 * np.cos(2 * math.pi * ph); a = LEAN; ax = np.cross(f, z); ax = ax if (rot(np.r_[ax * math.sin(.1), math.cos(.1)], z) @ f) > 0 else -ax; q = np.concatenate([np.broadcast_to(ax * math.sin(a / 2), (T, 3)), np.full((T, 1), math.cos(a / 2))], -1); turn('Pelvis', q)
    r = np.radians(sw) / 2; turn('Spine1', np.concatenate([z[None] * np.sin(r)[:, None], np.cos(r)[:, None]], -1)); b = -LEAN * 1.05; turn('Neck', np.concatenate([np.broadcast_to(ax * math.sin(b / 2), (T, 3)), np.full((T, 1), math.cos(b / 2))], -1))   # and he looks up over the edge
    flat = {s: raw[:, I[s + 'Foot'], 3:][0] for s in 'LR'}
    for s, o, sd in (('L', 0., 1), ('R', .5, -1)):
        t = (ph + o) % 1.; down = t < .62   # his weight is on it for a little over half the round
        k = np.where(down, t / .62, (t - .62) / .38); hold, low = 46., 46. - RISE * .62; ease = k * k * (3 - 2 * k)
        h = np.where(down, hold - RISE * t, low + (hold + 5 * np.sin(math.pi * k) - low) * ease); out = np.where(down, 30., 30 - 16 * np.sin(math.pi * k)); base = hipz - 6 - (la + lb) * .985 + (46 - 46)
        foot = f * out[:, None] + lft * (sd * 11.) + z * (base + h - low)[:, None]; hip = P[:, I[s + 'Thigh']].copy(); w = foot - hip; dd = np.minimum(np.linalg.norm(w, axis=1, keepdims=True), la + lb - .6); w = nrm(w); x = (la ** 2 - lb ** 2 + dd ** 2) / (2 * dd); hh = np.sqrt(np.maximum(la ** 2 - x ** 2, 0)); pole = f + z * .5 + lft * (sd * .30); pole = nrm(pole - w * (w * pole).sum(-1, keepdims=True))
        knee = hip + w * x + pole * hh; aim(s + 'Thigh', s + 'Calf', knee - hip); aim(s + 'Calf', s + 'Foot', hip + w * dd - P[:, I[s + 'Calf']]); tip = np.where(down, .18 - .5 * k, -.9 + .9 * ease); aim(s + 'Foot', s + 'Toe0', nrm(f + z * tip[:, None] + lft * (sd * .15)) - z * .30)
    end = np.abs(P[0] - P[-1]).max(); tr = {b: ([[round(float(v), 4) for v in r] for r in lp[:, k]], [[round(float(v), 5) for v in r] for r in lq[:, k]]) for k, b in enumerate(d['bones'])}; R[n] = {'MM_Climb': dict(n=T, tracks=tr, **{'from': SRC})}; shots[n] = (P.copy(), I, f, lft); print(f'{n}: hips {hipz:.0f} cm, thigh {la:.0f}, shin {lb:.0f}; first and last frame {end:.1f} cm apart; feet {P[:, I["LFoot"], 2].min():.0f} to {P[:, I["LFoot"], 2].max():.0f} cm')
json.dump(R, open(sys.argv[2], 'w'))
if len(sys.argv) > 3:
    from PIL import Image, ImageDraw
    C = [('Pelvis', 'Spine2'), ('Spine2', 'Neck'), ('Neck', 'Head')] + [(s + a, s + b) for s in 'LR' for a, b in (('Thigh', 'Calf'), ('Calf', 'Foot'), ('Foot', 'Toe0'), ('UpperArm', 'Forearm'), ('Forearm', 'Hand'))]; n, (P, I, f, l) = next(iter(shots.items())); o = Image.new('RGB', (190 * 8, 520), (24, 22, 20)); g = ImageDraw.Draw(o)
    for c, fr in enumerate(np.linspace(0, T - 1, 8).astype(int)):
        for r, ax in enumerate((f, l)):
            at = lambda b: (c * 190 + 95 + float(P[fr, I[b]] @ ax) * 1.2, r * 260 + 235 - P[fr, I[b], 2] * 1.2); g.line([(c * 190, r * 260 + 235), (c * 190 + 190, r * 260 + 235)], fill=(70, 60, 50))
            for a, b in C: g.line([at(a), at(b)], fill=(230, 120, 90) if a[0] == 'R' else (120, 170, 230) if a[0] == 'L' else (230, 225, 210), width=5)
    o.save(sys.argv[3])
