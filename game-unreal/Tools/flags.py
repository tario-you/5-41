# flags.py LOG [LOG ...] : a material drawn in a way it was not made for is quietly swapped for Unreal's grey squares (12-28: the whole census page). The game's own log names each one and the flag it lacks; this gives it to them
import unreal, re, sys, glob
E, L = unreal.EditorAssetLibrary, unreal.MaterialEditingLibrary; want = {}
for g in sys.argv[1:]:
    for f in glob.glob(g):
        for m in re.finditer(r'Material (/Game/\S+?)\.\S+ missing usage flag (\w+)!', open(f, errors='replace').read()): want.setdefault(m[1], set()).add(m[2])
U = {'InstancedStaticMeshes': 'MATUSAGE_INSTANCED_STATIC_MESHES', 'Nanite': 'MATUSAGE_NANITE', 'SkeletalMesh': 'MATUSAGE_SKELETAL_MESH', 'InstancedSkinnedMesh': 'MATUSAGE_INSTANCED_SKINNED_MESH', 'SplineMeshes': 'MATUSAGE_SPLINE_MESH', 'ParticleSprites': 'MATUSAGE_PARTICLE_SPRITES', 'MorphTargets': 'MATUSAGE_MORPH_TARGETS'}
for path, fl in sorted(want.items()):
    m = E.load_asset(path)
    if not m: unreal.log('541| not there: ' + path); continue
    base = m if isinstance(m, unreal.Material) else m.get_base_material(); got = []
    for f in sorted(fl):
        k = U.get(f)
        if k and hasattr(unreal.MaterialUsage, k): L.set_material_usage(base, getattr(unreal.MaterialUsage, k)); got.append(f)
        else: unreal.log('541| no such flag here: ' + f)
    L.recompile_material(base); ok = E.save_loaded_asset(base, False); unreal.log(f'541| {path}: {", ".join(got)} {"kept" if ok else "NOT KEPT"}')
unreal.log(f'541| {len(want)} materials')   # ("Invalid material ... on Nanite" in the same log is only a remark: glass there is drawn the plain way, and right)
