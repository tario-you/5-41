# (in the editor, draws nothing) flour_in.py : the flour on the baker's table (Tools/port/flour.py) as /Game/Props/flourtop/T_flourtop; FFBaker.cpp puts it where the old one lies
import unreal
E = unreal.EditorAssetLibrary; t = unreal.AssetImportTask(); t.filename = '/tmp/541/541u/pack/props/flourtop/flourtop.png'; t.destination_path = '/Game/Props/flourtop'; t.destination_name = 'T_flourtop'; t.automated = True; t.replace_existing = True; t.save = False
unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([t]); x = E.load_asset('/Game/Props/flourtop/T_flourtop')
for k, v in (('srgb', True), ('compression_settings', unreal.TextureCompressionSettings.TC_BC7), ('lod_group', unreal.TextureGroup.TEXTUREGROUP_WORLD), ('address_x', unreal.TextureAddress.TA_CLAMP), ('address_y', unreal.TextureAddress.TA_CLAMP)): x.set_editor_property(k, v)
unreal.log(f'541| flour in: {x.blueprint_get_size_x()} by {x.blueprint_get_size_y()}, saved {E.save_asset("/Game/Props/flourtop/T_flourtop", False)}')
