# pics_in.py NAME ... : takes somebody's repaired pictures (Art/people/NAME_colour2.png, NAME_mask2.png) into the engine and touches nothing else of theirs (port/spilt.py, 12-28)
import unreal, sys, os
unreal.SystemLibrary.execute_console_command(None, 'Editor.AsyncTextureCompilation 0'); E = unreal.EditorAssetLibrary; T = unreal.AssetToolsHelpers.get_asset_tools(); ART = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()) + 'Art/people/'; OUT = '/Game/People/Tex'; KEEP = ('srgb', 'compression_settings', 'max_texture_size', 'lod_group', 'mip_gen_settings', 'virtual_texture_streaming'); c = 0
for n in sys.argv[1:]:
    for which, pic in (('colour2', 'colour2'), ('mask', 'mask2')):
        p = f'{OUT}/T_{n}_{which}'; src = f'{ART}{n}_{pic}.png'
        if not E.does_asset_exist(p) or not os.path.exists(src): unreal.log(f'541| NOT THERE {p}'); continue
        old = {k: E.load_asset(p).get_editor_property(k) for k in KEEP}; t = unreal.AssetImportTask()
        for k, v in dict(filename=src, destination_path=OUT, destination_name=f'T_{n}_{which}', automated=True, save=False, replace_existing=True).items(): t.set_editor_property(k, v)
        T.import_asset_tasks([t]); x = E.load_asset(p); [x.set_editor_property(k, v) for k, v in old.items() if x.get_editor_property(k) != v]; c += E.save_asset(p, False); unreal.log(f'541| {n} {which} {x.blueprint_get_size_x()} ' + ' '.join(str(v).split('.')[-1].split(':')[0] for v in old.values()))
unreal.log(f'541| pics_in done {c}')
