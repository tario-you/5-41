# lantern.py GLTF OUTDIR : the wooden lantern (Poly Haven, wooden_lantern_01, CC0) as one thing, standing on nought, 38 cm to the top of its wire. Blender.
# Its door is wood with a strip of glass in it: that side gets the pane of the side behind it, all four posts are slimmer, and an oil burner with a flame stands where the candle was. Slots: wood, iron, brass, glass, flame
import bpy, bmesh, sys, os, math
from mathutils import Matrix, Vector
A = sys.argv[sys.argv.index('--') + 1:]; K = .72; bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=A[0]); ms = [o for o in bpy.data.objects if o.type == 'MESH']
for o in ms: o.data = o.data.copy(); o.data.transform(o.matrix_world); o.parent = None; o.matrix_world = Matrix()
bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in ms]; bpy.context.view_layer.objects.active = ms[0]; bpy.ops.object.join(); o = bpy.context.view_layer.objects.active; o.name = o.data.name = 'lantern'; lo = min(v.co.z for v in o.data.vertices); o.data.transform(Matrix.Scale(K, 4) @ Matrix.Translation((0, 0, -lo)))
for m in o.data.materials: m.name = 'glass' if 'glass' in m.name else 'wood'
b = bmesh.new(); b.from_mesh(o.data); bmesh.ops.remove_doubles(b, verts=b.verts, dist=1e-6); left = set(b.verts); parts = []
while left:
    st = [left.pop()]; c = []
    while st:
        q = st.pop(); c.append(q)
        for e in q.link_edges:
            w = e.other_vert(q)
            if w in left: left.discard(w); st.append(w)
    lo, hi = [min(v.co[k] for v in c) * 100 for k in range(3)], [max(v.co[k] for v in c) * 100 for k in range(3)]; parts.append((c, lo, hi, [(x + y) / 2 for x, y in zip(lo, hi)]))
names = [m.name for m in o.data.materials]; [o.data.materials.append(bpy.data.materials.new(n)) for n in ('iron', 'brass', 'flame')]; IRON, BRASS, FLAME = (len(names) + k for k in range(3)); dead, side = [], []
for c, lo, hi, m in parts:
    if (m[1] < -5.4 and abs(m[0]) < 5.1 and lo[2] > 1.9) or (abs(m[0]) < 3.2 and abs(m[1]) < 3.2 and lo[2] > 2.7 and hi[2] < 15.4): dead += c   # the door; the candle and its dish
    elif abs(m[0]) > 5.9 and abs(m[1]) > 5.9 and hi[2] - lo[2] > 20:   # a post: slimmer, its outer corner stays
        for v in c:
            for k in (0, 1): e = 7.05 * (1 if m[k] > 0 else -1) / 100; v.co[k] = e + (v.co[k] - e) * .5
    elif 4 < max(abs(m[0]), abs(m[1])) < 7 and lo[2] > 2.5 and hi[2] < 24.5:   # rails, frames and panes: wide enough for the slimmer posts
        k = 1 if abs(m[0]) > abs(m[1]) else 0
        for v in c: v.co[k] *= 1.17
        if m[1] > 4: side += [f for f in {f for v in c for f in v.link_faces}]
    elif hi[2] > 30:   # the wire
        for f in {f for v in c for f in v.link_faces}: f.material_index = IRON
new = bmesh.ops.duplicate(b, geom=side + list({v for f in side for v in f.verts}) + list({e for f in side for e in f.edges}))['geom']; bmesh.ops.rotate(b, verts=[v for v in new if isinstance(v, bmesh.types.BMVert)], matrix=Matrix.Rotation(math.pi, 3, 'Z')); bmesh.ops.delete(b, geom=dead, context='VERTS')
def lathe(rows, slot, n=28):   # (radius, height) in cm, from below
    R = [[b.verts.new((r_ / 100 * math.cos(2 * math.pi * k / n), r_ / 100 * math.sin(2 * math.pi * k / n), z / 100)) for k in range(n)] for r_, z in rows]
    for x, y in zip(R, R[1:]):
        for k in range(n): f = b.faces.new((x[k], x[(k + 1) % n], y[(k + 1) % n], y[k])); f.material_index = slot; f.smooth = True
    f = b.faces.new(R[-1]); f.material_index = slot; f = b.faces.new(R[0][::-1]); f.material_index = slot
lathe([(3.0, 2.7), (3.4, 3.0), (3.6, 4.2), (3.5, 5.6), (2.9, 6.8), (1.6, 7.5), (1.3, 7.8), (1.3, 8.6), (1.75, 8.8), (1.75, 9.6), (1.2, 9.9), (.75, 10.6), (.6, 10.9)], BRASS)
lathe([(.30, 10.9), (.62, 11.5), (.86, 12.4), (.90, 13.2), (.74, 14.3), (.48, 15.5), (.22, 16.6), (.05, 17.5)], FLAME); bmesh.ops.recalc_face_normals(b, faces=[f for f in b.faces if f.material_index in (BRASS, FLAME)]); b.to_mesh(o.data); b.free()
for q in list(bpy.data.objects):
    if q is not o: bpy.data.objects.remove(q, do_unlink=True)
os.makedirs(A[1], exist_ok=True); bpy.ops.export_scene.fbx(filepath=A[1] + '/lantern.fbx', use_selection=False, object_types={'MESH'}, mesh_smooth_type='FACE', bake_anim=False); print('LANTERN', len(o.data.vertices), 'points, high', round(max(v.co.z for v in o.data.vertices) * 100, 2), 'wide', round(max(v.co.x for v in o.data.vertices) * 200, 1), [m.name for m in o.data.materials])
