# /// script
# requires-python = ">=3.11"
# dependencies = ["numpy"]
# ///
"""weigh.py TAKE.json BODY.npz : does he slide, sink, float, go through himself? Measured on the skin of his soles and limbs, picture by picture."""
import sys, json, os, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from kin import *
T = json.load(open(sys.argv[1])); Z = np.load(sys.argv[2]); B = Body(T['scene']['body']); I = B.I; L = np.array(T['local']); n = T['n']; p, q = B.world(L[..., :3], N(L[..., 3:])); name = lambda x: x.replace('-', '').replace('_', '').replace(' ', ''); at = {name(b): i for i, b in enumerate(B.names)}; mp = np.array([at.get(name(str(b)), 0) for b in Z['bones']]); K = np.where(Z['K'] >= 0, mp[np.maximum(Z['K'], 0)], 0); W = Z['W']; P0 = Z['P'].astype(float)
d = qm(q, qi(B.q0)); V = np.zeros((n, len(P0), 3))
for j in range(4): V += W[:, j][None, :, None] * (qr(d[:, K[:, j]], P0 - B.p0[K[:, j]]) + p[:, K[:, j]])
own = K[np.arange(len(K)), W.argmax(1)]; ld = np.array(T['load']); say = lambda *a: print('WEIGH', *a); bad = 0
for s, X in enumerate('LR'):
    f = np.isin(own, [I[X + 'Foot'], I[X + 'Toe0']]) & (P0[:, 2] < 1.2); Q = V[:, f]; worst = (0, 0, 0); total = []
    for on, off, at_, yaw in T['down'][s]:
        a, b = max(0, int(np.ceil(on * 30 - 1e-6))), min(n - 1, int(np.floor(off * 30 + 1e-6))); run = np.zeros(f.sum()); 
        for k in range(a, b):   # what touches in this picture and the next and carries weight must not have moved over the floor
            if min(ld[s, k], ld[s, k + 1]) < .03: run[:] = 0; continue
            low = min(Q[k, :, 2].min(), Q[k + 1, :, 2].min()); tch = (Q[k, :, 2] < low + .6) & (Q[k + 1, :, 2] < low + .6); go = np.linalg.norm(Q[k + 1, :, :2] - Q[k, :, :2], axis=1); run = np.where(tch, run + go, 0); w = run.max() if tch.any() else 0
            if w > worst[0]: worst = (w, k, on)
        total.append(run.max())
    low = Q[:, :, 2].min(1); say(X, 'sole slides at most', round(worst[0], 2), 'cm in one standing (picture', worst[1], 'step of', worst[2], 's); deepest', round(low.min(), 2), 'at', int(low.argmin()), '; highest while it carries', round(low[ld[s] > .3].max(), 2), 'at', int(np.where(ld[s] > .3, low, -9).argmax())); bad += worst[0] > 1
# joints: how fast they turn and how evenly
sp = lambda a: np.linalg.norm(np.diff(a, axis=0), axis=1) * 30
for k in ('Pelvis', 'Spine2', 'Head', 'LHand', 'RHand', 'LCalf', 'RCalf', 'LFoot', 'RFoot'):
    v = np.diff(p[:, I[k]], axis=0) * 30; ac = np.linalg.norm(np.diff(v, axis=0), axis=1) * 30 / 981; say(k.ljust(7), 'fastest', int(np.linalg.norm(v, axis=1).max()), 'cm/s; hardest push', round(ac.max(), 2), 'g at', int(ac.argmax()) + 1)
r = lambda i, u: qm(qi(q[:, u]), q[:, i])
for i, nme in ((I['Head'], 'Head'), (I['Neck'], 'Neck'), (I['Spine2'], 'Spine2'), (I['RUpperArm'], 'RUpperArm'), (I['RForearm'], 'RForearm'), (I['RHand'], 'RHand'), (I['LHand'], 'LHand'), (I['LFoot'], 'LFoot'), (I['RFoot'], 'RFoot')):
    x = r(i, B.up[i]); g = 2 * np.degrees(np.arccos(np.clip(np.abs(np.sum(x * B.lq[i], 1)), 0, 1))); st = 2 * np.degrees(np.arccos(np.clip(np.abs(np.sum(x[1:] * x[:-1], 1)), 0, 1))); say(nme.ljust(9), 'from standing straight', int(g.min()), 'to', int(g.max()), 'degrees; most in one picture', round(st.max(), 1), 'at', int(st.argmax()))
# limbs through limbs: points of one inside the round of the other's bone
def rod(a, b, r, who, nme):
    A_, B_ = p[:, I[a]], p[:, I[b]]; m = np.isin(own, [I[x] for x in who]); Q = V[:, m]; ab = B_ - A_; u = np.clip(np.einsum('nvc,nc->nv', Q - A_[:, None], ab) / (ab ** 2).sum(1)[:, None], 0, 1); g = np.linalg.norm(Q - A_[:, None] - ab[:, None] * u[..., None], axis=2) - r; say(nme, 'nearest', round(float(g.min()), 1), 'cm at', int(g.min(1).argmin()))
rod('LThigh', 'LCalf', 7, ['RCalf', 'RFoot', 'RToe0'], 'right shin to left thigh'); rod('LCalf', 'LFoot', 5, ['RCalf', 'RFoot', 'RToe0'], 'right shin and foot to left shin'); rod('RCalf', 'RFoot', 5, ['LCalf', 'LFoot', 'LToe0'], 'left shin and foot to right shin'); rod('LFoot', 'LToe0', 5, ['RFoot', 'RToe0'], 'right foot to left foot')
for X in 'LR': rod('Pelvis', 'Spine2', 16, [X + 'Hand', X + 'Forearm'], X + ' forearm and hand to the trunk'); rod(X + 'Thigh', X + 'Calf', 8, [X + 'Hand'], X + ' hand to its thigh')
# him through the things: the boxes of the scene, and what he carries (its own box: the lantern is 16 cm square and 27 high to its roof)
def into(Q, lo, hi): d = np.maximum(np.maximum(lo - Q, Q - hi), 0); o = np.linalg.norm(d, axis=-1); i = np.minimum(np.minimum(Q - lo, hi - Q).min(-1), 0) if False else np.minimum(Q - lo, hi - Q).min(-1); return np.where(o > 0, o, -i)
for b in T['scene'].get('boxes', []): g = into(V, np.array(b['lo'], float), np.array(b['hi'], float)); k = np.unravel_index(g.argmin(), g.shape); say('he and', b['name'], 'nearest', round(float(g.min()), 1), 'cm at', int(k[0]), 'with', B.names[own[k[1]]])
if 'lamp' in T:
    M = np.array(T['lamp']); end = int(T['scene']['lamp']['down'] * 30); Q = qr(qi(M[:, None, 3:]), V - M[:, None, :3]); leg = np.isin(own, [I[x + y] for x in 'LR' for y in ('Thigh', 'Calf', 'Foot')] + [I['Pelvis'], I['Spine'], I['Spine1']]); g = into(Q[:end + 1, leg], np.array([-8, -8, 0.]), np.array([8, 8, 27.])); k = np.unravel_index(g.argmin(), g.shape); say('the lantern and his body nearest', round(float(g.min()), 1), 'cm at', int(k[0]), 'with', B.names[own[np.where(leg)[0][k[1]]]]); say('the lantern leans most by', round(float(np.degrees(np.arccos(np.clip(qr(M[:, 3:], np.array([0, 0, 1.]))[:, 2], -1, 1))).max()), 1), 'degrees; lowest over the table before it stands', round(float(M[max(0, end - 20):end, 2].min() - 76), 1), 'cm')
sys.exit(1 if bad else 0)
