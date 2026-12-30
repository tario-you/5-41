# skin.py BODY.fbx OUT.npz : a body as numbers: its points standing straight (cm, Unreal's axes), which bones pull each, its faces and colours. blender -b -P skin.py -- BODY.fbx OUT.npz
import bpy, sys, numpy as np, os
a = sys.argv[sys.argv.index('--') + 1:]; bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.fbx(filepath=a[0], use_anim=False); A = next(o for o in bpy.data.objects if o.type == 'ARMATURE'); A.data.pose_position = 'REST'; bpy.context.view_layer.update()
bones = [b.name for b in A.data.bones]; at = {b: i for i, b in enumerate(bones)}; ue = lambda v: (v.x * 100, -v.y * 100, v.z * 100); head = np.array([ue(A.matrix_world @ b.head_local) for b in A.data.bones]); P, W, K, F, FM, UV, part = [], [], [], [], [], [], []; mats = []
for o in [o for o in bpy.data.objects if o.type == 'MESH']:
    n0 = len(P); names = {g.index: at.get(g.name, -1) for g in o.vertex_groups}; M = o.matrix_world
    for v in o.data.vertices:
        P.append(ue(M @ v.co)); g = sorted(((x.weight, names[x.group]) for x in v.groups if names.get(x.group, -1) >= 0), reverse=True)[:4]; s = sum(x for x, _ in g) or 1; g = [(x / s, b) for x, b in g] + [(0, 0)] * (4 - len(g)); W.append([x for x, _ in g]); K.append([b for _, b in g])
    for m in o.data.materials: mats.append(m.name) if m.name not in mats else None
    uv = o.data.uv_layers.active
    for f in o.data.polygons:
        for i in range(1, len(f.vertices) - 1): F.append([f.vertices[0] + n0, f.vertices[i] + n0, f.vertices[i + 1] + n0]); FM.append(mats.index(o.data.materials[f.material_index].name) if len(o.data.materials) else 0); UV.append([uv.data[f.loop_indices[j]].uv[:] for j in (0, i, i + 1)] if uv else [(0, 0)] * 3)
np.savez_compressed(a[1], P=np.array(P, np.float32), W=np.array(W, np.float32), K=np.array(K, np.int32), F=np.array(F, np.int32), FM=np.array(FM, np.int32), UV=np.array(UV, np.float32), bones=np.array(bones), head=head, mats=np.array(mats)); print('SKIN', len(P), 'points', len(F), 'faces', mats, 'height', round(max(p[2] for p in P), 1), 'low', round(min(p[2] for p in P), 2))
