# crowd.py : lets every body be one of hundreds. Without this flag the engine shows a crowd standing in its rest pose
import sys, unreal
[unreal.SystemLibrary.execute_console_command(None, c) for c in ('Editor.AsyncSkinnedAssetCompilation 0', 'Editor.AsyncStaticMeshCompilation 0')]
E = unreal.EditorAssetLibrary; S = unreal.get_editor_subsystem(unreal.SkeletalMeshEditorSubsystem); log = lambda *a: unreal.log('541| ' + ' '.join(map(str, a)))
reg = unreal.AssetRegistryHelpers.get_asset_registry(); reg.scan_paths_synchronous(['/Game/People', '/Game/Props'], True); f = unreal.ARFilter(class_paths=[unreal.TopLevelAssetPath('/Script/Engine', 'SkeletalMesh')], package_paths=['/Game/People', '/Game/Props'], recursive_paths=True)
want = [v for v in sys.argv[1:] if v[:1] != '-' and not v.endswith('.py')]   # names, or the beginnings of names; none means everybody
for d in reg.get_assets(f):
    if want and not str(d.asset_name).startswith(tuple(want)): continue
    m = d.get_asset(); n = S.get_lod_count(m); did = []
    for i in range(n):
        b = S.get_lod_build_settings(m, i)
        if not b.get_editor_property('optimize_for_instancing'): b.set_editor_property('optimize_for_instancing', True); S.set_lod_build_settings(m, i, b); did.append(i)
    log('crowd', m.get_name(), 'levels', n, 'changed', did, 'nanite', m.get_editor_property('nanite_settings').get_editor_property('enabled'), 'saved', E.save_asset(m.get_path_name(), False))
log('crowd done')
