# /// script
# requires-python = ">=3.11"
# dependencies = ["numpy"]
# ///
"""take.py SCENE.json OUT.json : one man, one scene, out of recorded movement, thirty pictures a second.
What he looks like while he goes and stands is the recording (calm.py, out.py). What is worked out here is only what no recording can know: where this room wants his feet, and where the lamp goes.
1 steps: each foot is given places on the floor, with the moment it comes down and the moment it leaves; between them it goes the way the recorded foot goes. On the floor it rolls over heel and ball and nothing of it slides.
2 weight: the hips go where the weight has to be so that those feet carry him (a pendulum on the feet, seen ahead of time: Kajita 2003), not along a line somebody drew.
3 legs: hip to ankle, two bones, the knee over the foot. 4 the lamp's hand: back, shoulder, elbow, wrist together, as near to the recording as the reach allows."""
import sys, json, math, numpy as np, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kin import *
S = json.load(open(sys.argv[1])); OUT = sys.argv[2]; B = Body(S['body']); I = B.I; T = S['seconds']; n = int(round(T * FPS)) + 1; t = np.arange(n) / FPS; nb = len(B.names); say = lambda *a: print('TAKE', *a)
HIP, TH, CA, FO, TO = I['Pelvis'], [I['LThigh'], I['RThigh']], [I['LCalf'], I['RCalf']], [I['LFoot'], I['RFoot']], [I['LToe0'], I['RToe0']]; REST = B.p0
# ---- the recording: one round of the walk, seen from the hips' own way over the floor
def sample(A, ph, turns=False):   # A round, at ph in 0..1
    m = len(A); x = (np.asarray(ph) % 1) * m; i = np.floor(x).astype(int) % m; f = x - np.floor(x); j = (i + 1) % m
    return slerp(A[i], A[j], np.broadcast_to(f.reshape(f.shape + (1,) * (A.ndim - 2)), f.shape + A.shape[1:-1])) if turns else A[i] * (1 - f).reshape(f.shape + (1,) * (A.ndim - 1)) + A[j] * f.reshape(f.shape + (1,) * (A.ndim - 1))
def round_(name, walks=False):
    p, q, _ = B.clip(name); m = len(p) - 1; way = (p[-1, HIP] - p[0, HIP]) * [1, 1, 0]; p = p - (np.arange(m + 1) / m)[:, None, None] * way; mid = p[:m, HIP].mean(0) * [1, 1, 0]; p, q = (p - mid)[:m], q[:m]
    if not walks: return p, q, m / FPS
    y = p[:, FO[0], 1] - p[:, HIP, 1]; y = np.abs(np.fft.rfft(y - y.mean())); k = 1 + int(np.argmax(y[1:5])); M = 60; x = np.arange(M) / M / k   # how many strides the clip holds: one is taken, in sixty pictures
    w = ease((np.arange(M) / M - .7) / .3); before = x - 1 / k   # no two strides of a man are the same: the last third goes over into the end of the stride before, so that the round closes
    say('strides in the clip', k, '; its hips would jump', round(float(np.linalg.norm(sample(p, np.array([1 / k - 1e-6]))[0] - p[0], axis=-1).max()), 2), 'cm at the seam')
    return sample(p, x) * (1 - w)[:, None, None] + sample(p, before) * w[:, None, None], slerp(sample(q, x, True), sample(q, before, True), np.broadcast_to(w[:, None], (M, q.shape[1]))), m / FPS / k
WP, WQ, DUR = round_(S['walk'], True); m = len(WP); IP, IQ, IDUR = round_(S['rest']); mi = len(IP)
SOLE = [dict(heel=np.array([REST[FO[s]][0], REST[FO[s]][1] - S.get('heel', 5.0), 0]), ball=np.array([REST[TO[s]][0], REST[TO[s]][1], 0])) for s in (0, 1)]
def foot_of(q, s):   # how the recorded foot is held: turned out, toe up, and the rest
    r = qm(q[..., FO[s], :], qi(B.q0[FO[s]])); f = qr(r, np.array([0, 1., 0])); return np.arctan2(-f[..., 0], f[..., 1]), np.arcsin(np.clip(f[..., 2], -1, 1)), r
def events():   # when each recorded foot comes down and leaves: it stands while it goes back at the pace of the ground
    ev = []
    for s in (0, 1):
        pt = {k: WP[:, FO[s]] + qr(qm(WQ[:, FO[s]], qi(B.q0[FO[s]])), v - REST[FO[s]]) for k, v in SOLE[s].items()}; toe = WP[:, TO[s]]; hz, bz = (pt[k][:, 2] - np.percentile(pt[k][:, 2], 3) for k in ('heel', 'ball')); low = np.minimum(hz, bz); k = int(np.argmax(low)); hz, bz, vy = (np.roll(x, -k) for x in (hz, bz, np.roll(WP[:, FO[s], 1], -1) - np.roll(WP[:, FO[s], 1], 1))); h_ = S.get('touch', 1.6); on = np.where((hz < h_) & (vy < 0))[0]; of = np.where((bz < h_) & (vy < 0))[0]; a, b = int(on.min()), int(of.max()); ev.append((((a + k) % m) / m, ((b + k) % m) / m)); vy = np.roll(vy, k); stand = [(k + a + i) % m for i in range(int((b - a) * .35), int((b - a) * .65))]; ev[-1] += (-float(np.mean(vy[stand])) / 2 * m / DUR,)
    return ev
EV = events(); PACE = (EV[0][2] + EV[1][2]) / 2; STRIDE = PACE * DUR; say('recorded walk', S['walk'], 'round', round(DUR, 3), 's, over the ground', round(PACE, 1), 'cm/s, a step', round(STRIDE / 2, 1), 'cm; feet down and off', [[round(x, 3) for x in e[:2]] for e in EV])
# ---- the steps: {foot, on, at, yaw, via}; a foot leaves when the next of its own begins
ST = [[], []]
for q in S['steps']: ST[q['foot']].append(q)
def prof(s):   # the recorded swing of a foot, from leaving to coming down: how far it is on its way, how high the ankle, toe up, turned; and how it rolls while it stands
    a, b, _ = EV[s]; sw = (a - b) % 1; u = np.linspace(0, 1, 41); ph = b + u * sw; y = sample(WP, ph)[:, FO[s]]; q = sample(WQ, ph, True); yaw, pit, r = foot_of(q, s); go = y[:, 1] + u * sw * STRIDE; toe = qm(qi(q[:, FO[s]]), q[:, TO[s]]); st = (b - a) % 1; ps = a + u * st; qs = sample(WQ, ps, True); _, pits, _ = foot_of(qs, s); flat = np.median(pits[12:22])
    return dict(sw=sw, st=st, go=(go - go[0]) / (go[-1] - go[0]), up=y[:, 2] - np.interp(u, [0, 1], [y[0, 2], y[-1, 2]]), side=y[:, 0] - np.interp(u, [0, 1], [y[0, 0], y[-1, 0]]), pit=pit - flat, stand=pits - flat, toe=toe, u=u)
PR = [prof(0), prof(1)]; [say('foot', 'LR'[s], 'in the air', round(PR[s]['sw'], 3), 'heel strikes at', round(math.degrees(PR[s]['stand'][0]), 1), 'leaves at', round(math.degrees(PR[s]['stand'][-1]), 1), 'degrees; lift', round(float(PR[s]['up'].max()), 1), 'cm') for s in (0, 1)]
def stand_(s, at, yaw, pit):   # ankle and turns of a foot that stands on `at` (under the ankle), rolled by pit: over the heel while the toe is up, over the ball while the heel is; the toes stay flat then
    k = FO[s]; a0 = REST[k] * [0, 0, 1]; h = SOLE[s]['heel'] - REST[k] * [1, 1, 0]; b = SOLE[s]['ball'] - REST[k] * [1, 1, 0]; Y = turn(np.asarray(yaw, float)); R = ax([1, 0, 0], pit); piv = np.where((np.asarray(pit) > 0)[..., None], h, b); ank = np.asarray(at) + qr(Y, piv + qr(R, a0 - piv)); qf = qm(qm(Y, R), B.q0[k]); flat = qm(Y, B.q0[TO[s]]); stiff = qm(qm(Y, R), B.q0[TO[s]]); return ank, qf, np.where((np.asarray(pit) > 0)[..., None], stiff, flat)
for s in (0, 1):
    c = ST[s]
    for i, q in enumerate(c): q['off'] = c[i + 1]['on'] - q.get('air', c[i + 1].get('air', S.get('air', .42))) if i + 1 < len(c) else 1e9; q['a'] = np.array(q['at'] + [0.]); q['y'] = math.radians(q['yaw'])
    for i, q in enumerate(c): L0 = np.linalg.norm(q['a'] - c[i - 1]['a']) if i else S['pace_step'] * 2; L1 = np.linalg.norm(c[i + 1]['a'] - q['a']) if i + 1 < len(c) else 0; k0, k1 = (min(1, .15 + L / (S['pace_step'] * 2) * .85) for L in (L0, L1)); q['k0'], q['k1'] = k0 * S.get('strike', 1), (k1 if L1 else 0) * S.get('push', 1)
CON = [[(q['on'], q['off'], q['a'], q['y']) for q in ST[s]] for s in (0, 1)]
SKIN = [[], []]   # the soles as they are: every low point of every pair of feet he may wear, and how much of it goes with the toes (skin.py)
for f_ in S.get('soles', []):
    Z_ = np.load(f_); nm = [str(b).replace('_', '').replace('-', '').replace(' ', '') for b in Z_['bones']]
    for s, X in enumerate('LR'):
        k_ = Z_['K']; wt = (Z_['W'] * (k_ == next(i for i, b in enumerate(nm) if b.endswith(X + 'Toe0')))).sum(1); wf = (Z_['W'] * (k_ == next(i for i, b in enumerate(nm) if b.endswith(X + 'Foot')))).sum(1); m_ = (wt + wf > .7) & (Z_['P'][:, 2] < 2.2); SKIN[s].append(np.concatenate([Z_['P'][m_], (wt / np.maximum(wt + wf, 1e-6))[m_][:, None]], 1).astype(float))
SKIN = [np.concatenate(x) if x else None for x in SKIN]
def plant():
    A = np.zeros((2, n, 3)); QF = np.zeros((2, n, 4)); QT = np.zeros((2, n, 4)); DOWN = np.zeros((2, n), bool); PIT = np.zeros((2, n)); WHO = -np.ones((2, n), int)
    for s in (0, 1):
        c = ST[s]; P = PR[s]; hold = S['stand_time']
        for i, q in enumerate(c):
            w = (t >= q['on'] - 1e-6) & (t <= q['off'] + 1e-6); a = np.interp((t - q['on']) / hold, P['u'], P['stand'], right=0); b = np.interp(1 - (q['off'] - t) / hold, P['u'], P['stand'], left=0); a = np.where((t - q['on']) / hold < .45, a, 0) * q['k0']; b = np.where(1 - (q['off'] - t) / hold > .42, b, 0) * q['k1']; pit = np.maximum(a, 0) + np.minimum(b, 0); z, f, o = stand_(s, q['a'], q['y'] * np.ones(n), pit); A[s, w], QF[s, w], QT[s, w], PIT[s, w], DOWN[s, w], WHO[s, w] = z[w], f[w], o[w], pit[w], True, i
        for i, (q, r) in enumerate(zip(c, c[1:])):
            w = (t > q['off'] + 1e-6) & (t < r['on'] - 1e-6); u = (t[w] - q['off']) / (r['on'] - q['off'])
            if not len(u): continue
            z0, _, _ = stand_(s, q['a'], q['y'], np.array(P['stand'][-1] * q['k1'])); z1, _, _ = stand_(s, r['a'], r['y'], np.array(P['stand'][0] * r['k0'])); g = np.interp(u, P['u'], P['go'])[:, None]; far = np.linalg.norm(r['a'] - q['a']); big = min(1, .35 + far / (S['pace_step'] * 2) * .65)
            way = z0 + (z1 - z0) * g + np.array(r.get('via', [0, 0]) + [0.]) * (4 * g * (1 - g)); way[:, 2] += np.interp(u, P['u'], P['up']) * big + r.get('lift', 0) * np.sin(np.pi * u) ** 2; rec = np.interp(u, P['u'], P['pit']) * big; pit = rec + (P['stand'][-1] * q['k1'] - P['pit'][0] * big) * (1 - ease(u * 1.7)) + (P['stand'][0] * r['k0'] - P['pit'][-1] * big) * ease((u - .45) / .55); yaw = q['y'] + (r['y'] - q['y']) * ease(u); R = qm(turn(yaw), ax([1, 0, 0], pit)); A[s, w], QF[s, w], QT[s, w], PIT[s, w] = way, qm(R, B.q0[FO[s]]), slerp(qm(turn(yaw), B.q0[TO[s]]), qm(R, B.q0[TO[s]]), np.where(pit > 0, 1, ease(u * 2.2))), pit
        j = REST[TO[s]] - REST[FO[s]]; rf, rt = qm(QF[s], qi(B.q0[FO[s]])), qm(QT[s], qi(B.q0[TO[s]])); jt = A[s] + qr(rf, np.broadcast_to(j, (n, 3))); far_ = np.array(S.get('tip', [0, 8.4]), float); low = np.minimum(np.minimum((A[s] + qr(rf, np.broadcast_to([0, SOLE[s]['heel'][1] - REST[FO[s]][1] - 2.5, -REST[FO[s]][2]], (n, 3))))[:, 2], (jt + qr(rf, np.broadcast_to([0, 0, -REST[TO[s]][2]], (n, 3))))[:, 2]), (jt + qr(rt, np.broadcast_to([0, far_[1], -REST[TO[s]][2]], (n, 3))))[:, 2]); 
        if SKIN[s] is not None: v = SKIN[s]; low = np.min((1 - v[:, 3]) * (A[s][:, None] + qr(rf[:, None], v[None, :, :3] - REST[FO[s]]))[..., 2] + v[:, 3] * (jt[:, None] + qr(rt[:, None], v[None, :, :3] - REST[TO[s]]))[..., 2], 1)
        lay = -low if S.get('lies', 1) else np.maximum(0, -low); lay = np.interp(np.arange(n), np.where(DOWN[s])[0], lay[DOWN[s]]); A[s, :, 2] += np.where(DOWN[s], lay, np.maximum(lay, .03 - low))   # a foot that is down lies on the floor with its lowest point, neither in it nor over it (a round bare heel stood half a centimetre in the air); in the air it goes over from the one to the other
    return A, QF, QT, DOWN, PIT, WHO
A, QF, QT, DOWN, PIT, WHO = plant()
# ---- the weight: which foot carries how much, and where under it; then the hips that such feet can carry
LOAD = np.zeros((2, n + 120)); tt = (np.arange(n + 120) - 60) / FPS
on_ = lambda s, x: next((c for c in CON[s] if c[0] - 1e-6 <= x <= c[1] + 1e-6), None)
Z = np.zeros((n + 120, 2)); lean = S.get('lean', .5)
for k, x in enumerate(tt):
    c = [on_(0, x), on_(1, x)]
    if c[0] is None and x < CON[0][0][0]: c[0] = None
    if c[0] and c[1]:
        def held(a, b):   # how much of it is on a: it has just come, it is about to go, or it stands
            come = ease((x - a[0]) / .22) if a[0] > 0 else 1; go = ease((a[1] - x) / .26); return min(come, go)
        a, b = held(c[0], c[1]), held(c[1], c[0]); w0 = a / max(a + b, 1e-6); rest_ = S.get('stands_on', .5); w = [w0, 1 - w0]
    else: w = [1. if c[0] else 0., 1. if c[1] else 0.]
    if not c[0] and not c[1]: Z[k] = np.nan; continue
    z = np.zeros(2)
    for s in (0, 1):
        if c[s]: LOAD[s, k] = w[s]; roll = np.clip((x - c[s][0]) / max(.2, min(c[s][1] - c[s][0], 1.2)), 0, 1) if c[s][1] < 1e8 else .5; z += w[s] * (c[s][2][:2] + ahead(np.array(c[s][3]))[:2] * (S.get('zmp0', -2) + roll * S.get('zmp1', 9)))
    Z[k] = z
pace = S['speed']   # before the scene and after it he goes on as he went
bad = np.isnan(Z[:, 0]); good = np.where(~bad)[0]
for k in np.where(bad)[0]: j = good[0] if k < good[0] else good[-1] if k > good[-1] else good[np.argmin(np.abs(good - k))]; Z[k] = Z[j] + (np.array(S['comes' if k < good[0] else 'goes']) * pace * (k - j) / FPS)
g = 981.; h = 88.; K = len(tt); D2 = np.zeros((K, K)); D3 = np.zeros((K, K))
for k in range(1, K - 1): D2[k, k - 1:k + 2] = np.array([1, -2, 1]) * FPS ** 2
for k in range(2, K - 1): D3[k, k - 2:k + 2] = np.array([-1, 3, -3, 1]) * FPS ** 3
M_ = np.eye(K) - h / g * D2; lam = S.get('calm', 2e-3); E_ = np.zeros((4, K)); E_[0, 0] = 1; E_[1, 0], E_[1, 1] = -FPS, FPS; E_[2, -1] = 1; E_[3, -2], E_[3, -1] = -FPS, FPS; v0, v1 = np.array(S['comes']) * pace, np.array(S['goes']) * pace
G_ = np.concatenate([M_, lam * D3, E_ * [[1], [.3], [1], [.3]]]); C = np.linalg.lstsq(G_, np.concatenate([Z, np.zeros((K, 2)), [Z[0], v0 * .3, Z[-1], v1 * .3]]), rcond=None)[0]; HX = C[60:60 + n]; V = np.gradient(HX, 1 / FPS, axis=0); SPEED = np.linalg.norm(V, axis=1)
# ---- which moment of the recording: the round goes on so that its feet come down when his do
ev = sorted([(q['on'], s) for s in (0, 1) for q in ST[s] if q['on'] > -5]); KT, KP = [], []
for x, s in ev:
    p = EV[s][0]
    if KP:
        p += math.floor(KP[-1] - p); p += 1 if p <= KP[-1] + .12 else 0
        if p - KP[-1] > .9: p -= 1   # the same foot twice
    KT.append(x); KP.append(p)
KT, KP = np.array(KT), np.array(KP); rate = PACE / STRIDE; PH = np.interp(t, KT, KP); PH = np.where(t < KT[0], KP[0] + (t - KT[0]) * (KP[1] - KP[0]) / (KT[1] - KT[0]), np.where(t > KT[-1], KP[-1] + (t - KT[-1]) * (KP[-1] - KP[-2]) / (KT[-1] - KT[-2]), PH)); kern = np.hanning(9); kern /= kern.sum(); soft = lambda x, k=kern: np.stack([np.convolve(np.pad(c, len(k) // 2, mode='edge'), k, 'valid') for c in x.reshape(len(x), -1).T], 1).reshape(x.shape); PH = soft(PH)
WALK = np.clip(soft(np.interp(SPEED, [6, .55 * pace], [0, 1]), np.hanning(S.get('fade', 13)) / np.hanning(S.get('fade', 13)).sum()), 0, 1); YAW = np.radians(np.interp(t, *zip(*S['faces']))) if len(S['faces']) > 1 else np.zeros(n); YAW = soft(YAW, np.hanning(11) / np.hanning(11).sum()); LOOK = np.radians(np.interp(t, *zip(*S['looks']))); LOOK = soft(LOOK, np.hanning(9) / np.hanning(9).sum()); NOD = np.radians(np.interp(t, *zip(*S.get('nods', [[0, 0]])))); NOD = soft(NOD, np.hanning(9) / np.hanning(9).sum())
# ---- the posture: recorded walk and recorded rest, one fading into the other by how fast he goes
wl = B.local(WP, WQ); il = B.local(IP, IQ); QW = sample(wl[1], PH, True); QI = sample(il[1], (t / IDUR + S.get('rest_from', 0)) % 1, True); mean = wl[1][0]
for _ in range(4): mean = N(np.mean(np.where(np.sum(wl[1] * mean, -1, keepdims=True) < 0, -wl[1], wl[1]), 0))
amp = S.get('amount', {}); up_ = [i for i in range(nb) if i not in FO + TO + TH + CA]; QW = slerp(np.broadcast_to(mean, QW.shape), QW, np.broadcast_to(np.array([amp.get('arms', 1) if any(k in B.names[i] for k in ('Clavicle', 'Arm', 'Hand', 'Finger')) else amp.get('back', 1) for i in range(nb)]), QW.shape[:2]))
lq = slerp(QI, QW, np.broadcast_to(WALK[:, None], (n, nb))); lp = np.broadcast_to(B.lp, (n, nb, 3)).copy(); par = B.up[HIP]
wz, wq = WP[:, HIP, 2], WQ[:, HIP]; big = S['pace_step'] * 2 / STRIDE; bob = (np.interp(PH % 1 * m, np.arange(m + 1), np.append(wz, wz[0])) - wz.mean()) * big ** 2; rx = sample(wq, PH, True); meanh = wq[0]
for _ in range(4): meanh = N(np.mean(np.where(np.sum(wq * meanh, -1, keepdims=True) < 0, -wq, wq), 0))
rx = slerp(np.broadcast_to(meanh, rx.shape), rx, np.full(n, amp.get('hips', .8))); ihip = sample(IQ[:, HIP], (t / IDUR) % 1, True); iy = foot_of(IQ, 0); twist = lambda q: (lambda f: np.arctan2(-f[..., 0], f[..., 1]))(qr(qm(q, qi(B.q0[HIP])), np.array([0, 1., 0]))); ihip = qm(turn(-twist(ihip)), ihip); hq = qm(turn(YAW), slerp(ihip, rx, WALK)); HZ = REST[HIP][2] * S.get('tall', .985) + bob * WALK
SOCKET = [qr(qi(B.q0[HIP]), REST[TH[s]] - REST[HIP]) for s in (0, 1)]   # the hip joints sit in the pelvis, whatever the tree of bones says (here the thighs hang on the spine)
def feet_reach():   # as low as the longer leg makes him, softly
    H = np.zeros((2, n, 3));
    for s in (0, 1): H[s] = np.concatenate([HX, HZ[:, None]], 1) + qr(hq, np.broadcast_to(SOCKET[s], (n, 3)))
    return H
l1, l2 = [np.linalg.norm(REST[CA[s]] - REST[TH[s]]) for s in (0, 1)], [np.linalg.norm(REST[FO[s]] - REST[CA[s]]) for s in (0, 1)]
HZ0 = HZ.copy()
for k in range(S.get('tries', 14)):   # the heel comes up as far as the leg behind him needs it to; only what is still missing brings him down
    H = feet_reach(); over = np.zeros((2, n)); wants = False
    for s in (0, 1):
        full = (l1[s] + l2[s]) * S.get('straight', .996); over[s] = np.linalg.norm(A[s] - H[s], axis=1) - full
        for i, q in enumerate(ST[s]):
            w = (WHO[s] == i) & (t > (q['on'] + min(q['off'], 99)) / 2); x = over[s][w].max() if w.any() and q['off'] < T else 0
            if x > .1 and -math.degrees(PR[s]['stand'][-1] * q['k1']) < S.get('heel_most', 52): q['k1'] += x * math.radians(4.5) / -PR[s]['stand'][-1]; wants = True
    if not wants: break
    A, QF, QT, DOWN, PIT, WHO = plant()
for _ in range(6):
    H = feet_reach(); need = np.zeros(n)
    for s in (0, 1): d = H[s, :, :2] - A[s, :, :2]; full = (l1[s] + l2[s]) * S.get('straight', .996); top = A[s, :, 2] + np.sqrt(np.maximum(full ** 2 - (d ** 2).sum(1), 1)); need = np.maximum(need, H[s, :, 2] - top)
    if need.max() < .02: break
    gv = S.get('gives', 4); wide = np.array([need[max(0, i - gv):i + gv + 1].max() for i in range(n)]); HZ = HZ - soft(wide, np.hanning(2 * gv + 1) / np.hanning(2 * gv + 1).sum())
say('heels come up', [[round(-math.degrees(PR[s]['stand'][-1] * q['k1']), 0) for q in ST[s] if q['off'] < T] for s in (0, 1)], 'degrees; the hips give', round(float((HZ0 - HZ).max()), 2), 'cm')
say('hips', round(float(HZ.min()), 1), 'to', round(float(HZ.max()), 1), 'cm high (standing in his bones', round(float(REST[HIP][2]), 1), '); fastest', round(float(SPEED.max()), 1), 'cm/s; side to side', round(float(np.ptp(HX[:, 0])), 1))
rootq = qm(hq, qi(np.broadcast_to(B.lq[HIP], hq.shape))) if par >= 0 else None
def pose(lq):
    lq = lq.copy(); l_ = lp.copy()
    if par >= 0:   # whatever stands above the hips in the tree stays at nought; the hips carry him
        for i in range(HIP):
            if i != HIP: lq[:, i] = B.lq[i]
        p, q = B.world(l_[:1], lq[:1]); pp, pq = p[0, par], q[0, par]; lq[:, HIP] = qm(qi(pq), hq); l_[:, HIP] = qr(qi(pq), np.concatenate([HX, HZ[:, None]], 1) - pp)
    else: lq[:, HIP] = hq; l_[:, HIP] = np.concatenate([HX, HZ[:, None]], 1)
    return l_, lq
def world(lq): l_, q_ = pose(lq); return B.world(l_, q_)
# ---- where he looks: a little by the back, more by the neck, the rest by the head
def look(lq):
    lq = lq.copy(); chain = [(I['Spine1'], .12), (I['Spine2'], .16), (I['Neck'], .32), (I['Head'], .40)]
    for i, k in chain: p, q = world(lq); d = qm(turn((LOOK - YAW) * k), ax(N(np.cross(np.broadcast_to([0, 0, 1.], (n, 3)), ahead(LOOK))), NOD * k)); lq[:, i] = qm(lq[:, i], qm(qi(q[:, i]), qm(d, q[:, i])))
    return lq
lq = look(lq)
def arms_in(lq, deg):   # the recorded man is broader than ours: his arms hang closer, about the way he faces
    lq = lq.copy()
    for X, g in (('L', 1), ('R', -1)): i = I[X + 'UpperArm']; p, q = world(lq); d = ax(qr(turn(YAW), np.array([0, 1., 0])), np.radians(deg) * g * (.35 + .65 * WALK)); lq[:, i] = qm(lq[:, i], qm(qi(q[:, i]), qm(d, q[:, i])))
    return lq
if S.get('arms_in'): lq = arms_in(lq, S['arms_in'])
# ---- the lamp's hand
def fingers(lq, close):   # a hand closed round something, out of a recording as well
    if 'grip' not in S: return lq
    G = json.load(open(S['grip']['file'])); gq = np.array(G['turns'], float);
    for k, i in enumerate(G['bones']): lq[:, I[i]] = slerp(lq[:, I[i]], np.broadcast_to(gq[k], (n, 4)), close)
    return lq
LM = S.get('lamp'); info = {}
if LM:
    side = LM.get('side', 1); X = 'LR'[side]; CH = [I['Spine'], I['Spine1'], I['Spine2'], I[X + 'Clavicle'], I[X + 'UpperArm'], I[X + 'Forearm'], I[X + 'Hand']]; SOFT = np.array(LM.get('soft', [.10, .12, .14, .35, 1., 1., .8])); HAND = CH[-1]; close = np.interp(t, [0, LM['down'], LM['down'] + .18], [1, 1, .15]); close = np.where(t > LM['down'] + .18, np.interp(t, [LM['down'] + .18, LM['down'] + .9], [.15, 0]), close); lq = fingers(lq, close); GR = json.load(open(S['grip']['file'])); grip = np.array(GR['at'], float)   # the point in the fist where the wire lies, seen from the hand (grip.py)
    p, q = world(lq); free = p[:, HAND] + qr(q[:, HAND], np.broadcast_to(grip, (n, 3))); C0 = np.concatenate([HX, HZ[:, None]], 1); put = np.array(LM['put'], float); tall = LM['tall']; top = put + [0, 0, tall]
    # carried: beside him, a bent elbow, and only a part of the swing that arm would have with nothing in it
    rel = qr(qi(turn(YAW)), free - C0); keep = np.array(LM['carry'], float); rel = keep + (rel - rel[t < LM['reach']].mean(0)) * LM.get('swing', .35); carry = C0 + qr(turn(YAW), rel); goal = carry.copy(); a, b = LM['reach'], LM['down']; w = (t >= a) & (t <= b); u = (t[w] - a) / (b - a); P0 = carry[w]; P3 = np.broadcast_to(top, P0.shape); over = np.array(LM['over'], float); u1 = ease(u); goal[w] = ((1 - u1) ** 3)[:, None] * P0 + (3 * (1 - u1) ** 2 * u1)[:, None] * (P0 + np.array(LM.get('up', [0, 6, 10.]))) + (3 * (1 - u1) * u1 ** 2)[:, None] * (P3 + over) + (u1 ** 3)[:, None] * P3
    c = LM['back']; w2 = (t > b); u2 = np.clip((t[w2] - b - LM.get('stays', .2)) / c, 0, 1); goal[w2] = top + np.array(LM.get('away', [0, -14, 7.])) * ease(u2 * 1.6)[:, None]; W_ = np.ones(n); W_[w2] = 1 - ease(u2)
    goal = free + (goal - free) * W_[:, None]; qfree = q[:, HAND].copy(); dip = math.radians(LM.get('dip', 40)); sx = 1 if side == 0 else -1; f0, p0, th0, f1, p1 = np.array(GR['fingers']), np.array(GR['palm']), np.array(GR['thumb']), np.array([0, math.cos(dip), -math.sin(dip)]), np.array([0, -math.sin(dip), -math.cos(dip)]); inn = turn(math.radians(LM.get('inward', 0)) * (-1 if side else 1)); roll_ = ax(f1, math.radians(LM.get('roll', 0)) * (1 if side else -1)); f1, p1 = qr(inn, f1), qr(inn, qr(roll_, p1)); over_ = mat2q(np.stack([f1, np.cross(p1, f1), p1], -1) @ np.stack([f0, np.cross(p0, f0), p0], -1).T)   # over the table the palm looks down and the fingers ahead; beside him the hand is as it was recorded
    TURN = np.where(t <= b, ease(np.clip((t - a) / (b - a) * LM.get('early', 1.0), 0, 1)), W_); yw = turn(np.where(t <= b, YAW, YAW[np.searchsorted(t, b)])); own = lq[:, HAND].copy(); th1 = np.cross(p1, f1); F1 = qr(yw, np.broadcast_to(f1, (n, 3))); FOLLOW = np.where(t <= b, ease(np.clip((t - a) / (b - a) * 3, 0, 1)), W_); base = np.stack([f0, th0, p0], -1).T
    LEV = LM.get('level', .3) * FOLLOW[:, None]
    def held():   # a straight wrist, in every picture: the hand is held from its own forearm, never from the room; as recorded while it hangs, and straight on from the forearm, a little nearer to level, at the table; only the thumb turns inwards on the way there
        qh = qm(q[:, B.up[HAND]], own); thf, ff_ = (qr(qm(qh, qi(B.q0[HAND])), np.broadcast_to(v, (n, 3))) for v in (th0, f0)); fd = N(p[:, HAND] - p[:, CH[-2]]); fT = N(fd * (1 - LEV) + F1 * LEV); c_ = np.cross(ff_, fT); mr = N(np.concatenate([c_, 1 + np.sum(ff_ * fT, 1, keepdims=True)], 1)); tA = qr(mr, thf); tA = N(tA - fT * np.sum(tA * fT, 1, keepdims=True)); tB = qr(yw, np.broadcast_to(th1, (n, 3))); tB = N(tB - fT * np.sum(tB * fT, 1, keepdims=True)); an = np.arctan2(np.sum(np.cross(tA, tB) * fT, 1), np.sum(tA * tB, 1)); tT = qr(ax(fT, an * TURN), tA); return slerp(qh, qm(mat2q(np.stack([fT, tT, np.cross(fT, tT)], -1) @ base), np.broadcast_to(B.q0[HAND], (n, 4))), FOLLOW)
    before = lq.copy(); FULL = SOFT
    for it in range(110):   # first back, shoulder and arm together; then the back's and the collarbone's share is made even over time, and the arm alone closes what is left: each picture is worked out by itself, and two neighbours may share a reach out differently
        if it == 60:
            for i in CH[:4]: d = qm(qi(before[:, i]), lq[:, i]); d = np.where(np.sum(d * d[:1], 1, keepdims=True) < 0, -d, d); d = np.where(d[:, 3:] < 0, -d, d); lq[:, i] = N(qm(before[:, i], N(soft(d, np.hanning(LM.get('even', 13)) / np.hanning(LM.get('even', 13)).sum()))))
            SOFT = np.where(np.arange(len(CH)) < 4, 0, FULL)
        p, q = world(lq); tip = p[:, HAND] + qr(q[:, HAND], np.broadcast_to(grip, (n, 3))); e = goal - tip; er = qm(held(), qi(q[:, HAND])); er = np.where(er[:, 3:] < 0, -er, er); rv = er[:, :3] * 2 * LM.get('keep_hand', .9) * 20
        if np.abs(e).max() < .03 and it > 84: break
        ua, fa = CH[-3], CH[-2]; sw_, ww = p[:, ua], p[:, HAND]; d_ = np.linalg.norm(ww - sw_, axis=1); x_ = N(ww - sw_); r1, r2 = np.linalg.norm(REST[fa] - REST[ua]), np.linalg.norm(REST[HAND] - REST[fa]); al = np.clip((r1 ** 2 - r2 ** 2 + d_ ** 2) / (2 * d_), -r1, r1); out_ = LM.get('elbow', .35); dn = qr(turn(YAW), np.array([-out_ if side else out_, -LM.get('elbow_back', .8), -1.])); dn = N(dn - x_ * np.sum(dn * x_, 1, keepdims=True)); el_ = sw_ + x_ * al[:, None] + dn * np.sqrt(np.maximum(r1 ** 2 - al ** 2, 0))[:, None]; ee_ = (el_ - p[:, fa]) * (FOLLOW * LM.get('hang_elbow', .6))[:, None]   # the elbow hangs by its own weight, a little out; and behind him while the whole arm hangs
        J = np.zeros((n, 9, len(CH) * 3))
        for k, i in enumerate(CH):
            for a_ in range(3): d = np.zeros(3); d[a_] = 1; J[:, :3, k * 3 + a_] = np.cross(d, tip - p[:, i]) * SOFT[k] * (k > 2 or a_ != 1); J[:, 3 + a_, k * 3 + a_] = 20 * SOFT[k] * (k > len(CH) - 4); J[:, 6:, k * 3 + a_] = np.cross(d, p[:, fa] - p[:, i]) * SOFT[k] * FOLLOW[:, None] * (k == len(CH) - 3)
        ee = np.concatenate([np.clip(e, -12, 12), np.clip(rv, -12, 12), np.clip(ee_, -6, 6)], 1); R_ = np.diag([1., 1, 1, 8, 8, 8, 6, 6, 6]) * 3; dth = np.einsum('nij,nj->ni', np.transpose(J, (0, 2, 1)) @ np.linalg.inv(J @ np.transpose(J, (0, 2, 1)) + R_), ee)
        for k, i in enumerate(CH): v = dth[:, k * 3:k * 3 + 3] * SOFT[k]; r = np.linalg.norm(v, axis=1); d = ax(np.where(r[:, None] > 1e-9, v, [1, 0, 0]), r); lq[:, i] = N(qm(lq[:, i], qm(qi(q[:, i]), qm(d, q[:, i]))))
    p, q = world(lq); tip = p[:, HAND] + qr(q[:, HAND], np.broadcast_to(grip, (n, 3))); info['reach misses by, cm'] = round(float(np.abs(goal - tip).max()), 3); info['rounds'] = it + 1; w_ = np.degrees(np.arccos(np.clip(np.sum(N(p[:, HAND] - p[:, CH[-2]]) * qr(qm(q[:, HAND], qi(B.q0[HAND])), np.broadcast_to(f0, (n, 3))), 1), -1, 1))); sh, el = p[:, CH[-3]], p[:, CH[-2]]; kk = [int(round(x * FPS)) for x in (a, a + (b - a) * .25, a + (b - a) * .5, a + (b - a) * .75, b, b + .3)]; tl = np.degrees(np.arctan2((p[:, I['Neck']] - p[:, HIP])[:, 0], (p[:, I['Neck']] - p[:, HIP])[:, 2])); info['trunk leans sideways, degrees'] = [round(float(tl[k]), 1) for k in kk]; info['wrist off straight, degrees; elbow below the shoulder, and out from it, cm'] = [(round(float(w_[k])), round(float(sh[k, 2] - el[k, 2]), 1), round(float((sh[k] - el[k])[0] * (1 if side else -1)), 1)) for k in kk]
    # it hangs from the fist: a pendulum, held a little by the hand; on the table it stands
    acc = np.gradient(np.gradient(tip, 1 / FPS, axis=0), 1 / FPS, axis=0); acc = soft(acc, np.hanning(5) / np.hanning(5).sum()); th = np.zeros((n, 2)); v = np.zeros(2); L_ = LM.get('hang', 16.)
    for k in range(1, n):
        for _ in range(8): dt = 1 / FPS / 8; f = -(981 / L_) * th[k - 1] - acc[k, :2] / L_ - v * LM.get('damp', 5.); v = v + f * dt; th[k] = th[k - 1] = th[k - 1] + v * dt
    th *= LM.get('sway', 1) * np.interp(t, [0, a + (b - a) * .55, b - .25], [1, 1, 0])[:, None]; bar = qr(qm(q[:, HAND], qi(B.q0[HAND])), np.broadcast_to(th0, (n, 3))); bar = np.unwrap(np.arctan2(-bar[:, 0], bar[:, 1])); bar = soft(bar, np.hanning(7) / np.hanning(7).sum()); bar = np.where(t <= b, bar, bar[np.searchsorted(t, b)]); lampq = qm(ax([0, 1, 0], -th[:, 0]), ax([1, 0, 0], th[:, 1])); spin = LM.get('spin', 0); lampq = qm(lampq, turn(bar + math.radians(spin))); lampp = tip + qr(lampq, np.broadcast_to([0, 0, -tall], (n, 3))); lampp[t > b] = put; lampq[t > b] = lampq[np.searchsorted(t, b)]; info['lamp swings, degrees'] = round(float(np.degrees(np.abs(th)).max()), 1)
PROPS = {}
if 'act' in S:   # a scene that needs both hands has a file of its own: act(c, lq) -> lq, {thing: (where, how it is turned), ...}
    import importlib, types; soft_ = lambda x, k: soft(x, k); lq, PROPS, more = importlib.import_module(S['act']).act(types.SimpleNamespace(S=S, B=B, t=t, n=n, YAW=YAW, WALK=WALK, HX=HX, HZ=HZ, world=world, soft=soft_), lq); info.update(more)
# ---- the legs, last: the hips and the feet are settled. Once at thirty a second, and once finer, with the feet planted anew for every picture in between: a foot blended from one picture to the next slides a little
lq30, keeps = lq, dict(HX=HX, HZ=HZ, YAW=YAW, WALK=WALK, hq=hq, LOAD=LOAD[:, 60:60 + n].T); n30, lamp30 = n, (lampp, lampq) if LM else None; props30 = {k: (np.array(a), np.array(b)) for k, (a, b) in PROPS.items()}
for fine in [1] + ([int(S['fine'])] if S.get('fine') else []):
    if fine > 1:
        n = (n30 - 1) * fine + 1; x_ = np.arange(n) / fine; t = x_ / FPS; i_ = np.minimum(x_.astype(int), n30 - 2); f_ = x_ - i_; lin = lambda a: a[i_] * (1 - f_).reshape((-1,) + (1,) * (a.ndim - 1)) + a[i_ + 1] * f_.reshape((-1,) + (1,) * (a.ndim - 1)); HX, HZ, YAW, WALK = (lin(keeps[k]) for k in ('HX', 'HZ', 'YAW', 'WALK')); hq = slerp(keeps['hq'][i_], keeps['hq'][i_ + 1], f_); A, QF, QT, DOWN, PIT, WHO = plant()
        PROPS = {k: (lin(a), slerp(b[i_], b[i_ + 1], f_)) for k, (a, b) in props30.items()}
        if LM: lampp, lampq = lin(lamp30[0]), slerp(lamp30[1][i_], lamp30[1][i_ + 1], f_)
    lp = np.broadcast_to(B.lp, (n, nb, 3)).copy(); lq = lq30 if fine == 1 else slerp(lq30[i_], lq30[i_ + 1], np.broadcast_to(f_[:, None], (n, nb)))
    l_, lq = pose(lq); p, q = B.world(l_, lq); bend = np.zeros((2, n))
    for s in (0, 1):
        a, b, c, d = TH[s], CA[s], FO[s], TO[s]; Hp = p[:, HIP] + qr(q[:, HIP], np.broadcast_to(SOCKET[s], (n, 3))); An = A[s]; v = An - Hp; dist = np.linalg.norm(v, axis=1); dist = np.minimum(dist, (l1[s] + l2[s]) * .9995); v = N(v); ff = qr(qm(QF[s], qi(B.q0[c])), np.array([0, 1., 0])); fw = N(ff * [1, 1, 0]) * .55 + ahead(YAW) * .45; fw = N(fw); pole = N(fw - v * np.sum(fw * v, 1, keepdims=True)); ca = np.clip((l1[s] ** 2 + dist ** 2 - l2[s] ** 2) / (2 * l1[s] * dist), -1, 1); Kn = Hp + v * (l1[s] * ca)[:, None] + pole * (l1[s] * np.sqrt(1 - ca ** 2))[:, None]; nrm = N(np.cross(v, pole)); bend[s] = 180 - np.degrees(np.arccos(np.clip(np.sum(N(Hp - Kn) * N(An - Kn), 1), -1, 1)))
        def frame(dirn, nr): return np.stack([dirn, nr, np.cross(dirn, nr)], -1)
        for i, x0, x1, P0_, P1_ in ((a, REST[a], REST[b], Hp, Kn), (b, REST[b], REST[c], Kn, An)): d0 = N(x1 - x0); n0 = np.cross(d0, np.array([0, 1., 0])); n0 = N(n0 - d0 * (n0 @ d0)); R = frame(N(P1_ - P0_), nrm) @ np.swapaxes(frame(d0, n0), -1, -2); q[:, i] = qm(mat2q(R), B.q0[i])
        q[:, c], q[:, d] = QF[s], QT[s]
    for s in (0, 1):
        for i in (TH[s], CA[s], FO[s], TO[s]): lq[:, i] = qm(qi(q[:, B.up[i]]), q[:, i])
        u = B.up[TH[s]]; l_[:, TH[s]] = qr(qi(q[:, u]), p[:, HIP] + qr(q[:, HIP], np.broadcast_to(SOCKET[s], (n, 3))) - p[:, u])
    l_[:, :HIP] = B.lp[:HIP]; p, q = B.world(l_, lq); miss = np.array([np.linalg.norm(p[:, FO[s]] - A[s], axis=1) for s in (0, 1)]); far = np.array([np.linalg.norm(A[s] - p[:, TH[s]], axis=1) - l1[s] - l2[s] for s in (0, 1)]); say('knees bend', [[round(float(x.min()), 1), round(float(x.max()), 1)] for x in bend], 'degrees; an ankle is off its place by', round(float(miss.max()), 2), 'cm', [[int(k), round(float(miss[s, k]), 2), 'air' if not DOWN[s, k] else 'down', 'too far by', round(float(far[s, k]), 2)] for s in (0, 1) for k in np.argsort(-miss[s])[:4]]); [say(k, v) for k, v in info.items()]
    sg = np.sign(np.sum(lq[1:] * lq[:-1], -1)); lq[1:] *= np.cumprod(np.where(sg == 0, 1, sg), 0)[..., None]
    r = lambda a, k: np.round(a, k).tolist(); O = dict(who=B.D['who'], fps=FPS * fine, n=n, bones=B.names, up=B.up, local=r(np.concatenate([l_, lq], -1), 5), down=[[[c[0], min(c[1], 99.), r(c[2], 2), round(c[3], 4)] for c in CON[s]] for s in (0, 1)], load=r((keeps['LOAD'] if fine == 1 else lin(keeps['LOAD'])).T, 3), pitch=r(np.degrees(PIT), 2), hips=r(np.concatenate([HX, HZ[:, None]], 1), 3), walk=r(WALK, 3), scene=json.load(open(sys.argv[1])))
    if PROPS: O['props'] = {k: r(np.concatenate(v, 1), 4) for k, v in PROPS.items()}
    if LM: O['lamp'] = r(np.concatenate([lampp, lampq], 1), 4)
    to_ = OUT if fine == 1 else OUT[:-5] + '_fine.json'; json.dump(O, open(to_, 'w'), separators=(',', ':')); say('written', to_, n, 'pictures')
