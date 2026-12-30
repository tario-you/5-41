# blender -b X.blend --python ren.py -- DIR PUB OUT.exr key=value... : light the frozen moment and render it
import bpy, sys, json, math, time, numpy as np
from mathutils import Matrix, Vector
a=sys.argv[sys.argv.index('--')+1:]; D,PUB,OUT=a[:3]; A=dict(x.split('=') for x in a[3:]); f=lambda k,d:float(A.get(k,d)); man=json.load(open(D+'/scene.json')); sc=bpy.context.scene; t0=time.time()
p=bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type='METAL'; p.get_devices()
for d in p.devices: d.use=d.type=='METAL'
sc.render.engine='CYCLES'; c=sc.cycles; c.device='GPU'; c.samples=int(f('spp',64)); c.use_adaptive_sampling=True; c.adaptive_threshold=f('noise',.02); c.use_denoising=True; c.denoiser='OPENIMAGEDENOISE'; c.denoising_use_gpu=False; c.max_bounces=int(f('bounces',6)); c.diffuse_bounces=int(f('db',4)); c.glossy_bounces=3; c.transmission_bounces=4; c.volume_bounces=int(f('vb',1)); c.transparent_max_bounces=24; c.sample_clamp_indirect=8; c.caustics_reflective=False; c.caustics_refractive=False
sc.render.resolution_x=int(f('w',1512)); sc.render.resolution_y=int(f('h',860)); sc.render.resolution_percentage=100; sc.render.image_settings.file_format='OPEN_EXR'; sc.render.image_settings.color_mode='RGB'; sc.view_settings.view_transform='Raw'; sc.render.filepath=OUT; sc.render.use_persistent_data=False; sc.render.use_simplify=True; c.texture_limit_render='1024'; c.use_auto_tile=True; c.tile_size=512
# the sky the game uses, turned until its sun stands where the game's sun stands
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; t=w.node_tree; t.nodes.clear(); o=t.nodes.new('ShaderNodeOutputWorld'); b=t.nodes.new('ShaderNodeBackground'); e=t.nodes.new('ShaderNodeTexEnvironment'); m=t.nodes.new('ShaderNodeMapping'); g=t.nodes.new('ShaderNodeTexCoord'); img=bpy.data.images.load(PUB+'/assets/hdr/'+A.get('sky','wasteland_clouds_puresky')+'.hdr'); W,H=img.size; px=np.empty(W*H*4,np.float32); img.pixels.foreach_get(px); px=px.reshape(H,W,4); L=px[...,:3].sum(-1); k=np.argmax(L); r,q=divmod(k,W); u=(q+.5)/W; v=(r+.5)/H; print('sky sun at',u,v,'peak',L.max(),'mean',L.mean()); cl=f('skymax',12); s=np.minimum(1,cl/np.maximum(px[...,:3].max(-1),1e-6))[...,None]; px[...,:3]*=s; im2=bpy.data.images.new('sky2',W,H,float_buffer=True); im2.pixels.foreach_set(px.ravel()); im2.pack(); e.image=im2
sun=Vector(man['sun']); sd=Vector((sun.x,-sun.z,sun.y)).normalized(); az=math.atan2(sd.y,sd.x); ua=(.5-u)*2*math.pi   # Blender: u=.5 looks along +x, u grows clockwise seen from above
m.inputs['Rotation'].default_value=(0,0,ua-az+math.radians(f('skyrot',0))); t.links.new(g.outputs['Generated'],m.inputs[0]); t.links.new(m.outputs[0],e.inputs[0]); t.links.new(e.outputs[0],b.inputs[0]); b.inputs[1].default_value=f('skyk',.32); t.links.new(b.outputs[0],o.inputs[0])
for l in bpy.data.objects:
    if l.type=='LIGHT' and l.data.type=='SUN': l.data.energy=f('sunk',2.6); l.data.angle=math.radians(f('soft',1.0)); S=l
if f('sunalign',1): S.rotation_euler=(sd+Vector((0,0,f('lift',.05)))).to_track_quat('Z','Y').to_euler()
if f('fog',.012)>0:   # one layer of air, thicker near the ground
    z0=-4; H1=f('fogh',14); bpy.ops.mesh.primitive_cube_add(size=1,location=(0,80,z0+H1/2)); q=bpy.context.object; q.scale=(400,400,H1); vm=bpy.data.materials.new('air'); vm.use_nodes=True; n=vm.node_tree; n.nodes.clear(); vo=n.nodes.new('ShaderNodeOutputMaterial'); vs=n.nodes.new('ShaderNodeVolumeScatter'); vs.inputs['Color'].default_value=(.93,.86,.77,1); vs.inputs['Density'].default_value=f('fog',.012); vs.inputs['Anisotropy'].default_value=f('ani',.62); n.links.new(vs.outputs[0],vo.inputs['Volume']); q.data.materials.append(vm); q.visible_shadow=False
cam=sc.camera.data; cam.dof.use_dof=f('dof',0)>0; cam.dof.focus_distance=f('focus',7); cam.dof.aperture_fstop=f('fstop',2.8)
# whatever is wrapped round the lens (the game hides it) goes
bpy.context.view_layer.update(); co=sc.camera.matrix_world.translation.copy(); R3=sc.camera.matrix_world.to_3x3(); hid=[]
for rnd in range(int(f('peel',6))):
    dg=bpy.context.evaluated_depsgraph_get(); H={}
    for ix in range(-6,7):
        for iy in range(-4,5):
            d=(R3@Vector((ix/6*.95,iy/4*.54,-1))).normalized(); ok,loc,nor,idx,ob,mw=sc.ray_cast(dg,co,d,distance=f('near',.30))
            if ok: H.setdefault(ob.name,[]).append((loc-co).length)
    print('NEAR',rnd,{k:(len(v),round(min(v),3)) for k,v in H.items()},flush=True)
    if not H: break
    for k in H: bpy.data.objects[k].hide_render=True; bpy.data.objects[k].hide_viewport=True; hid.append(k)
    bpy.context.view_layer.update()
print('ready %.0fs'%(time.time()-t0),flush=True); t1=time.time(); bpy.ops.render.render(write_still=True); print('RENDER %.1fs'%(time.time()-t1))
im3=bpy.data.images.load(OUT); a=np.empty(im3.size[0]*im3.size[1]*4,np.float32); im3.pixels.foreach_get(a); np.save(OUT.replace('.exr','.npy'),a.reshape(im3.size[1],im3.size[0],4)[::-1,:,:3].astype(np.float16)); print('DONE',im3.size[:])

# depth pass: how far away everything is, so the game's own fog can be laid over the light
dm=bpy.data.materials.new('dist'); dm.use_nodes=True; n=dm.node_tree; n.nodes.clear(); o2=n.nodes.new('ShaderNodeOutputMaterial'); em=n.nodes.new('ShaderNodeEmission'); cd=n.nodes.new('ShaderNodeCameraData'); n.links.new(cd.outputs['View Distance'],em.inputs['Strength']); n.links.new(em.outputs[0],o2.inputs['Surface']); sc.view_layers[0].material_override=dm; b.inputs[1].default_value=0; c.samples=12; c.use_denoising=False; c.use_adaptive_sampling=False
for l in bpy.data.objects:
    if l.type=='LIGHT': l.hide_render=True
OUT2=OUT.replace('.exr','_d.exr'); sc.render.filepath=OUT2; t1=time.time(); bpy.ops.render.render(write_still=True); im4=bpy.data.images.load(OUT2); a=np.empty(im4.size[0]*im4.size[1]*4,np.float32); im4.pixels.foreach_get(a); np.save(OUT.replace('.exr','_d.npy'),a.reshape(im4.size[1],im4.size[0],4)[::-1,:,0].astype(np.float32)); print('DEPTH %.1fs'%(time.time()-t1))
