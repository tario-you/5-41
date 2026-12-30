# grip.py : how this hand takes this pawn. Looks for the pose of hand and fingers in which three pads lie on the head of the piece, thumb against first and middle finger, every joint near where a person's rests when he pinches. All tries at once
from hand import *
TH = nz(J0[0][1]-J0[0][0]); TA1 = AX[0]; TA2 = nz(np.cross(TH, TA1))
def rv(ax, a):   # turns about one axis by many angles (radians)
    a = np.asarray(a, float); K = np.array([[0, -ax[2], ax[1]], [ax[2], 0, -ax[0]], [-ax[1], ax[0], 0]]); return np.eye(3) + np.sin(a)[..., None, None]*K + (1-np.cos(a))[..., None, None]*(K@K)
def rvec(w): th = np.linalg.norm(w, axis=-1)+1e-12; u = w/th[..., None]; z = np.zeros_like(th); K = np.stack([np.stack([z, -u[..., 2], u[..., 1]], -1), np.stack([u[..., 2], z, -u[..., 0]], -1), np.stack([-u[..., 1], u[..., 0], z], -1)], -2); return np.eye(3) + np.sin(th)[..., None, None]*K + (1-np.cos(th))[..., None, None]*(K@K)
mv = lambda R, v: np.einsum('...ij,...j->...i', R, np.broadcast_to(v, R.shape[:-1])); dr = np.radians; un = lambda a: a/np.linalg.norm(a, axis=-1, keepdims=True); dot = lambda a, b: (a*b).sum(-1)
def fk(q):   # q[f]: (tries, angles) in degrees. fingers 1-4: aside, root, middle, end (as doctors measure); thumb: across, away, round, middle, end (from how he was made). -> joints (tries, 4, 3), turns (tries, 3, 3, 3), pad, pad's direction, in the hand's own space
    out = {}
    for f in range(5):
        a = np.atleast_2d(np.asarray(q[f], float)); j = [x - W0 for x in J0[f]] + [TIP[f] - W0, PAD[f] - W0]
        if f: R = rv(N0, dr(a[:, 0])) @ rv(AX[f], dr(a[:, 1]-MADE[f][0])); fl = [a[:, 2]-MADE[f][1], a[:, 3]-MADE[f][2]]
        else: R = rv(TA2, dr(a[:, 1])) @ rv(TA1, dr(a[:, 0])) @ rv(TH, dr(a[:, 2])); fl = [a[:, 3], a[:, 4]]
        Rs = [R]; p = [np.broadcast_to(j[0], (len(a), 3))]; p.append(p[0] + mv(R, j[1]-j[0]))
        for k in (0, 1): R = R @ rv(AX[f], dr(fl[k])); Rs.append(R); p.append(p[-1] + mv(R, j[k+2]-j[k+1]))
        out[f] = (np.stack(p, 1), np.stack(Rs, 1), p[2] + mv(Rs[2], j[4]-j[2]), mv(Rs[2], PADN[f]))
    return out
MID = {0: (6, -22, 0, 10, 14), 1: (0, 48, 45, 24), 2: (0, 54, 46, 24), 3: (-2, 50, 58, 32), 4: (-6, 46, 52, 28)}   # what is comfortable (degrees), how much it may be left, and where it ends
SOFT = {0: (22, 26, 16, 14, 14), 1: (6, 10, 14, 9), 2: (5, 10, 14, 9)}
LO = {0: (-35, -58, -40, -8, -8), 1: (-12, -5, 5, 5), 2: (-8, -5, 5, 5)}; HI = {0: (50, 40, 35, 45, 50), 1: (14, 85, 95, 48), 2: (8, 85, 95, 48)}
RAD = {0: .80, 1: .62, 2: .64, 3: .62, 4: .54}; S0 = np.array([-19.5, 10., 105.5]); LU, LF = 27.67, 26.23
def seg(a, b_, c, d):
    u, v, w = b_-a, d-c, a-c; A, B_, C_, D_, E_ = dot(u, u), dot(u, v), dot(v, v), dot(u, w), dot(v, w); den = np.maximum(A*C_-B_*B_, 1e-9); s = np.clip((B_*E_-C_*D_)/den, 0, 1); t = np.clip((B_*s+E_)/C_, 0, 1); s = np.clip((B_*t-D_)/A, 0, 1); return np.linalg.norm(w + u*s[..., None] - v*t[..., None], axis=-1)
def elbow(w, psi):   # the elbow on its circle; psi nought: straight out to the side, 90: straight down
    d = w - S0; L = np.linalg.norm(d, axis=-1); d = d/L[..., None]; L = np.minimum(L, LU+LF-.1); a = (LU*LU - LF*LF + L*L)/(2*L); h = np.sqrt(np.maximum(LU*LU - a*a, 0)); z = np.array([0, 0, -1.]); dn = un(z - d*d[..., 2:]*-1); out = un(np.cross(d, dn)); out = out*np.where(out[..., :1] < 0, 1, -1); p = dr(psi)[..., None]; return S0 + d*a[..., None] + h[..., None]*(out*np.cos(p) + dn*np.sin(p))
KS = [(f, k) for f in (0, 1, 2) for k in range(len(MID[f]))]; NK = len(KS); G = lambda T_: np.array([T_[f][k] for f, k in KS], float)
def parts(x): x = np.atleast_2d(x); i = 6; q = {}; [q.__setitem__(f, x[:, 6+sum(len(MID[g]) for g in range(f)):6+sum(len(MID[g]) for g in range(f+1))]) for f in (0, 1, 2)]; [q.__setitem__(f, np.broadcast_to(np.array(MID[f], float), (len(x), 4))) for f in (3, 4)]; return x[:, :3], rvec(x[:, 3:6]), q, x[:, 6+NK]
PRO = np.array(PAWN, float)
def sdf(P, C0, tilt=None):   # how far a point is from the turned piece whose foot stands at C0 (inside: below nought), and which way is out
    d = P - C0; r = np.linalg.norm(d[..., :2], axis=-1); q = np.stack([r, d[..., 2]], -1)[..., None, :]; a, b = PRO[:-1], PRO[1:]; e = b-a; t = np.clip(((q-a)*e).sum(-1)/np.maximum((e*e).sum(-1), 1e-12), 0, 1); w = q - (a + e*t[..., None]); L = np.linalg.norm(w, axis=-1); k = L.argmin(-1); g = np.take_along_axis(w, k[..., None, None], -2)[..., 0, :]; L = np.take_along_axis(L, k[..., None], -1)[..., 0]
    z = d[..., 2]; zi = np.clip(z, 0, PRO[-1, 1]); rad = np.interp(zi, PRO[1:, 1], PRO[1:, 0]); ins = (r < rad) & (z > 0) & (z < PRO[-1, 1]); s = np.where(ins, -1., 1.); g = g/np.maximum(L, 1e-9)[..., None]*s[..., None]; h = d[..., :2]/np.maximum(r, 1e-9)[..., None]; return L*s, np.concatenate([h*g[..., :1], g[..., 1:]], -1)
def solve(C, r=.88, table=0., press=.04, el=(8, -6, -6), start=None, F1=(.25, .82, -.50), N1=(.40, -.42, -.81), tries=60, seed=1, want=None):   # C: middle of the round head, el: how far above its waist thumb, first and middle finger touch
    FT = np.array([C[0], C[1], table]); mid, so, lo, hi = G(MID), G(SOFT), G(LO), G(HI)
    def res(x):
        p, R, q, psi = parts(x); o = fk(q); r_ = []; U = {}; A = lambda *v: r_.extend(v)
        for f in (0, 1, 2): d = p + mv(R, o[f][2]) - C; nw = mv(R, o[f][3]); L = np.linalg.norm(d, axis=-1); U[f] = d/L[:, None]; sd, gr = sdf(d + C, FT); A((sd+press)*30, (U[f][:, 2]-np.sin(dr(el[f])))*4); c = nw + gr; A(*(c*2.4).T)
        hz = lambda u: un(u*np.array([1, 1, 0])); m = un(hz(U[1])+hz(U[2])); A(*((hz(U[0])+m)*3).T); A(np.maximum(0, .75-m[:, 1])*8, (np.degrees(np.arccos(np.clip(dot(hz(U[1]), hz(U[2])), -1, 1)))-62)/6); a_ = x[:, 6:6+NK]; A(*((a_-mid)/so*.55).T); A(*(np.maximum(0, lo-a_)*.6).T); A(*(np.maximum(0, a_-hi)*.6).T)
        B_ = {f: p[:, None] + np.einsum('tij,tkj->tki', R, o[f][0]) for f in range(5)}
        for a, b_ in ((1, 2), (2, 3), (3, 4), (0, 1), (0, 2)):
            for i in (1, 2):
                for j in (1, 2): A(np.maximum(0, RAD[a]+RAD[b_]+.03-seg(B_[a][:, i], B_[a][:, i+1], B_[b_][:, j], B_[b_][:, j+1]))*10)
        for f in range(3):
            for i, u in ((2, .15), (2, .4), (2, .65), (2, .9), (1, .5), (1, .85)): sd, _ = sdf(B_[f][:, i]*(1-u) + B_[f][:, i+1]*u, FT); A(np.maximum(0, (.74 if f == 0 else .50) - (.10 if u > .8 and i == 2 else 0) - sd)*12)
        a0, a1 = np.array([C[0], C[1], table]), np.asarray(C, float)
        for f in (3, 4):
            for i in range(3): A(np.maximum(0, RAD[f]+1.0-seg(B_[f][:, i], B_[f][:, i+1], np.broadcast_to(a0, p.shape), np.broadcast_to(a1, p.shape)))*6)
        for f in range(5): A(np.maximum(0, table+RAD[f]+.5-B_[f][:, 2:, 2].min(1))*5)
        E_ = elbow(p, psi); fo = un(p-E_); F, N = mv(R, F0), mv(R, N0); s = un(np.cross(N, F)); ext = np.degrees(np.arctan2(-dot(fo, N), dot(fo, F))); dev = np.degrees(np.arcsin(np.clip(dot(fo, s), -1, 1)))
        A((1-dot(F, un(np.array(F1))))*5, (1-dot(N, un(np.array(N1))))*5, np.maximum(0, N[:, 2]+.45)*14, np.maximum(0, F[:, 2]+.2)*14); A((ext+14)/9, dev/7, (psi-50)/13, np.maximum(0, table+5-p[:, 2])*2, np.maximum(0, psi-88)*.3)
        if want is not None: A(*((p-want[0])*.8).T)
        return np.stack(r_, 1)
    if start is None:
        f1, n1 = nz(np.array(F1)), np.array(N1); n1 = nz(n1-f1*(n1@f1)); M0 = np.stack([f1, n1, np.cross(f1, n1)], 1) @ np.stack([F0, N0, np.cross(F0, N0)], 1).T; q4 = mq(M0); an = 2*np.arccos(np.clip(q4[3], -1, 1)); w0 = q4[:3]/max(np.sin(an/2), 1e-9)*an; o0 = fk(MID); c0 = .5*o0[0][2][0]+.25*o0[1][2][0]+.25*o0[2][2][0]
        X = np.tile(np.r_[C-M0@c0, w0, mid, 45.], (tries, 1)); g = np.random.default_rng(seed); X[1:, :3] += g.normal(0, .8, (tries-1, 3)); X[1:, 3:6] += g.normal(0, .15, (tries-1, 3)); X[1:, 6:6+NK] += g.normal(0, 6, (tries-1, NK))
    else: X = np.atleast_2d(start).copy()
    n = X.shape[1]; sc = np.r_[[1.]*3, [.12]*3, [10.]*NK, 10.]; lam = np.full(len(X), 1e-2); c = (res(X)**2).sum(1)
    for it in range(90):
        X_ = (X[:, None] + np.concatenate([np.zeros((1, n)), np.diag(sc*1e-4)])).reshape(-1, n); Y = res(X_).reshape(len(X), n+1, -1); r0 = Y[:, 0]; J = np.swapaxes((Y[:, 1:]-r0[:, None])/1e-4, 1, 2); H_ = np.swapaxes(J, 1, 2)@J; g_ = np.einsum('tij,ti->tj', J, r0)
        st = np.linalg.solve(H_ + lam[:, None, None]*(np.eye(n)*(np.einsum('tii->ti', H_)[:, None]+1e-3)), -g_[..., None])[..., 0]; Z = X + np.clip(st, -1.5, 1.5)*sc; cz = (res(Z)**2).sum(1); ok = cz < c; X[ok] = Z[ok]; dl = np.where(ok, c-cz, 0); c = np.where(ok, cz, c); lam = np.where(ok, lam*.4, lam*4).clip(1e-6, 1e6)
        if it > 25 and dl.max() < 1e-4: break
        if it == 25 and len(X) > 12: k = np.argsort(c)[:12]; X, c, lam = X[k], c[k], lam[k]
    k = np.argmin(c); x = X[k]; p, R, q, psi = parts(x); o = fk(q); p, R, psi = p[0], R[0], psi[0]; q = {f: q[f][0] for f in q}; E_ = elbow(p[None], np.array([psi]))[0]; fo = nz(p-E_)
    info = dict(cost=round(float(c[k]), 2), others=np.sort(c)[:6].round(1).tolist(), wrist=p.round(1).tolist(), elbow=E_.round(1).tolist(), psi=round(float(psi)), F=(R@F0).round(2).tolist(), N=(R@N0).round(2).tolist(), bent=round(float(np.degrees(np.arccos(np.clip(fo@(R@F0), -1, 1))))), q={f: [round(float(v)) for v in q[f]] for f in q}, pads={f: [round(float(sdf((p+R@o[f][2][0])[None], FT)[0][0]), 3), round(float((R@o[f][3][0])@(-nz(p+R@o[f][2][0]-C))), 2), (nz(p+R@o[f][2][0]-C)).round(2).tolist()] for f in (0, 1, 2)}); return x, p, R, q, E_, info
def pose(p, R, q):   # every joint of the hand in the world: where, and how it is turned against how it was made
    o = fk(q); P = {'Bip01 R Hand': (p, R)}
    for f in range(5):
        for k, s in enumerate(('', '1', '2')): P[f'Bip01 R Finger{f}{s}'] = (p + R@o[f][0][0, k], R@o[f][1][0, k])
    return P
bx = lambda a, b: (np.array([[x, y, z] for x in (a[0], b[0]) for y in (a[1], b[1]) for z in (a[2], b[2])], float), np.array([(0,1,3),(0,3,2),(4,6,7),(4,7,5),(0,4,5),(0,5,1),(2,3,7),(2,7,6),(0,2,6),(0,6,4),(1,5,7),(1,7,3)]))
if __name__ == '__main__':
    import time, json; t = time.time(); C = np.array([-7.5, 46.5, 76.9+3.93]); x, p, R, q, E_, i = solve(C, table=76.9); [print(k, v) for k, v in i.items()]; print(round(time.time()-t, 1), 's'); np.save(B+'grip.npy', x)
    P = pose(p, R, q); r0 = ref(); PP = r0.p.copy(); RR = r0.R.copy()
    for n, (a, m) in P.items(): PP[IX[n]] = a; RR[IX[n]] = m @ r0.R[IX[n]]
    v = skin(PP, RR, r0); far = ~np.isin(JJ[:, 0], [IX[n] for n in P]); v[far] = np.array([0, -300, 0]); pv, pf = lathe(PAWN); tv, tf = bx((-40, 20, 72), (40, 90, 76.9))
    np.savez(B+'g0.npz', V=v[None].astype(np.float32), pawn=np.array([[-7.5, 46.5, 76.9]+list(np.eye(3).reshape(-1))]), pawnv=pv, pawnf=pf, v_table=tv, f_table=tf); c = C.tolist()
    json.dump({'a': ((C+[-20, 18, 16]).tolist(), c, 50), 'b': ((C+[24, 6, 8]).tolist(), c, 50), 'c': ((C+[-2, 30, 5]).tolist(), c, 50), 'd': ((C+[-24, -8, 14]).tolist(), c, 50)}, open(B+'see.json', 'w'))
