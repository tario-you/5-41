# blender -b --factory-startup --python dough.py -- PACKDIR [PICTURE.png] : a lump of dough that has been folded over and leaned on: PACKDIR/kneaded/kneaded.glb. Metres, y up in the file, its foot at nought, the near side is +z
# (the old one was a ball with bumps: a plucked chicken, 12-28)
import bpy, sys, math, os, numpy as np
a = sys.argv[sys.argv.index('--') + 1:]; [bpy.data.objects.remove(o) for o in list(bpy.data.objects)]; R = np.random.default_rng(402)
ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1)); g = lambda x, s: np.exp(-(x / s) ** 2)
N, M = 160, 72; V = []; F = []
def lay(cx, cy, rx, ry, h, z0, wob, tilt, seed):   # one lap of it: round, thick at the edge, slack on top
    b = len(V); q = np.random.default_rng(seed); ph = q.random(6) * 6.28; am = q.random(6) * wob
    for j in range(M + 1):
        v = j / M; t = v * math.pi   # from under the middle, round the edge, to the top
        for i in range(N):
            w = i / N * 2 * math.pi; e = 1 + sum(am[k] * math.cos((k + 2) * w + ph[k]) for k in range(6)); s = math.sin(t); r = (s ** .62 if t > math.pi / 2 else s ** .35); z = (1 - math.cos(t)) / 2; z = z ** .8 if t < math.pi / 2 else .574 + (z - .5) * .852
            V.append([cx + rx * e * r * math.cos(w), cy + ry * e * r * math.sin(w), z0 + h * z * (1 + tilt * r * math.sin(w))])
        if j: F.extend([(b + (j - 1) * N + i, b + (j - 1) * N + (i + 1) % N, b + j * N + (i + 1) % N, b + j * N + i) for i in range(N)])
lay(0, 0, .168, .128, .078, 0, .030, .05, 3); lay(.006, .020, .140, .092, .052, .050, .045, .22, 8)   # what lies on the table, and the half that was folded back over it (y is away from you here)
P = np.array(V); x, y, z = P.T
for sx in (-1, 1): d = np.sqrt(((x - sx * .066) / .034) ** 2 + ((y + .040) / .042) ** 2); z -= .013 * np.exp(-d ** 2) * ss(.03, .07, z); z += .003 * g(d - 1.45, .40) * ss(.04, .08, z)   # the heels of two hands, and what they push up round them
z -= .007 * g(y + .072 + .012 * np.sin(x * 26), .007) * ss(.045, .075, z) * (1 - ss(.10, .14, abs(x)))   # the seam where it does not hold yet
for k, amp in ((23, .0030), (47, .0014), (95, .0006)): p = R.random(6) * 6.28; z += amp * ss(.012, .05, z) * (np.sin(k * x + p[0] + 1.7 * np.sin(k * .6 * y + p[1])) + np.sin(k * .9 * y + p[2] + 1.3 * np.sin(k * .7 * x + p[3]))) / 2
z[:] = np.maximum(z, 0); P[:, 2] = z; me = bpy.data.meshes.new('kneaded'); me.from_pydata([tuple(map(float, v)) for v in P], [], F); o = bpy.data.objects.new('kneaded', me); bpy.context.scene.collection.objects.link(o)
rm = o.modifiers.new('r', 'REMESH'); rm.mode = 'VOXEL'; rm.voxel_size = .0026; sm = o.modifiers.new('s', 'SMOOTH'); sm.factor = .5; sm.iterations = 9; dc = o.modifiers.new('d', 'DECIMATE'); dc.ratio = .22; bpy.context.view_layer.objects.active = o; o.select_set(True)
for n in ('r', 's', 'd'): bpy.ops.object.modifier_apply(modifier=n)
me = o.data; l = me.uv_layers.new(name='UVMap'); [p.__setattr__('use_smooth', True) for p in me.polygons]
for q in me.loops: v = me.vertices[q.vertex_index].co; l.data[q.index].uv = (v.x * 3 + .5, v.y * 3 + v.z * 3 + .5)
m = bpy.data.materials.new('dough'); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (.47, .385, .27, 1); b.inputs['Roughness'].default_value = .62; me.materials.clear(); me.materials.append(m)
B = np.array([v.co[:] for v in me.vertices]); os.makedirs(a[0] + '/kneaded', exist_ok=True); bpy.ops.export_scene.gltf(filepath=a[0] + '/kneaded/kneaded.glb', use_selection=True, export_apply=True); print('541| kneaded', len(me.polygons), 'faces, from', B.min(0).round(3), 'to', B.max(0).round(3))
if len(a) > 1:
    s = bpy.context.scene; s.render.engine = 'BLENDER_EEVEE' if 'BLENDER_EEVEE' in [e.identifier for e in bpy.types.RenderSettings.bl_rna.properties['engine'].enum_items] else 'BLENDER_EEVEE_NEXT'; s.render.resolution_x, s.render.resolution_y = 900, 560
    c = bpy.data.cameras.new('c'); co = bpy.data.objects.new('c', c); s.collection.objects.link(co); co.location = (0, -.58, .50); co.rotation_euler = (math.radians(50), 0, 0); c.lens = 50; s.camera = co; L = bpy.data.lights.new('l', 'AREA'); L.energy = 38; L.size = .5; lo = bpy.data.objects.new('l', L); s.collection.objects.link(lo); lo.location = (-.8, .5, .6); lo.rotation_euler = (math.radians(55), 0, math.radians(-125 - 90))
    w = bpy.data.worlds.new('w'); s.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[1].default_value = .8; bpy.ops.mesh.primitive_plane_add(size=3); s.render.filepath = a[1]; bpy.ops.render.render(write_still=True)
