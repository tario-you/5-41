# hand.py : the right hand as a person's: which way every joint bends, how far (degrees between the bones, as doctors measure it), where the pads are. All read from the man's own mesh, nothing set by hand but the limits of a person
from body import *
H = D['head']; own = JJ[:, 0]; hi = IX['Bip01 R Hand']; W0 = H[hi]; nz = lambda a: a/np.linalg.norm(a)
FB = [[IX[f'Bip01 R Finger{f}{j}'] for j in ('', '1', '2')] for f in range(5)]; J0 = [[H[b].copy() for b in FB[f]] for f in range(5)]
F0 = nz(J0[2][0] - W0); A0 = J0[4][0] - J0[1][0]; A0 = nz(A0 - F0*(A0@F0)); N0 = nz(np.cross(F0, A0)); b = nz(J0[2][2]-J0[2][1]) - nz(J0[2][1]-J0[2][0]); N0 = N0 if N0@b > 0 else -N0   # F0 along the hand, N0 out of the palm
hand_t = np.isin(own[T], [hi] + [x for f in FB for x in f]).all(1); HT = T[hand_t]
def ray(o, d, tri, vv):   # the last skin a line from inside meets
    a, b_, c = vv[tri[:, 0]], vv[tri[:, 1]], vv[tri[:, 2]]; e1, e2 = b_-a, c-a; h = np.cross(d, e2); det = (e1*h).sum(1); ok = np.abs(det) > 1e-9; f = np.where(ok, 1/np.where(ok, det, 1), 0); s = o-a; u = f*(s*h).sum(1); q = np.cross(s, e1); v = f*(q@d); t = f*(e2*q).sum(1); m = ok & (u >= -1e-6) & (v >= -1e-6) & (u+v <= 1+1e-6) & (t > .3)
    if not m.any(): return None, None, 9
    i = np.nonzero(m)[0][np.argmin(t[m])]; n = nz(np.cross(e1[i], e2[i])); return o + d*t[i], (n if n@d > 0 else -n), t[i]
TIP, AX, PADN, PAD, THICK = [], [], [], [], []
for f in range(5):
    j = J0[f]; d = nz(j[2]-j[1]); m = (own == FB[f][2]) & (KK[:, 0] > .5); ln = float(((V0[m]-j[2])@d).max()); dl = d
    c = V0[m][(V0[m]-j[2])@d > ln*.75].mean(0); dl = nz(c - j[2]); TIP.append(j[2] + dl*ln)
    if f: ax = nz(np.cross(nz(TIP[-1]-j[0]), N0))
    else: ax = nz(np.cross(nz(j[1]-j[0]), nz(j[2]-j[1]))); th_bend = np.degrees(np.arccos(np.clip(nz(j[1]-j[0])@nz(j[2]-j[1]), -1, 1)))
    AX.append(ax); p = nz(np.cross(ax, dl)); PADN.append(p); o = j[2] + dl*ln*(.60, .66, .66, .60, .60)[f]; P_, n_, t_ = ray(o, p, HT, V0); PAD.append(P_); B2 = ray(o, -p, HT, V0)[2]; S1, S2 = ray(o, ax, HT, V0)[2], ray(o, -ax, HT, V0)[2]; THICK.append((t_, B2, S1, S2))
def made(f):   # degrees between the bones as he was made
    j = J0[f] + [TIP[f]]; o = []; p = F0
    for k in range(3): d = nz(j[k+1]-j[k]); a = AX[f]; pp, dd = nz(p-a*(p@a)), nz(d-a*(d@a)); o.append(float(np.degrees(np.arctan2(np.cross(pp, dd)@a, pp@dd)))); p = d
    return o
MADE = [made(f) for f in range(5)]
if __name__ == '__main__':
    print('along', F0.round(2), 'palm', N0.round(2)); print('made', [[round(x) for x in m] for m in MADE], 'thumb bend', round(th_bend)); print('pads', [p.round(2).tolist() if p is not None else None for p in PAD]); print('thick (pad, nail, sides)', [[round(float(x), 2) if x else None for x in t] for t in THICK]); print('axes', [a.round(2).tolist() for a in AX])
