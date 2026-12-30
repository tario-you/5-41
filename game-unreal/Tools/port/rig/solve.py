# solve.py : Unreal's full-body solver (Engine/Plugins/Experimental/FullBodyIK, its own source, built as a small library in pbik/) asked for poses of our man. Every pose starts from a rest pose he is shown first: his joint limits are counted from that one
from hand import *
import json, os, time, ctypes
RF = ref(); LP = np.array([RF.R[UP[i]].T @ (RF.p[i]-RF.p[UP[i]]) if UP[i] >= 0 else RF.p[i] for i in range(len(NAMES))]); LR = np.array([RF.R[UP[i]].T @ RF.R[i] if UP[i] >= 0 else RF.R[i] for i in range(len(NAMES))]); X, Y, Z = np.eye(3)
def fkb(turn, root, own=None):   # turn: joint -> turn in the whole body's axes on top of what it takes from its parent; own: joint -> turn in its own axes. root: where the hips' joint is
    P, R = np.zeros((len(NAMES), 3)), np.zeros((len(NAMES), 3, 3))
    for i, n in enumerate(NAMES):
        u = UP[i]; P[i], R[i] = (np.asarray(root, float), RF.R[i]) if u < 0 else (P[u] + R[u]@LP[i], R[u]@LR[i])
        if own and n in own: R[i] = R[i] @ own[n]
        if n in turn: R[i] = turn[n] @ R[i]
    return P, R
# a point on every finger's pad, held by the last joint
MX = np.diag([-1., 1, 1]); NB = NAMES + [f'Pad R{f}' for f in range(5)] + [f'Pad L{f}' for f in range(5)]; IB = {n: i for i, n in enumerate(NB)}; PU = [IX[f'Bip01 {S} Finger{f}2'] for S in 'RL' for f in range(5)]; PL = np.array([RF.R[u].T @ ((PAD[k % 5] if k < 5 else MX@PAD[k % 5]) - RF.p[u]) for k, u in enumerate(PU)]); UB = np.r_[UP, PU].astype(np.int32)
def full(P, R): return np.concatenate([P, P[PU] + np.einsum('nij,nj->ni', R[PU], PL)]), np.concatenate([R, R[PU]])
def eff(b, p, R=None, pos=1, turn=1, pull=1, depth=0, chain=1, pin=1): return (IB[b], np.r_[p, mq(R) if R is not None else [0, 0, 0, 1], pos, turn, pull, depth, chain, pin].astype(float))
def lim(b, x=None, y=None, z=None, stiff=0, pref=None): return (IB[b], np.r_[stiff, 0, np.concatenate([[0, 0, 0] if v is None else [2, 0, 0] if np.isscalar(v) else [1, *v] for v in (x, y, z)]), [1, *pref] if pref else [0, 0, 0, 0]].astype(float))   # (least, most) in degrees from the rest pose; 0: does not turn that way; None: free
LIB = ctypes.CDLL(B+'pbik/pbik.dylib'); ptr = lambda a: a.ctypes.data_as(ctypes.c_void_p)
def ik(root, P, R, goals, limits, rest, it=150, sub=0, ang=30., over=1.3, mass=1.):   # one pose
    P, R = (P, R) if len(P) == len(NB) else full(P, R); P0, R0 = rest if len(rest[0]) == len(NB) else full(*rest); q7 = lambda a, b: np.ascontiguousarray(np.concatenate([a, mq(b)], 1), dtype=np.float64); i0, i1 = q7(P0, R0), q7(P, R); eb = np.array([g[0] for g in goals], np.int32); ev = np.ascontiguousarray(np.stack([g[1] for g in goals])); sb = np.array([l[0] for l in limits] or [0], np.int32); sv = np.ascontiguousarray(np.stack([l[1] for l in limits])) if limits else np.zeros((1, 15)); o = np.zeros((len(NB), 7))
    assert LIB.pbik(len(NB), ptr(UB), IB[root], ptr(i0), ptr(i1), len(eb), ptr(eb), ptr(ev), len(limits), ptr(sb), ptr(sv), it, sub, ctypes.c_double(ang), ctypes.c_double(over), ctypes.c_double(mass), ptr(o)) == 0; return o[:, :3], qm(o[:, 3:])
