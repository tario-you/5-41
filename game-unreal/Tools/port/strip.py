# blender -b --factory-startup --python strip.py -- OUT NAME=BODY [lo hi] ... : somebody without her beads and the studs in her ears. Small loose pieces between her collar and her ears go; bones, shapes and weights stay
import bpy, bmesh, sys, os, numpy as np
H = os.path.dirname(os.path.abspath(__file__)); A = H + '/../../Art/people/'; a = sys.argv[sys.argv.index('--') + 1:]; OUT = a[0].rstrip('/') + '/'; os.makedirs(OUT, exist_ok=True)
for q in a[1:]:
    n, b = q.split('='); bpy.ops.wm.read_factory_settings(use_empty=True); bpy.context.scene.unit_settings.scale_length = .01; bpy.ops.import_scene.fbx(filepath=f'{A}{b}.fbx', automatic_bone_orientation=False, ignore_leaf_bones=False, use_anim=False)
    ob = next(o for o in bpy.data.objects if o.type == 'MESH'); arm = next(o for o in bpy.data.objects if o.type == 'ARMATURE'); me = ob.data; hd = next(x for x in arm.data.bones if x.name.replace(' ', '').replace('_', '').replace('-', '').endswith('Bip01Head')); hz = (ob.matrix_world.inverted() @ arm.matrix_world @ hd.head_local); k = 100. if max(v.co.z for v in me.vertices) - min(v.co.z for v in me.vertices) > 20 else 1.; cm = k / 100
    bm = bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table(); W = {}; key = lambda v: tuple(round(c / (.01 * cm)) for c in v.co)
    for v in bm.verts: W.setdefault(key(v), []).append(v)   # a seam of the picture is no gap: points that lie on one another are one
    seen, gone, said = set(), [], []
    for v0 in bm.verts:
        if v0.index in seen: continue
        part, todo = [], [v0]; seen.add(v0.index)
        while todo:
            v = todo.pop(); part.append(v)
            for w in [e.other_vert(v) for e in v.link_edges] + W[key(v)]:
                if w.index not in seen: seen.add(w.index); todo.append(w)
        P = np.array([v.co[:] for v in part]); z = (P[:, 2].mean() - hz.z) / cm; big = np.ptp(P, 0).max() / cm; slots = {me.materials[f.material_index].name.split('.')[0] for v in part for f in v.link_faces}
        if -16 < z < 6 and big < 16 and abs(P[:, 0].mean() - hz.x) < 12 * cm: said.append((round(z, 1), round(big, 1), len(part), round((P[:, 0].mean() - hz.x) / cm, 1), round((P[:, 1].mean() - hz.y) / cm, 1), sorted(slots)))
        eyeball = 0 < z < 12 and big > 1.8 and abs(P[:, 0].mean() - hz.x) < 5 * cm
        if ((-16 < z < -3 and big < 16 and np.ptp(P[:, 2]) < 7 * cm) or (-3 <= z < 5 and big < 1.6 and abs(P[:, 0].mean() - hz.x) > 5.5 * cm)) and not eyeball and len(part) < 1500: gone += part
    for s in said: print('  piece', s)
    bmesh.ops.delete(bm, geom=gone, context='VERTS'); bm.to_mesh(me); bm.free(); me.update(); ob.name = me.name = n
    for x in (me.shape_keys.key_blocks if me.shape_keys else []): x.value = 0
    bpy.ops.object.select_all(action='DESELECT'); arm.select_set(True); ob.select_set(True); bpy.context.view_layer.objects.active = arm
    bpy.ops.export_scene.fbx(filepath=f'{OUT}{n}.fbx', use_selection=True, object_types={'ARMATURE', 'MESH'}, add_leaf_bones=False, bake_anim=False, mesh_smooth_type='FACE', use_mesh_modifiers=False, use_tspace=False, path_mode='STRIP'); print('MADE', n, 'without', len(gone), 'points; left', len(me.vertices), 'keys', len(me.shape_keys.key_blocks) if me.shape_keys else 0)
