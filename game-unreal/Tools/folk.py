# folk.py [body] [cloth] [make] [wear] [name ...] : everybody who has come to look (the rally, the concert, the gallows, the statue). Real people out of /Game/People, which is only read:
# their clothes in a picture a crowd can afford, a dye of each one's own, and what a crowd does, worked out of our own poses. Everything it makes is in /Game/Folk
# (12-28, 5:18 AM: they stood there as white plaster dummies)
import unreal, sys, json, math
[unreal.SystemLibrary.execute_console_command(None, c) for c in ('Editor.AsyncTextureCompilation 0', 'Editor.AsyncSkinnedAssetCompilation 0', 'Editor.AsyncStaticMeshCompilation 0')]
ROOT = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()); E = unreal.EditorAssetLibrary; MEL = unreal.MaterialEditingLibrary; T = unreal.AssetToolsHelpers.get_asset_tools(); P = '/Game/People'; O = '/Game/Folk'; log = lambda *a: unreal.log('541| ' + ' '.join(map(str, a)))
WHO = json.load(open(ROOT + 'Art/folk.json')); MODE = [a for a in sys.argv[1:] if a in ('body', 'cloth', 'make', 'wear')] or ['body', 'cloth', 'make', 'wear']; names = [a for a in sys.argv[1:] if a not in MODE] or list(WHO); POSES = json.load(open(ROOT + 'Content/Data/poses.json'))['poses']
JOINT = ['Pelvis', 'Spine2', 'Head', 'LUpperArm', 'LForearm', 'RUpperArm', 'RForearm', 'LThigh', 'LCalf', 'RThigh', 'RCalf', 'LHand', 'RHand', 'LFoot', 'RFoot']; OTHER = [0, 1, 2, 5, 6, 3, 4, 9, 10, 7, 8, 12, 11, 14, 13]
# ---- turning
def mul(a, b): ax, ay, az, aw = a; bx, by, bz, bw = b; return (aw * bx + ax * bw + ay * bz - az * by, aw * by - ax * bz + ay * bw + az * bx, aw * bz + ax * by - ay * bx + az * bw, aw * bw - ax * bx - ay * by - az * bz)
def inv(q): return (-q[0], -q[1], -q[2], q[3])
def unit(q): n = math.sqrt(sum(v * v for v in q)) or 1; return tuple(v / n for v in q)
def turn(q, v): x, y, z, _ = mul(mul(q, (*v, 0)), inv(q)); return (x, y, z)
def slerp(a, b, k):
    d = sum(x * y for x, y in zip(a, b)); b = b if d >= 0 else tuple(-v for v in b); return unit(tuple(x + (y - x) * k for x, y in zip(a, b)))   # (short ways only: near enough)
def norm(v): n = math.sqrt(sum(x * x for x in v)) or 1; return tuple(x / n for x in v)
def to(a, b):
    a, b = norm(a), norm(b); c = (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]); return unit((*c, 1 + sum(x * y for x, y in zip(a, b))))
def about(axis, r): s = math.sin(r / 2); return (axis[0] * s, axis[1] * s, axis[2] * s, math.cos(r / 2))
sub = lambda a, b: tuple(x - y for x, y in zip(a, b)); add = lambda a, b: tuple(x + y for x, y in zip(a, b))
# ---- what they do: per picture fifteen turns and where the hips are, in our axes (FFFigure.cpp, Turned)
def clip(name, flip=False):
    c = POSES[name]; out = []
    for r in c['frames']:
        q = [(-r[j * 4], -r[j * 4 + 2], -r[j * 4 + 1], r[j * 4 + 3]) for j in range(15)]; at = (r[68], r[70], r[69])
        if flip: q = [(q[OTHER[j]][0], -q[OTHER[j]][1], -q[OTHER[j]][2], q[OTHER[j]][3]) for j in range(15)]; at = (-at[0], at[1], at[2])
        out.append((q, at))
    return c['fps'], c['hip'], out
def leap(c, high, times):   # off the ground with it, now and then
    f, h, L = c; return f, h, [(q, (a[0], a[1], a[2] + high * max(0, math.sin(i / len(L) * 2 * math.pi * times)))) for i, (q, a) in enumerate(L)]
def both(c, d):   # the left arm of the one with the right arm of the other: both of them up
    f, h, L = c; M_ = d[2]; n = len(L); return f, h, [([M_[(i + 9) % n][0][j] if j in (3, 4, 11) else v for j, v in enumerate(q)], a) for i, (q, a) in enumerate(L)]
def nod(c):   # one slow nod, out of standing: the head first, a little of the back with it (we look along +y with the head up +z: less than nought about x is down)
    f, h, L = c; q0, a0 = L[0]; out = []
    for i in range(17): k = max(0, math.sin(min(1, i / 14) * math.pi)) ** 1.3; q = list(q0); q[2] = mul(about((1, 0, 0), -.62 * k), q[2]); q[1] = mul(about((1, 0, 0), -.13 * k), q[1]); out.append((q, a0))
    return 12, h, out
HANG = lambda g: ((g * .082, -.004, -.24), (g * .052, .034, -.215), (g * .012, .13, -1))   # an arm that hangs, piece by piece; g: 1 on their left
def arm(q, s, up, fore, k=1):   # that arm pointed somewhere else: upper arm, forearm and the hand along with it
    g = -1 if s else 1; a, b, c = HANG(g); u, f = (up[0] * g, up[1], up[2]), (fore[0] * g, fore[1], fore[2]); j = 3 + s * 2; q[j] = slerp(q[j], to(a, u), k); q[j + 1] = slerp(q[j + 1], to(b, f), k); q[11 + s] = slerp(q[11 + s], to(c, f), k); return q
def torch(c):   # holding a light up, in their left hand, and the arm gets tired
    f, h, L = c; n = len(L); return f, h, [(arm(list(q), 0, (.35, .45, .55 + .05 * math.sin(i / n * 2 * math.pi)), (.05 + .06 * math.sin(i / n * 4 * math.pi), .15, 1)), a) for i, (q, a) in enumerate(L)]
def wrist(c):   # what time is it
    f, h, L = c; q0, a0 = L[0]; out = []
    for i in range(37): k = min(1, i / 9) * min(1, (36 - i) / 9); k = k * k * (3 - 2 * k); q = arm(list(q0), 0, (.25, .45, -.85), (-.70, .60, .28), k); q[2] = mul(about((1, 0, 0), -.50 * k), q[2]); out.append((q, a0))
    return 12, h, out
DOES = dict(Stand=clip('idle0'), StandB=clip('idle0', True), Wait=clip('queue'), Cheer=clip('cheer'), CheerB=clip('cheer', True), Leap=leap(clip('cheer'), .11, 6), LeapB=leap(both(clip('cheer'), clip('cheer', True)), .13, 5), Point=clip('point0'), Nod=nod(clip('idle0')), Wrist=wrist(clip('idle0')), Torch=torch(clip('idle0'))); ONCE = ('Nod', 'Wrist')
def even(c, once):   # fifteen a second: the one they are copied from has thirty, and the engine only takes what divides it
    f, h, L = c; n = len(L); long = (n - 1 if once else n) / f; N = round(long * 15); out = []
    for i in range(N + 1):
        t = i / N * (n - 1 if once else n); a = int(t); k = t - a; (q0, a0), (q1, a1) = (L[min(a + d, n - 1)] if once else L[(a + d) % n] for d in (0, 1)); out.append(([slerp(x, y, k) for x, y in zip(q0, q1)], tuple(x + (y - x) * k for x, y in zip(a0, a1))))
    return h, out
def body(n):
    sk = E.load_asset(f'{P}/{n}/{n}'); m = unreal.SkeletonModifier(); m.set_skeletal_mesh(sk); B = [str(b) for b in m.get_all_bone_names()]; up = [str(m.get_parent_name(b)) for b in B]; up = [B.index(u) if u in B else -1 for u in up]
    key = {''.join(c for c in b.replace('Bip01', '') if c.isalnum()): i for i, b in enumerate(B)}; G = [m.get_bone_transform(b, True) for b in B]; R = [(t.rotation.x, t.rotation.y, t.rotation.z, t.rotation.w) for t in G]; X = [(t.translation.x, t.translation.y, t.translation.z) for t in G]; big = max(abs(t.scale3d.x - 1) for t in G)
    J = {key[k]: j for j, k in enumerate(JOINT) if k in key}; s1, s2 = key.get('Spine'), key.get('Spine1'); hip = X[key['Pelvis']][2]
    # the scans were taken with their arms held out, and the poses were made for arms that hang
    lay = [(0, 0, 0, 1)] * 15
    for s, side in enumerate('LR'):
        sh, el, wr, fi = (X[key[side + k]] for k in ('UpperArm', 'Forearm', 'Hand', 'Finger2')); g = 1 if sh[0] > 0 else -1; qu = to(sub(el, sh), (g * .082, -.004, -.24)); qf = mul(to(turn(qu, sub(wr, el)), (g * .052, .034, -.215)), qu); lay[3 + s * 2] = qu; lay[4 + s * 2] = qf; lay[11 + s] = mul(to(turn(qf, sub(fi, wr)), (g * .012, .13, -1)), qf)
    loc = [sub(X[i], X[up[i]]) if up[i] >= 0 else X[i] for i in range(len(B))]; loc = [turn(inv(R[up[i]]), v) if up[i] >= 0 else v for i, v in enumerate(loc)]
    out = {}
    for name, c0 in DOES.items():
        h, frames = even(c0, name in ONCE)
        rots = [[] for _ in B]; poss = [[] for _ in B]
        for q, at in frames:
            D = [None] * len(B)
            for i in range(len(B)):
                j = J.get(i); D[i] = unit(mul(q[j], lay[j])) if j is not None else slerp(q[0], q[1], .33) if i == s1 else slerp(q[0], q[1], .66) if i == s2 else D[up[i]] if up[i] >= 0 else (0, 0, 0, 1)
                mine = mul(D[i], R[i]); r = unit(mul(inv(mul(D[up[i]], R[up[i]])), mine)) if up[i] >= 0 else mine
                if rots[i] and sum(a * b for a, b in zip(rots[i][-1], r)) < 0: r = tuple(-v for v in r)
                rots[i].append(r); v = loc[i]
                if j == 0: move = tuple((a - b) * hip / max(.1, h) for a, b in zip(at, (0, 0, h))); v = add(v, turn(inv(R[up[i]]), move) if up[i] >= 0 else move)
                poss[i].append(v)
        dst = f'{O}/{n}/{name}'; E.does_asset_exist(dst) and E.delete_asset(dst); s = E.duplicate_asset(f'{P}/{n}/Moves/MM_Idle', dst); s.set_editor_property('enable_root_motion', False); s.set_editor_property('force_root_lock', False); c = s.controller; one = unreal.Vector(1, 1, 1)
        c.open_bracket('folk', False); c.remove_all_bone_tracks(False); c.set_frame_rate(unreal.FrameRate(15, 1), False); c.set_number_of_frames(unreal.FrameNumber(len(frames) - 1), False)
        for i, b in enumerate(B): c.add_bone_curve(b, False); c.set_bone_track_keys(b, [unreal.Vector(*v) for v in poss[i]], [unreal.Quat(*v) for v in rots[i]], [one] * len(frames), False)
        c.close_bracket(False); E.save_asset(dst, False); out[name] = round(s.get_play_length(), 2)
    return len(B), len(J), round(big, 3), out
# ---- what they wear
DYE = """float up=smoothstep(90,97,Z); float R2=frac(R*7.13+.37); float fq=lerp(frac(R2*17.3),frac(R*17.3),step(.5,up)), fk=lerp(frac(R2*41.9),frac(R*41.9),up);
float3 dye=fq<.15?float3(.034,.038,.050):fq<.29?float3(.098,.066,.040):fq<.42?float3(.056,.066,.046):fq<.54?float3(.115,.104,.088):fq<.63?float3(.084,.027,.023):fq<.75?float3(.036,.052,.088):fq<.85?float3(.145,.112,.070):fq<.91?float3(.27,.24,.185):fq<.95?float3(.11,.145,.19):float3(.018,.018,.019);
own=lerp(own,dye*clamp(l/max(Mean,.012),.30,2.4),(1-smoothstep(.26,.48,l))*Dyed*step(.18,frac(R*29.1))); own*=lerp(.72,1.18,fk);
"""
SKIN = "s*=lerp(float3(.64,.56,.50),float3(1.08,1.06,1.04),sqrt(frac(R*23.3)));\n"   # nobody has quite the same
def cloth():
    d = f'{O}/M_Folk'; E.does_asset_exist(d) and E.delete_asset(d); m = E.duplicate_asset(f'{P}/Mat/M_Body', d); x = MEL.get_material_property_input_node(m, unreal.MaterialProperty.MP_BASE_COLOR); code = x.get_editor_property('code'); mark = 'float3 wool=Wool*'; assert code.count(mark) == 1, code[:200]
    more = list(x.get_editor_property('inputs')); a = {}
    for k, v in (('Mean', .08), ('Dyed', .85)):
        q = MEL.create_material_expression(m, unreal.MaterialExpressionScalarParameter, -900, -300 - 90 * len(a)); q.set_editor_property('parameter_name', k); q.set_editor_property('default_value', v); a[k] = q; i = unreal.CustomInput(); i.set_editor_property('input_name', k); more.append(i)
    x.set_editor_property('inputs', more); face = 'float3 o=lerp(lerp(C*'; assert code.count(face) == 1; x.set_editor_property('code', code.replace(mark, DYE + mark).replace(face, SKIN + face)); [MEL.connect_material_expressions(q, '', x, k) for k, q in a.items()]
    MEL.set_material_usage(m, unreal.MaterialUsage.MATUSAGE_INSTANCED_SKINNED_MESH); MEL.recompile_material(m); E.save_asset(d, False); log('cloth', d, 'inputs', len(more)); return m
def small(n, which, size):
    d = f'{O}/Tex/T_{n}_{which}'
    if not E.does_asset_exist(d): t = E.duplicate_asset(f'{P}/Tex/T_{n}_{which}', d); t.set_editor_property('max_texture_size', size); E.save_asset(d, False)
    return E.load_asset(d)
def wear(n, m):
    c, k, b = small(n, 'colour', 2048), small(n, 'mask', 1024), small(n, 'normal', 1024); did = []
    for kind, up in (('body', m), ('hair', E.load_asset(f'{P}/Mat/M_Hair'))):
        if not E.does_asset_exist(f'{P}/Mat/MI_{n}_{kind}'): continue
        d = f'{O}/{n}/MI_{kind}'; E.does_asset_exist(d) and E.delete_asset(d); i = E.duplicate_asset(f'{P}/Mat/MI_{n}_{kind}', d); MEL.set_material_instance_parent(i, up); MEL.set_material_instance_texture_parameter_value(i, 'Colour', c)
        if kind == 'body': MEL.set_material_instance_texture_parameter_value(i, 'Mask', k); MEL.set_material_instance_texture_parameter_value(i, 'Normal', b); MEL.set_material_instance_scalar_parameter_value(i, 'Mean', WHO[n])
        MEL.update_material_instance(i); E.save_asset(d, False); did.append(kind)
    return did
import time, traceback
# the engine moves a crowd only when the body says it may be one of many, and /Game/People is not ours to change: a copy, with that said. (Without it they stood with their arms held out: 12-28, 6:12 AM)
if 'body' in MODE:
    SUB = unreal.get_editor_subsystem(unreal.SkeletalMeshEditorSubsystem)
    for n in names:
        t = time.time(); d = f'{O}/{n}/Body'; E.does_asset_exist(d) and E.delete_asset(d); m = E.duplicate_asset(f'{P}/{n}/{n}', d); did = []
        for i in range(SUB.get_lod_count(m)): b = SUB.get_lod_build_settings(m, i); b.set_editor_property('optimize_for_instancing', True); SUB.set_lod_build_settings(m, i, b); did.append(SUB.get_lod_build_settings(m, i).get_editor_property('optimize_for_instancing'))
        E.save_asset(d, False); log('body', n, 'one of many', did, f'{time.time() - t:.0f} s'); unreal.SystemLibrary.collect_garbage()
# cloth draws, so it needs the graphics chip (no -nullrhi); make, the long part, does not. wear wants both done
if 'cloth' in MODE: cloth()
for n in names if 'make' in MODE else []:
    t = time.time(); slots = [str(x.get_editor_property('material_slot_name')) for x in E.load_asset(f'{P}/{n}/{n}').get_editor_property('materials')]
    try: small(n, 'colour', 2048), small(n, 'mask', 1024), small(n, 'normal', 1024); log('folk', n, 'slots', slots, 'bones, joints, scale, moves', *body(n), f'{time.time() - t:.0f} s')
    except Exception: log('BROKE', n, traceback.format_exc().replace('\n', ' / ')[-700:]); break
    unreal.SystemLibrary.collect_garbage()
if 'wear' in MODE:
    unreal.AssetRegistryHelpers.get_asset_registry().scan_paths_synchronous([O], True)
    if E.does_asset_exist(f'{O}/M_Folk'): M = E.load_asset(f'{O}/M_Folk'); log('wears', {n: len(wear(n, M)) for n in names if E.does_asset_exist(f'{O}/Tex/T_{n}_normal')})
    else: log('no cloth yet')
have = [n for n in WHO if all(E.does_asset_exist(f'{O}/{n}/{k}') for k in (*DOES, 'MI_body', 'Body'))]; log('folk ready', len(have), 'of', len(WHO))
if len(have) == len(WHO) and not E.does_asset_exist(f'{O}/Ready'): E.duplicate_asset(f'{O}/{have[-1]}/MI_body', f'{O}/Ready'); E.save_asset(f'{O}/Ready', False)   # the game goes by this one: without it the crowd is the old plaster
