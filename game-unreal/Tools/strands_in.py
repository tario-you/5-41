# strands_in.py : brings in again the colour of the four women whose loose hair now matches their heads, and of the man in long johns (port/strands.py). No graphics needed
import unreal, os
E, T = unreal.EditorAssetLibrary, unreal.AssetToolsHelpers.get_asset_tools(); ROOT = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()); unreal.SystemLibrary.execute_console_command(None, 'Editor.AsyncTextureCompilation 0')
for n in ('granny_Business_Female_02', 'granny_Female_Adult_11', 'granny_Female_Adult_13', 'granny_Female_Adult_14', 'undressed_Male_Adult_06'):
    p = f'/Game/People/Tex/T_{n}_colour'; t = unreal.AssetImportTask(); [t.set_editor_property(k, v) for k, v in dict(filename=f'{ROOT}Art/people/{n}_strands.png', destination_path='/Game/People/Tex', destination_name=f'T_{n}_colour', automated=True, save=False, replace_existing=True).items()]; T.import_asset_tasks([t]); x = E.load_asset(p); unreal.log(f'541| strands {n} {x.blueprint_get_size_x()} saved {E.save_asset(p, False)}')
unreal.log('541| strands done')
