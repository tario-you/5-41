# blender -b --factory-startup --python join.py -- THINGS_DIR MODELS_DIR OUT : each small thing as one piece, its own point of balance at nought, ready for Unreal
import bpy, sys, os, re, glob, json
from mathutils import Matrix, Vector
A, M, OUT = sys.argv[sys.argv.index('--') + 1:][:3]
# name: source, what to leave out, what to keep only, how many triangles at most
R = {'rifle': ('bolt_action_rifle_7_62', r'scope|bullet|bolt_a$', None, 0), 'riflebolt': ('bolt_action_rifle_7_62', None, r'bolt_a$', 0), 'riflefar': ('bolt_action_rifle_7_62', r'scope|bullet', None, 2600), 'pistol': ('service_pistol', r'_b$|magazine|bullet', None, 0), 'oillamp': ('vintage_oil_lamp', None, None, 0)}
jobs = [(n, f'{M}/{s}/{s}.gltf', d, k, t) for n, (s, d, k, t) in R.items()] + [(os.path.basename(f)[:-4], f, None, None, 0) for f in sorted(glob.glob(A + '/*.glb'))]; only = sys.argv[sys.argv.index('--') + 4:]; jobs = [j for j in jobs if not only or j[0] in only]; bad = []
for n, f, drop, keep, most in jobs:
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=f); ob = [o for o in bpy.context.scene.objects if o.type == 'MESH' and not (drop and re.search(drop, o.name)) and (not keep or re.search(keep, o.name))]
    if not ob: bad.append(n); continue
    for o in list(bpy.context.scene.objects):
        if o.type == 'MESH' and o not in ob: bpy.data.objects.remove(o)
    for o in ob: w = o.matrix_world.copy(); o.parent = None; o.data = o.data.copy(); o.data.transform(w); o.matrix_world = Matrix.Identity(4)
    for o in ob:
        if o.data.polygons and w.determinant() < 0: o.data.flip_normals()
    bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in ob]; bpy.context.view_layer.objects.active = ob[0]; len(ob) > 1 and bpy.ops.object.join(); o = bpy.context.view_layer.objects.active; o.name = o.data.name = n
    while len(o.data.uv_layers) > 1: o.data.uv_layers.remove(o.data.uv_layers[-1])
    if not o.data.uv_layers: o.data.uv_layers.new(name='UVMap')
    tri = sum(len(p.vertices) - 2 for p in o.data.polygons)
    if most and tri > most: q = o.modifiers.new('d', 'DECIMATE'); q.ratio = most / tri; bpy.ops.object.modifier_apply(modifier='d')
    for q in list(bpy.context.scene.objects):
        if q != o: bpy.data.objects.remove(q)
    os.makedirs(f'{OUT}/{n}', exist_ok=True); bpy.ops.export_scene.gltf(filepath=f'{OUT}/{n}/{n}.glb', export_format='GLB', use_selection=False, export_yup=True, export_apply=False, export_animations=False); c = [Vector(v) for v in o.bound_box]; print('THING', n, sum(len(p.vertices) - 2 for p in o.data.polygons), 'triangles', [round(min(v[i] for v in c), 3) for i in range(3)], [round(max(v[i] for v in c), 3) for i in range(3)], len(o.data.materials), 'surfaces')
print('MISSING', bad)
