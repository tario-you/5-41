# hold.py : how a right hand holds one barrel of a pair of opera glasses: first and middle finger over the top from outside, thumb beneath, the other two loose. All tries at once, as grip.py does for a pawn; the left hand is its mirror
from grip import *; import grip as G_
GAP, LEN = 3.05, 7.0   # half the way between the barrels, how long they are
BARREL = np.array([(0, 0), (1.15, 0), (1.15, .5), (1.0, .65), (1.02, 1.7), (1.10, 1.72), (1.84, 6.45), (1.98, 6.5), (1.98, LEN), (0, LEN)], float)   # its outline: how thick, how far from the eye
def bar(P, side=-1):   # points in the glasses' own space (x her left, y away from the eye, z up): how far from the barrel's skin, and which way is out
    d = P - np.array([side*GAP, 0, 0]); r = np.linalg.norm(d[..., [0, 2]], axis=-1); q = np.stack([r, d[..., 1]], -1)[..., None, :]; a, b = BARREL[:-1], BARREL[1:]; e = b-a; t = np.clip(((q-a)*e).sum(-1)/np.maximum((e*e).sum(-1), 1e-12), 0, 1); w = q-(a+e*t[..., None]); L = np.linalg.norm(w, axis=-1); k = L.argmin(-1); g = np.take_along_axis(w, k[..., None, None], -2)[..., 0, :]; L = np.take_along_axis(L, k[..., None], -1)[..., 0]
    y = d[..., 1]; ins = (y > 0) & (y < LEN) & (r < np.interp(y, BARREL[1:-1, 1], BARREL[1:-1, 0])); s = np.where(ins, -1., 1.); g = g/np.maximum(L, 1e-9)[..., None]*s[..., None]; h = d[..., [0, 2]]/np.maximum(r, 1e-9)[..., None]; return L*s, np.stack([h[..., 0]*g[..., 0], g[..., 1], h[..., 1]*g[..., 0]], -1)
WANT = {0: (.10, -1., .34), 1: (.28, 1., .22), 2: (.22, 1., .46)}   # where the pads lie: way out from the barrel's middle (her left, up), how far along it
def hold(S_, F1=(.55, .25, .80), N1=(.72, -.05, -.62), mid=None, tries=80, seed=2, press=.05, psi0=62., say=True, at=None, W_=None):   # S_: the shoulder in the glasses' space
    MID_ = mid or {0: (4, -20, 0, 12, 16), 1: (0, 46, 46, 22), 2: (0, 50, 48, 24), 3: (-2, 56, 56, 30), 4: (-6, 58, 58, 32)}; MID.update(MID_); G_.S0 = np.asarray(S_, float); G_.LU, G_.LF = LU_, LF_; mid, so, lo, hi = G(MID), G(SOFT), G(LO), G(HI); c0_ = np.array([-GAP, 0, 0])
    WT = W_ or WANT
    def res(x):
        p, R, q, psi = parts(x); o = fk(q); r_ = []; A = lambda *v: r_.extend(v)
        if at is not None: A(*((p-np.array(at))*.9).T)
        for f in (0, 1, 2):
            pt = p + mv(R, o[f][2]); nw = mv(R, o[f][3]); sd, gr = bar(pt); A((sd+press)*30); A(*((nw+gr)*2.2).T); w = np.array(WT[f]); u = w[:2]/np.linalg.norm(w[:2]); d = pt-c0_; h = d[:, [0, 2]]/np.linalg.norm(d[:, [0, 2]], axis=1, keepdims=True); A(*((h-u)*2.2).T); A((d[:, 1]-w[2]*LEN)*1.6)
        a_ = x[:, 6:6+NK]; A(*((a_-mid)/so*.6).T); A(*(np.maximum(0, lo-a_)*.6).T); A(*(np.maximum(0, a_-hi)*.6).T)
        B_ = {f: p[:, None] + np.einsum('tij,tkj->tki', R, o[f][0]) for f in range(5)}
        for a, b_ in ((1, 2), (2, 3), (3, 4), (0, 1), (0, 2), (0, 3)):
            for i in (1, 2):
                for j in (1, 2): A(np.maximum(0, RD[a]+RD[b_]+.03-seg(B_[a][:, i], B_[a][:, i+1], B_[b_][:, j], B_[b_][:, j+1]))*10)
        for f in range(5):
            for i, u in ((2, .15), (2, .4), (2, .65), (2, .95), (1, .15), (1, .5), (1, .85), (0, .5), (0, .9)): pt = B_[f][:, i]*(1-u)+B_[f][:, i+1]*u; need = RD[f]-(.12 if f < 3 and i == 2 and u > .5 else 0); A(np.maximum(0, need-bar(pt)[0])*12); A(np.maximum(0, need+.05-bar(pt, 1)[0])*12)
        for u in (.35, .7, 1.): pt = p + mv(R, F0*8.4*u*.98); A(np.maximum(0, 1.25-bar(pt)[0])*10)   # the palm itself
        E_ = elbow(p, psi); fo = un(p-E_); F, N = mv(R, F0), mv(R, N0); s = un(np.cross(N, F)); ext = np.degrees(np.arctan2(-dot(fo, N), dot(fo, F))); dev = np.degrees(np.arcsin(np.clip(dot(fo, s), -1, 1)))
        A((1-dot(F, un(np.array(F1))))*3, (1-dot(N, un(np.array(N1))))*3); A((ext-8)/9, dev/8, (psi-psi0)/12, np.maximum(0, psi-max(88, psi0+10))*.3, np.maximum(0, abs(ext-5)-24)*.6); return np.stack(r_, 1)
    f1, n1 = nz(np.array(F1)), np.array(N1); n1 = nz(n1-f1*(n1@f1)); M0 = np.stack([f1, n1, np.cross(f1, n1)], 1)@np.stack([F0, N0, np.cross(F0, N0)], 1).T; q4 = mq(M0); an = 2*np.arccos(np.clip(q4[3], -1, 1)); w0 = q4[:3]/max(np.sin(an/2), 1e-9)*an; o0 = fk(MID); c0 = .5*o0[0][2][0]+.25*o0[1][2][0]+.25*o0[2][2][0]
    X = np.tile(np.r_[c0_+[0, LEN*.45, 0]-M0@c0, w0, mid, psi0], (tries, 1)); g = np.random.default_rng(seed); X[1:, :3] += g.normal(0, 1.2, (tries-1, 3)); X[1:, 3:6] += g.normal(0, .30, (tries-1, 3)); X[1:, 6:6+NK] += g.normal(0, 8, (tries-1, NK))
    n = X.shape[1]; sc = np.r_[[1.]*3, [.12]*3, [10.]*NK, 10.]; lam = np.full(len(X), 1e-2); c = (res(X)**2).sum(1)
    for it in range(110):
        X_ = (X[:, None]+np.concatenate([np.zeros((1, n)), np.diag(sc*1e-4)])).reshape(-1, n); Y = res(X_).reshape(len(X), n+1, -1); r0 = Y[:, 0]; J = np.swapaxes((Y[:, 1:]-r0[:, None])/1e-4, 1, 2); H_ = np.swapaxes(J, 1, 2)@J; g_ = np.einsum('tij,ti->tj', J, r0)
        st = np.linalg.solve(H_+lam[:, None, None]*(np.eye(n)*(np.einsum('tii->ti', H_)[:, None]+1e-3)), -g_[..., None])[..., 0]; Z = X+np.clip(st, -1.5, 1.5)*sc; cz = (res(Z)**2).sum(1); ok = cz < c; X[ok] = Z[ok]; dl = np.where(ok, c-cz, 0); c = np.where(ok, cz, c); lam = np.where(ok, lam*.4, lam*4).clip(1e-6, 1e6)
        if it > 30 and dl.max() < 1e-4: break
        if it == 25 and len(X) > 16: k = np.argsort(c)[:16]; X, c, lam = X[k], c[k], lam[k]
    k = np.argmin(c); p, R, q, psi = parts(X[k]); o = fk(q); p, R, psi = p[0], R[0], psi[0]; q = {f: np.array(q[f][0]) for f in q}; E_ = elbow(p[None], np.array([psi]))[0]; fo = nz(p-E_)
    global LAST; LAST = float(c[k])
    if say: print('hold: cost', round(float(c[k]), 2), 'others', np.sort(c)[:5].round(1).tolist(), 'wrist', p.round(1).tolist(), 'elbow', E_.round(1).tolist(), 'psi', round(float(psi)), 'F', (R@F0).round(2).tolist(), 'N', (R@N0).round(2).tolist(), 'bent', round(float(np.degrees(np.arccos(np.clip(fo@(R@F0), -1, 1))))), {f: [round(float(v)) for v in q[f]] for f in q}, 'pads', {f: round(float(bar((p+R@o[f][2][0])[None])[0][0]), 3) for f in (0, 1, 2)})
    return p, R, q, psi
_r = ref(); LU_, LF_ = [float(np.linalg.norm(_r.p[IX[f'Bip01 R {a}']]-_r.p[IX[f'Bip01 R {b}']])) for a, b in (('Forearm', 'UpperArm'), ('Hand', 'Forearm'))]
RD = {f: v*.88 for f, v in RAD.items()}   # a woman's fingers
if __name__ == '__main__':
    import time; t = time.time(); eye = np.array([0, 15.2, 118.6]); hold(np.array([-17.4, -3.7, 102.6])-(eye+[0, 1.2, 0])); print(round(time.time()-t, 1), 's')
