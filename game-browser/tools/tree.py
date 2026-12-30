# Photographs of the scanned firs, for forests. In: tree.gltf from tools/fetch-tree.mjs. Out: public/assets/tree/fir_{c,s,n}.png
# blender -b --factory-startup -P tools/tree.py -- /path/to/folder/with/tree.gltf [c|s|n ...]   (first run with no letters imports and saves tree.blend)
import bpy,sys,os,math
import numpy as np
from mathutils import Vector
A=sys.argv[sys.argv.index('--')+1:]; SRC=A[0]; KINDS=''.join(A[1:]); OUT=os.path.dirname(os.path.abspath(__file__))+'/../public/assets/tree/'
if KINDS: bpy.ops.wm.open_mainfile(filepath=SRC+'/tree.blend')
else: bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=SRC+'/tree.gltf'); bpy.ops.wm.save_as_mainfile(filepath=SRC+'/tree.blend'); print('SAVED'); sys.exit()
sc=bpy.context.scene
obs=[o for o in sc.objects if o.type=='MESH']; print('trees',[(o.name,len(o.data.polygons)) for o in obs])
sc.render.engine='CYCLES'; cy=sc.cycles; cy.samples=24; cy.use_denoising=False; cy.max_bounces=0; sc.render.film_transparent=True; sc.view_settings.view_transform='Raw'; sc.render.image_settings.file_format='PNG'; sc.render.image_settings.color_mode='RGBA'
try:
    pr=bpy.context.preferences.addons['cycles'].preferences; pr.compute_device_type='METAL'; pr.get_devices()
    for d in pr.devices: d.use=True
    cy.device='GPU'
except Exception as e: print('cpu',e)
def mats(kind):
    for m in bpy.data.materials:
        if not m.use_nodes: continue
        t=m.node_tree; im=next((n.image for n in t.nodes if n.type=='TEX_IMAGE' and n.image and 'diff' in n.image.name),None)
        for n in [n for n in t.nodes if n.name.startswith('q_')]: t.nodes.remove(n)
        def N(k,**a):
            n=t.nodes.new(k); n.name='q_'+n.name
            for i,v in a.items(): setattr(n,i,v)
            return n
        out=next((n for n in t.nodes if n.type=='OUTPUT_MATERIAL'),None) or t.nodes.new('ShaderNodeOutputMaterial'); em=N('ShaderNodeEmission'); g=N('ShaderNodeNewGeometry')
        if kind=='n':
            vt=N('ShaderNodeVectorTransform',vector_type='NORMAL',convert_from='WORLD',convert_to='CAMERA'); ad=N('ShaderNodeVectorMath',operation='MULTIPLY_ADD'); ad.inputs[1].default_value=(.5,.5,-.5); ad.inputs[2].default_value=(.5,.5,.5); t.links.new(g.outputs['Normal'],vt.inputs[0]); t.links.new(vt.outputs[0],ad.inputs[0]); t.links.new(ad.outputs[0],em.inputs[0])
        else:
            tx=N('ShaderNodeTexImage'); tx.image=im; ao=N('ShaderNodeAmbientOcclusion',samples=8); ao.inputs['Distance'].default_value=.9; mx=N('ShaderNodeMix',data_type='RGBA',blend_type='MULTIPLY'); mx.inputs[0].default_value=.85; t.links.new(tx.outputs[0],mx.inputs[6]); t.links.new(ao.outputs[0],mx.inputs[7]); src=mx.outputs[2]
            if kind=='s':
                sp=N('ShaderNodeSeparateXYZ'); ns=N('ShaderNodeTexNoise'); ns.inputs['Scale'].default_value=1.6; tc=N('ShaderNodeTexCoord'); t.links.new(tc.outputs['Object'],ns.inputs[0]); ad=N('ShaderNodeMath',operation='ADD'); t.links.new(g.outputs['Normal'],sp.inputs[0]); t.links.new(sp.outputs[2],ad.inputs[0]); t.links.new(ns.outputs[0],ad.inputs[1]); mr=N('ShaderNodeMapRange'); mr.inputs[1].default_value=.55; mr.inputs[2].default_value=.95; t.links.new(ad.outputs[0],mr.inputs[0]); sw=N('ShaderNodeMix',data_type='RGBA'); sw.inputs[7].default_value=(.80,.84,.90,1); a2=N('ShaderNodeMix',data_type='RGBA',blend_type='MULTIPLY'); a2.inputs[0].default_value=.6; t.links.new(mr.outputs[0],sw.inputs[0]); t.links.new(src,sw.inputs[6]); t.links.new(sw.outputs[2],a2.inputs[6]); t.links.new(ao.outputs[0],a2.inputs[7]); src=a2.outputs[2]
            gm=N('ShaderNodeGamma'); gm.inputs[1].default_value=1/2.2; t.links.new(src,gm.inputs[0]); t.links.new(gm.outputs[0],em.inputs[0])
        t.links.new(em.outputs[0],out.inputs[0])
cam=bpy.data.objects.new('c',bpy.data.cameras.new('c')); sc.collection.objects.link(cam); sc.camera=cam; cam.data.type='ORTHO'; cam.data.clip_end=200
W,H=512,1024; sc.render.resolution_x=W; sc.render.resolution_y=H; sc.render.resolution_percentage=100
boxes=[]
for o in obs:
    bb=np.array([o.matrix_world@Vector(c) for c in o.bound_box]); boxes.append((bb.min(0),bb.max(0)))
SIDE=[(0,0),(75,0)]; TOP=[(20,38),(110,38)]; rows=[SIDE,TOP]; info=[]
for kind in KINDS:
    mats(kind); sheet=np.zeros((H*2,W*2*len(obs),4),np.float32)
    for i,o in enumerate(obs):
        for x in obs: x.hide_render=x is not o
        lo,hi=boxes[i]; c=(lo+hi)/2; h=hi[2]-min(lo[2],0); rad=max(np.abs(np.r_[lo[:2]-c[:2],hi[:2]-c[:2]]))
        for r,row in enumerate(rows):
            for k,(az,el) in enumerate(row):
                a,e=math.radians(az),math.radians(el); d=Vector((math.sin(a)*math.cos(e),-math.cos(a)*math.cos(e),math.sin(e))); mid=Vector((c[0],c[1],h/2)); cam.location=mid+d*60; cam.rotation_euler=(-d).to_track_quat('-Z','Y').to_euler(); tall=h*math.cos(e)+2*rad*math.sin(e); s=max(tall,2*rad*H/W)*1.02; cam.data.ortho_scale=s
                f=f'/tmp/541/rb/t_{kind}{i}{r}{k}.png'; sc.render.filepath=f; bpy.ops.render.render(write_still=True); im=bpy.data.images.load(f); im.colorspace_settings.name='Non-Color'; px=np.empty(W*H*4,np.float32); im.pixels.foreach_get(px); bpy.data.images.remove(im); px=px.reshape(H,W,4); y0=(1-r)*H; x0=(i*2+k)*W; sheet[y0:y0+H,x0:x0+W]=px
                if kind=='c': info.append((i,r,k,round(s,2),round(h,2)))
    a=sheet[...,3:]; col=sheet[...,:3]
    for _ in range(24): # bleed colour outwards so the edges don't go dark
        m=a>.5 if _==0 else m; acc=np.zeros_like(col); n=np.zeros_like(a)
        for dy,dx in ((0,1),(0,-1),(1,0),(-1,0)): acc+=np.roll(col*m,(dy,dx),(0,1)); n+=np.roll(m.astype(np.float32),(dy,dx),(0,1))
        g=(~m)&(n>0); col=np.where(g,acc/np.maximum(n,1),col); m=m|g
    sheet[...,:3]=col; hh,ww=sheet.shape[:2]; im=bpy.data.images.new('o',ww,hh,alpha=True,float_buffer=False); im.colorspace_settings.name='Non-Color'; im.alpha_mode='CHANNEL_PACKED'; im.pixels.foreach_set(sheet.ravel()); im.filepath_raw=OUT+f'fir_{kind}.png'; im.file_format='PNG'; im.save(); print('DONE',kind,ww,hh)
print('INFO',info)
