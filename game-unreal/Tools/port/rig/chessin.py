# the finished move as a moving-picture asset on our soldier: every joint, every picture, just as the solver left it
import json
J = json.load(open(BOX+'/chess.json')); SK_ = unreal.EditorAssetLibrary.load_asset('/Game/People/soldier_Military_Male_05/soldier_Military_Male_05_Skeleton'); path, name = '/Game/People/soldier_Military_Male_05/Moves', 'Chess_Move'
if unreal.EditorAssetLibrary.does_asset_exist(f'{path}/{name}'): unreal.EditorAssetLibrary.delete_asset(f'{path}/{name}')
f = unreal.AnimSequenceFactory(); f.set_editor_property('target_skeleton', SK_); q = unreal.AssetToolsHelpers.get_asset_tools().create_asset(name, path, unreal.AnimSequence, f); c = q.controller if hasattr(q, 'controller') else q.get_editor_property('controller')
c.open_bracket(unreal.Text('chess'), False); c.initialize_model() if hasattr(c, 'initialize_model') else None; c.set_frame_rate(unreal.FrameRate(30, 1), False); n = len(J['frames']); c.set_number_of_frames(unreal.FrameNumber(n-1), False); bad = 0
for i, b in enumerate(J['bones']):
    c.add_bone_curve(b, False); k = [fr[i] for fr in J['frames']]; ok = c.set_bone_track_keys(b, [unreal.Vector(*x[:3]) for x in k], [unreal.Quat(*x[3:7]) for x in k], [unreal.Vector(1, 1, 1)]*n, False); bad += not ok
c.close_bracket(False); unreal.EditorAssetLibrary.save_loaded_asset(q)
O = unreal.AnimPoseEvaluationOptions(); X_ = unreal.AnimPoseExtensions; worst = 0
for fr in (0, 45, 60, 100, 149):
    p_ = X_.get_anim_pose_at_time(q, fr/30, O)
    for b in ('Bip01-R-Hand', 'Bip01-R-Finger12', 'Bip01-Head', 'Bip01-L-Finger22'): t = X_.get_bone_pose(p_, b, unreal.AnimPoseSpaces.WORLD).translation; w = J['world'][str(fr)][b]; worst = max(worst, ((t.x-w[0])**2+(t.y-w[1])**2+(t.z-w[2])**2)**.5)
print('bones', len(J['bones']), 'refused', bad, 'length', q.get_play_length(), 'furthest from the solved place, cm', round(worst, 4))
