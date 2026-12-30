# UnrealEditor FiveFortyOne.uproject -ExecutePythonScript="moment.py tent" : brings one frozen moment (../../sleep-of-nations/tools/unreal/pack.py) in as a level
import unreal, sys, time
[unreal.SystemLibrary.execute_console_command(None, c) for c in ('Editor.AsyncTextureCompilation 0', 'Editor.AsyncSkinnedAssetCompilation 0', 'Editor.AsyncStaticMeshCompilation 0')]   # saving something still being built on another thread crashed the editor once
M = sys.argv[1]; SRC = f'/tmp/541/541u/pack/{M}/scene.gltf'; N = M.capitalize(); DST = f'/Game/Moments/{N}'; MAP = f'/Game/Maps/{N}'
E = unreal.EditorAssetLibrary; t0 = time.time(); log = lambda *a: unreal.log('541| ' + ' '.join(map(str, a)))
levels = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem); actors = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
if E.does_asset_exist(MAP): levels.load_level(MAP); [actors.destroy_actor(a) for a in actors.get_all_level_actors()]
else: levels.new_level(MAP)
stack = []
for name in ('DefaultGLTFSceneAssetsPipeline', 'DefaultGLTFPipeline', 'DefaultSceneLevelPipeline'):
    mine = f'/Game/Import/{name}'
    p = E.load_asset(mine) if E.does_asset_exist(mine) else E.duplicate_asset(f'/Interchange/Pipelines/{name}', mine)
    log(name, p.get_class().get_name() if p else None)
    if p and hasattr(p, 'mesh_pipeline'):
        for k, v in dict(build_nanite=True, distance_field_resolution_scale=.12, combine_static_meshes=False, generate_lightmap_u_vs=False, collision=False, import_collision=False).items():
            try: p.mesh_pipeline.set_editor_property(k, v)
            except Exception as e: log('no', k, str(e)[:90])
    E.save_asset(mine, False); stack.append(unreal.SoftObjectPath(f'{mine}.{name}'))
q = unreal.ImportAssetParameters(); q.is_automated = True; q.override_pipelines = stack
ok = unreal.InterchangeManager.get_interchange_manager_scripted().import_scene(DST, unreal.InterchangeManager.create_source_data(SRC), q)
log('import', ok, f'{time.time()-t0:.0f}s')
kinds = {}
for a in actors.get_all_level_actors(): kinds[a.get_class().get_name()] = kinds.get(a.get_class().get_name(), 0) + 1
log('actors', kinds); got = {}
for p in E.list_assets(DST, True): c = E.find_asset_data(p).asset_class_path.asset_name; got[str(c)] = got.get(str(c), 0) + 1
log('assets', got); E.save_directory(DST, False, True); levels.save_current_level(); log('saved', f'{time.time()-t0:.0f}s')
