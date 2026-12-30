# (in the editor) skin.py NAME ... : what a thing's surface is made of: parent, colours, pictures (and each picture written out beside it, to look at)
import unreal, sys
E = unreal.EditorAssetLibrary; MEL = unreal.MaterialEditingLibrary
for n in sys.argv[1:]:
    m = E.load_asset(f'/Game/Props/{n}/{n}'); b = m.get_bounding_box()
    for i, s in enumerate(m.static_materials):
        q = s.material_interface; unreal.log(f'541| {n} {i} {q.get_name()} of {q.parent.get_path_name()} nanite {m.get_editor_property("nanite_settings").enabled} triangles {m.get_num_triangles(0)}')
        for p in MEL.get_vector_parameter_names(q): v = MEL.get_material_instance_vector_parameter_value(q, p); str(p) in ('BaseColorFactor', 'EmissiveFactor') and unreal.log(f'541|   {p} {v.r:.3f} {v.g:.3f} {v.b:.3f} {v.a:.3f}')
        for p in q.get_editor_property('texture_parameter_values'):
            t = p.get_editor_property('parameter_value'); unreal.log(f'541|   {p.get_editor_property("parameter_info").name} = {t and t.get_path_name()} {t and (t.blueprint_get_size_x(), t.blueprint_get_size_y(), str(t.compression_settings), t.srgb, t.never_stream)}')
            if t and t.blueprint_get_size_x() > 8: x = unreal.AssetExportTask(); x.object = t; x.filename = f'/tmp/541/541u/cast/skin-{n}-{i}.png'; x.automated = True; x.replace_identical = True; x.prompt = False; x.exporter = unreal.TextureExporterPNG(); unreal.log(f'541|   written {unreal.Exporter.run_asset_export_task(x)}')
unreal.log('541| skin done')
