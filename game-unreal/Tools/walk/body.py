# body.py OUT.fbx : Unreal's own human body (MetaHuman, SKM_Body, comes with the engine) as a file Blender reads; its bare feet are the orderly's (Tools/walk/feet.py)
# SLOT=in4 LIGHT=2 Tools/ue.sh NAME walk/body.py OUT.fbx -- -EnablePlugins=MetaHumanCharacter . It saves nothing into the project.
import unreal, sys
E = unreal.EditorAssetLibrary; log = lambda *a: unreal.log('541| ' + ' '.join(map(str, a))); out = sys.argv[1]
q = E.load_asset('/MetaHumanCharacter/Body/IdentityTemplate/SKM_Body'); log('body', q, q and [str(m.material_slot_name) for m in q.materials])
o = unreal.FbxExportOption(); o.set_editor_property('level_of_detail', False); o.set_editor_property('collision', False); o.set_editor_property('vertex_color', False)
t = unreal.AssetExportTask(); [t.set_editor_property(k, v) for k, v in dict(object=q, filename=out, automated=True, prompt=False, replace_identical=True, options=o, exporter=unreal.SkeletalMeshExporterFBX()).items()]
log('written', unreal.Exporter.run_asset_export_task(t), out, list(t.errors))
