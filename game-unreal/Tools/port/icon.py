# blender -b --factory-startup --python icon.py -- CLOCK.glb OUT.png : the clock, at the minute it stops, on nothing
import bpy, sys, math
from mathutils import Vector
A = sys.argv[sys.argv.index('--') + 1:]; bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=A[0]); S = bpy.context.scene; ob = [o for o in S.objects if o.type == 'MESH']; c = [o.matrix_world @ Vector(v) for o in ob for v in o.bound_box]; lo = Vector([min(q[i] for q in c) for i in range(3)]); hi = Vector([max(q[i] for q in c) for i in range(3)]); mid = (lo + hi) / 2; size = max(hi - lo)
def light(p, power, col, sz):
    l = bpy.data.lights.new('l', 'AREA'); l.energy = power * size * size; l.color = col; l.size = sz * size; o = bpy.data.objects.new('l', l); S.collection.objects.link(o); o.location = mid + Vector(p) * size; o.rotation_euler = (mid - o.location).to_track_quat('-Z', 'Y').to_euler()
light((-1.3, -1.5, 1.5), 26, (1, .72, .42), .5); light((1.6, .9, .6), 40, (1, .16, .08), .7); light((.5, -2.2, -.4), 3, (.5, .6, .8), 1.2)
cam = bpy.data.cameras.new('c'); co = bpy.data.objects.new('c', cam); S.collection.objects.link(co); co.location = mid + Vector((-.32, -2.35, .22)) * size; co.rotation_euler = (mid - co.location).to_track_quat('-Z', 'Y').to_euler(); cam.lens = 72; cam.clip_end = size * 20; S.camera = co
w = bpy.data.worlds.new('w'); S.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.006, .004, .004, 1); S.render.engine = 'CYCLES'; S.cycles.samples = 96; S.cycles.use_denoising = True; S.render.resolution_x = S.render.resolution_y = 1024; S.view_settings.view_transform = 'AgX'; S.view_settings.look = 'AgX - Punchy'; S.render.filepath = A[1]; bpy.ops.render.render(write_still=True); print('ICON', A[1])
