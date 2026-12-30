# pastpieces.py FILE x,y[,x,y] "Nd5 ..." : the soldier's right arm past every piece on his board as it stands after f3-f4, a7-a5; cm, minus is inside. And past the lying pawn, table, step sizes
import sys; from scene import *; import pieces as pc
F = np.load(B+sys.argv[1]); P, R, pawn, N = F['P'], F['R'], F['pawn'], len(F['P']); V = np.stack([skin(a, b, RF) for a, b in zip(P, R)]); m = SK['handR'] | SK['foreR']; own = np.array([NAMES[i] for i in JJ[np.arange(len(JJ)), KK.argmax(1)]])[m]; o = []; move_ = {(-7.5, 63.5): None}
ALL = []; MY = pc.QUEEN if 'queen' in sys.argv[1] else PAWN; import grip as G_; G_.PRO = np.array(MY, float); SKIP = ((2.5, 58.5), (12.5, 48.5), (17.5, 68.5)) if 'queen' in sys.argv[1] else ((2.5, 58.5), (17.5, 68.5))
for n, pr, at in OTHERS+[('own f4', PAWN, (-7.5, 53.5)), ('a5', PAWN, (17.5, 58.5))]:
    if n and tuple(np.round(at, 1)) in SKIP: continue
    ALL.append((n, pr, at)); q = np.array(pr); z = V[:, m]-np.array([*at, BT]); r = np.linalg.norm(z[..., :2], axis=-1); in_ = (z[..., 2] > 0) & (z[..., 2] < q[-1, 1]+.3); rad = np.interp(z[..., 2], q[1:, 1], q[1:, 0]); gg = np.where(in_, r-rad, 9.); k = np.unravel_index(gg.argmin(), gg.shape); o.append((round(float(gg.min()), 1), n, tuple(at), int(k[0]), own[k[1]]))
    w = lathe(MY)[0]; C_ = np.einsum('kij,vj->kvi', pawn[:, 3:].reshape(-1, 3, 3), w)+pawn[:, None, :3]-np.array([*at, BT]); r = np.linalg.norm(C_[..., :2], axis=-1); in_ = (C_[..., 2] > 0) & (C_[..., 2] < q[-1, 1]); gg = np.where(in_, r-np.interp(C_[..., 2], q[1:, 1], q[1:, 0]), 9.); o.append((round(float(gg.min()), 1), 'PAWN IN HAND past '+n, tuple(at), int(gg.min(1).argmin()), ''))
for x in sorted(o, key=lambda x: x[0])[:7]: print(x)
S = own; hh = np.linalg.norm(np.diff(P[:, hR], axis=0), axis=1); print('hand fastest', hh.max().round(2), 'at', int(hh.argmax()), '| wrist most bent', max((round(bent(P[k], R[k]), 1), k) for k in range(N)))
hm = SK['handR']; sd = np.array([sdf((V[k][hm]-pawn[k, :3])@pawn[k, 3:].reshape(3, 3), np.zeros(3))[0].min() for k in range(N)]); print('hand and the pawn: deepest mm', round(float(-sd.min()*10), 1), 'at', int(sd.argmin()), 'touching', int((sd < .03).sum()), 'pictures, from', int(np.argmax(sd < .03)), 'to', int(N-1-np.argmax(sd[::-1] < .03)), 'at the end, cm', round(float(sd[-1]), 1))
def low(mk): x = V[:, mk]; bd = (np.abs(x[..., 0]) < 22) & (x[..., 1] > BY) & (x[..., 1] < BY+44); h = np.where(bd, BT, TT); on = x[..., 1] > 19; g = np.where(on, x[..., 2]-h, 9); return round(float(g.min()), 2), int(g.min(1).argmin())
print('over the wood: hand', low(SK['handR']), 'sleeve', low(SK['foreR']))

if 'lay' in sys.argv[1]: 
  for k in range(112, 150, 4): print(k, {f: round(float(V[k][own_all][:, 2].min()-TT), 2) if (own_all := np.array([f'R Finger{f}' in NAMES[i] for i in JJ[np.arange(len(JJ)), KK.argmax(1)]])).any() else 0 for f in range(5)}, 'to the pawn mm', {f: round(float(10*sdf((V[k][o2]-pawn[k, :3])@pawn[k, 3:].reshape(3, 3), np.zeros(3))[0].min()), 1) for f in range(5) if (o2 := np.array([f'R Finger{f}' in NAMES[i] for i in JJ[np.arange(len(JJ)), KK.argmax(1)]])).any()})

if 'lying' in F.files:
    y = F['lying']; w = np.stack([sdf0_((V[k][hm]-y[:3])@y[3:].reshape(3, 3)) for k in range(N)]) if False else None; from scipy.spatial import cKDTree; t = cKDTree(lathe(PAWN)[0]@y[3:].reshape(3, 3).T+y[:3]); d = np.array([t.query(V[k][hm])[0].min() for k in range(N)]); print('hand to the lying pawn, nearest cm', round(float(d.min()), 1), 'at', int(d.argmin()))
