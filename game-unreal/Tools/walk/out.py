# out.py OUT.json BODY : Unreal's own recorded walks and rests on one of our bodies, every bone, thirty times a second (cm, x y z then the turn x y z w, in the room)
# LIGHT=2 Tools/ue.sh NAME walk/out.py OUT.json BODY . It goes through the retargeter that Tools/moves.py made (Content/People/Rig) and saves nothing into the project.
import unreal, json, sys
out, who = sys.argv[1:3]; E = unreal.EditorAssetLibrary; T = unreal.AssetToolsHelpers.get_asset_tools(); X = unreal.AnimPoseExtensions; log = lambda *a: unreal.log('541| ' + ' '.join(map(str, a)))
[unreal.SystemLibrary.execute_console_command(None, c) for c in ('Editor.AsyncTextureCompilation 0', 'Editor.AsyncSkinnedAssetCompilation 0', 'Editor.AsyncStaticMeshCompilation 0')]
FROM = '/Users/Shared/Epic Games/UE_5.9/Templates/TemplateResources/High/Characters/Content/Mannequins/Anims'; MAN = '/Game/Characters/Mannequins'
want = [f'{MAN}/Anims/Unarmed/Walk/MF_Unarmed_Walk_{d}' for d in 'Fwd Fwd_Left Fwd_Right Left Right Bwd Bwd_Left Bwd_Right'.split()] + [f'{MAN}/Anims/Unarmed/MM_Idle']
have = [a for a in want if E.does_asset_exist(a)]; log('here', len(have), 'of', len(want), [a.rsplit('/', 1)[1] for a in want if a not in have])
sk = next(x for x in (E.load_asset(a) for a in E.list_assets(f'/Game/People/{who}', False)) if isinstance(x, unreal.SkeletalMesh)); man = E.load_asset(f'{MAN}/Meshes/SKM_Manny_Simple'); rt = E.load_asset(f'/Game/People/Rig/RTG_{who}')
i = unreal.IKRetargetBatchOperationInputs()
for k, v in dict(assets_to_retarget=[E.find_asset_data(a) for a in have], source_mesh=man, target_mesh=sk, ik_retarget_asset=rt, target_path='/Game/Developers/Walk541', include_referenced_assets=False, overwrite_existing_files=True, retain_additive_flags=False).items(): i.set_editor_property(k, v)
try: made = unreal.IKRetargetBatchOperation.run_batch_retarget(i)
except Exception as e: log('the retargeter says', e); made = [E.find_asset_data(f'/Game/People/{who}/Moves/{n}') for n in ('MF_Unarmed_Walk_Fwd', 'MM_Idle')]
log('carried over', len(made))
O = unreal.AnimPoseEvaluationOptions(); O.set_editor_property('evaluation_type', unreal.AnimDataEvalType.SOURCE); W = unreal.AnimPoseSpaces.WORLD
def dump(q, mesh, B):
    L = q.get_play_length(); N = int(L * 30 + .5); F = []
    for k in range(N + 1):
        p = X.get_anim_pose_at_time(q, min(k / 30, L - 1e-4), O); r = []
        for b in B: t = X.get_bone_pose(p, b, W); a, c = t.translation, t.rotation; r.append([round(v, 5) for v in (a.x, a.y, a.z, c.x, c.y, c.z, c.w)])
        F.append(r)
    return dict(len=L, frames=F)
def bones(m): s = unreal.SkeletonModifier(); s.set_skeletal_mesh(m); B = [str(b) for b in s.get_all_bone_names()]; up = [str(s.get_parent_name(b)) for b in B]; return s, B, [B.index(u) if u in B else -1 for u in up]
s, B, up = bones(sk); g = [s.get_bone_transform(b, True) for b in B]; rest = [[round(v, 5) for v in (t.translation.x, t.translation.y, t.translation.z, t.rotation.x, t.rotation.y, t.rotation.z, t.rotation.w)] for t in g]
_, MB, mup = bones(man); D = dict(who=who, bones=B, up=up, rest=rest, runs={}, man=dict(bones=MB, up=mup, runs={}))
for a in made:
    q = a.get_asset() if hasattr(a, 'get_asset') else a; n = str(a.asset_name) if hasattr(a, 'asset_name') else q.get_name(); D['runs'][n] = dump(q, sk, B); log(n, round(D['runs'][n]['len'], 3), 's')
for a in have: q = E.load_asset(a); D['man']['runs'][q.get_name()] = dump(q, man, MB)
json.dump(D, open(out, 'w'), separators=(',', ':')); log('written', out)
