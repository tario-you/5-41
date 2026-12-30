# (in the editor) bench_io.py out FILE : how the people of the works (or whoever is named after it) stand, for bench.py to set to work ; bench_io.py in FILE : what it made of it, as /Game/Look/Work/BODY_1 to _3 (Content/People stays as it is)
import unreal, json, sys, os
E = unreal.EditorAssetLibrary; log = lambda *a: unreal.log('541| ' + ' '.join(map(str, a))); mode, path = sys.argv[1:3]; P = '/Game/People'
[unreal.SystemLibrary.execute_console_command(None, c) for c in ('Editor.AsyncTextureCompilation 0', 'Editor.AsyncSkinnedAssetCompilation 0', 'Editor.AsyncStaticMeshCompilation 0')]
names = ['worker_Construction_Male_02', 'worker_Construction_Male_04', 'worker_Construction_Male_06', 'workwoman_Female_Adult_04', 'workwoman_Female_Adult_07', 'man_Wood_Male_01'] if len(sys.argv) < 4 else sys.argv[3:]
if mode == 'out':
    O = unreal.AnimPoseEvaluationOptions(); O.set_editor_property('evaluation_type', unreal.AnimDataEvalType.SOURCE); X = unreal.AnimPoseExtensions; W = unreal.AnimPoseSpaces.WORLD; out = {}
    for n in names:
        sk = next((x for x in (E.load_asset(a) for a in E.list_assets(f'{P}/{n}', False)) if isinstance(x, unreal.SkeletalMesh)), None); m = unreal.SkeletonModifier(); m.set_skeletal_mesh(sk); B = [str(b) for b in m.get_all_bone_names()]; up = [str(m.get_parent_name(b)) for b in B]; q = E.load_asset(f'{P}/{n}/Moves/MM_Idle'); p = X.get_anim_pose_at_time(q, .5, O); r = []
        for b in B: t = X.get_bone_pose(p, b, W); a, c = t.translation, t.rotation; r.append([round(v, 4) for v in (a.x, a.y, a.z, c.x, c.y, c.z, c.w)])
        out[n] = dict(bones=B, up=[B.index(u) if u in B else -1 for u in up], pose=r); log('stands', n, len(B), 'bones')
    json.dump(out, open(path, 'w'))
else:
    D = json.load(open(path)); one = unreal.Vector(1, 1, 1)
    for n, rs in D.items():
        for k, f in rs.items():
            dst = f'/Game/Look/Work/{n}_{k}'; E.does_asset_exist(dst) and E.delete_asset(dst); q = E.duplicate_asset(f'{P}/{n}/Moves/MM_Idle', dst); q.set_editor_property('enable_root_motion', False); q.set_editor_property('force_root_lock', False); c = q.controller; c.open_bracket('work', False); c.remove_all_bone_tracks(False); c.set_frame_rate(unreal.FrameRate(30, 1), False); c.set_number_of_frames(unreal.FrameNumber(f['n'] - 1), False)
            for b, (ps, qs) in f['tracks'].items(): c.add_bone_curve(b, False); c.set_bone_track_keys(b, [unreal.Vector(*v) for v in ps], [unreal.Quat(*v) for v in qs], [one] * len(qs), False)
            c.close_bracket(False); E.save_asset(dst, False)
        log('at work', n, len(rs), 'length', round(q.get_play_length(), 2))
