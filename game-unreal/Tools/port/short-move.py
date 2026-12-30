import fnmatch
# short-move.py : how somebody moves in front of the lens. Part of short.py.
# "he still like jitters his head around like between waypoints ... nobody moves like that" (12-29, 7:40 PM). A person holds still, makes ONE movement with the whole upper body, and is still again. So: one movement a shot, two where the story needs two; all axes on one course, quick to start, a long soft end, nothing too far and nothing back; breast and shoulders from the same moment, a third of it, there last. In between: a breath, and one drift too slow to see.
# What was here before and stays out: a head pulled along by every look, leans and dips and delays of their own for each axis, weight going from side to side, small movement recorded from people TALKING. Tools/port/short-still.py measures it: still (under 1.5 degrees a second) six tenths of the time, one turning back at most, never over 22.
RAD = np.pi / 180
STILL, BENT = 'kneel', 11 / 3   # the pose under it all. 'sit' is eight pictures at four a second: a nod of 1.1 degrees with a corner in it, every two seconds, under everything said here (the film showed it, the numbers of this file did not: 12-29, 7:47 PM). 'kneel' stands quite still; its back is bent 11 degrees, and that comes off again, a third in each joint
def mj(u): u = np.clip(u, 0, 1); return u ** 3 * (10 - 15 * u + 6 * u * u)
def bell(u): u = np.clip(u, 0, 1); return 16 * u * u * (1 - u) ** 2
def come(t, t0, D): u = np.maximum(0, t - t0) * 6.3 / D; return 1 - (1 + u + u * u / 2) * np.exp(-u)   # nought to one: fastest after a third of D, nineteen twentieths there after D, and it never goes over
def at(t, K, D=.7): v = np.full(len(t), float(K[0][1])); [v.__iadd__((K[i][1] - K[i - 1][1]) * mj((t - K[i][0]) / (K[i][2] if len(K[i]) > 2 else D))) for i in range(1, len(K))]; return v   # [(when it starts, where to, how long)]
def gaze(t, eyes):   # there in 21 ms and 2.2 more for each degree; and then they stay
    G = np.tile(np.array(eyes[0][1:3], float), (len(t), 1)); J = []
    for a, b in zip(eyes, eyes[1:]): d = np.array(b[1:3], float) - a[1:3]; A = np.hypot(*d); D = .021 + .0022 * A; G += d * mj((t - (b[0] - D)) / D)[:, None]; J.append((b[0] - D, A, d))
    return G, J
def air(t, seed, K=None, P=4.4):   # how full he is, nought to one: 4.4 s a breath. K: said by hand [(when it starts, how full, how long)]
    if K: return at(t, K, 1.2)
    u = (t / P + np.random.RandomState(seed + 70).uniform(0, 1)) % 1; return .15 + .6 * (mj(u / .42) - mj((u - .46) / .54))
# Out of recordings (main, 12-29, 8:13 PM: movement comes from real people, not from curves of ours). short-clips.json is written by short-clip.py out of clips on our own skeleton; without that file everything stays as it was. A shot says which clips suit it: how=dict(real='m_sit_table_idle*'). `head` says what the story needs, as before, and the place in the clips is looked for where somebody really does that: held as long, moved as far, held again
CLIPS_ = os.environ.get('CLIPS') or os.path.dirname(os.path.abspath(__file__)) + '/short-clips.json'; CLIPS = json.load(open(CLIPS_)) if os.path.exists(CLIPS_) else {}
TAKEN = []   # no two people the same second of the same man
def calm(K, s=2.2):   # a recording trembles from one picture to the next (steps of .03 to .18 degrees side by side): over a tenth of a second it goes, the movement stays
    k = np.arange(-9, 10); w = np.exp(-.5 * (k / s) ** 2); w /= w.sum(); loop = np.abs(K[-1] - K[0]).max() < .5; P = np.concatenate([K[-10:-1], K, K[1:10]]) if loop else np.pad(K, ((9, 9), (0, 0)), 'edge'); return np.stack([np.convolve(c, w, 'valid') for c in P.T], 1)
for c_ in CLIPS.values(): c_['k'] = calm(np.array(c_['k'], float))
def seek(want, names, secs, taken=()):   # want: (n, 3) degrees to the right, up, over, from where the head stands at the start -> clip, first picture, mirrored or not, how strong, how far off (degrees), its seven joints
    n = len(want); best = None; far = float(np.abs(want).max())
    for k, c in CLIPS.items():
        if not any(fnmatch.fnmatch(k.lower(), q.strip().lower()) for q in names.split(',')): continue
        K = np.array(c['k'], float)
        for s0 in range(0, len(K) - n + 1, 3):
            if any(k == q and abs(s0 - a) < n for q, a in taken): continue
            C = K[s0:s0 + n, 12:15] - K[s0:s0 + 4, 12:15].mean(0)
            fast = float(np.linalg.norm(np.gradient(C, axis=0), axis=1).max()) * FPS   # over 22 degrees a second it counts against them: nobody throws his head round in this film
            for mir in (0, 1):
                D = C * ([1, 1, -1] if mir else [-1, 1, 1]); g = 1. if far < 3 else float(np.clip((D * want).sum() / max(1e-6, (D * D).sum()), .7, 1.3)); e = float(np.sqrt((((g * D - want) * [1, 1, .5]) ** 2).sum(1).mean())) + .25 * max(0, g * fast - 22)
                if best is None or e < best[4]: best = (k, s0, mir, g, e)
    if not best: raise SystemExit('no clip for ' + names)
    k, s0, mir, g, e = best; J = np.array(CLIPS[k]['k'], float)[s0:s0 + n, :21].reshape(n, 7, 3); J = J - J[:4].mean(0)
    if mir: J = J[:, [0, 1, 2, 3, 4, 6, 5]] * [-1, 1, -1]
    return k, s0, mir, g, e, J * g
def bear(secs, eyes, head, seed=1, breath=None, laugh=None, sink=0, real=None, under=None):
    """head: [(0, right, up, lean), (when it starts, right, up, lean[, how long])]. laugh: (when, how many, how much). sink: cm the breast goes down with a nod of 10 degrees
    under: (clip, from which second, how strong): how a recorded person stands and breathes, laid under the one movement the story needs; goes round and round if the clip closes on itself
    -> angles in degrees (n, 26), gaze, head, how much of the laugh is in him just now"""
    n = int((secs + .6) * FPS); t = np.arange(n) / FPS; r = np.random.RandomState(seed); G, J = gaze(t, eyes); H = np.tile(np.array(head[0][1:4], float), (n, 1)); T = np.zeros((n, 3)); W = np.zeros((n, 3))
    for a, b in zip(head, head[1:]):
        d = np.array(b[1:4], float) - a[1:4]; A = float(np.linalg.norm(d)); D = b[4] if len(b) > 4 else float(np.clip(.95 + .07 * A, 1.3, 2.4)); H += np.outer(come(t, b[0], D), d); q = come(t, b[0], 1.3 * D); T += np.outer(q, .35 * d); W += np.outer(q, [.05 * d[0], -.03 * d[1], sink * d[1] / 10])
    B = air(t, seed, breath); P = np.zeros(n)
    if laugh: P = sum(laugh[2] * .72 ** i * bell((t - laugh[0] - .36 * i) / .42) for i in range(min(3, laugh[1])))   # the breath goes out of him in soft pushes; the shoulders have it, the head hardly
    f = r.uniform(0, 2 * np.pi, 3); H += .22 * np.sin(2 * np.pi * np.array([.07, .09, .06]) * t[:, None] + f) - .22 * np.sin(f); H[:, 1] += .25 * (B - B[0]) + .3 * P
    J_ = None; U_ = None
    if under and under[0] in CLIPS:
        K = np.array(CLIPS[under[0]]['k'], float)[:, :21].reshape(-1, 7, 3); K = np.concatenate([K[:-1]] * (2 + n // len(K))) if np.abs(K[-1] - K[0]).max() < .5 else K; s0 = int(under[1] * FPS); U_ = K[s0:s0 + n] * under[2]; assert len(U_) == n, 'the clip is too short'; U_ = U_ - U_[:1]; B = B * .4   # it breathes by itself; of our breath only what the story wants is left
    if real and any(fnmatch.fnmatch(k.lower(), q.strip().lower()) for k in CLIPS for q in real.split(',')):
        want = H - H[0]; k, s0, mir, g, off, J_ = seek(want, real, secs, TAKEN); TAKEN.append((k, s0)); short = want[-1] - J_[-8:, 4].mean(0) * [-1, 1, 1]; short[2] *= .5   # what they did not quite do is given to them on the way, as slowly as the whole movement
        way = np.linalg.norm(want, axis=1) / max(.5, np.linalg.norm(want[-1])); H = np.array(head[0][1:4], float) + J_[:, 4] * [-1, 1, 1] + (np.outer(np.clip(way, 0, 1), short) if np.linalg.norm(want[-1]) > 2 else 0); B = np.zeros(n); W[:] = 0
        print(f'541| out of {k}, from {s0 / FPS:.1f} s{", mirrored" if mir else ""}, times {g:.2f}, {off:.1f} degrees off')
    O = np.zeros((n, 26)); by = [.15, .30, .55]   # lower, middle, upper back
    for j in range(3): O[:, j * 3:j * 3 + 3] = T * by[j] * [-1, 1, 1] if J_ is None else J_[:, j] - (J_[:, j - 1] if j else 0)   # (each joint is turned on top of the one below it)
    O[:, [1, 4, 7]] += BENT; O[:, 4] += .55 * B; O[:, 7] += .55 * B - .35 * P; Nk = .42 * (H - (T if J_ is None else J_[:, 2] * [-1, 1, 1])); O[:, 9] = -Nk[:, 0]; O[:, 10] = .68 * Nk[:, 1] - .8 * B; O[:, 11] = Nk[:, 2]; O[:, 12] = -H[:, 0]; O[:, 13] = H[:, 1]; O[:, 14] = H[:, 2]
    up = 2.9 * B + 1.7 * P; O[:, 17] = -up; O[:, 20] = up; O[:, 15] = -.5 * B; O[:, 18] = .5 * B; O[:, 21:24] = W
    if J_ is not None: O[:, 15:18] = J_[:, 5] - J_[:, 2]; O[:, 18:21] = J_[:, 6] - J_[:, 2]; O[:, 17] -= 1.7 * P; O[:, 20] += 1.7 * P
    if U_ is not None:
        for j in range(3): O[:, j * 3:j * 3 + 3] += U_[:, j] - (U_[:, j - 1] if j else 0)
        O[:, 9:12] += U_[:, 3] - U_[:, 2]; O[:, 12:15] += U_[:, 4]; O[:, 15:18] += U_[:, 5] - U_[:, 2]; O[:, 18:21] += U_[:, 6] - U_[:, 2]; H = H + U_[:, 4] * [-1, 1, 1]
    gy, gp = -G[:, 0] * RAD, G[:, 1] * RAD; d = np.stack([-np.sin(gy) * np.cos(gp), np.cos(gy) * np.cos(gp), np.sin(gp)], 1)   # where he looks, in the head as it stands: the eyes hold on to it while the head moves
    y, p, q = O[:, 12] * RAD, O[:, 13] * RAD, O[:, 14] * RAD; c, s = np.cos(y), np.sin(y); e = np.stack([d[:, 0] * c + d[:, 1] * s, -d[:, 0] * s + d[:, 1] * c, d[:, 2]], 1); c, s = np.cos(p), np.sin(p); e = np.stack([e[:, 0], e[:, 1] * c + e[:, 2] * s, -e[:, 1] * s + e[:, 2] * c], 1); c, s = np.cos(q), np.sin(q); e = np.stack([e[:, 0] * c - e[:, 2] * s, e[:, 1], e[:, 0] * s + e[:, 2] * c], 1)
    O[:, 24] = np.clip(np.arctan2(-e[:, 0], e[:, 1]) / RAD, -34, 34); O[:, 25] = np.clip(np.arctan2(e[:, 2], np.hypot(e[:, 0], e[:, 1])) / RAD, -30, 22); return O, G, H, P, J
def reach(secs, side, K, O=None, hang=.35):
    """K: [(starts, takes, where to, fingers, palm, curl, thumb)], the first is where it is at the beginning. In an arc, open widest at two thirds of the way, one course, and then it lies still; what hangs in the air goes a little with the breast (O: bear's angles)"""
    n = int((secs + .6) * FPS); t = np.arange(n) / FPS; V = np.tile(np.array([*K[0][2], *K[0][3], *K[0][4], K[0][5], K[0][6]], float), (n, 1)); was = V[0].copy()
    for q in K[1:]:
        now = np.array([*q[2], *q[3], *q[4], q[5], q[6]], float); d = now - was; u = (t - q[0]) / q[1]; far = np.linalg.norm(d[:3]); m = mj(np.clip(u, 0, 1) ** .85); V[:, :9] += d[:9] * m[:, None]; V[:, 2] += .10 * far * bell(u); V[:, 1] += .05 * far * bell(u)
        V[:, 9:] += d[9:] * mj((u - .35) / .65)[:, None]; V[:, 9] -= (.16 if far > 6 else .0) * bell(u / 1.2); was = now
    if O is not None: V[:, 0] += hang * (O[:, 21] - O[0, 21]); V[:, 2] += hang * .12 * (O[:, 20] - O[0, 20])
    V[:, 9:] = np.clip(V[:, 9:], 0, 1.1); return dict(side=side, to=[round(float(v), 2) for v in V[0, :3]], f=[round(float(v), 3) for v in V[0, 3:6]], n=[round(float(v), 3) for v in V[0, 6:9]], curl=round(float(V[0, 9]), 3), keys=[[round(i / FPS, 4)] + [round(float(v), 3) for v in V[i]] for i in range(n)])
