# grips.py [body ...] : the left hand of every man with a rifle, on his rifle. The runs, walks and aims came with a gun twice as thick in them: under a wooden stock that hand was wide open and a hand's width off (12-28).
# The rifle stays where his right hand has it (FFHerd's Palm and FFFigure's HoldAt read it off the two first knuckles); the left first knuckle goes under the wood on that same line, so both read the same rifle afterwards. Again and again gives the same.
import unreal, math, os, sys
E = unreal.EditorAssetLibrary; X = unreal.AnimPoseExtensions; WO, LO = unreal.AnimPoseSpaces.WORLD, unreal.AnimPoseSpaces.LOCAL; log = lambda *a: unreal.log('541| ' + ' '.join(map(str, a)))
[unreal.SystemLibrary.execute_console_command(None, c) for c in ('Editor.AsyncTextureCompilation 0', 'Editor.AsyncSkinnedAssetCompilation 0', 'Editor.AsyncStaticMeshCompilation 0')]
P = '/Game/People'; KIND = ('soldier_', 'enemy_', 'masked_', 'muffled_', 'undressed_'); want = [a for a in sys.argv[1:] if not a.startswith('-')]; names = want or sorted(d for d in os.listdir(unreal.Paths.project_content_dir() + 'People') if d.startswith(KIND))
JOG = 'MF_Rifle_Jog_Fwd'; ADS = 'MF_Rifle_Idle_ADS'; MOVES = [(JOG, JOG), (ADS, ADS), ('MF_Rifle_Walk_Fwd', JOG)] + [(f'MM_Run_0{i}', JOG) for i in range(1, 8)] + [('MM_Rifle_Fire', ADS), ('MM_Rifle_DryFire', ADS)]
CURL, AT, BEND = .86, (9., 17.), (1.05, 1.45, .85)   # how far closed; where along the wood, in centimetres before the middle of the rifle; and each joint's share
add = lambda a, b: (a[0] + b[0], a[1] + b[1], a[2] + b[2]); sub = lambda a, b: (a[0] - b[0], a[1] - b[1], a[2] - b[2]); mulf = lambda a, k: (a[0] * k, a[1] * k, a[2] * k); dot = lambda a, b: a[0] * b[0] + a[1] * b[1] + a[2] * b[2]; cross = lambda a, b: (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]); size = lambda a: math.sqrt(dot(a, a))
def nrm(a): return mulf(a, 1 / max(size(a), 1e-9))
def qm(a, b): return (a[3] * b[0] + a[0] * b[3] + a[1] * b[2] - a[2] * b[1], a[3] * b[1] - a[0] * b[2] + a[1] * b[3] + a[2] * b[0], a[3] * b[2] + a[0] * b[1] - a[1] * b[0] + a[2] * b[3], a[3] * b[3] - a[0] * b[0] - a[1] * b[1] - a[2] * b[2])
def qi(q): return (-q[0], -q[1], -q[2], q[3])
def qn(q): l = math.sqrt(sum(v * v for v in q)); return tuple(v / l for v in q)
def qr(q, v): u = q[:3]; t = mulf(cross(u, v), 2); return add(add(v, mulf(t, q[3])), cross(u, t))
def ax(a, v): s = math.sin(a / 2); return (v[0] * s, v[1] * s, v[2] * s, math.cos(a / 2))
def arc(a, b): c = cross(a, b); return qn((*c, 1 + dot(a, b)))
def frame(x, y): x = nrm(x); y = nrm(sub(y, mulf(x, dot(x, y)))); return x, y, cross(x, y)   # three edges of a box, the first as given
def turn(f, g):   # the turn that takes box f to box g
    m = [[sum(g[k][i] * f[k][j] for k in range(3)) for j in range(3)] for i in range(3)]; t = m[0][0] + m[1][1] + m[2][2]
    if t > 0: s = math.sqrt(t + 1) * 2; q = ((m[2][1] - m[1][2]) / s, (m[0][2] - m[2][0]) / s, (m[1][0] - m[0][1]) / s, s / 4)
    else:
        i = max(range(3), key=lambda k: m[k][k]); j, k = (i + 1) % 3, (i + 2) % 3; s = math.sqrt(max(1e-9, 1 + m[i][i] - m[j][j] - m[k][k])) * 2; q = [0, 0, 0, (m[k][j] - m[j][k]) / s]; q[i] = s / 4; q[j] = (m[j][i] + m[i][j]) / s; q[k] = (m[k][i] + m[i][k]) / s
    return qn(tuple(q))
BOX = ((1, 0, 0), (0, 1, 0), (0, 0, 1)); UP = (0, 0, 1)
def along(x): x = nrm(x); y = nrm(cross(UP, x)); return turn(BOX, (x, y, cross(x, y)))   # as MakeFromXZ: forwards as given, the top as near to upwards as it goes
def tr(t): a, c = t.translation, t.rotation; return (a.x, a.y, a.z), (c.x, c.y, c.z, c.w)
O = unreal.AnimPoseEvaluationOptions(); O.set_editor_property('evaluation_type', unreal.AnimDataEvalType.SOURCE)
def held(ps, B, high):   # where the rifle sits in the right hand, exactly as the game works it out
    at, tot, q0 = (0, 0, 0), (0, 0, 0, 0), None
    for p in ps:
        a, b, (hp, hq) = tr(X.get_bone_pose(p, B['rfinger1'], WO))[0], tr(X.get_bone_pose(p, B['lfinger1'], WO))[0], tr(X.get_bone_pose(p, B['rhand'], WO)); q = along(sub(b, a)); g = add(a, qr(q, (29.5, 0, high))); k = qm(qi(hq), q); q0 = q0 or k
        if sum(u * v for u, v in zip(k, q0)) < 0: k = tuple(-v for v in k)
        at = add(at, mulf(qr(qi(hq), sub(g, hp)), 1 / len(ps))); tot = tuple(u + v for u, v in zip(tot, k))
    return at, qn(tot)
def eight(q): L = q.get_play_length(); return [X.get_anim_pose_at_time(q, L * i / 8, O) for i in range(8)]
for n in names:
    sk = next((x for x in (E.load_asset(a) for a in E.list_assets(f'{P}/{n}', False)) if isinstance(x, unreal.SkeletalMesh)), None)
    if not sk: log('NO BODY', n); continue
    m = unreal.SkeletonModifier(); m.set_skeletal_mesh(sk); B = {''.join(c for c in str(b) if c.isalnum()).lower().replace('bip01', '', 1): str(b) for b in m.get_all_bone_names()}; ref = lambda b: tr(m.get_bone_transform(B[b], True)); up = lambda b: str(m.get_parent_name(B[b]))
    (RU, _), (RF, QF0), (RH, QH0) = ref('lupperarm'), ref('lforearm'), ref('lhand'); K = [ref(f'lfinger{i}')[0] for i in (1, 2, 3, 4)]; mid = mulf(add(add(K[0], K[1]), add(K[2], K[3])), .25); F0 = nrm(sub(mid, RH)); N0 = nrm(cross(F0, sub(K[3], K[0]))); A0 = cross(F0, N0); la, lb = size(sub(RF, RU)), size(sub(RH, RF)); knuckle = sub(K[0], RH)
    shut = {}   # every joint of the hand, closed round something as thick as a stock
    for f in range(5):
        for j, t in enumerate(('', '1', '2')):
            b = f'lfinger{f}{t}'; pq = tr(m.get_bone_transform(up(b), True))[1]; lp, lq = tr(m.get_bone_transform(B[b], False)); q = ax(CURL * BEND[j], A0) if f else ax(CURL * .55, A0) if j else ax(CURL * .75, mulf(F0, -1)); shut[b] = (lp, qn(qm(qm(qm(qi(pq), q), pq), lq)))
    hold = {}; said = []
    for mv, by in MOVES:
        q = E.load_asset(f'{P}/{n}/Moves/{mv}') if E.does_asset_exist(f'{P}/{n}/Moves/{mv}') else None
        if not q: continue
        if by not in hold: r = E.load_asset(f'{P}/{n}/Moves/{by}'); ps = eight(r); hold[by] = held(ps, B, .5); hp, hq = tr(X.get_bone_pose(ps[0], B['rhand'], WO)); gp, gq = add(hp, qr(hq, hold[by][0])), qm(hq, hold[by][1]); was = qr(qi(gq), sub(tr(X.get_bone_pose(ps[0], B['lfinger1'], WO))[0], gp))[0]; hold[by] += (min(max(was, AT[0]), AT[1]),)
        kp, kq, x0 = hold[by]; N = unreal.AnimationLibrary.get_num_keys(q); L = q.get_play_length(); T = {b: [] for b in ('lupperarm', 'lforearm', 'lhand')}; far = 0; bent = 0
        for i in range(N):
            p = X.get_anim_pose_at_time(q, min(L * i / max(1, N - 1), L - 1e-4), O); hp, hq = tr(X.get_bone_pose(p, B['rhand'], WO)); gp, gq = add(hp, qr(hq, kp)), qn(qm(hq, kq)); C, cq = tr(X.get_bone_pose(p, up('lupperarm'), WO)); (S, uq), (F, fq), (H, wq) = (tr(X.get_bone_pose(p, B[b], WO)) for b in ('lupperarm', 'lforearm', 'lhand'))
            D = turn(frame(F0, N0), frame(qr(gq, (.62, .77, .10)), qr(gq, (0, .12, 1)))); W = sub(add(gp, qr(gq, (x0, 0, -.5))), qr(D, knuckle)); d = sub(W, S); l = size(d); most = (la + lb) * .985; far = max(far, l - most); l = min(max(l, abs(la - lb) + .5), most); d = nrm(d); W = add(S, mulf(d, l)); pole = sub(F, mulf(add(S, H), .5)); pole = add(pole, (0, 0, -4)); pole = nrm(sub(pole, mulf(d, dot(pole, d)))); co = min(max((la * la + l * l - lb * lb) / (2 * la * l), -1), 1); el = add(add(S, mulf(d, la * co)), mulf(pole, la * math.sqrt(1 - co * co)))
            a1 = arc(nrm(sub(F, S)), nrm(sub(el, S))); nu = qn(qm(a1, uq)); dn = nrm(sub(W, el)); nf = qn(qm(arc(nrm(qr(a1, sub(H, F))), dn), qm(a1, fq))); nh = qn(qm(D, QH0)); easy = qm(qm(nf, qi(QF0)), QH0); e = qm(nh, qi(easy)); e = e if e[3] >= 0 else tuple(-v for v in e); tw = 2 * math.atan2(dot(e[:3], dn), e[3]); tw = (tw + math.pi) % (2 * math.pi) - math.pi; bent = max(bent, abs(tw)); nf = qn(qm(ax(tw * .6, dn), nf))   # a wrist only turns so far: the forearm does the rest
            T['lupperarm'].append((qr(qi(cq), sub(S, C)), qm(qi(cq), nu))); T['lforearm'].append((qr(qi(nu), sub(el, S)), qm(qi(nu), nf))); T['lhand'].append((qr(qi(nf), sub(W, el)), qm(qi(nf), nh)))
        c = q.controller; c.open_bracket('grip', False); one = [unreal.Vector(1, 1, 1)] * N
        for b, ks in list(T.items()) + [(b, [k] * N) for b, k in shut.items()]:
            out = []; last = None
            for a, r in ks: r = tuple(-v for v in r) if last and sum(u * v for u, v in zip(r, last)) < 0 else r; last = r; out.append((unreal.Vector(*a), unreal.Quat(*r)))
            c.add_bone_curve(B[b], False); ok = c.set_bone_track_keys(B[b], [a for a, _ in out], [r for _, r in out], one, False)
        c.close_bracket(False); E.save_asset(f'{P}/{n}/Moves/{mv}', False); said.append(f'{mv}:{N}' + (f' short {far:.1f}' if far > 0 else '') + (f' wrist {math.degrees(bent):.0f}' if bent > 1.7 else ''))
    r = E.load_asset(f'{P}/{n}/Moves/{JOG}'); a, b = hold[JOG][:2]; a2, b2 = held(eight(r), B, .5); log('grips', n, 'hand at', round(hold[JOG][2], 1), 'and', round(hold[ADS][2], 1) if ADS in hold else '-', '| the game will put the rifle', round(size(sub(a2, a)), 2), 'cm and', round(math.degrees(2 * math.acos(min(1, abs(sum(u * v for u, v in zip(b, b2)))))), 2), 'degrees from where it was |', ', '.join(said))
log('the hands are on')
