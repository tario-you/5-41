# hands.py ORDERLY.fbx OUT.fbx : bare hands for a man whose own are painted as work gloves. Cut from another man of the same pack (the same bones to the last digit) with the cuff of his shirt, and set into the sleeve.
# And his trousers become a part with a surface of their own (slot legs), so that they can climb with his shoes; legs.blend beside OUT is for paint.py.
# /opt/homebrew/bin/blender -b --factory-startup -t 2 -P Tools/walk/hands.py -- feet/orderly.fbx feet/orderly_h.fbx
import bpy, bmesh, sys, os
from mathutils import Vector
A = sys.argv[sys.argv.index('--') + 1:]; ART = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../Art/people/'); say = lambda *a: print('HANDS', *a); CUT = -.075
bpy.ops.wm.read_factory_settings(use_empty=True)
def body(f):
    old = set(bpy.data.objects); bpy.ops.import_scene.fbx(filepath=f, use_anim=False); new = [o for o in bpy.data.objects if o not in old]; R = next(o for o in new if o.type == 'ARMATURE'); R.data.pose_position = 'REST'; bpy.context.view_layer.update(); return R, next(o for o in new if o.type == 'MESH')
R, him = body(A[0]); R2, other = body(ART + 'soldier_Military_Male_05.fbx'); at = lambda q, n: q.matrix_world @ next(b for b in q.data.bones if b.name.replace('_', ' ').replace('-', ' ') == n).head_local
W = {s: at(R, f'Bip01 {s} Hand') for s in 'LR'}; AX = {s: (W[s] - at(R, f'Bip01 {s} Forearm')).normalized() for s in 'LR'}; say('wrists apart by', [round((W[s] - at(R2, f'Bip01 {s} Hand')).length * 100, 4) for s in 'LR'], 'cm')
def where(p): s = 'L' if (p - W['L']).length < (p - W['R']).length else 'R'; d = p - W[s]; k = d.dot(AX[s]); return s, k, (d - AX[s] * k)   # along the forearm from the wrist on, and out from it
M = him.matrix_world; b = bmesh.new(); b.from_mesh(him.data); uv = b.loops.layers.uv.active; gone = [f for f in b.faces if all(where(M @ v.co)[1] > -.05 and where(M @ v.co)[2].length < .16 and (v.co is not None) for v in f.verts) and max(l[uv].uv.y for l in f.loops) < .095]; bmesh.ops.delete(b, geom=gone, context='FACES'); lone = [v for v in b.verts if not v.link_faces]; bmesh.ops.delete(b, geom=lone, context='VERTS'); b.to_mesh(him.data); b.free(); say('gloves: faces cut away', len(gone))
M2 = other.matrix_world; body_ = next(i for i, m in enumerate(other.data.materials) if m.name.split('.')[0] == 'body'); b = bmesh.new(); b.from_mesh(other.data)
bmesh.ops.delete(b, geom=[f for f in b.faces if f.material_index != body_ or not all(where(M2 @ v.co)[1] > CUT and where(M2 @ v.co)[2].length < .16 for v in f.verts)], context='FACES'); bmesh.ops.delete(b, geom=[v for v in b.verts if not v.link_faces], context='VERTS'); inv = M2.inverted()
uv = b.loops.layers.uv.active; cloth = {f for f in b.faces if max(l[uv].uv.y for l in f.loops) > .0855}; of = {v for f in cloth for v in f.verts}
for f in b.faces: f.material_index = 1 if f in cloth else 0
for v in of:   # the cuff: narrower than the sleeve it comes out of, and drawn together inside it, or it would come through the cloth
    p = M2 @ v.co; s, k, out = where(p); t = min(1, max(0, (-.004 - k) / .026)); v.co = inv @ (p - out * (.05 + .33 * t))
b.to_mesh(other.data); b.free(); say('hands and cuffs', len(other.data.vertices), 'points', len(other.data.polygons), 'faces')
idx = [p.material_index for p in other.data.polygons]; other.data.materials.clear(); [other.data.materials.append(bpy.data.materials.new(n)) for n in ('hands', 'cuff')]; other.data.polygons.foreach_set('material_index', idx); other.data.polygons.foreach_set('use_smooth', [True] * len(idx))
if other.data.shape_keys: bpy.context.view_layer.objects.active = other; other.shape_key_clear()
other.data.uv_layers.active.name = him.data.uv_layers.active.name
for m in list(other.modifiers): other.modifiers.remove(m)
other.parent = him.parent; other.matrix_world = M2; bpy.ops.object.select_all(action='DESELECT'); other.select_set(True); him.select_set(True); bpy.context.view_layer.objects.active = him; bpy.ops.object.join(); him.name = him.data.name = 'orderly'
for o in list(bpy.data.objects):
    if o not in (him, R) and o.type in ('MESH', 'ARMATURE'): bpy.data.objects.remove(o)
L = him.data.uv_layers.active; old = [q.uv.copy() for q in L.data]; TROUSERS = ((0, .14, .005), (.36, .50, .505)); him.data.materials.append(bpy.data.materials.new('legs')); k = len(him.data.materials) - 1; legs = []
for f in him.data.polygons:
    q = [old[l] for l in f.loop_indices]; h = next((t for t in TROUSERS if all(t[0] < u.x < t[1] and .338 < u.y < .49 for u in q)), None)
    if h and him.data.materials[f.material_index].name.split('.')[0] == 'body':
        f.material_index = k; legs.append(f.index)
        for l in f.loop_indices: L.data[l].uv = (h[2] + (old[l].x - h[0]) / .14 * .49, .01 + (old[l].y - .338) / .152 * .98)
say('trousers', len(legs), 'faces'); M = him.matrix_world; ids = sorted({v for i in legs for v in him.data.polygons[i].vertices}); at_ = {v: i for i, v in enumerate(ids)}; me = bpy.data.meshes.new('legs'); me.from_pydata([M @ him.data.vertices[v].co for v in ids], [], [[at_[v] for v in him.data.polygons[i].vertices] for i in legs]); lp = bpy.data.objects.new('legs_part', me); bpy.context.scene.collection.objects.link(lp); a_, b_ = me.uv_layers.new(name='UVMap'), me.uv_layers.new(name='old'); j = 0
for i in legs:
    for l in him.data.polygons[i].loop_indices: a_.data[j].uv = L.data[l].uv; b_.data[j].uv = old[l]; j += 1
me.polygons.foreach_set('use_smooth', [True] * len(me.polygons)); me.uv_layers.active = a_; a_.active_render = True; me.materials.append(bpy.data.materials.new('legs_paint')); bpy.data.libraries.write(os.path.join(os.path.dirname(A[1]), 'legs.blend'), {lp, bpy.context.scene}, fake_user=True); bpy.data.objects.remove(lp)
say('slots', [m.name for m in him.data.materials], 'groups', len(him.vertex_groups), 'shapes', len(him.data.shape_keys.key_blocks) if him.data.shape_keys else 0)
bpy.ops.object.select_all(action='DESELECT'); him.select_set(True); R.select_set(True); bpy.context.view_layer.objects.active = him; R.data.pose_position = 'POSE'; bpy.ops.export_scene.fbx(filepath=A[1], use_selection=True, add_leaf_bones=False, bake_anim=False, mesh_smooth_type='FACE', use_mesh_modifiers=False, object_types={'ARMATURE', 'MESH'}, use_tspace=False); say('written', A[1])
