# the control rig: our man's own bones as they were imported, a point on every finger's pad, and Unreal's full-body solver three times: body, right hand, left hand
import json
E = unreal.EditorAssetLibrary; P = '/Game/People/soldier_Military_Male_05'; SK = E.load_asset(P + '/soldier_Military_Male_05'); NB = globals().get('NB', 0) + 1; V2 = unreal.Vector2D
bp = unreal.ControlRigBlueprintFactory.create_new_control_rig_asset(f'/Game/Developers/CR_Chess{NB}'); hc = bp.get_hierarchy_controller(); hc.import_bones_from_skeletal_mesh(SK, '', True, True, False); H = bp.hierarchy
key = lambda n: unreal.RigElementKey(unreal.RigElementType.BONE, n)
for n, (up, p) in json.load(open(BOX + '/pads.json')).items(): t = H.get_global_transform(key(up), True); t2 = unreal.Transform(); t2.translation = unreal.Vector(*p); t2.rotation = t.rotation; hc.add_bone(n, key(up), t2, True)
ct = bp.get_controller_by_name('RigVMModel') or bp.get_controller(); ct.add_unit_node_from_struct_path('/Script/ControlRig.RigUnit_BeginExecution', 'Execute', V2(0, 0), 'Begin'); last = 'Begin'
for n, root, st in (('Body', 'Bip01-Pelvis', '(Iterations=150,RootBehavior=PinToInput)'), ('HandR', 'Bip01-R-Hand', '(Iterations=250,RootBehavior=PinToInput,MaxAngle=8,OverRelaxation=1.1)'), ('HandL', 'Bip01-L-Hand', '(Iterations=250,RootBehavior=PinToInput,MaxAngle=8,OverRelaxation=1.1)')):
    x = ct.add_unit_node_from_struct_path('/Script/PBIK.RigUnit_PBIK', 'Execute', V2(400, 0), n)
    for v, t, pin in ((f'G{n}', 'PBIKEffector', 'Effectors'), (f'S{n}', 'PBIKBoneSetting', 'BoneSettings')): bp.add_member_variable(v, f'TArray</Script/PBIK.{t}>', True, False, ''); ct.add_variable_node_from_object_path(v, f'TArray<F{t}>', f'/Script/PBIK.{t}', True, '()', V2(200, 200), 'Get' + v); ct.add_link(f'Get{v}.Value', f'{n}.{pin}')
    pn = lambda nm: [str(p.get_name()) for p in ct.get_graph().find_node(nm).get_pins() if 'xecut' in str(p.get_name())][0]; ok = ct.add_link(f'{last}.{pn(last)}', f'{n}.{pn(n)}'); last = n; print(n, ok, ct.set_pin_default_value(n + '.Root', root), ct.set_pin_default_value(n + '.Settings', st))
bp.recompile_vm(); rig = bp.create_control_rig(); HH = rig.get_hierarchy(); BN = [str(k.name) for k in HH.get_all_keys() if k.type == unreal.RigElementType.BONE]; IXS = {n: i for i, n in enumerate(BN)}
def job(path, out):
    J = json.load(open(path)); O = []; ks = [key(n) for n in BN]
    for v, s in J['settings'].items(): rig.set_variable_from_string(v, s)
    if 'solver' in J: [ct.set_pin_default_value(a, b) for a, b in J['solver'].items()]
    rig.request_init(); B_ = J['bones']; kb = [key(n) for n in B_]
    for F in J['frames']:
        for k, a in zip(kb, F['pose']): t = unreal.Transform(); t.translation = unreal.Vector(*a[:3]); t.rotation = unreal.Quat(*a[3:7]); HH.set_global_transform(k, t, False, False)
        for v, s in F['goals'].items(): rig.set_variable_from_string(v, s)
        ok = rig.execute('Forwards Solve'); r = []
        for k in ks: t = HH.get_global_transform(k); q = t.rotation; r.append([round(x, 5) for x in (t.translation.x, t.translation.y, t.translation.z, q.x, q.y, q.z, q.w)])
        O.append(r)
    json.dump(dict(bones=BN, frames=O), open(out + '.tmp', 'w')); import os; os.rename(out + '.tmp', out); print(len(O), 'pictures', ok)
print(len(BN), 'bones')
