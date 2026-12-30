# kin.py : what take.py stands on. Turns as x y z w, lengths in cm, Unreal's axes on our bodies: x to his left, y ahead, z up
import json, math, numpy as np
FPS = 30
N = lambda v: v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9)
def qm(a, b): a, b = np.broadcast_arrays(a, b); x, y, z, w = np.moveaxis(a, -1, 0); X, Y, Z, W = np.moveaxis(b, -1, 0); return np.stack([w * X + x * W + y * Z - z * Y, w * Y - x * Z + y * W + z * X, w * Z + x * Y - y * X + z * W, w * W - x * X - y * Y - z * Z], -1)
def qi(q): return q * np.array([-1, -1, -1, 1.])
def qr(q, v): q, v = np.asarray(q, float), np.asarray(v, float); u = q[..., :3]; t = 2 * np.cross(u, v); return v + q[..., 3:] * t + np.cross(u, t)
def ax(a, r): a = N(np.asarray(a, float)); r = np.asarray(r, float)[..., None] / 2; return np.concatenate([a * np.sin(r), np.cos(r) * np.ones_like(a[..., :1])], -1)
def slerp(a, b, t):
    t = np.asarray(t, float)[..., None] if np.ndim(t) else t; d = np.sum(a * b, -1, keepdims=True); b = np.where(d < 0, -b, b); d = np.clip(np.abs(d), 0, 1); o = np.arccos(d); s = np.sin(o); near = s < 1e-5; s = np.where(near, 1, s); return N(np.where(near, a * (1 - t) + b * t, (np.sin((1 - t) * o) * a + np.sin(t * o) * b) / s))
def mat2q(M):
    M = np.asarray(M, float); K = np.empty(M.shape[:-2] + (4, 4)); m = lambda i, j: M[..., i, j]
    K[..., 0, :] = np.stack([m(0, 0) - m(1, 1) - m(2, 2), m(0, 1) + m(1, 0), m(0, 2) + m(2, 0), m(2, 1) - m(1, 2)], -1); K[..., 1, :] = np.stack([m(0, 1) + m(1, 0), m(1, 1) - m(0, 0) - m(2, 2), m(1, 2) + m(2, 1), m(0, 2) - m(2, 0)], -1)
    K[..., 2, :] = np.stack([m(0, 2) + m(2, 0), m(1, 2) + m(2, 1), m(2, 2) - m(0, 0) - m(1, 1), m(1, 0) - m(0, 1)], -1); K[..., 3, :] = np.stack([m(2, 1) - m(1, 2), m(0, 2) - m(2, 0), m(1, 0) - m(0, 1), m(0, 0) + m(1, 1) + m(2, 2)], -1)
    w, v = np.linalg.eigh(K / 3); return v[..., :, -1]
def between(u, v): u, v = N(u), N(v); return N(np.concatenate([np.cross(u, v), 1 + np.sum(u * v, -1, keepdims=True)], -1))
def turn(yaw): return ax([0, 0, 1], yaw)   # to his left is minus: x is left, so forward (0,1,0) turned by yaw is (-sin, cos)
def ahead(yaw): return np.stack([-np.sin(yaw), np.cos(yaw), np.zeros_like(yaw)], -1)
def ease(u): u = np.clip(u, 0, 1); return u ** 3 * (10 - 15 * u + 6 * u * u)
class Body:
    def __init__(s, path):
        D = json.load(open(path)); s.D = D; s.names = D['bones']; s.up = D['up']; s.I = {b.replace('Bip01', '').replace('-', '').replace('_', '').replace(' ', ''): i for i, b in enumerate(s.names)}; R = np.array(D['rest'], float); s.p0, s.q0 = R[:, :3], N(R[:, 3:]); s.lp, s.lq = s.local(s.p0, s.q0)
    def local(s, p, q):
        lp, lq = p.copy(), q.copy()
        for i, u in enumerate(s.up):
            if u >= 0: c = qi(q[..., u, :]); lq[..., i, :] = qm(c, q[..., i, :]); lp[..., i, :] = qr(c, p[..., i, :] - p[..., u, :])
        return lp, lq
    def world(s, lp, lq, base=None):
        p, q = lp.copy(), lq.copy()
        for i, u in enumerate(s.up):
            if u >= 0: q[..., i, :] = qm(q[..., u, :], lq[..., i, :]); p[..., i, :] = p[..., u, :] + qr(q[..., u, :], lp[..., i, :])
        return p, q
    def kids(s, i): out = [i]; [out.append(j) for j, u in enumerate(s.up) if u in out]; return out
    def clip(s, name): F = np.array(s.D['runs'][name]['frames'], float); return F[..., :3], N(F[..., 3:]), s.D['runs'][name]['len']
