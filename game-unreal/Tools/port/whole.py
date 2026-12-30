# blender -b --factory-startup --python whole.py -- MODELSDIR PACKDIR NAME ... : a model that came in parts (a crate, its lid, its latch), joined: PACKDIR/NAME/NAME.glb. props.py only gives a thing its name when it is one piece
import bpy, sys, os
a = sys.argv[sys.argv.index('--') + 1:]
for n in a[2:]:
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=f'{a[0]}/{n}/{n}.gltf'); O = [o for o in bpy.data.objects if o.type == 'MESH']; bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in O]; bpy.context.view_layer.objects.active = O[0]
    bpy.ops.object.parent_clear(type='CLEAR_KEEP_TRANSFORM'); bpy.ops.object.transform_apply(location=True, rotation=True, scale=True); len(O) > 1 and bpy.ops.object.join(); o = bpy.context.view_layer.objects.active; o.name = o.data.name = n; [bpy.data.objects.remove(x) for x in list(bpy.data.objects) if x != o]; o.select_set(True)
    os.makedirs(f'{a[1]}/{n}', exist_ok=True); bpy.ops.export_scene.gltf(filepath=f'{a[1]}/{n}/{n}.glb', use_selection=True); print('541| whole', n, len(O), 'parts', len(o.data.polygons), 'faces', [round(v, 2) for v in o.dimensions])
