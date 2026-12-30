# gaits.py out FILE : how every fighting body jogs, thirty times a second, for port/gait.py to make different men of
# gaits.py in FILE  : what it made, written back as MM_Run_01 and so on
import unreal, json, sys, os
E = unreal.EditorAssetLibrary; log = lambda *a: unreal.log('541| ' + ' '.join(map(str, a))); mode, path = sys.argv[1:3]
[unreal.SystemLibrary.execute_console_command(None, c) for c in ('Editor.AsyncTextureCompilation 0', 'Editor.AsyncSkinnedAssetCompilation 0', 'Editor.AsyncStaticMeshCompilation 0')]
SRC = os.environ.get('GAITS_SRC', 'MF_Rifle_Jog_Fwd MF_Unarmed_Jog_Fwd').split(); P = '/Game/People'; KIND = ('soldier_', 'enemy_', 'undressed_', 'masked_', 'muffled_')
names = sorted(d for d in os.listdir(unreal.Paths.project_content_dir() + 'People') if d.startswith(KIND))
if mode == 'out':
    O = unreal.AnimPoseEvaluationOptions(); O.set_editor_property('evaluation_type', unreal.AnimDataEvalType.SOURCE); X = unreal.AnimPoseExtensions; W = unreal.AnimPoseSpaces.WORLD; out = {}
    for n in names:
        sk = next((x for x in (E.load_asset(a) for a in E.list_assets(f'{P}/{n}', False)) if isinstance(x, unreal.SkeletalMesh)), None); m = unreal.SkeletonModifier(); m.set_skeletal_mesh(sk); B = [str(b) for b in m.get_all_bone_names()]; up = [str(m.get_parent_name(b)) for b in B]; out[n] = dict(bones=B, up=[B.index(u) if u in B else -1 for u in up], runs={})
        for s in SRC:
            q = E.load_asset(f'{P}/{n}/Moves/{s}'); L = q.get_play_length(); N = int(L * 30 + .5); F = []
            for i in range(N + 1):
                p = X.get_anim_pose_at_time(q, min(i / 30, L - 1e-4), O); r = []
                for b in B: t = X.get_bone_pose(p, b, W); a, c = t.translation, t.rotation; r.append([round(v, 4) for v in (a.x, a.y, a.z, c.x, c.y, c.z, c.w)])
                F.append(r)
            out[n]['runs'][s] = dict(len=L, frames=F)
        log('runs out', n, len(B), 'bones', [round(v['len'], 3) for v in out[n]['runs'].values()])
    json.dump(out, open(path, 'w'))
else:
    D = json.load(open(path)); one = unreal.Vector(1, 1, 1)
    for n, rs in D.items():
        for k, f in rs.items():
            dst = f'{P}/{n}/Moves/{k}'; E.does_asset_exist(dst) and E.delete_asset(dst); q = E.duplicate_asset(f'{P}/{n}/Moves/{f["from"]}', dst); q.set_editor_property('enable_root_motion', False); q.set_editor_property('force_root_lock', False); c = q.controller; c.open_bracket('run', False); c.remove_all_bone_tracks(False); c.set_frame_rate(unreal.FrameRate(30, 1), False); c.set_number_of_frames(unreal.FrameNumber(f['n'] - 1), False)
            for b, (ps, qs) in f['tracks'].items(): c.add_bone_curve(b, False); c.set_bone_track_keys(b, [unreal.Vector(*v) for v in ps], [unreal.Quat(*v) for v in qs], [one] * len(qs), False)
            c.close_bracket(False); E.save_asset(dst, False)
        log('runs in', n, len(rs), 'length', round(q.get_play_length(), 2))
