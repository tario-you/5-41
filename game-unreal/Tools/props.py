# props.py NAME... : single things from the browser game's models, or from /tmp/541/541u/pack/props/NAME.gltf, each in one piece at /Game/Props/NAME
import unreal, sys, os, time
[unreal.SystemLibrary.execute_console_command(None, c) for c in ('Editor.AsyncTextureCompilation 0', 'Editor.AsyncSkinnedAssetCompilation 0', 'Editor.AsyncStaticMeshCompilation 0')]
E = unreal.EditorAssetLibrary; log = lambda *a: unreal.log('541| ' + ' '.join(map(str, a))); PUB = os.path.abspath(unreal.Paths.project_dir() + '../sleep-of-nations/public/assets/mdl')
SK = '-bones' in sys.argv; want = [a for a in sys.argv[1:] if not a.startswith('-')] or sorted(os.listdir('/tmp/541/541u/pack/props')); stack = []
for name in ('DefaultGLTFAssetsPipeline', 'DefaultGLTFPipeline'):
    p = f'/Interchange/Pipelines/{name}'
    if not E.does_asset_exist(p): log('no', p); continue
    m = f'/Game/Import/{"Bone" if SK else "Prop"}{name}'; q = E.load_asset(m) if E.does_asset_exist(m) else E.duplicate_asset(p, m)
    if hasattr(q, 'mesh_pipeline'):
        for k, v in dict(build_nanite=True, distance_field_resolution_scale=.12, generate_lightmap_u_vs=False, collision=False, force_all_mesh_as_type=unreal.InterchangeForceMeshType.IFMT_SKELETAL_MESH if SK else unreal.InterchangeForceMeshType.IFMT_STATIC_MESH).items():
            for o in (q.mesh_pipeline, q.common_meshes_properties):
                try: o.set_editor_property(k, v); break
                except Exception as e: pass
            else: log('no', k)
    if hasattr(q, 'use_source_name_for_asset'): q.set_editor_property('use_source_name_for_asset', True)
    E.save_asset(m, False); stack.append(unreal.SoftObjectPath(m + '.' + m.rsplit('/', 1)[1]))
log('steps', len(stack))
for n in want:
    t0 = time.time(); d = f'/Game/Props/{n}{"_sk" if SK else ""}'; src = next((f for f in (f'/tmp/541/541u/pack/props/{n}/{n}.glb', f'{PUB}/{n}/{n}.gltf') if os.path.exists(f)), None)
    if not src: log('NO FILE', n); continue
    if '-fresh' in sys.argv and E.does_directory_exist(d): E.delete_directory(d)   # brought in again over itself, a thing keeps its old pictures
    q = unreal.ImportAssetParameters(); q.is_automated = True; q.replace_existing = True; q.override_pipelines = stack; ok = unreal.InterchangeManager.get_interchange_manager_scripted().import_asset(d, unreal.InterchangeManager.create_source_data(src), q)
    ms = [p for p in E.list_assets(d, True) if str(E.find_asset_data(p).asset_class_path.asset_name) == ('SkeletalMesh' if SK else 'StaticMesh')]
    for p in ms: b = E.load_asset(p).get_bounds(); log(n, p, 'centre', [round(v, 1) for v in (b.origin.x, b.origin.y, b.origin.z)], 'half', [round(v, 1) for v in (b.box_extent.x, b.box_extent.y, b.box_extent.z)])
    t = d.rsplit('/', 1)[1]
    if len(ms) == 1 and ms[0].split('.')[0] != f'{d}/{t}': log('called', ms[0]); E.rename_asset(ms[0].split('.')[0], f'{d}/{t}')
    E.save_directory(d, False, True); log('in', n, ok, len(ms), 'pieces', f'{time.time()-t0:.0f}s')
