# the recorded man who only stands and breathes (Unreal's MM_Idle, already carried onto our soldiers): how every joint is turned, thirty times a second
import json
E = unreal.EditorAssetLibrary; q = None
for p in ('/Game/People/soldier_Military_Male_05/Moves/MM_Idle', '/Game/People/soldier_Military_Male_04/Moves/MM_Idle'):
    if E.does_asset_exist(p): q = E.load_asset(p); break
O = unreal.AnimPoseEvaluationOptions(); O.set_editor_property('evaluation_type', unreal.AnimDataEvalType.SOURCE); X_ = unreal.AnimPoseExtensions; L = q.get_play_length(); N = int(L*30+.5); A = []
for i in range(N+1):
    p_ = X_.get_anim_pose_at_time(q, min(i/30, L-1e-4), O); r = []
    for b in BN:
        if b.startswith('Pad'): continue
        t = X_.get_bone_pose(p_, b, unreal.AnimPoseSpaces.LOCAL); c = t.rotation; r.append([round(v, 6) for v in (c.x, c.y, c.z, c.w)])
    A.append(r)
json.dump(dict(bones=[b for b in BN if not b.startswith('Pad')], frames=A), open(BOX+'/idle.json', 'w')); print(p, L, len(A))
