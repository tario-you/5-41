"""short-real.py HEADS.json IDLE.json : what is small and always there, from people -> short-real.json, thirty a second, degrees. HEADS: Tools/mh/speak.py (Epic's speech model moves the head as its actors did). IDLE: Tools/gaits.py out with GAITS_SRC=MM_Idle (recorded, breast and shoulders)."""
import json, sys, os, numpy as np
D = 180 / np.pi; out = dict(head=[], body=[])
def slow(v, s): k = np.arange(-int(3 * s), int(3 * s) + 1); w = np.exp(-.5 * (k / s) ** 2); w /= w.sum(); return np.stack([np.convolve(np.pad(c, len(k) // 2, 'reflect'), w, 'valid') for c in v.T], 1)
for k, v in json.load(open(sys.argv[1])).items():
    C = v['curves']; n = int(v['secs'] * 30); t = np.arange(n) / 30; X = np.stack([np.interp(t, *C[c]) if c in C else np.zeros(n) for c in ('HeadYaw', 'HeadPitch', 'HeadRoll')], 1)
    S = np.abs(np.gradient(X, 1 / 30, axis=0)); print(k, n, 'std', X.std(0).round(2), 'top speed', S.max(0).round(1), 'median', np.median(S, 0).round(2)); m = min(len(X) // 7, 34); X = X - slow(X, m); X = slow(X, 1.1); out['head'].append(X.round(3).tolist()); print('   kept', X.std(0).round(2), 'top speed', np.abs(np.gradient(X, 1 / 30, axis=0)).max(0).round(1))
def q(a): return np.array(a, float)
def mul(a, b): x, y, z, w = a.T; X, Y, Z, W = b.T; return np.stack([w * X + x * W + y * Z - z * Y, w * Y - x * Z + y * W + z * X, w * Z + x * Y - y * X + z * W, w * W - x * X - y * Y - z * Z], 1)
for n, b in json.load(open(sys.argv[2])).items():
    if n != 'soldier_Military_Male_04': continue
    I = {x.replace('Bip01-', '').replace('-', '').replace(' ', ''): i for i, x in enumerate(b['bones'])}
    for s, r in b['runs'].items():
        F = np.array(r['frames'], float); cols = []
        for j in ('Spine', 'Spine1', 'Spine2', 'LClavicle', 'RClavicle'):
            Q = F[:, I[j], 3:7]; Q = Q * np.sign((Q * Q[:1]).sum(1, keepdims=True)); m = Q.mean(0); m /= np.linalg.norm(m); d = mul(Q, np.tile(m * [-1, -1, -1, 1], (len(Q), 1))); cols.append(2 * d[:, :3] * D)   # turned from its own middle, in the room: x nods, y leans, z turns
        g = [c[:, [2, 0, 1]] for c in cols]; h = [g[0], g[1] - g[0], g[2] - g[1]]; A = np.concatenate(h + [(g[3] - g[2])[:, 2:3], (g[4] - g[2])[:, 2:3], np.zeros((len(F), 1))], 1)[:-1]; hip = F[:, I['Pelvis'], :3]; print(n, s, len(A), 'std', A.std(0).round(2), 'hips cm', hip.std(0).round(2)); 
        if s == 'MM_Idle': out['body'].append(A.round(3).tolist())
json.dump(out, open(os.path.dirname(os.path.abspath(__file__)) + '/short-real.json', 'w'), separators=(',', ':'))
