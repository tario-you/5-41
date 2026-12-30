# blender -b --factory-startup --python noose.py -- OUT.glb [PICTURE.png] : three strands of hemp, laid round each other, where there was a ring of smooth pipe. The same size and the same middle as before
import bpy, sys, math, numpy as np
from mathutils import Vector
a = sys.argv[sys.argv.index('--') + 1:]; [bpy.data.objects.remove(o) for o in list(bpy.data.objects)]; R = np.random.default_rng(541)
V, F, UV = [], [], []
def rope(pts, r, pitch, step=.006, n=7, wob=.0):
    pts = np.array(pts, float); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(pts, axis=0), axis=1))]; L = d[-1]; s = np.linspace(0, L, max(8, int(L / step))); c = np.stack([np.interp(s, d, pts[:, i]) for i in range(3)], 1)
    k = np.array([.25, .5, .25]); [c.__setitem__(slice(1, -1), np.stack([np.convolve(c[:, i], k, 'valid') for i in range(3)], 1)) for _ in range(6)]
    if wob: c[1:-1] += np.stack([np.sin(s * 3.1 + i) * wob for i in (0, 2, 4)], 1)[1:-1]
    t = np.gradient(c, axis=0); t /= np.linalg.norm(t, axis=1, keepdims=True); N = np.zeros_like(t); u = np.cross(t[0], (0, 1, 0)); u = u if np.linalg.norm(u) > .1 else np.cross(t[0], (1, 0, 0)); u /= np.linalg.norm(u)
    for i in range(len(t)): u = u - t[i] * u.dot(t[i]); u /= np.linalg.norm(u); N[i] = u
    B = np.cross(t, N); hair = 1 + .05 * (R.random((3, len(s))) - .5)
    for q in range(3):
        ph = q * 2 * math.pi / 3 + s / pitch * 2 * math.pi; m = c + (N * np.cos(ph)[:, None] + B * np.sin(ph)[:, None]) * r * .50; b0 = len(V)
        for i in range(len(s)):
            for j in range(n): w = 2 * math.pi * j / n; V.append(m[i] + (N[i] * math.cos(w) + B[i] * math.sin(w)) * r * .56 * hair[q, i]); UV.append((s[i] * 9 + q * .3, j / n * .33 + q / 3))
        for i in range(len(s) - 1):
            for j in range(n): F.append((b0 + i * n + j, b0 + i * n + (j + 1) % n, b0 + (i + 1) * n + (j + 1) % n, b0 + (i + 1) * n + j))
A = np.linspace(math.radians(-152), math.radians(152), 70); loop = [(.142 * math.sin(w), .003 * math.sin(w * 2), -.142 * math.cos(w)) for w in A]; rope([(-.010, 0, .275), (-.011, 0, .20), (-.020, 0, .150)] + loop + [(.020, 0, .150), (.011, 0, .20), (.010, 0, .275)], .0135, .046)
# seven turns round it, close together, and the end tucked under the last
H = np.linspace(0, 7 * 2 * math.pi, 7 * 26); rope([(.031 * math.cos(w), .0245 * math.sin(w), .134 + w / (2 * math.pi) * .0212) for w in H], .0112, .040, .005); rope([(.030, .010, .282), (.022, .016, .300), (.012, .020, .318), (.017, .024, .340), (.030, .026, .352)], .0112, .040, .005)
rope([(0, 0, .262), (0, 0, .5), (.002, 0, 1.2), (0, 0, 2.6), (0, 0, 4.2)], .0135, .046, .0075, 6, .0012)
me = bpy.data.meshes.new('noose'); me.from_pydata([tuple(map(float, v)) for v in V], [], F); l = me.uv_layers.new(name='UVMap')
for q in me.loops: l.data[q.index].uv = UV[q.vertex_index]
[setattr(p, 'use_smooth', True) for p in me.polygons]; me.validate(); o = bpy.data.objects.new('noose', me); bpy.context.scene.collection.objects.link(o); print('triangles', sum(len(p.vertices) - 2 for p in me.polygons))
W = 512; y, x = np.mgrid[0:W, 0:W] / W; f = np.zeros((W, W))   # fibres, a little askew, some of them pale
for i in range(5): n = 24 * 2 ** i; g = R.random((n, 9)); u = (y * n + x * 3 * (1 + i % 2)) % n; j = u.astype(int) % n; k = (x * 9) % 9; k0 = k.astype(int) % 9; fr = k - np.floor(k); f += (g[j, k0] * (1 - fr) + g[j, (k0 + 1) % 9] * fr) * .55 ** i
f = (f - f.min()) / (f.max() - f.min()); c = np.stack([.50 * (.45 + .8 * f), .385 * (.42 + .8 * f), .235 * (.38 + .8 * f)], -1); im = bpy.data.images.new('hemp', W, W); im.pixels.foreach_set(np.dstack([np.clip(c, 0, 1), np.ones((W, W))]).astype(np.float32).ravel()); im.pack()
m = bpy.data.materials.new('hemp'); m.use_nodes = True; n = m.node_tree; b = n.nodes['Principled BSDF']; t = n.nodes.new('ShaderNodeTexImage'); t.image = im; n.links.new(t.outputs[0], b.inputs['Base Color']); b.inputs['Roughness'].default_value = .93; me.materials.append(m); o.select_set(True); bpy.context.view_layer.objects.active = o
bpy.ops.export_scene.gltf(filepath=a[0], export_format='GLB', export_yup=True, use_selection=True)
if len(a) > 1:
    S = bpy.context.scene; S.render.engine = 'BLENDER_EEVEE' if 'BLENDER_EEVEE' in {i.identifier for i in S.render.bl_rna.properties['engine'].enum_items} else 'BLENDER_EEVEE_NEXT'; S.render.resolution_x, S.render.resolution_y = 700, 860; S.world = bpy.data.worlds.new('w'); S.world.use_nodes = True; S.world.node_tree.nodes['Background'].inputs[0].default_value = (.16, .18, .21, 1); k = bpy.data.objects.new('c', bpy.data.cameras.new('c')); k.data.lens = 50; S.collection.objects.link(k); S.camera = k; k.location = (.12, -.85, .16); k.rotation_euler = (Vector((0, 0, .12)) - k.location).to_track_quat('-Z', 'Y').to_euler()
    q = bpy.data.lights.new('l', 'AREA'); q.energy = 14; q.size = .4; j = bpy.data.objects.new('l', q); j.location = (-.9, -.5, .9); j.rotation_euler = (-j.location).to_track_quat('-Z', 'Y').to_euler(); S.collection.objects.link(j); S.render.filepath = a[1]; bpy.ops.render.render(write_still=True)
