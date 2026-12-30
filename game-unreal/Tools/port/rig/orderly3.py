# orderly3.py [STATE] [FROM TO] : the orderly from the power chat's recorded walk (take_STATE.json, feet/man_STATE.npz), put into the soldier's night room behind him; and the soldier sitting still, breathing. -> three.npz
import sys, json, numpy as np
sys.path.insert(0, './Tools/walk'); from kin import *; sys.path.pop(0)
from scipy.spatial import cKDTree
B = '/tmp/541/541u/faces/rig/'; W = B+'own/'; ST = sys.argv[1] if len(sys.argv) > 1 else 'shoes'; a, b = (int(x) for x in sys.argv[2:4]) if len(sys.argv) > 3 else (24, 186)
T = json.load(open(W+f'take_{ST}.json')); Z = np.load(W+f'man_{ST}.npz', allow_pickle=True); Bd = Body(W+'calm.json'); L = np.array(T['local'])[a:b]; n = len(L); p, q = Bd.world(L[..., :3], N(L[..., 3:]))
name = lambda x: x.replace('-', '').replace('_', '').replace(' ', ''); at = {name(x): i for i, x in enumerate(Bd.names)}; mp = np.array([at.get(name(str(x)), 0) for x in Z['bones']]); K = np.where(Z['K'] >= 0, mp[np.maximum(Z['K'], 0)], 0); Wt = Z['W']; P0 = Z['P'].astype(float); ab = np.arange(a, b); ez = lambda lo, hi: (lambda u: u*u*u*(10-15*u+6*u*u))(np.clip((ab-lo)/(hi-lo), 0, 1))   # where he looks: with the lantern down, straight into her glass for half a second; then down to the board, and there he stays
iN, iH = at['Bip01Neck'], at['Bip01Head']; kids = lambda i: np.array(Bd.kids(i)); GO = np.array([float(x) for x in (sys.argv[5] if len(sys.argv) > 5 else '-100,-28').split(',')]); hipk = p[min(n-1, 125-a), at['Bip01Pelvis'], :2]; GLASS = np.array([math.cos(math.radians(-5.5))*.9986, math.sin(math.radians(-5.5))*.9986, math.sin(math.radians(1.))]); seen = []; tip = []
wg, wb = ez(94, 104), ez(122, 135)
for k in range(n):
    if wg[k] <= 0: continue
    f0 = qr(qm(q[k, iH], qi(Bd.q0[iH])), np.array([0, 1., 0])); here = p[k, iH]+[0, 6, 4]; board = np.array([0, 52., 77.5])-(here+[*(GO-hipk), 0]); board /= np.linalg.norm(board); gl = np.array([.970, .242, -.03]); gl /= np.linalg.norm(gl); bo = N(board*[.80, 1, 1.]); goal = slerp(np.array([0, 0, 0, 1.]), between(gl, bo), wb[k]); goal = qr(goal, gl); r_ = slerp(np.array([0, 0, 0, 1.]), between(f0, goal), wg[k])
    for i, part in ((iN, .38), (iH, 1.)):
        f1 = qr(qm(q[k, iH], qi(Bd.q0[iH])), np.array([0, 1., 0])); r1 = slerp(np.array([0, 0, 0, 1.]), between(f1, qr(r_, f0)), part); js = kids(i); p[k, js] = p[k, i]+qr(r1[None], p[k, js]-p[k, i]); q[k, js] = qm(np.repeat(r1[None], len(js), 0), q[k, js])
    fN = qr(qm(q[k, iH], qi(Bd.q0[iH])), np.array([0, 1., 0])); uN = qr(qm(q[k, iH], qi(Bd.q0[iH])), np.array([0, 0, 1.])); up_ = np.array([0, 0, 1.])-fN*fN[2]; up_ /= np.linalg.norm(up_); an = math.atan2(np.cross(uN, up_)@fN, uN@up_)*.72*wg[k]   # a head looks down over a shoulder nearly upright: most of the tipping to the side off
    for i, part in ((iN, .35), (iH, .65)): a_ = an*part/2; r1 = np.r_[fN*math.sin(a_), math.cos(a_)]; js = kids(i); p[k, js] = p[k, i]+qr(r1[None], p[k, js]-p[k, i]); q[k, js] = qm(np.repeat(r1[None], len(js), 0), q[k, js])
    tip.append(round(math.degrees(an)))
    for e in ('Bip01REye', 'Bip01LEye'):
        i = at[e]; f1 = qr(qm(q[k, i], qi(Bd.q0[i])), np.array([0, 1., 0])); t_ = N(slerp(np.array([0, 0, 0, 1.]), between(GLASS, board), wb[k])); t_ = qr(t_, GLASS); q[k, i] = qm(slerp(np.array([0, 0, 0, 1.]), between(f1, t_), .85*wg[k]), q[k, i])
    seen.append((k, *np.degrees([np.arctan2(-qr(qm(q[k, iH], qi(Bd.q0[iH])), np.array([0, 1., 0]))[0], qr(qm(q[k, iH], qi(Bd.q0[iH])), np.array([0, 1., 0]))[1]), np.arcsin(qr(qm(q[k, iH], qi(Bd.q0[iH])), np.array([0, 1., 0]))[2])]).round(0)))
print('tipping taken off', tip[::6]); print('head, picture, turned, up:', [tuple(int(v) for v in x) for x in seen[::6]])
d = qm(q, qi(Bd.q0)); V = np.zeros((n, len(P0), 3))
for j in range(4): V += Wt[:, j][None, :, None]*(qr(d[:, K[:, j]], P0-Bd.p0[K[:, j]])+p[:, K[:, j]])
th = np.radians(float(sys.argv[4]) if len(sys.argv) > 4 else 0.); G = np.array([[np.cos(th), np.sin(th), 0], [-np.sin(th), np.cos(th), 0], [0, 0, 1.]]); hip = p[:, at['Bip01Pelvis']]; k0 = min(n-1, 125-a); go = np.array([float(x) for x in (sys.argv[5] if len(sys.argv) > 5 else '-100,-28').split(',')]+[0])-G @ np.array([*hip[k0][:2], 0]); go[2] = -.5
V = V @ G.T+go; lamp = np.array(T['lamp'])[a:b]; LP = lamp[:, :3] @ G.T+go; gq = mat2q(G[None])[0]; LQ = N(qm(np.repeat(gq[None], n, 0), N(lamp[:, 3:]))); LR = np.stack([qr(LQ, np.eye(3)[i][None]) for i in range(3)], -1)
F = np.load(B+'done.npz'); t = 134.5-14.5*np.cos(2*np.pi*np.arange(n)/116.); i0 = np.floor(t).astype(int).clip(0, 148); f = (t-i0)[:, None, None]; P = F['P'][i0]*(1-f)+F['P'][i0+1]*f; R = F['R'][i0]*(1-f[..., None])+F['R'][i0+1]*f[..., None]; u, _, vt = np.linalg.svd(R); R = u @ vt
print(ST, 'pictures', n, 'hips', (hip @ G.T+go)[[0, 30, 60, 90, n-1]].round(0).tolist()); print('lantern', LP[[0, 60, 80, 90, n-1]].round(1).tolist(), 'stands from picture', int(np.where(np.linalg.norm(np.diff(LP, axis=0), axis=1) > .02)[0].max())+1)
sys.path.insert(0, B); import body as man_
S0 = man_.skin(P[0], R[0], man_.ref()) if hasattr(man_, 'skin') else None
if S0 is not None:
    tr = cKDTree(S0); use = np.unique(Z['F'][~np.isin(Z['FM'], [i for i, x in enumerate(Z['mats']) if 'feet' in str(x)])]); D = [tr.query(V[k][use])[0].min() for k in range(0, n, 10)]; print('nearest to the soldier, cm, every tenth picture', np.round(D, 1).tolist())
hd = at['Bip01Head']; print('head', (p[:, hd] @ G.T+go)[[0, 60, 90, n-1]].round(0).tolist())
np.savez(B+'three.npz', P=P, R=R, pawn=np.repeat(F['pawn'][-1:], n, 0), V=V.astype(np.float32), F=Z['F'], FM=Z['FM'], UV=Z['UV'], mats=np.array([str(x) for x in Z['mats']]), LP=LP, LR=LR, state=ST)
