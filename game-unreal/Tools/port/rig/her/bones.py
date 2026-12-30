import bpy, sys, numpy as np
A = sys.argv[sys.argv.index('--')+1:]
for f, o in zip(A[0::2], A[1::2]):
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.fbx(filepath=f); a = next(x for x in bpy.data.objects if x.type == 'ARMATURE'); w = np.array(a.matrix_world); np.savez(o, names=np.array([b.name for b in a.data.bones]), M=np.array([w@np.array(b.matrix_local) for b in a.data.bones])); print('BONES', f[-30:], len(a.data.bones))
