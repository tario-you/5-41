# orderly_in.py FOLDER : the orderly (head and trousers), his three pairs of feet (feet.py) and what he wears above, three times (tops.py), painted (paint.py), into /Game/People/orderly, on the bones of cook_Gardener_Male_01 and with his movements.
#   SLOT=in4 Tools/ue.sh NAME walk/orderly_in.py FOLDER        -fresh: over what is there. (with a renderer: without one 5.9 builds no surfaces)
import unreal, sys, os
[unreal.SystemLibrary.execute_console_command(None, c) for c in ('Editor.AsyncTextureCompilation 0', 'Editor.AsyncSkinnedAssetCompilation 0', 'Editor.AsyncStaticMeshCompilation 0')]
E = unreal.EditorAssetLibrary; MEL = unreal.MaterialEditingLibrary; T = unreal.AssetToolsHelpers.get_asset_tools(); P = unreal.MaterialProperty; S = unreal.MaterialSamplerType; C = unreal.TextureCompressionSettings; log = lambda *a: unreal.log('541| ' + ' '.join(map(str, a)))
SRC = [a for a in sys.argv[1:] if not a.startswith('-')][0].rstrip('/'); FRESH = '-fresh' in sys.argv; WHO = 'cook_Gardener_Male_01'; TWIN = f'/Game/People/{WHO}/{WHO}'; OUT = '/Game/People/orderly'; IM = unreal.InterchangeManager.get_interchange_manager_scripted(); twin = E.load_asset(TWIN)
def put(o, **kw):
    for n, v in kw.items():
        try: o.set_editor_property(n, v)
        except Exception as e: log('NO', type(o).__name__, n, str(e).splitlines()[0][:140])
def old(p):   # still to do: not there, or with -fresh older than the gathering (FOLDER/READY). A run that was ended halfway goes on where it stood
    f = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_content_dir()) + p[len('/Game/'):] + '.uasset'; r = SRC + '/READY'; return not os.path.exists(f) or FRESH and (not os.path.exists(r) or os.path.getmtime(f) < os.path.getmtime(r))
def make(path, cls, fac): return E.load_asset(path) if E.does_asset_exist(path) else T.create_asset(path.rsplit('/', 1)[1], path.rsplit('/', 1)[0], cls, fac)
def picture(n, w):
    p = f'{OUT}/Tex/T_{n}_{w}'
    if old(p):
        t = unreal.AssetImportTask(); put(t, filename=f'{SRC}/T_{n}_{w}.png', destination_path=f'{OUT}/Tex', destination_name=f'T_{n}_{w}', automated=True, save=False, replace_existing=True); T.import_asset_tasks([t]); x = E.load_asset(p)
        if w == 'rough': put(x, srgb=False, compression_settings=C.TC_MASKS)
        if w == 'normal': put(x, srgb=False, compression_settings=C.TC_NORMALMAP)
        E.save_asset(p, False)
    return E.load_asset(p)
def surface(name, skin):   # colour, roughness, relief; skin lets a little light in, as his own does
    p = f'{OUT}/Mat/{name}'
    if not old(p): return E.load_asset(p)
    m = make(p, unreal.Material, unreal.MaterialFactoryNew()); MEL.delete_all_material_expressions(m); skin or put(m, two_sided=True); k = 'skin' if skin else 'boots'
    if skin: put(m, shading_model=unreal.MaterialShadingModel.MSM_SUBSURFACE_PROFILE, subsurface_profile=E.load_asset('/Game/People/Mat/SSP_Skin'))
    def tex(n, kind, t, y): e = MEL.create_material_expression(m, unreal.MaterialExpressionTextureSampleParameter2D, -600, y); put(e, parameter_name=n, sampler_type=kind, texture=t); return e
    c, r, n = tex('Colour', S.SAMPLERTYPE_COLOR, picture(k, 'colour'), 0), tex('Rough', S.SAMPLERTYPE_MASKS, picture(k, 'rough'), 260), tex('Normal', S.SAMPLERTYPE_NORMAL, picture(k, 'normal'), 520); g = MEL.create_material_expression(m, unreal.MaterialExpressionScalarParameter, -600, 780); put(g, parameter_name='Shine', default_value=.42)
    assert MEL.connect_material_property(c, 'RGB', P.MP_BASE_COLOR) and MEL.connect_material_property(r, 'R', P.MP_ROUGHNESS) and MEL.connect_material_property(n, 'RGB', P.MP_NORMAL) and MEL.connect_material_property(g, '', P.MP_SPECULAR)
    [MEL.set_material_usage(m, getattr(unreal.MaterialUsage, u)) for u in ('MATUSAGE_SKELETAL_MESH', 'MATUSAGE_MORPH_TARGETS', 'MATUSAGE_NANITE') if hasattr(unreal.MaterialUsage, u)]; MEL.recompile_material(m); E.save_asset(p, False); return m
def plain():   # sole, laces, braces, buttons, fur: one colour
    p = f'{OUT}/Mat/M_FootPlain'
    if not old(p): return E.load_asset(p)
    m = make(p, unreal.Material, unreal.MaterialFactoryNew()); MEL.delete_all_material_expressions(m); put(m, two_sided=True); c = MEL.create_material_expression(m, unreal.MaterialExpressionVectorParameter, -500, 0); put(c, parameter_name='Colour', default_value=unreal.LinearColor(.03, .02, .013, 1)); r = MEL.create_material_expression(m, unreal.MaterialExpressionScalarParameter, -500, 220); put(r, parameter_name='Rough', default_value=.8)
    assert MEL.connect_material_property(c, '', P.MP_BASE_COLOR) and MEL.connect_material_property(r, '', P.MP_ROUGHNESS); [MEL.set_material_usage(m, getattr(unreal.MaterialUsage, u)) for u in ('MATUSAGE_SKELETAL_MESH', 'MATUSAGE_MORPH_TARGETS', 'MATUSAGE_NANITE') if hasattr(unreal.MaterialUsage, u)]; MEL.recompile_material(m); E.save_asset(p, False); return m
def worn(k):   # slot name -> surface
    q = f'{OUT}/Mat/MI_{k}'; flat = {'sole_boots': (.034, .023, .015, .82), 'sole_shoes': (.0065, .006, .0055, .42), 'lace_boots': (.052, .038, .024, .86), 'lace_shoes': (.030, .028, .027, .55), 'linen': (.430, .385, .300, .90), 'braces': (.060, .038, .024, .62), 'button': (.340, .290, .210, .38), 'horn': (.028, .019, .013, .38), 'fur': (.034, .021, .013, .80), 'dress': (.600, .580, .540, .80), 'tie': (.024, .010, .012, .46)}; kit = {'feet_bare': 'skin', 'feet_boots': 'boots', 'feet_shoes': 'shoes', 'sock': 'sock', 'legs': 'legs_bare', 'legs_bare': 'legs_bare', 'legs_boots': 'legs_boots', 'legs_shoes': 'legs_shoes', 'slacks': 'slacks', 'shirt': 'shirt', 'arms': 'arms', 'vest': 'vest', 'coat': 'coat'}   # legs: his trousers, one pair for each state of his feet (FFWalk.cpp puts them on)
    if not old(q): return E.load_asset(q)
    mi = make(q, unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
    if k in flat: MEL.set_material_instance_parent(mi, plain()); MEL.set_material_instance_vector_parameter_value(mi, 'Colour', unreal.LinearColor(*flat[k][:3], 1)); MEL.set_material_instance_scalar_parameter_value(mi, 'Rough', flat[k][3])
    elif k in kit: MEL.set_material_instance_parent(mi, surface('M_FootSkin', True) if k in ('feet_bare', 'arms') else surface('M_FootWear', False)); [MEL.set_material_instance_texture_parameter_value(mi, a, picture(kit[k], b)) for a, b in (('Colour', 'colour'), ('Rough', 'rough'), ('Normal', 'normal'))]; MEL.set_material_instance_scalar_parameter_value(mi, 'Shine', .5 if k == 'feet_shoes' else .15 if k in ('sock', 'shirt', 'vest', 'coat', 'slacks') or k.startswith('legs') else .4)
    else: log('NO SURFACE FOR', k); return None
    MEL.update_material_instance(mi); E.save_asset(q, False); return mi
def same(a, b):
    A, B = unreal.SkeletonModifier(), unreal.SkeletonModifier(); A.set_skeletal_mesh(a); B.set_skeletal_mesh(b); d = [0, 0]; have = {str(q) for q in B.get_all_bone_names()}; miss = [str(q) for q in A.get_all_bone_names() if str(q) not in have]
    for q in A.get_all_bone_names():
        if str(q) in have: x, y = A.get_bone_transform(q, False), B.get_bone_transform(q, False); d = [max(d[0], (x.translation - y.translation).length()), max(d[1], x.rotation.angular_distance(y.rotation) * 57.3)]
    return [round(v, 3) for v in d], 'bones not there', miss[:6], len(miss)
def bring(n):
    p = f'{OUT}/{n}'
    if not old(p): log(n, 'is in already'); return
    if True:
        pipe = unreal.InterchangeGenericAssetsPipeline(); mp = pipe.get_editor_property('mesh_pipeline'); put(mp, import_static_meshes=False, import_skeletal_meshes=True, import_morph_targets=n == 'orderly', create_physics_asset=n == 'orderly', use_high_precision_skin_weights=True); put(pipe.get_editor_property('material_pipeline'), import_materials=False); put(pipe.get_editor_property('material_pipeline').get_editor_property('texture_pipeline'), import_textures=False); put(pipe.get_editor_property('animation_pipeline'), import_animations=False); put(pipe.get_editor_property('common_meshes_properties'), import_lods=False)
        put(pipe.get_editor_property('common_skeletal_meshes_and_animations_properties'), skeleton=twin.get_editor_property('skeleton')); had = set(E.list_assets(OUT, False)) if E.does_directory_exist(OUT) else set(); q = unreal.ImportAssetParameters(); put(q, is_automated=True, replace_existing=True, override_pipelines=[unreal.SoftObjectPath(pipe.get_path_name())]); IM.import_asset(OUT, unreal.InterchangeManager.create_source_data(f'{SRC}/{n}.fbx'), q)
        new = [a for a in E.list_assets(OUT, False) if a not in had and isinstance(E.load_asset(a), unreal.SkeletalMesh)]; log('came in', n, new)
        if not E.does_asset_exist(p) and len(new) == 1: E.rename_asset(new[0].split('.')[0], p)
    sk = E.load_asset(p)
    if not sk: log('NO MESH', n, E.list_assets(OUT, False)); return
    mats = []; theirs = {str(s.get_editor_property('material_slot_name')).split('.')[0]: s.get_editor_property('material_interface') for s in twin.get_editor_property('materials')}
    for s in sk.get_editor_property('materials'): k = str(s.get_editor_property('material_slot_name')).split('.')[0]; mi = (theirs.get(k) or worn(k)) if n == 'orderly' else E.load_asset('/Game/People/Mat/MI_suit_Medical_Male_03_body') if k == 'handsfine' else worn(k); s.set_editor_property('material_interface', mi); mats.append(s); mi or log('nothing on', n, k)
    sk.set_editor_property('materials', mats); E.save_asset(p, False)   # saved piece by piece
    if n == 'orderly':
        for a in E.list_assets(f'/Game/People/{WHO}/Moves', False): b = f'{OUT}/Moves/' + a.rsplit('/', 1)[1].split('.')[0]; E.does_asset_exist(b) or E.duplicate_asset(a, b)
    b = sk.get_bounds(); log(n, 'slots', [(str(x.get_editor_property('material_slot_name')), x.get_editor_property('material_interface').get_name() if x.get_editor_property('material_interface') else '-') for x in mats], 'same skeleton', sk.get_editor_property('skeleton') == twin.get_editor_property('skeleton'), 'apart, cm and degrees', same(twin, sk), 'middle', [round(v, 1) for v in (b.origin.x, b.origin.y, b.origin.z)], 'half', [round(v, 1) for v in (b.box_extent.x, b.box_extent.y, b.box_extent.z)])
for n in ('orderly', 'feet_bare', 'feet_boots', 'feet_shoes', 'top_bare', 'top_boots', 'top_shoes'): bring(n); unreal.SystemLibrary.collect_garbage()
E.save_directory(OUT, False, True); log('orderly done', len(E.list_assets(OUT, True)), 'things in his folder')
