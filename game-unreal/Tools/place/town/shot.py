import sys,time; sys.path.insert(0,'/tmp/541/s/903036210996/scratchpad/town'); t0=time.time()
from kit import *; import town as T
a=sys.argv[sys.argv.index('--')+1:]; what=a[0]; W=int(a[1]) if len(a)>1 else 960; SP=int(a[2]) if len(a)>2 else 24; out=a[3] if len(a)>3 else what
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; random.seed(541)
def sky(c,e):
    w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(*c,1); w.node_tree.nodes['Background'].inputs[1].default_value=e
def light(kind,at,e,c,size=.1,to=None):
    l=bpy.data.objects.new('l',bpy.data.lights.new('l',kind)); l.data.energy=e; l.data.color=c; sc.collection.objects.link(l); l.location=at
    if kind=='SUN': l.data.angle=size
    else: l.data.shadow_soft_size=size
    if to is not None: l.rotation_euler=(Vector(to)-Vector(at)).to_track_quat('-Z','Y').to_euler()
    return l
def cam(at,to,mm):
    c=bpy.data.objects.new('c',bpy.data.cameras.new('c')); sc.collection.objects.link(c); c.location=at; c.rotation_euler=(Vector(to)-Vector(at)).to_track_quat('-Z','Y').to_euler(); c.data.lens=mm; c.data.clip_end=2000; c.data.clip_start=.02; sc.camera=c; return c
WARM=(1,.60,.27)
exec(open('/tmp/541/s/903036210996/scratchpad/town/scenes.py').read())
sc.view_settings.exposure=globals().get('EXP',0); r=sc.render; r.engine='CYCLES'; sc.cycles.device='CPU'; sc.cycles.samples=SP; sc.cycles.use_denoising=True; sc.cycles.max_bounces=6; sc.cycles.transparent_max_bounces=12; sc.cycles.sample_clamp_indirect=4; sc.cycles.use_light_tree=True; r.threads_mode='FIXED'; r.threads=int(__import__('os').environ.get('N','3')); r.resolution_x=W; r.resolution_y=W*9//16; sc.view_settings.view_transform='AgX'; sc.view_settings.look='AgX - Base Contrast'; r.filepath=f'/tmp/541/s/903036210996/scratchpad/town/{out}.png'; print('541| built %.1f s'%(time.time()-t0),sum(len(o.data.polygons) for o in bpy.data.objects if o.type=='MESH'),'faces'); bpy.ops.render.render(write_still=True); print('541| drawn %.1f s'%(time.time()-t0))
