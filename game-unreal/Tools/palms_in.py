# palms_in.py : brings in again the two pictures of every body whose palms were mended (port/palms.py). No graphics needed
import unreal, os
E, T = unreal.EditorAssetLibrary, unreal.AssetToolsHelpers.get_asset_tools(); ROOT = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()); [unreal.SystemLibrary.execute_console_command(None, c) for c in ('Editor.AsyncTextureCompilation 0',)]
for n in ('enemy_Military_Male_02', 'enemy_Military_Male_05', 'enemy_Military_Male_06', 'masked_Military_Male_02', 'masked_Military_Male_05', 'muffled_Military_Male_06', 'soldier_Military_Male_02', 'soldier_Military_Male_05', 'soldier_Military_Male_06'):
    for w, f in (('colour2', 'colour2'), ('mask', 'mask2')):
        p = f'/Game/People/Tex/T_{n}_{w}'; src = f'{ROOT}Art/people/{n}_{f}.png'
        if not os.path.exists(src) or not E.does_asset_exist(p): unreal.log(f'541| skipped {p}'); continue
        t = unreal.AssetImportTask(); [t.set_editor_property(k, v) for k, v in dict(filename=src, destination_path='/Game/People/Tex', destination_name=f'T_{n}_{w}', automated=True, save=False, replace_existing=True).items()]; T.import_asset_tasks([t]); x = E.load_asset(p)
        if w == 'mask': x.set_editor_property('srgb', False); x.set_editor_property('compression_settings', unreal.TextureCompressionSettings.TC_MASKS)
        unreal.log(f'541| palms {n} {w} {x.blueprint_get_size_x()} saved {E.save_asset(p, False)}')
unreal.log('541| palms done')
