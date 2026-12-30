# blender -b --factory-startup --python headlook.py -- OUT.png DIR NAME ... : the heads side by side in plain light, front and half profile, on the processor alone
import bpy, sys, math
from mathutils import Vector
a = sys.argv[sys.argv.index('--') + 1:]; out, d, names = a[0], a[1].rstrip('/') + '/', a[2:]; bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = 12; sc.cycles.use_denoising = True; sc.render.threads_mode = 'FIXED'; sc.render.threads = 4; X = 0
def mat(n, col=None, rough=.8, img=None):
    m = bpy.data.materials.new(n); m.use_nodes = True; b = next(q for q in m.node_tree.nodes if q.type == 'BSDF_PRINCIPLED'); b.inputs['Roughness'].default_value = rough
    if img: t = m.node_tree.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(img); m.node_tree.links.new(t.outputs['Color'], b.inputs['Base Color'])
    else: b.inputs['Base Color'].default_value = (*col, 1)
    return m
import os
for n in names:
    for turn in (0, 50):
        before = set(bpy.data.objects); bpy.ops.import_scene.fbx(filepath=f'{d}{n}.fbx', use_anim=False); new = [o for o in bpy.data.objects if o not in before]; o = next(q for q in new if q.type == 'MESH'); r = next(q for q in new if q.type == 'ARMATURE')
        pic = next(p for p in (f'{d}{n}_colour2.png', f'{d}{n}_colour.png') if os.path.exists(p)); K = {'body': mat('b', img=pic), 'hair': mat('h', (.05, .03, .02)), 'kit_cloth': mat('c', (.12, .10, .06)), 'kit_leather': mat('l', (.08, .045, .02)), 'kit_metal': mat('m', (.07, .075, .05), .5), 'kit_iron': mat('i', (.1, .1, .1), .4)}
        for i, s in enumerate(o.data.materials): o.data.materials[i] = K.get(s.name.split('.')[0], K['kit_cloth'])
        r.rotation_euler.z += math.radians(turn); r.location.x += X; X += .42
sc.world = bpy.data.worlds.new('w'); sc.world.use_nodes = True; sc.world.node_tree.nodes['Background'].inputs[0].default_value = (.35, .37, .4, 1); L = bpy.data.objects.new('s', bpy.data.lights.new('s', 'SUN')); L.data.energy = 2.5; L.rotation_euler = (math.radians(55), 0, math.radians(-30)); sc.collection.objects.link(L)
w = X; c = bpy.data.objects.new('c', bpy.data.cameras.new('c')); c.data.type = 'ORTHO'; c.data.ortho_scale = w; c.location = (w / 2 - .21, -5, 1.60); c.rotation_euler = (math.radians(90), 0, 0); sc.collection.objects.link(c); sc.camera = c; n = len(names) * 2; sc.render.resolution_x = min(1920, 330 * n); sc.render.resolution_y = int(sc.render.resolution_x / n * 1.25); sc.view_settings.view_transform = 'Standard'; sc.render.filepath = out; bpy.ops.render.render(write_still=True); print('LOOKED', out)
