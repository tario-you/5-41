# moves.py [name ...] : carries the engine's own running, flinching, jamming and dying onto our soldiers' bones, then packs each kind of body for the crowd
import unreal, sys
[unreal.SystemLibrary.execute_console_command(None, c) for c in ('Editor.AsyncTextureCompilation 0', 'Editor.AsyncSkinnedAssetCompilation 0', 'Editor.AsyncStaticMeshCompilation 0')]   # saving something still being built on another thread crashed the editor once
sys.argv = [sys.argv[0]] + [a for a in sys.argv[1:]]; OUT = '/Game/People'; MAN = '/Game/Characters/Mannequins'; E = unreal.EditorAssetLibrary; T = unreal.AssetToolsHelpers.get_asset_tools(); log = lambda *a: unreal.log('541| ' + ' '.join(map(str, a))); SRC, DST = unreal.RetargetSourceOrTarget.SOURCE, unreal.RetargetSourceOrTarget.TARGET
RUNS = ['Rifle/Jog/MF_Rifle_Jog_Fwd', 'Unarmed/Jog/MF_Unarmed_Jog_Fwd']; FALLS = ['Death/MM_Death_Back_01', 'Death/MM_Death_Front_01', 'Death/MM_Death_Front_02', 'Death/MM_Death_Front_03', 'Death/MM_Death_Left_01', 'Death/MM_Death_Right_01']
REST = ['Rifle/HitReact/MM_HitReact_Front_Hvy_01', 'Rifle/HitReact/MM_HitReact_Back_Med_01', 'Rifle/HitReact/MM_HitReact_Front_Med_01', 'Rifle/MF_Rifle_Idle_ADS', 'Rifle/MM_Rifle_Fire', 'Rifle/MM_Rifle_DryFire', 'Rifle/MM_Rifle_Reload', 'Rifle/Walk/MF_Rifle_Walk_Fwd', 'Unarmed/MM_Idle', 'Unarmed/Walk/MF_Unarmed_Walk_Fwd', 'Pistol/MF_Pistol_Idle_ADS', 'Pistol/MM_Pistol_Fire', 'Pistol/MM_Pistol_DryFire']
def make(path, cls, fac): return E.load_asset(path) if E.does_asset_exist(path) else T.create_asset(path.rsplit('/', 1)[1], path.rsplit('/', 1)[0], cls, fac)
def mesh(n): return next((x for x in (E.load_asset(a) for a in E.list_assets(f'{OUT}/{n}', True)) if isinstance(x, unreal.SkeletalMesh)), None)
def bones(sk): m = unreal.SkeletonModifier(); m.set_skeletal_mesh(sk); return [str(b) for b in m.get_all_bone_names()]
def rig(path, sk, root, limbs):
    r = make(path, unreal.IKRigDefinition, unreal.IKRigDefinitionFactory()); c = unreal.IKRigController.get_controller(r); c.set_skeletal_mesh(sk); [c.remove_retarget_chain(x.get_editor_property('chain_name')) for x in list(c.get_retarget_chains())]; ok = c.set_retarget_root(root); miss = []
    for n, a, b in limbs:
        c.add_retarget_chain(n, a, b, '')
        if str(c.get_retarget_chain_start_bone(n)) != a or str(c.get_retarget_chain_end_bone(n)) != b: miss.append((n, a, b))
    E.save_asset(path, False); log('rig', path.rsplit('/', 1)[1], 'root', root, ok, 'limbs', len(c.get_retarget_chains()), 'missing', miss); return r
FING = {'Thumb': 0, 'Index': 1, 'Middle': 2, 'Ring': 3, 'Pinky': 4}
MANLIMBS = [('Spine', 'spine_01', 'spine_05'), ('Neck', 'neck_01', 'neck_02'), ('Head', 'head', 'head')] + [q for s in 'lr' for q in ((s.upper() + 'Shoulder', f'clavicle_{s}', f'clavicle_{s}'), (s.upper() + 'Arm', f'upperarm_{s}', f'hand_{s}'), (s.upper() + 'Leg', f'thigh_{s}', f'ball_{s}'))] + [(s.upper() + f, f'{f.lower()}_01_{s}', f'{f.lower()}_03_{s}') for s in 'lr' for f in FING]
man = E.load_asset(f'{MAN}/Meshes/SKM_Manny_Simple'); log('source', man.get_name(), len(bones(man)), 'bones'); IKM = rig(f'{OUT}/Rig/IK_Man', man, 'pelvis', MANLIMBS)
def carry(n):
    sk = mesh(n)
    if not sk: log('NO BODY', n); return
    B = {''.join(c for c in b if c.isalnum()).lower(): b for b in bones(sk)}; f = lambda x: B.get('bip01' + x.replace(' ', '').lower(), 'MISSING ' + x)
    limbs = [('Spine', f('Spine'), f('Spine2')), ('Neck', f('Neck'), f('Neck')), ('Head', f('Head'), f('Head'))] + [q for s in 'LR' for q in ((s + 'Shoulder', f(s + ' Clavicle'), f(s + ' Clavicle')), (s + 'Arm', f(s + ' UpperArm'), f(s + ' Hand')), (s + 'Leg', f(s + ' Thigh'), f(s + ' Toe0')))] + [(s + k, f(f'{s} Finger{i}'), f(f'{s} Finger{i}2')) for s in 'LR' for k, i in FING.items()]
    ikt = rig(f'{OUT}/Rig/IK_{n}', sk, f('Pelvis'), limbs); p = f'{OUT}/Rig/RTG_{n}'; rt = make(p, unreal.IKRetargeter, unreal.IKRetargetFactory()); c = unreal.IKRetargeterController.get_controller(rt)
    c.set_ik_rig(SRC, IKM); c.set_ik_rig(DST, ikt); c.set_preview_mesh(SRC, man); c.set_preview_mesh(DST, sk)
    if not c.get_num_retarget_ops(): c.add_default_ops()
    c.assign_ik_rig_to_all_ops(SRC, IKM); c.assign_ik_rig_to_all_ops(DST, ikt); c.auto_map_chains(unreal.AutoMapChainType.EXACT, True); c.auto_align_all_bones(DST); E.save_asset(p, False)
    i = unreal.IKRetargetBatchOperationInputs(); want = [f'{MAN}/Anims/{a}' for a in RUNS + FALLS + REST]; have = [a for a in want if E.does_asset_exist(a)]; dst = f'{OUT}/{n}/Moves'
    for k, v in dict(assets_to_retarget=[E.find_asset_data(a) for a in have], source_mesh=man, target_mesh=sk, ik_retarget_asset=rt, target_path=dst, include_referenced_assets=False, overwrite_existing_files=True, retain_additive_flags=False).items(): i.set_editor_property(k, v)
    out = unreal.IKRetargetBatchOperation.run_batch_retarget(i); E.save_directory(dst, False, True); log('moves', n, len(out), 'of', len(want), 'missing', [a for a in want if a not in have]); return out
for n in sys.argv[1:]: carry(n)
