# stand.py [check] NAME ... : puts everybody's feet back under their hips in the recorded movements (check: only says how far off they are)
# moves.py carried them over with the legs some ten degrees behind: hips 12 to 14 cm beside the feet, where the man they were recorded from has 3 to 5. Whoever stood leaned forward, and the six who aim leaned over like a fence (12-28, 3:16 PM, measured).
# So every frame takes the directions of thigh, shin and foot from the recorded man himself, at the same moment of the same movement. (One fixed turn read off MM_Idle, the first try, set the standing right and left the aiming at 16 of its 20 cm: the error is not the same in every stance.) Nothing above the hips is touched, so hands, rifles and seats stay where they were set; the hips go up or down by what the soles would otherwise leave the ground.
# After moves.py, once: a movement that has been done carries the mark 'Stands'. Not the runs, falls and the knee: gait.py, fall.py and kneel.py place those feet themselves.
import unreal, sys, math
[unreal.SystemLibrary.execute_console_command(None, c) for c in ('Editor.AsyncTextureCompilation 0', 'Editor.AsyncSkinnedAssetCompilation 0', 'Editor.AsyncStaticMeshCompilation 0')]
E, ML, X, P, MAN = unreal.EditorAssetLibrary, unreal.MathLibrary, unreal.AnimPoseExtensions, '/Game/People', '/Game/Characters/Mannequins'; log = lambda *a: unreal.log('541| ' + ' '.join(map(str, a))); W, L = unreal.AnimPoseSpaces.WORLD, unreal.AnimPoseSpaces.LOCAL
A = sys.argv[1:]; CHECK = 'check' in A; names = [a for a in A if a != 'check']
STAND = {'MM_Idle': 'Unarmed', 'MF_Rifle_Idle_ADS': 'Rifle', 'MF_Pistol_Idle_ADS': 'Pistol', 'MF_Rifle_Walk_Fwd': 'Rifle/Walk', 'MF_Unarmed_Walk_Fwd': 'Unarmed/Walk', 'MM_Rifle_Fire': 'Rifle', 'MM_Rifle_DryFire': 'Rifle', 'MM_Rifle_Reload': 'Rifle', 'MM_Pistol_Fire': 'Pistol', 'MM_Pistol_DryFire': 'Pistol', 'MM_HitReact_Front_Hvy_01': 'Rifle/HitReact', 'MM_HitReact_Front_Med_01': 'Rifle/HitReact', 'MM_HitReact_Back_Med_01': 'Rifle/HitReact'}
O = unreal.AnimPoseEvaluationOptions(); O.set_editor_property('evaluation_type', unreal.AnimDataEvalType.SOURCE)
def q(x): r = x.rotation; return (r.x, r.y, r.z, r.w)
def mul(a, b): ax, ay, az, aw = a; bx, by, bz, bw = b; return (aw*bx + ax*bw + ay*bz - az*by, aw*by - ax*bz + ay*bw + az*bx, aw*bz + ax*by - ay*bx + az*bw, aw*bw - ax*bx - ay*by - az*bz)   # a after b, as Unreal multiplies
inv = lambda a: (-a[0], -a[1], -a[2], a[3]); t3 = lambda x: (x.translation.x, x.translation.y, x.translation.z)
def rot(a, v): r = mul(mul(a, (*v, 0.)), inv(a)); return r[:3]
def nrm(v): n = math.sqrt(sum(c*c for c in v)); return tuple(c/n for c in v)
sub = lambda a, b: tuple(x - y for x, y in zip(a, b)); dot = lambda a, b: sum(x*y for x, y in zip(a, b)); cross = lambda a, b: (a[1]*b[2] - a[2]*b[1], a[2]*b[0] - a[0]*b[2], a[0]*b[1] - a[1]*b[0])
def between(a, b): a, b = nrm(a), nrm(b); c = cross(a, b); return nrm((*c, 1 + dot(a, b)))
deg = lambda a: math.degrees(2 * math.acos(min(1, abs(a[3]))))
def mesh(n): return next((x for x in (E.load_asset(a) for a in E.list_assets(f'{P}/{n}', False)) if isinstance(x, unreal.SkeletalMesh)), None)
msk = E.load_asset(f'{MAN}/Meshes/SKM_Manny_Simple'); mm = unreal.SkeletonModifier(); mm.set_skeletal_mesh(msk); MR = {x: q(mm.get_bone_transform(f'foot_{x}', True)) for x in 'lr'}; HIM, done = {}, 0
def him(k, N):   # the recorded man's legs in all N frames of this movement: which way each thigh and shin runs, how each foot is turned; and how far his hips are beside his feet
    if (k, N) not in HIM:
        s = E.load_asset(f'{MAN}/Anims/{STAND[k]}/{k}'); ln = s.get_play_length(); F = []; o = []
        for i in range(N):
            p = X.get_anim_pose_at_time(s, min(ln * i / max(1, N - 1), ln - 1e-4), O); g = {b: X.get_bone_pose(p, b, W) for b in ('pelvis', 'thigh_l', 'calf_l', 'foot_l', 'thigh_r', 'calf_r', 'foot_r')}; f = {}
            for x in 'lr': f[x + 'thigh'], f[x + 'calf'], f[x + 'foot'] = sub(t3(g['calf_' + x]), t3(g['thigh_' + x])), sub(t3(g['foot_' + x]), t3(g['calf_' + x])), q(g['foot_' + x])
            F.append(f); a, b, c = t3(g['pelvis']), t3(g['foot_l']), t3(g['foot_r']); o.append(math.hypot(a[0] - (b[0] + c[0]) / 2, a[1] - (b[1] + c[1]) / 2))
        HIM[k, N] = (F, ln, sum(o) / N)
    return HIM[k, N]
for n in names:
    sk = mesh(n); d = f'{P}/{n}/Moves'; idle = E.load_asset(f'{d}/MM_Idle') if E.does_asset_exist(f'{d}/MM_Idle') else None
    if not sk or not idle: log('stand', n, 'has no body or no MM_Idle'); continue
    m = unreal.SkeletonModifier(); m.set_skeletal_mesh(sk); B = {''.join(c for c in str(b) if c.isalnum()).lower()[5:]: str(b) for b in m.get_all_bone_names()}
    def off(s):   # how far the middle of his hips stands from the middle of his feet, for the log
        p = X.get_anim_pose_at_time(s, min(.5, s.get_play_length() * .5), O); a = [t3(X.get_bone_pose(p, B[k], W)) for k in ('pelvis', 'lfoot', 'rfoot')]; return math.hypot(a[0][0] - (a[1][0] + a[2][0]) / 2, a[0][1] - (a[1][1] + a[2][1]) / 2)
    if E.get_metadata_tag(idle, 'Stands'): log('stand', n, 'was done, off by %.0f cm' % off(idle)); done += 1; continue
    if CHECK: log('stand', n, 'hips beside feet %.0f cm' % off(idle)); done += 1; continue
    sole = min(t3(m.get_bone_transform(B[x + 'foot'], True))[2] for x in 'lr'); out = []   # how high his ankles are when he stands flat
    OR = {x: q(m.get_bone_transform(B[x + 'foot'], True)) for x in 'lr'}
    for k in STAND:
        dst = f'{d}/{k}'
        if not E.does_asset_exist(dst): continue
        s = E.load_asset(dst); N = unreal.AnimationLibrary.get_num_keys(s); ln = s.get_play_length(); his, hl, ho = him(k, N); keys = {b: ([], [], []) for b in ('pelvis', 'lthigh', 'rthigh', 'lcalf', 'rcalf', 'lfoot', 'rfoot')}; drop = []; beside = [0, 0]
        if abs(hl - ln) > .05: log('stand', n, k, 'is', ln, 's long and his', hl, ': left alone'); continue
        for i in range(N):
            p = X.get_anim_pose_at_time(s, min(ln * i / max(1, N - 1), ln - 1e-4), O); g = {b: X.get_bone_pose(p, B[b], W) for b in keys}; l = {b: X.get_bone_pose(p, B[b], L) for b in keys}; low = []
            for x in 'lr':
                th, ca, fo = x + 'thigh', x + 'calf', x + 'foot'; base = mul(q(g[th]), inv(q(l[th])))   # what the thigh hangs from
                Gt = mul(between(sub(t3(g[ca]), t3(g[th])), his[i][th]), q(g[th])); Gc = mul(between(sub(t3(g[fo]), t3(g[ca])), his[i][ca]), q(g[ca])); Gf = mul(mul(his[i][fo], inv(MR[x])), OR[x]); lq = {th: mul(inv(base), Gt), ca: mul(inv(Gt), Gc), fo: mul(inv(Gc), Gf)}
                knee = tuple(a + b for a, b in zip(t3(g[th]), rot(Gt, t3(l[ca])))); ank = tuple(a + b for a, b in zip(knee, rot(Gc, t3(l[fo])))); low.append((t3(g[fo])[2], ank[2], ank))
                for b in (th, ca, fo): keys[b][0].append(l[b].translation); keys[b][1].append(nrm(lq[b])); keys[b][2].append(l[b].scale3d)
            drop.append((min(a[0] for a in low), min(a[1] for a in low))); h = t3(g['pelvis']); A0, A1 = t3(g['lfoot']), t3(g['rfoot']); beside[0] += math.hypot(h[0] - (A0[0] + A1[0]) / 2, h[1] - (A0[1] + A1[1]) / 2) / N; beside[1] += math.hypot(h[0] - (low[0][2][0] + low[1][2][0]) / 2, h[1] - (low[0][2][1] + low[1][2][1]) / 2) / N; keys['pelvis'][0].append(l['pelvis'].translation); keys['pelvis'][1].append(q(l['pelvis'])); keys['pelvis'][2].append(l['pelvis'].scale3d); up_ = q(g['pelvis'])
            if i == 0: hang = mul(up_, inv(q(l['pelvis'])))   # the hips' own parent stands still
        lift = sole - sorted(b for _, b in drop)[len(drop) // 10]; v = rot(inv(hang), (0, 0, lift)); keys['pelvis'][0][:] = [unreal.Vector(a.x + v[0], a.y + v[1], a.z + v[2]) for a in keys['pelvis'][0]]
        c = s.controller; c.open_bracket('stand', False)
        for b, (ps, rs, ss) in keys.items():
            for i in range(1, len(rs)):
                if dot(rs[i], rs[i - 1]) < 0: rs[i] = tuple(-a for a in rs[i])
            c.set_bone_track_keys(B[b], ps, [unreal.Quat(*r) for r in rs], ss, False)
        c.close_bracket(False); E.set_metadata_tag(s, 'Stands', '1'); E.save_asset(dst, False); out.append('%s %.1f>%.1f, his %.1f; read back %.0f (ankles %.1f, were %.1f, flat %.1f)' % (k.replace('MF_', '').replace('MM_', ''), beside[0], beside[1], ho, off(s), sorted(b for _, b in drop)[len(drop) // 10] + lift, sorted(a for a, _ in drop)[len(drop) // 10], sole))
    log('stand', n, 'hips beside the feet, cm, before>after:', ', '.join(out)); done += 1
log('stood', done, 'of', len(names))
