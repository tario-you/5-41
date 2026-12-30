# /// script
# requires-python = ">=3.11"
# dependencies = ["numpy"]
# ///
"""gap.py TAKE.json MAN.npz [FROM-TO/EVERY ...] : (a scene with things in it: he against them as well) how near do arm and trunk, leg and leg really come, cloth to cloth: every point of one to the nearest triangle of the other (weigh.py measures against round rods). Below zero: inside."""
import sys, json, os, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from kin import *
T, Z = json.load(open(sys.argv[1])), np.load(sys.argv[2], allow_pickle=True); B = Body(T['scene']['body']); L = np.array(T['local']); p, q = B.world(L[..., :3], N(L[..., 3:])); nm = lambda x: x.replace('-', '').replace('_', '').replace(' ', ''); at = {nm(b): i for i, b in enumerate(B.names)}
mp = np.array([at.get(nm(str(b)), 0) for b in Z['bones']]); K = np.where(Z['K'] >= 0, mp[np.maximum(Z['K'], 0)], 0); W = Z['W']; P0 = Z['P'].astype(float); F = Z['F']; d = qm(q, qi(B.q0)); own = K[np.arange(len(K)), W.argmax(1)]; nb = [nm(b) for b in B.names]
pose = lambda k, s: sum(W[s, j:j + 1] * (qr(d[k, K[s, j]], P0[s] - B.p0[K[s, j]]) + p[k, K[s, j]]) for j in range(4))
has = lambda *w: np.array([any(x in nb[o] for x in w) for o in range(len(nb))])[own]
PICS = [k for a in sys.argv[3:] for r in [(a + '/1').split('/')] for k in range(*(min(T['n'], int(x) * T['fps'] // 30) for x in r[0].split('-')), int(r[1]))] or range(T['n'])   # 90-110 180-190/3: only these, counted at 30 a second, every third
def tri(P, A, B_, C):   # distance of points to triangles, point by point
    ab, ac = B_ - A, C - A; n = np.cross(ab, ac); l = np.linalg.norm(n, axis=1, keepdims=True) + 1e-12; n = n / l; h = ((P - A) * n).sum(1); Q = P - n * h[:, None]
    e = lambda U, V: ((np.cross(V - U, Q - U) * n).sum(1) >= -1e-9); ins = e(A, B_) & e(B_, C) & e(C, A)
    def seg(U, V): w = V - U; u = np.clip(((P - U) * w).sum(1) / ((w * w).sum(1) + 1e-12), 0, 1); return np.linalg.norm(P - U - w * u[:, None], axis=1)
    return np.where(ins, abs(h), np.minimum(np.minimum(seg(A, B_), seg(B_, C)), seg(C, A))), np.sign(h)
def wind(P, A, B_, C):   # how often a surface goes round each point: about 1 inside, 0 outside, whichever way its faces look
    a, b, c = A[None] - P[:, None], B_[None] - P[:, None], C[None] - P[:, None]; la, lb, lc = (np.linalg.norm(x, axis=2) for x in (a, b, c)); dot = lambda x, y: (x * y).sum(2)
    return abs(2 * np.arctan2(dot(a, np.cross(b, c)), la * lb * lc + dot(a, b) * lc + dot(b, c) * la + dot(c, a) * lb).sum(1) / (4 * np.pi))
def near_(name, pts, tris, F, say=True):   # pts(k), tris(k): points of one thing, corners of the other in picture k; F the other's triangles
    near, deep = {}, {}
    for k in PICS:
        A, Pb = pts(k), tris(k); c = Pb[F].mean(1); size = 7 + np.linalg.norm(Pb[F].max(1) - Pb[F].min(1), axis=1); m = ((c > A.min(0) - size[:, None]) & (c < A.max(0) + size[:, None])).all(1); g, c = F[m], c[m]
        if not len(g): continue
        s = np.where(((A > Pb[g].min((0, 1)) - 7) & (A < Pb[g].max((0, 1)) + 7)).all(1))[0]; s = s[::max(1, int(np.ceil(len(s) * len(c) / 8e6)))]
        if not len(s): continue
        X = A[s]; D = ((X[:, None] - c[None]) ** 2).sum(2) - (size[m] - 7)[None] ** 2 * .3; J = np.argpartition(D, min(12, D.shape[1] - 1), axis=1)[:, :12]; r, w = J.shape; t = g[J.ravel()]; v = tri(np.repeat(X, w, 0), Pb[t[:, 0]], Pb[t[:, 1]], Pb[t[:, 2]])[0].reshape(r, w).min(1); i = v.argmin(); near[k] = (v[i], X[i], s[i])
        if v[i] < .8:
            h = np.where(v < 6)[0]; h = h[::max(1, len(h) // 400)]; f_ = F[((Pb[F].mean(1) - X[i]) ** 2).sum(1) < 60 ** 2]; o = wind(X[h], Pb[f_[:, 0]], Pb[f_[:, 1]], Pb[f_[:, 2]]); q_ = np.where(o > .5, v[h], 0); y = q_.argmax()
            if q_[y] > 0: deep[k] = (q_[y], X[h[y]], s[h[y]])
    return near, deep
def gap(name, a, b):
    ia = np.where(a)[0]; fb = F[b[F].all(1)]; fb = fb[np.linalg.norm(np.cross(P0[fb[:, 1]] - P0[fb[:, 0]], P0[fb[:, 2]] - P0[fb[:, 0]]), axis=1) > 1e-5]; used = np.unique(fb)
    def tris(k): Pb = np.zeros_like(P0); Pb[used] = pose(k, used); return Pb
    near, deep = near_(name, lambda k: pose(k, ia), tris, fb); report(name, near, deep, lambda i: nb[own[ia[i]]])
def report(name, near, deep, who):
    if not near: print('GAP', name.ljust(32), 'never near'); return
    x = sorted(near, key=lambda k: near[k][0])[:5]; print('GAP', name.ljust(32), 'nearest', [(k, round(float(near[k][0]), 2)) for k in x], who(near[x[0]][2]), [int(e) for e in near[x[0]][1]], '; inside in', len(deep), 'pictures', [(k, round(float(deep[k][0]), 2), who(deep[k][2]), [int(e) for e in deep[k][1]]) for k in sorted(deep, key=lambda k: -deep[k][0])[:4]], (min(deep), max(deep)) if deep else '')
if T['scene'].get('set'):   # a scene with things in it (can.py): he against each of them, each of them against her
    G = np.load(T['scene']['set']); pr = {k: np.array(v) for k, v in T['props'].items()}; ids = range(len(G['who'])); whose = lambda w: [i for i in ids if str(G['who'][i]) in w]
    def part(I_):   # shapes put together: corners in picture k, triangles
        off, V, F_, w = 0, [], [], []
        for i in I_: V.append(G[f'v{i}']); F_.append(G[f'f{i}'] + off); off += len(V[-1]); w.append('lamp' if str(G['who'][i]) == 'glass' else str(G['who'][i]))
        return (lambda k: np.concatenate([pr[a][k, :3] + qr(N(pr[a][k, 3:]), v) if a in pr else v for a, v in zip(w, V)])), np.concatenate(F_)
    still = whose(('',)); HERS = still[-9:]; ROOM = still[:-9]; every = np.arange(len(P0)); body = lambda not_: np.where(~np.isin(own, [i for i, x in enumerate(nb) if any(y in x for y in not_)]))[0]; dense = lambda f, F_: (lambda k: (lambda V: np.concatenate([V, V[F_].mean(1), (V[F_[:, 0]] + V[F_[:, 1]]) / 2, (V[F_[:, 1]] + V[F_[:, 2]]) / 2]))(f(k)))
    for nme, a, no in (('can', ('can',), ('RHand', 'RFinger', 'RForearm')), ('lamp', ('lamp', 'glass'), ('LHand', 'LFinger')), ('door', ('door',), ('LHand', 'LFinger'))): f, F_ = part(whose(a)); I_ = body(no); Fb = F[np.isin(F, I_).all(1)]; Fb = Fb[np.linalg.norm(np.cross(P0[Fb[:, 1]] - P0[Fb[:, 0]], P0[Fb[:, 2]] - P0[Fb[:, 0]]), axis=1) > 1e-5]; report(nme + ' to him, but for the hand', *near_(nme, dense(f, F_), lambda k: pose(k, every), Fb), lambda i: '')
    f, F_ = part(HERS); near, deep = near_('her', lambda k: pose(k, every)[::2], f, F_); report('he to her', near, deep, lambda i: nb[own[i * 2]]); f, F_ = part(ROOM); near, deep = near_('room', lambda k: pose(k, every)[::2], f, F_); report('he to table, chair, walls', near, deep, lambda i: nb[own[i * 2]] if not nb[own[i * 2]].endswith(('Foot', 'Toe0')) else 'sole')
    for nme, a in (('can', ('can',)), ('lamp', ('lamp', 'glass'))): f, F_ = part(whose(a)); g_, G2 = part(HERS); report(nme + ' to her', *near_('', dense(f, F_), g_, G2), lambda i: '')
gap('left forearm and hand to trunk', has('LForearm', 'LHand', 'LFinger') , has('Pelvis', 'Spine', 'LThigh', 'RThigh')); gap('right forearm and hand to trunk', has('RForearm', 'RHand', 'RFinger'), has('Pelvis', 'Spine', 'LThigh', 'RThigh')); gap('left shin and foot to right leg', has('LCalf', 'LFoot', 'LToe'), has('RCalf', 'RFoot', 'RToe'))
