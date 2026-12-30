# body.py : the man in numbers. Unreal's centimetres: x to his left, y to the front, z up
import numpy as np, json
B = '/tmp/541/541u/faces/her/'; D = np.load(B + __import__('os').environ.get('MAN', 'man.npz'), allow_pickle=True); NAMES = [str(b) for b in D['bones']]; IX = {b: i for i, b in enumerate(NAMES)}; UP = D['up']; V0 = D['v'].astype(float); T = D['t']; JJ = D['J']; KK = D['K']; MAT = D['mat']; MATS = [str(x) for x in D['mats']]
def qm(q): x, y, z, w = np.moveaxis(np.asarray(q, float), -1, 0); return np.stack([np.stack([1-2*(y*y+z*z), 2*(x*y-z*w), 2*(x*z+y*w)], -1), np.stack([2*(x*y+z*w), 1-2*(x*x+z*z), 2*(y*z-x*w)], -1), np.stack([2*(x*z-y*w), 2*(y*z+x*w), 1-2*(x*x+y*y)], -1)], -2)
def mq(R):
    R = np.asarray(R, float); K = np.empty(R.shape[:-2] + (4, 4)); a = R; K[..., 0, 0] = a[..., 0, 0]-a[..., 1, 1]-a[..., 2, 2]; K[..., 1, 1] = a[..., 1, 1]-a[..., 0, 0]-a[..., 2, 2]; K[..., 2, 2] = a[..., 2, 2]-a[..., 0, 0]-a[..., 1, 1]; K[..., 3, 3] = a[..., 0, 0]+a[..., 1, 1]+a[..., 2, 2]
    K[..., 0, 1] = K[..., 1, 0] = a[..., 1, 0]+a[..., 0, 1]; K[..., 0, 2] = K[..., 2, 0] = a[..., 2, 0]+a[..., 0, 2]; K[..., 1, 2] = K[..., 2, 1] = a[..., 2, 1]+a[..., 1, 2]; K[..., 0, 3] = K[..., 3, 0] = a[..., 2, 1]-a[..., 1, 2]; K[..., 1, 3] = K[..., 3, 1] = a[..., 0, 2]-a[..., 2, 0]; K[..., 2, 3] = K[..., 3, 2] = a[..., 1, 0]-a[..., 0, 1]
    w, v = np.linalg.eigh(K); return v[..., :, -1]
def rot(ax, deg): ax = np.asarray(ax, float); ax = ax/np.linalg.norm(ax); a = np.radians(deg)/2; return qm(np.r_[ax*np.sin(a), np.cos(a)])
class Ref: pass
def ref():
    r = json.load(open(B + 'ref.json'))['bones']; o = Ref(); u = lambda n: n.replace(' ', '-'); o.p = np.array([r[u(n)][:3] for n in NAMES]); o.R = np.array([qm(r[u(n)][3:7]) for n in NAMES]); return o
def skin(P, R, r, idx=slice(None)):   # P, R: where every joint is now and how it is turned, in the whole body's space
    L = R @ np.swapaxes(r.R, -1, -2); t = P - np.einsum('bij,bj->bi', L, r.p); v = V0[idx]; J = JJ[idx]; K = KK[idx]; o = np.zeros_like(v)
    for k in range(6): o += K[:, k:k+1] * (np.einsum('nij,nj->ni', L[J[:, k]], v) + t[J[:, k]])
    return o
def lathe(prof, n=48): a = np.linspace(0, 2*np.pi, n, endpoint=False); p = np.asarray(prof, float); v = np.concatenate([np.stack([r*np.cos(a), r*np.sin(a), np.full(n, z)], 1) for r, z in p]); f = [(i*n+j, i*n+(j+1) % n, (i+1)*n+(j+1) % n) for i in range(len(p)-1) for j in range(n)] + [(i*n+j, (i+1)*n+(j+1) % n, (i+1)*n+j) for i in range(len(p)-1) for j in range(n)]; return v, np.array(f)
def ball(r, z0, a0, a1, n=10): return [(r*np.cos(a), z0 + r*np.sin(a)) for a in np.radians(np.linspace(a0, a1, n))]
# Staunton's own shapes (1849), 9.2 cm the king, squares of 5.2
PAWN = [(0, 0), (1.42, 0), (1.5, .12), (1.5, .42), (1.4, .58), (1.22, .72), (1.24, .9), (1.12, 1.08), (.92, 1.4), (.74, 1.9), (.62, 2.45), (.58, 2.75), (.66, 2.86), (.98, 2.95), (1.02, 3.05), (.98, 3.15), (.7, 3.25)] + ball(.88, 3.93, -48, 90, 14)
