# blender -b --factory-startup --python batard.py -- OUT.glb MASKS.png [PICTURE.png] : a loaf with four cuts across it, a dark crust and flour on top, in the place of a glowing potato. MASKS: red how dark, green how much of the inside shows, blue flour
import bpy, sys, math, numpy as np
from mathutils import Vector
a = sys.argv[sys.argv.index('--') + 1:]; [bpy.data.objects.remove(o) for o in list(bpy.data.objects)]; R = np.random.default_rng(541)
def grid(n): return R.random((n, n, n))
G = [grid(32) for _ in range(4)]
def noise(p, g):
    i = np.floor(p).astype(int); f = p - i; f = f * f * (3 - 2 * f); o = 0
    for dx in (0, 1):
        for dy in (0, 1):
            for dz in (0, 1): o = o + g[(i[..., 0] + dx) % 32, (i[..., 1] + dy) % 32, (i[..., 2] + dz) % 32] * np.where(dx, f[..., 0], 1 - f[..., 0]) * np.where(dy, f[..., 1], 1 - f[..., 1]) * np.where(dz, f[..., 2], 1 - f[..., 2])
    return o
def fbm(p, k, n=4): return sum(noise(p * k * 2.03 ** i + 7.3 * i, G[i]) * .5 ** (i + 1) for i in range(n)) / (1 - .5 ** n)
ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
def loaf(th, ph):   # th along it, 0 to pi; ph round it, 0 on top
    x = np.cos(th); r = np.sin(th) ** .74; p0 = np.stack([x * 1.6, r * np.cos(ph), r * np.sin(ph)], -1); big = fbm(p0, 1.7); mid = fbm(p0 + 5, 6); fine = fbm(p0 + 9, 26, 3)
    cut = np.zeros_like(x); ear = cut.copy(); side = cut.copy()
    for i, c in enumerate((-.60, -.21, .19, .57)):
        wob = .035 * (fbm(p0 + 20 + i, 3) - .5) * 2; d = (x - c - .24 * ph - wob) / .070; t = 1 - ss(.62 + .12 * (i % 2), 1.02, np.abs(ph + .03 * i)); cut = np.maximum(cut, np.exp(-np.abs(d) ** 2.6) * t); ear = np.maximum(ear, np.exp(-((d - 1.28) / .34) ** 2) * t); side = np.maximum(side, np.exp(-((d + 1.35) / .5) ** 2) * t)
    h = 1 + .10 * (big - .5) + .035 * (mid - .5) + .012 * (fine - .5) - .105 * cut * (.8 + .5 * mid) + .060 * ear + .022 * side
    y = r * np.cos(ph) * h; z = r * np.sin(ph) * h; low = y < -.35; y = np.where(low, -.35 - (y + .35) * .06, y); under = ss(-.12, -.36, r * np.cos(ph))
    dark = 1.02 - .42 * ear - .30 * ss(.45, .72, big) * ss(0, .5, np.cos(ph)) - .20 * (mid - .5) - .25 * ss(.80, 1, np.abs(x)) + .22 * ss(.35, -.2, np.cos(ph)) * (1 - under) - .22 * under + .16 * (fine - .5)
    inside = cut * (.72 + .5 * (mid - .3)) * (1 - .35 * ss(.5, .8, fine)); flour = ss(.50, .68, fbm(p0 + 31, 2.6)) * ss(.15, .75, np.cos(ph)) * (1 - .9 * cut) * (.45 + .9 * (fine - .1)) * .8 + .30 * side * ss(.4, .7, fine)
    return np.stack([x * h * .155, z * .092, y * .078 + .028], -1), np.clip(np.stack([dark * .62, inside, flour], -1), 0, 1)
NU, NV = 220, 120; th = np.linspace(.0001, math.pi - .0001, NU + 1); ph = np.linspace(-math.pi, math.pi, NV + 1); A, B = np.meshgrid(th, ph, indexing='ij'); V, _ = loaf(A, B); V[:, -1] = V[:, 0]
F = [(i * (NV + 1) + j, (i + 1) * (NV + 1) + j, (i + 1) * (NV + 1) + j + 1, i * (NV + 1) + j + 1) for i in range(NU) for j in range(NV)]; me = bpy.data.meshes.new('batard'); me.from_pydata(V.reshape(-1, 3).tolist(), [], F); uv = me.uv_layers.new(name='UVMap'); U = np.stack([A / math.pi, (B + math.pi) / (2 * math.pi)], -1).reshape(-1, 2)
for l in me.loops: uv.data[l.index].uv = U[l.vertex_index]
import bmesh; bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free(); [setattr(p, 'use_smooth', True) for p in me.polygons]; o = bpy.data.objects.new('batard', me); bpy.context.scene.collection.objects.link(o)
W, H = 1024, 1024; tx, py = np.meshgrid((np.arange(W) + .5) / W * math.pi, (np.arange(H) + .5) / H * 2 * math.pi - math.pi); _, M = loaf(tx, py); im = bpy.data.images.new('m', W, H); im.colorspace_settings.name = 'Non-Color'; im.pixels.foreach_set(np.dstack([M, np.ones((H, W))]).astype(np.float32).ravel()); im.filepath_raw = a[1]; im.file_format = 'PNG'; im.save()
m = bpy.data.materials.new('crust'); me.materials.append(m); o.select_set(True); bpy.context.view_layer.objects.active = o; bpy.ops.export_scene.gltf(filepath=a[0], export_format='GLB', export_yup=True, use_selection=True); print('triangles', len(me.polygons) * 2)
if len(a) > 2:   # as it will look: the same sum the game does
    m.use_nodes = True; n = m.node_tree; b = n.nodes['Principled BSDF']; t = n.nodes.new('ShaderNodeTexImage'); t.image = im; s = n.nodes.new('ShaderNodeSeparateColor'); n.links.new(t.outputs[0], s.inputs[0])
    def mix(f, A, B, k=1.): q = n.nodes.new('ShaderNodeMix'); q.data_type = 'RGBA'; n.links.new(f, q.inputs[0]); [n.links.new(v, q.inputs[i]) if hasattr(v, 'links') else setattr(q.inputs[i], 'default_value', (*v, 1)) for i, v in ((6, A), (7, B))]; return q.outputs[2]
    c = mix(s.outputs[0], (.0, .0, .0), (.41, .155, .037)); c = mix(s.outputs[1], c, (.52, .36, .19)); c = mix(s.outputs[2], c, (.56, .51, .43)); n.links.new(c, b.inputs['Base Color']); b.inputs['Roughness'].default_value = .62
    S = bpy.context.scene; S.render.engine = 'BLENDER_EEVEE' if 'BLENDER_EEVEE' in {i.identifier for i in S.render.bl_rna.properties['engine'].enum_items} else 'BLENDER_EEVEE_NEXT'; S.render.resolution_x, S.render.resolution_y = 1000, 640; S.world = bpy.data.worlds.new('w'); S.world.use_nodes = True; S.world.node_tree.nodes['Background'].inputs[0].default_value = (.10, .10, .11, 1); k = bpy.data.objects.new('c', bpy.data.cameras.new('c')); k.data.lens = 70; k.data.clip_start = .01; S.collection.objects.link(k); S.camera = k; k.location = (.16, -.62, .40); k.rotation_euler = (Vector((0, 0, .035)) - k.location).to_track_quat('-Z', 'Y').to_euler()
    l = bpy.data.lights.new('l', 'AREA'); l.energy = 9; l.size = .3; j = bpy.data.objects.new('l', l); j.location = (-.6, -.3, .7); j.rotation_euler = (-j.location).to_track_quat('-Z', 'Y').to_euler(); S.collection.objects.link(j); S.render.filepath = a[2]; bpy.ops.render.render(write_still=True)
