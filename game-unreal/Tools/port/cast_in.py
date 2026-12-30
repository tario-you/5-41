# (in the editor) cast_in.py [who ...] : Art/cast/WHO.png -> /Game/Look/Cast/T_WHO, small enough for the graphics chip. -fresh: over what is there
import unreal, sys, os, glob
unreal.SystemLibrary.execute_console_command(None, 'Editor.AsyncTextureCompilation 0')
ROOT = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()); E = unreal.EditorAssetLibrary; T = unreal.AssetToolsHelpers.get_asset_tools(); O = '/Game/Look/Cast'
want = [a for a in sys.argv[1:] if not a.startswith('-')] or sorted(os.path.basename(f)[:-4] for f in glob.glob(ROOT + 'Art/cast/*.png')); n = 0
for w in want:
    p = f'{O}/T_{w}'
    if E.does_asset_exist(p) and '-fresh' not in sys.argv: continue
    t = unreal.AssetImportTask()
    for k, v in dict(filename=f'{ROOT}Art/cast/{w}.png', destination_path=O, destination_name=f'T_{w}', automated=True, save=False, replace_existing=True).items(): t.set_editor_property(k, v)
    T.import_asset_tasks([t]); x = E.load_asset(p)
    if not x: unreal.log(f'541| NOT IN: {w}'); continue
    x.set_editor_property('compression_settings', unreal.TextureCompressionSettings.TC_BC7); x.set_editor_property('lod_group', unreal.TextureGroup.TEXTUREGROUP_CHARACTER); E.save_asset(p, False); n += 1
unreal.log(f'541| {n} pictures of people in, {len(want)} asked for')
