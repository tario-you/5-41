# blender -b --factory-startup --python dump.py -- OUTDIR NAME... : a body taken apart for age.py: where every spot of its picture sits on it, which surface, and where the joints are
import bpy, sys, numpy as np
import os
A=os.environ.get('PEOPLE','./Art/people/')
a=sys.argv[sys.argv.index('--')+1:]
for n in a[1:]:
    [bpy.data.objects.remove(o,do_unlink=True) for o in list(bpy.data.objects)]; bpy.ops.import_scene.fbx(filepath=A+n+'.fbx'); ms=[o for o in bpy.data.objects if o.type=='MESH']; arm=[o for o in bpy.data.objects if o.type=='ARMATURE'][0]
    Q=[];U=[];M=[];N=[]
    J={}
    for b in arm.data.bones: v=arm.matrix_world@b.head_local; J[''.join(c for c in b.name.replace('Bip01','') if c.isalnum())]=tuple(v)
    for o in ms:
        me=o.data
        if me.shape_keys:
            for k in me.shape_keys.key_blocks: k.value=0
        me.calc_loop_triangles(); w=np.array(o.matrix_world); co=np.zeros(len(me.vertices)*3); (me.shape_keys.key_blocks[0].data if me.shape_keys else me.vertices).foreach_get('co',co); co=co.reshape(-1,3)@w[:3,:3].T+w[:3,3]
        uv=np.zeros(len(me.loops)*2); me.uv_layers[0].data.foreach_get('uv',uv); uv=uv.reshape(-1,2); tl=np.zeros(len(me.loop_triangles)*3,int); me.loop_triangles.foreach_get('loops',tl); tv=np.zeros(len(me.loop_triangles)*3,int); me.loop_triangles.foreach_get('vertices',tv); mi=np.zeros(len(me.loop_triangles),int); me.loop_triangles.foreach_get('material_index',mi)
        nm=[m.name.lower() for m in me.materials]; Q.append(co[tv].reshape(-1,3,3)); U.append(uv[tl].reshape(-1,3,2)); M.append(np.array([0 if 'body' in nm[i] else 1 if 'hair' in nm[i] else 2 for i in mi],'i1'))
    np.savez(f'{a[0]}/{n}.npz',p=np.concatenate(Q).astype('f4'),uv=np.concatenate(U).astype('f4'),body=np.concatenate(M),jn=np.array(list(J)),jp=np.array(list(J.values()),'f4')); print('DUMP',n,sum(map(len,M)),nm,len(J),flush=True)
