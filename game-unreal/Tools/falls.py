# falls.py out FILE : every body's recorded falls, thirty times a second, for port/fall.py to finish
# falls.py in FILE  : the finished ones, written back as MM_Fall_01 and so on
# falls.py check - LIST.txt : hip and head height, standing > lying, read back out of the finished files
# falls.py out FILE LIST.txt : only the bodies named in LIST.txt, in that order. Whoever has no MM_Fall is lowered stiff as a board (FFFigure::Sync): run this for every new body (12-28, 9 PM: forty in plain clothes had none and stayed standing)
import unreal, json, sys, os
E = unreal.EditorAssetLibrary; log = lambda *a: unreal.log('541| ' + ' '.join(map(str, a))); mode, path = sys.argv[1:3]
[unreal.SystemLibrary.execute_console_command(None, c) for c in ('Editor.AsyncTextureCompilation 0', 'Editor.AsyncSkinnedAssetCompilation 0', 'Editor.AsyncStaticMeshCompilation 0')]
SRC = ['MM_Death_Back_01', 'MM_Death_Front_01', 'MM_Death_Front_02', 'MM_Death_Front_03', 'MM_Death_Left_01', 'MM_Death_Right_01']; P = '/Game/People'
names = sorted(d for d in os.listdir(unreal.Paths.project_content_dir() + 'People') if d.count('_') >= 3)
if len(sys.argv) > 3: names = open(sys.argv[3]).read().split()
if mode == 'out':
    O = unreal.AnimPoseEvaluationOptions(); O.set_editor_property('evaluation_type', unreal.AnimDataEvalType.SOURCE); X = unreal.AnimPoseExtensions; W = unreal.AnimPoseSpaces.WORLD; out = {}
    for n in names:
        sk = next((x for x in (E.load_asset(a) for a in E.list_assets(f'{P}/{n}', False)) if isinstance(x, unreal.SkeletalMesh)), None); m = unreal.SkeletonModifier(); m.set_skeletal_mesh(sk); B = [str(b) for b in m.get_all_bone_names()]; up = [str(m.get_parent_name(b)) for b in B]; out[n] = dict(bones=B, up=[B.index(u) if u in B else -1 for u in up], falls={})
        for s in SRC:
            q = E.load_asset(f'{P}/{n}/Moves/{s}'); N = int(q.get_play_length() * 30 + .5); F = []
            for i in range(N + 1):
                p = X.get_anim_pose_at_time(q, min(i / 30, q.get_play_length() - 1e-4), O); r = []
                for b in B: t = X.get_bone_pose(p, b, W); a, c = t.translation, t.rotation; r.append([round(v, 4) for v in (a.x, a.y, a.z, c.x, c.y, c.z, c.w)])
                F.append(r)
            out[n]['falls'][s] = F
        log('falls out', n, len(B), 'bones')
    json.dump(out, open(path, 'w'))
elif mode == 'check':
    O = unreal.AnimPoseEvaluationOptions(); O.set_editor_property('evaluation_type', unreal.AnimDataEvalType.SOURCE); X = unreal.AnimPoseExtensions; W = unreal.AnimPoseSpaces.WORLD; bad = 0
    for n in names:
        r = []
        for k in range(1, 9):
            q = E.load_asset(f'{P}/{n}/Moves/MM_Fall_{k:02d}')
            if not q: r.append('MISSING'); bad += 1; continue
            z = []
            for t in (0, q.get_play_length() - 1e-4):
                p = X.get_anim_pose_at_time(q, t, O); B = [str(b) for b in X.get_bone_names(p)]; z += [X.get_bone_pose(p, next(b for b in B if b.replace('_', ' ').replace('-', ' ').endswith(e)), W).translation.z for e in ('Pelvis', ' Head')]
            ok = z[0] > 60 and z[2] < 35 and z[3] < 60; bad += not ok; r.append(f'{z[0]:.0f}/{z[1]:.0f}>{z[2]:.0f}/{z[3]:.0f}' + ('' if ok else ' BAD'))
        log('falls check', n, *r)
    log('falls check done', len(names), 'bodies,', bad, 'bad')
else:
    D = json.load(open(path)); one = unreal.Vector(1, 1, 1)
    for n, fs in D.items():
        for k, f in fs.items():
            dst = f'{P}/{n}/Moves/{k}'; E.does_asset_exist(dst) and E.delete_asset(dst); q = E.duplicate_asset(f'{P}/{n}/Moves/{f["from"]}', dst); q.set_editor_property('enable_root_motion', False); q.set_editor_property('force_root_lock', False); c = q.controller; c.open_bracket('fall', False); c.remove_all_bone_tracks(False); c.set_frame_rate(unreal.FrameRate(30, 1), False); c.set_number_of_frames(unreal.FrameNumber(f['n'] - 1), False)
            for b, (ps, rs) in f['tracks'].items(): c.add_bone_curve(b, False); c.set_bone_track_keys(b, [unreal.Vector(*v) for v in ps], [unreal.Quat(*v) for v in rs], [one] * len(rs), False)
            c.close_bracket(False); E.save_asset(dst, False)
        log('falls in', n, len(fs), 'length', round(q.get_play_length(), 2))
