# blender -b --factory-startup --python razor.py -- OUT.glb [LOOK.png] : a cut-throat razor, open. Metres; the pin at nought, the handle along -x, the blade along +x, its edge down. Slots: razor0 steel, razor1 horn
import bpy, sys, math, bmesh
from mathutils import Vector
a = sys.argv[sys.argv.index('--') + 1:]; bpy.ops.wm.read_factory_settings(use_empty=True); M = []
for n, c, r, m in (('razor0', (.55, .56, .58), .16, 1), ('razor1', (.02, .015, .012), .35, 0)):
    q = bpy.data.materials.new(n); q.use_nodes = True; b = next(x for x in q.node_tree.nodes if x.type == 'BSDF_PRINCIPLED'); b.inputs['Base Color'].default_value = (*c, 1); b.inputs['Roughness'].default_value = r; b.inputs['Metallic'].default_value = m; M.append(q)
bm = bmesh.new()
def rings(R, mat, close=True):   # one ring after another along x
    V = [[bm.verts.new(p) for p in r] for r in R]; n = len(R[0]); F = []
    for r0, r1 in zip(V, V[1:]): F += [bm.faces.new((r0[i], r0[(i + 1) % n], r1[(i + 1) % n], r1[i])) for i in range(n)]
    if close: F += [bm.faces.new(V[0][::-1]), bm.faces.new(V[-1])]
    for f in F: f.material_index = mat; f.smooth = True
def blade(x, top, low, th):   # ground hollow: thick at the back, nothing at the edge
    h = top - low; return [(x, th * s, top - h * t) for t, s in ((0, .55), (.06, 1), (.16, .95), (.35, .42), (.6, .14), (1, .02))] + [(x, -th * s, top - h * t) for t, s in ((1, .02), (.6, .14), (.35, .42), (.16, .95), (.06, 1), (0, .55))]
rings([blade(x, t, l, w) for x, t, l, w in ((-.006, .0035, -.0035, .0016), (.004, .0040, -.0040, .0018), (.022, .0045, -.0030, .0020), (.034, .0050, -.0032, .0024), (.038, .0055, -.0115, .0026), (.044, .0055, -.0150, .0027), (.075, .0052, -.0152, .0027), (.103, .0050, -.0152, .0026), (.109, .0040, -.0140, .0022), (.112, .0012, -.0100, .0014))], 0)
for s in (1, -1):   # two scales of horn, a little bent, with a pin at both ends
    P = [(-.150 + .156 * t, -.0052 * math.sin(math.pi * t) + .0005, .0050 + .0040 * math.sin(math.pi * min(1, t * 1.15)) - .0015 * t) for t in [i / 14 for i in range(15)]]
    rings([[(x, s * (.0019 + .0026 * max(0, math.cos(u))), z + h * math.sin(u)) for u in [2 * math.pi * k / 12 for k in range(12)]] for x, z, h in P], 1)
for x in (0, -.146): rings([[(x + .0018 * math.cos(u), y, .0005 + .0018 * math.sin(u)) for u in [2 * math.pi * k / 10 for k in range(10)]] for y in (-.0051, .0051)], 0)
bmesh.ops.recalc_face_normals(bm, faces=bm.faces); me = bpy.data.meshes.new('razor'); bm.to_mesh(me); [me.materials.append(m) for m in M]; o = bpy.data.objects.new('razor', me); bpy.context.scene.collection.objects.link(o); uv = me.uv_layers.new(name='UVMap')
for l in me.loops: v = me.vertices[l.vertex_index].co; uv.data[l.index].uv = (v.x * 8, v.z * 8)
bpy.context.view_layer.objects.active = o; o.select_set(True); bpy.ops.export_scene.gltf(filepath=a[0], use_selection=True, export_format='GLB'); print('RAZOR', len(me.vertices), 'points', [round(q, 3) for q in o.dimensions])
if len(a) > 1:
    sc = bpy.context.scene; bpy.ops.mesh.primitive_plane_add(size=2, location=(0, 0, -.02)); g = bpy.data.materials.new('g'); g.use_nodes = True; next(x for x in g.node_tree.nodes if x.type == 'BSDF_PRINCIPLED').inputs['Base Color'].default_value = (.35, .33, .3, 1); bpy.context.object.data.materials.append(g); w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.7, .75, .85, 1)
    s = bpy.data.lights.new('s', 'SUN'); s.energy = 2.5; so = bpy.data.objects.new('s', s); so.rotation_euler = (.7, .2, .5); sc.collection.objects.link(so); c = bpy.data.cameras.new('c'); co = bpy.data.objects.new('c', c); sc.collection.objects.link(co); sc.camera = co; c.lens = 60; co.location = (.03, -.36, .15); co.rotation_euler = (Vector((-.02, 0, 0)) - co.location).to_track_quat('-Z', 'Y').to_euler(); sc.render.engine = 'CYCLES'; sc.cycles.samples = 24; sc.cycles.device = 'CPU'; sc.render.threads_mode = 'FIXED'; sc.render.threads = 4; sc.render.resolution_x = 900; sc.render.resolution_y = 420; sc.render.filepath = a[1]; bpy.ops.render.render(write_still=True)
