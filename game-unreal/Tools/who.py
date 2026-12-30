# who.py NAME ... : brings in whoever Tools/port/dress.py has painted (/tmp/541/541u/who/out): /Game/Who/NAME/Colour, Normal and what they wear. Needs no graphics chip
import unreal, sys, os, json, time, traceback
[unreal.SystemLibrary.execute_console_command(None, c) for c in ('Editor.AsyncTextureCompilation 0', 'Editor.AsyncStaticMeshCompilation 0')]
SRC = '/tmp/541/541u/who/out/'; E = unreal.EditorAssetLibrary; MEL = unreal.MaterialEditingLibrary; T = unreal.AssetToolsHelpers.get_asset_tools(); log = lambda *a: unreal.log('541| ' + ' '.join(map(str, a))); IM = unreal.InterchangeManager.get_interchange_manager_scripted()
def put(o, **kw): [o.set_editor_property(k, v) for k, v in kw.items()]
cloth = E.load_asset('/Game/People/Mat/M_KitCloth'); log('cloth takes', [str(n) for n in MEL.get_vector_parameter_names(cloth)], [str(n) for n in MEL.get_scalar_parameter_names(cloth)])
for n in sys.argv[1:] or sorted(f[:-5] for f in os.listdir(SRC) if f.endswith('.json')):
    t0 = time.time(); D = f'/Game/Who/{n}'
    try:
        if E.does_directory_exist(D): E.delete_directory(D)
        for which, f in (('Colour', 'colour'), ('Normal', 'normal'), ('Mask', 'mask')):
            t = unreal.AssetImportTask(); put(t, filename=f'{SRC}T_{n}_{f}.png', destination_path=D, destination_name=which, automated=True, save=False, replace_existing=True); T.import_asset_tasks([t]); x = E.load_asset(f'{D}/{which}')
            if which == 'Mask': put(x, srgb=False, compression_settings=unreal.TextureCompressionSettings.TC_MASKS)
            if which == 'Normal': put(x, srgb=False, compression_settings=unreal.TextureCompressionSettings.TC_NORMALMAP)
            E.save_asset(f'{D}/{which}', False)
        W = json.load(open(f'{SRC}{n}.json')); got = {}
        for thing, col in W.items():
            pipe = unreal.InterchangeGenericAssetsPipeline(); put(pipe.get_editor_property('mesh_pipeline'), import_static_meshes=True, import_skeletal_meshes=False, combine_static_meshes_behavior=unreal.InterchangeCombineStaticMeshesBehavior.ALL, build_nanite=False, collision=False); put(pipe.get_editor_property('material_pipeline'), import_materials=False); put(pipe.get_editor_property('material_pipeline').get_editor_property('texture_pipeline'), import_textures=False); put(pipe.get_editor_property('common_meshes_properties'), import_lods=False)
            d = f'{D}/in_{thing}'; q = unreal.ImportAssetParameters(); put(q, is_automated=True, replace_existing=True, override_pipelines=[unreal.SoftObjectPath(pipe.get_path_name())]); IM.import_asset(d, unreal.InterchangeManager.create_source_data(f'{SRC}{n}_{thing}.fbx'), q)
            ms = [a for a in E.list_assets(d, True) if isinstance(E.load_asset(a), unreal.StaticMesh)]; assert len(ms) == 1, (thing, ms); E.rename_asset(ms[0].split('.')[0], f'{D}/{thing}'); m = E.load_asset(f'{D}/{thing}'); mi = T.create_asset(f'MI_{thing}', D, unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew()); MEL.set_material_instance_parent(mi, cloth); MEL.set_material_instance_vector_parameter_value(mi, 'Colour', unreal.LinearColor(*col, 1)); MEL.update_material_instance(mi)
            m.set_material(0, mi); E.save_asset(f'{D}/MI_{thing}', False); E.save_asset(f'{D}/{thing}', False); b = m.get_bounds(); got[thing] = ([round(v, 1) for v in (b.origin.x, b.origin.y, b.origin.z)], [round(v, 1) for v in (b.box_extent.x, b.box_extent.y, b.box_extent.z)])
        log('who', n, got, f'{time.time() - t0:.0f} s')
    except Exception: log('BROKE', n, traceback.format_exc().replace('\n', ' / ')[-600:])
    unreal.SystemLibrary.collect_garbage()
# both sides of everything that is worn: a cap's band was only there from the inside (seen in the mine, 12-28, 8:05 AM)
n = 0
for a in E.list_assets('/Game/Who', True):
    mi = E.load_asset(a) if '/MI_' in a else None
    if not isinstance(mi, unreal.MaterialInstanceConstant): continue
    o = mi.get_editor_property('base_property_overrides')
    if o.get_editor_property('two_sided') and o.get_editor_property('override_two_sided'): continue
    put(o, override_two_sided=True, two_sided=True); put(mi, base_property_overrides=o); MEL.update_material_instance(mi); E.save_asset(a.split('.')[0], False); n += 1
log('both sides now:', n)
