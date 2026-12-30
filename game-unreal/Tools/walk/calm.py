# calm.py OUT.json BODY : the engine's calm walk and rest (the older mannequin's, in the plugin NetworkPredictionExtras) on one of our bodies, every bone, thirty times a second; the same file as out.py writes
# SLOT=in4 LIGHT=2 Tools/ue.sh NAME walk/calm.py OUT.json BODY -- -EnablePlugins=NetworkPredictionExtras . Unreal's own retargeter; it saves nothing into the project.
import unreal, json, sys
out, who = sys.argv[1:3]; E = unreal.EditorAssetLibrary; T = unreal.AssetToolsHelpers.get_asset_tools(); X = unreal.AnimPoseExtensions; log = lambda *a: unreal.log('541| ' + ' '.join(map(str, a))); SRC, DST = unreal.RetargetSourceOrTarget.SOURCE, unreal.RetargetSourceOrTarget.TARGET
[unreal.SystemLibrary.execute_console_command(None, c) for c in ('Editor.AsyncTextureCompilation 0', 'Editor.AsyncSkinnedAssetCompilation 0', 'Editor.AsyncStaticMeshCompilation 0')]
D4 = '/NetworkPredictionExtras/Animation/Characters/UE4_Guy'; have = [f'{D4}/Animations/{n}' for n in ('ThirdPersonWalk', 'ThirdPersonWalk_RootMotion', 'ThirdPersonIdle')]; log([(a.rsplit('/', 1)[1], E.does_asset_exist(a)) for a in have])
man = E.load_asset(f'{D4}/Mesh/SK_Mannequin'); sk = next(x for x in (E.load_asset(a) for a in E.list_assets(f'/Game/People/{who}', False)) if isinstance(x, unreal.SkeletalMesh)); ikt = E.load_asset(f'/Game/People/Rig/IK_{who}')
FING = 'Thumb Index Middle Ring Pinky'.split(); LIMBS = [('Spine', 'spine_01', 'spine_03'), ('Neck', 'neck_01', 'neck_01'), ('Head', 'head', 'head')] + [q for s in 'lr' for q in ((s.upper() + 'Shoulder', f'clavicle_{s}', f'clavicle_{s}'), (s.upper() + 'Arm', f'upperarm_{s}', f'hand_{s}'), (s.upper() + 'Leg', f'thigh_{s}', f'ball_{s}'))] + [(s.upper() + f, f'{f.lower()}_01_{s}', f'{f.lower()}_03_{s}') for s in 'lr' for f in FING]
r = T.create_asset('IK_Old541', '/Game/Developers/Walk541', unreal.IKRigDefinition, unreal.IKRigDefinitionFactory()); c = unreal.IKRigController.get_controller(r); c.set_skeletal_mesh(man); log('hips', c.set_retarget_root('pelvis')); [c.add_retarget_chain(n, a, b, '') for n, a, b in LIMBS]; log('limbs', len(c.get_retarget_chains()), 'of', len(LIMBS))
rt = T.create_asset('RTG_Old541', '/Game/Developers/Walk541', unreal.IKRetargeter, unreal.IKRetargetFactory()); c = unreal.IKRetargeterController.get_controller(rt); c.set_ik_rig(SRC, r); c.set_ik_rig(DST, ikt); c.set_preview_mesh(SRC, man); c.set_preview_mesh(DST, sk)
if not c.get_num_retarget_ops(): c.add_default_ops()
c.assign_ik_rig_to_all_ops(SRC, r); c.assign_ik_rig_to_all_ops(DST, ikt); c.auto_map_chains(unreal.AutoMapChainType.EXACT, True); c.auto_align_all_bones(DST)
i = unreal.IKRetargetBatchOperationInputs()
for k, v in dict(assets_to_retarget=[E.find_asset_data(a) for a in have if E.does_asset_exist(a)], source_mesh=man, target_mesh=sk, ik_retarget_asset=rt, target_path='/Game/Developers/Walk541', include_referenced_assets=False, overwrite_existing_files=True, retain_additive_flags=False).items(): i.set_editor_property(k, v)
made = []
try: made = unreal.IKRetargetBatchOperation.run_batch_retarget(i)
except Exception as e: log('the retargeter says', e)
log('carried over', len(made)); O = unreal.AnimPoseEvaluationOptions(); O.set_editor_property('evaluation_type', unreal.AnimDataEvalType.SOURCE); W = unreal.AnimPoseSpaces.WORLD
def dump(q, B):
    L = q.get_play_length(); N = int(L * 30 + .5); F = []
    for k in range(N + 1):
        p = X.get_anim_pose_at_time(q, min(k / 30, L - 1e-4), O); r = []
        for b in B: t = X.get_bone_pose(p, b, W); a, c = t.translation, t.rotation; r.append([round(v, 5) for v in (a.x, a.y, a.z, c.x, c.y, c.z, c.w)])
        F.append(r)
    return dict(len=L, frames=F)
def bones(m): s = unreal.SkeletonModifier(); s.set_skeletal_mesh(m); B = [str(b) for b in s.get_all_bone_names()]; up = [str(s.get_parent_name(b)) for b in B]; return s, B, [B.index(u) if u in B else -1 for u in up]
s, B, up = bones(sk); g = [s.get_bone_transform(b, True) for b in B]; rest = [[round(v, 5) for v in (t.translation.x, t.translation.y, t.translation.z, t.rotation.x, t.rotation.y, t.rotation.z, t.rotation.w)] for t in g]; _, MB, mup = bones(man); D = dict(who=who, bones=B, up=up, rest=rest, runs={}, man=dict(bones=MB, up=mup, runs={}))
for a in made: q = a.get_asset() if hasattr(a, 'get_asset') else a; n = q.get_name(); D['runs'][n] = dump(q, B); log(n, round(D['runs'][n]['len'], 3), 's')
for a in have:
    if E.does_asset_exist(a): q = E.load_asset(a); D['man']['runs'][q.get_name()] = dump(q, MB)
for n in ('MF_Unarmed_Walk_Fwd', 'MM_Idle', 'MF_Pistol_Idle_ADS', 'MF_Rifle_Walk_Fwd'):   # what is on him already
    q = E.load_asset(f'/Game/People/{who}/Moves/{n}')
    if q: D['runs'][n] = dump(q, B); log(n, round(D['runs'][n]['len'], 3), 's')
json.dump(D, open(out, 'w'), separators=(',', ':')); log('written', out)
for n in ('oillamp', 'wooden_table_02', 'SchoolChair_01'):   # the things he goes among, as shapes
    q = E.load_asset(f'/Game/Props/{n}/{n}') or E.load_asset(f'/Game/Props/{n}'); t = unreal.AssetExportTask()
    if not q: log('no', n); continue
    b = q.get_bounding_box(); log(n, [round(v, 1) for v in (b.min.x, b.min.y, b.min.z, b.max.x, b.max.y, b.max.z)]); [t.set_editor_property(k, v) for k, v in dict(object=q, filename=out.rsplit('/', 1)[0] + f'/{n}.fbx', automated=True, prompt=False, replace_identical=True, exporter=unreal.StaticMeshExporterFBX()).items()]; log(n, 'out', unreal.Exporter.run_asset_export_task(t))
