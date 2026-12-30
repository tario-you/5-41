# mesh.py FBX OUT.npz : the man as numbers, in Unreal's own centimetres (x, -y, z of Blender's metres): points, faces, picture places, who pulls at which point, joints as they were made
import bpy, sys, numpy as np
A = sys.argv[sys.argv.index('--')+1:]; bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.fbx(filepath=A[0])
arm = next(o for o in bpy.data.objects if o.type == 'ARMATURE'); me = next(o for o in bpy.data.objects if o.type == 'MESH'); W = me.matrix_world; d = me.data
import bmesh; bm = bmesh.new(); bm.from_mesh(d); kit = [x.name.startswith('kit') for x in me.material_slots]; bmesh.ops.delete(bm, geom=[f for f in bm.faces if kit[f.material_index]], context='FACES'); bmesh.ops.delete(bm, geom=[x for x in bm.verts if not x.link_faces], context='VERTS'); bm.to_mesh(d); bm.free(); hd = 0; M = np.diag([1., -1., 1.])
v = np.empty(len(d.vertices)*3, np.float32); d.vertices.foreach_get('co', v); v = v.reshape(-1, 3); w = np.array(W); v = v @ w[:3, :3].T + w[:3, 3]; v = v @ M * 100
d.calc_loop_triangles(); t = np.empty(len(d.loop_triangles)*3, np.int32); d.loop_triangles.foreach_get('vertices', t); t = t.reshape(-1, 3); tl = np.empty(len(d.loop_triangles)*3, np.int32); d.loop_triangles.foreach_get('loops', tl); m = np.empty(len(d.loop_triangles), np.int32); d.loop_triangles.foreach_get('material_index', m)
uv = np.empty(len(d.loops)*2, np.float32); d.uv_layers.active.data.foreach_get('uv', uv); uv = uv.reshape(-1, 2)[tl].reshape(-1, 3, 2)
B = [b.name for b in arm.data.bones]; gi = {g.index: B.index(g.name) for g in me.vertex_groups if g.name in B}; J = np.zeros((len(v), 6), np.int16); K = np.zeros((len(v), 6), np.float32)
for i, x in enumerate(d.vertices):
    g = sorted(((e.weight, gi[e.group]) for e in x.groups if e.group in gi and e.weight > 0), reverse=True)[:6]; s = sum(a for a, _ in g) or 1
    for k, (a, b) in enumerate(g): J[i, k] = b; K[i, k] = a / s
aw = np.array(arm.matrix_world); H = np.array([(aw @ np.array(b.matrix_local))[:3, 3] for b in arm.data.bones]) @ M * 100
np.savez(A[1], v=v, t=t[:, ::-1], uv=uv[:, ::-1], mat=m, mats=np.array([s.name for s in me.material_slots]), bones=np.array(B), up=np.array([B.index(b.parent.name) if b.parent else -1 for b in arm.data.bones]), head=H, J=J, K=K)
print('OK', v.shape, t.shape, v.min(0), v.max(0), {s.name: int((m == i).sum()) for i, s in enumerate(me.material_slots)})
