# /// script
# requires-python = ">=3.11"
# dependencies = ["numpy", "pillow"]
# ///
"""peek.py SCENE.json TAKE.json SKIN.npz VIEW PICTURE OUT.png [TEXTUREFOLDER] [BELOW cm] : the shape of a part of him from the film's camera, on one core in a few seconds; two lamps, no shadows. For a real picture: look.py."""
import sys, os, json, math, numpy as np
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from kin import *
a = sys.argv[1:]; J, T, Z = json.load(open(a[0])), json.load(open(a[1])), np.load(a[2], allow_pickle=True); k = int(a[4]); TX = a[6] if len(a) > 6 else ''; TOP = float(a[7]) if len(a) > 7 else 999; X, Y = 1200, 675
B = Body(T['scene']['body']); L = np.array(T['local'][k:k + 1]); p, q = B.world(L[..., :3], N(L[..., 3:])); nm = lambda x: x.replace('-', '').replace('_', '').replace(' ', ''); at = {nm(b): i for i, b in enumerate(B.names)}; mp = np.array([at.get(nm(str(b)), 0) for b in Z['bones']]); K = np.where(Z['K'] >= 0, mp[np.maximum(Z['K'], 0)], 0); W = Z['W']; P0 = Z['P'].astype(float); d = qm(q[0], qi(B.q0)); P = sum(W[:, j:j + 1] * (qr(d[K[:, j]], P0 - B.p0[K[:, j]]) + p[0][K[:, j]]) for j in range(4))
ON = (P0[:, 2][Z['F']] < TOP).all(1); F, FM, UV = Z['F'][ON], Z['FM'][ON], Z['UV'][ON]; mats = [str(x).split('.')[0] for x in Z['mats']]
TINT = {}
if J.get('set'):   # what stands round him and what he carries (can.py): each shape goes with a thing of the take, or stands still
    G = np.load(J['set']); G_ = {k_: np.array(v_[k]) for k_, v_ in T.get('props', {}).items()}
    for i, w_ in enumerate(G['who']):
        V = G[f'v{i}'].copy(); w_ = 'lamp' if w_ == 'glass' else str(w_)
        if str(G['who'][i]) == 'glass': continue
        if w_ in G_: V = G_[w_][:3] + qr(N(G_[w_][3:]), V)
        F = np.concatenate([F, G[f'f{i}'] + len(P)]); FM = np.concatenate([FM, np.full(len(G[f'f{i}']), len(mats))]); UV = np.concatenate([UV, np.zeros((len(G[f'f{i}']), 3, 2))]); P = np.concatenate([P, V]); TINT[len(mats)] = G['col'][i]; mats.append('set')
v = J['views'][a[3]]; h = np.array([T['hips'][k][0], T['hips'][k][1], 0]) * v.get('goes', 0); eye, to = np.array(v['eye']) + h, np.array(v['to']) + h; fw = (to - eye) / np.linalg.norm(to - eye); rt = np.cross(np.array([0, 0, 1.]), fw); rt /= np.linalg.norm(rt); up = np.cross(fw, rt); up *= np.sign(up[2]); f = Y / 2 / math.tan(math.radians(v['fov']) / 2)
C = P - eye; z = C @ fw; sx, sy = X / 2 + f * (C @ rt) / z, Y / 2 - f * (C @ up) / z
fn = np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]]); vn = np.zeros_like(P); [np.add.at(vn, F[:, j], fn) for j in range(3)]; vn /= np.linalg.norm(vn, axis=1, keepdims=True) + 1e-9
kit = {'feet_bare': 'skin', 'feet_boots': 'boots', 'feet_shoes': 'shoes', 'sock': 'sock', 'legs_bare': 'legs_bare', 'legs_boots': 'legs_boots', 'shirt': 'shirt', 'arms': 'arms', 'vest': 'vest', 'coat': 'coat', 'slacks': 'slacks'}; dye = {'sole_boots': (52, 40, 30), 'lace_boots': (66, 54, 42), 'sole_shoes': (24, 22, 21), 'lace_shoes': (48, 46, 45), 'braces': (70, 52, 40), 'linen': (170, 160, 142), 'fur': (52, 40, 30), 'dress': (200, 197, 190), 'tie': (42, 26, 30), 'body': (176, 134, 112), 'handsfine': (176, 134, 112), 'hair': (48, 42, 38), 'slacks': (40, 40, 44), 'horn': (46, 38, 30), 'button': (150, 140, 118)}; pics = {}
for i, n in enumerate(mats):
    g = f'{TX}/T_{kit.get(n)}_colour.png'; g = g if os.path.exists(g) else f'{os.path.dirname(os.path.abspath(a[0]))}/feet/T_{kit.get(n)}_colour.png'
    if n in kit and os.path.exists(g): pics[i] = np.asarray(Image.open(g).convert('RGB').resize((1024, 1024))).astype(float)
I = np.full((Y, X, 3), (70., 74., 80.)); D = np.full((Y, X), 1e9); lamps = [(np.array([-120., 160, 90]), np.array([1, .9, .78]), 1.0), (np.array([-160., -120, 60]), np.array([.6, .75, 1]), .5)]
for i, t in enumerate(F):
    if z[t].min() < 2: continue
    x_, y_ = sx[t], sy[t]; x0, x1, y0, y1 = max(0, int(x_.min())), min(X - 1, int(x_.max()) + 1), max(0, int(y_.min())), min(Y - 1, int(y_.max()) + 1)
    if x0 >= x1 or y0 >= y1: continue
    ar = (x_[1] - x_[0]) * (y_[2] - y_[0]) - (x_[2] - x_[0]) * (y_[1] - y_[0])
    if abs(ar) < 1e-6: continue
    gx, gy = np.meshgrid(np.arange(x0, x1 + 1) + .5, np.arange(y0, y1 + 1) + .5); b1 = ((gx - x_[0]) * (y_[2] - y_[0]) - (x_[2] - x_[0]) * (gy - y_[0])) / ar; b2 = ((x_[1] - x_[0]) * (gy - y_[0]) - (gx - x_[0]) * (y_[1] - y_[0])) / ar; b0 = 1 - b1 - b2; zz = b0 * z[t[0]] + b1 * z[t[1]] + b2 * z[t[2]]; s = (b0 >= -1e-6) & (b1 >= -1e-6) & (b2 >= -1e-6) & (zz < D[y0:y1 + 1, x0:x1 + 1])
    if not s.any(): continue
    w = np.stack([b0[s], b1[s], b2[s]], 1); n = w @ vn[t]; n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-9; pt = w @ P[t]; n *= np.where(((eye - pt) * n).sum(1) < 0, -1, 1)[:, None]; m = int(FM[i]); u = w @ UV[i]
    c = pics[m][np.clip(((1 - u[:, 1] % 1) * 1023).astype(int), 0, 1023), np.clip((u[:, 0] % 1 * 1023).astype(int), 0, 1023)] if m in pics else np.array(TINT.get(m, dye.get(mats[m], (120, 110, 100))), float)[None]; e = np.full((len(n), 3), .22)
    for lp, col, g in lamps: r = lp - pt; e += np.maximum(0, (r * n).sum(1) / np.linalg.norm(r, axis=1))[:, None] * col * g
    Q, E = I[y0:y1 + 1, x0:x1 + 1], D[y0:y1 + 1, x0:x1 + 1]; Q[s] = np.minimum(255, c * e * 1.5); E[s] = zz[s]
Image.fromarray(I.astype(np.uint8)).save(a[5]); print('PEEK', a[5], len(F), 'faces')
