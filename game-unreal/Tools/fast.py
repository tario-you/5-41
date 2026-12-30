# fast.py : the rifles of the crowd go the engine's quick way (Nanite) like the men who carry them. 453 of them, 1.2 million triangles, were drawn one by one into the picture and again into every shadow (12-28, 6:37 AM: -FFWho=10 lists who still goes the slow way)
import unreal
E = unreal.EditorAssetLibrary; MEL = unreal.MaterialEditingLibrary; log = lambda *a: unreal.log('541| ' + ' '.join(map(str, a))); U = unreal.MaterialUsage
[unreal.SystemLibrary.execute_console_command(None, c) for c in ('Editor.AsyncSkinnedAssetCompilation 0', 'Editor.AsyncStaticMeshCompilation 0')]
for p in ('/Game/Look/M_Steel',):
    m = E.load_asset(p); did = [str(u).split('.')[-1] for u in (U.MATUSAGE_SKELETAL_MESH, U.MATUSAGE_NANITE, U.MATUSAGE_INSTANCED_SKINNED_MESH) if MEL.set_material_usage(m, u)]; MEL.recompile_material(m); log('surface', p, did, 'saved', E.save_asset(p, False))
for p in ('/Game/Props/riflefar_sk/riflefar_sk',):
    k = E.load_asset(p); n = k.get_editor_property('nanite_settings'); was = n.get_editor_property('enabled'); n.set_editor_property('enabled', True); k.set_editor_property('nanite_settings', n)
    S = unreal.get_editor_subsystem(unreal.SkeletalMeshEditorSubsystem); b = S.get_lod_build_settings(k, 0); b.set_editor_property('optimize_for_instancing', True); S.set_lod_build_settings(k, 0, b)
    log('rifle', p, 'was', was, 'is', k.get_editor_property('nanite_settings').get_editor_property('enabled'), 'saved', E.save_asset(p, False))
log('fast done')
