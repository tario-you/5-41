# blender -b --factory-startup --python platecamera.py -- OUT.glb [PICTURE.png] : the photographer's plate camera. It was a brown box with a yellow circle on it. Stands on the floor, looks along +y (three's -z)
import bpy, bmesh, math, sys, os
from mathutils import Vector, Matrix
a = sys.argv[sys.argv.index('--') + 1:]; T = os.path.abspath(os.path.dirname(__file__) + '/../../../sleep-of-nations/public/assets/tex') + '/'; [bpy.data.objects.remove(o) for o in list(bpy.data.objects)]
def mat(name, col=(1, 1, 1), rough=.5, metal=0., tex=None, size=1024, tint=(1, 1, 1)):
    m = bpy.data.materials.new(name); m.use_nodes = True; n = m.node_tree; b = n.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (*col, 1); b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal
    if tex:
        def im(k, data=False):
            i = bpy.data.images.load(T + f'{tex}_{k}.jpg'); i.scale(size, size); i.colorspace_settings.name = 'Non-Color' if data else 'sRGB'; q = n.nodes.new('ShaderNodeTexImage'); q.image = i; return q
        d = im('diff')
        if tint != (1, 1, 1):
            import numpy as np; px = np.empty(size * size * 4, np.float32); d.image.pixels.foreach_get(px); px = px.reshape(-1, 4); px[:, :3] = np.clip(px[:, :3] * np.array(tint), 0, 1); d.image.pixels.foreach_set(px.ravel()); d.image.pack()
        n.links.new(d.outputs[0], b.inputs['Base Color']); nm = n.nodes.new('ShaderNodeNormalMap'); n.links.new(im('nor', True).outputs[0], nm.inputs['Color']); n.links.new(nm.outputs[0], b.inputs['Normal'])
        s = n.nodes.new('ShaderNodeSeparateColor'); n.links.new(im('arm', True).outputs[0], s.inputs[0]); n.links.new(s.outputs[1], b.inputs['Roughness']); n.links.new(s.outputs[2], b.inputs['Metallic'])
    return m
WOOD = mat('wood', tex='wood_table_worn', tint=(.80, .52, .36)); HIDE = mat('hide', tex='fabric_leather_02', tint=(.17, .13, .12)); BRASS = mat('brass', (.60, .39, .13), .30, 1.); DULL = mat('dullbrass', (.36, .24, .10), .48, 1.); GLASS = mat('glass', (.012, .014, .022), .04, 0.); CLOTH = mat('cloth', (.012, .011, .012), .95); IRON = mat('iron', (.05, .05, .052), .5, 1.)
def add(bm, m, uv=1.6, smooth=False, bevel=0):
    me = bpy.data.meshes.new('p'); bm.normal_update(); bm.to_mesh(me); bm.free(); o = bpy.data.objects.new('p', me); bpy.context.scene.collection.objects.link(o); me.materials.append(m); bpy.context.view_layer.objects.active = o; o.select_set(True)
    if bevel: q = o.modifiers.new('b', 'BEVEL'); q.width = bevel; q.segments = 2; q.limit_method = 'ANGLE'; bpy.ops.object.modifier_apply(modifier='b')
    l = me.uv_layers.new(name='UVMap') if not me.uv_layers else me.uv_layers[0]
    for p in me.polygons:   # each face from its own side, the grain along the longest way
        n = p.normal; k = max(range(3), key=lambda i: abs(n[i])); u, v = [(1, 2), (0, 2), (0, 1)][k]
        for i in p.loop_indices: c = me.vertices[me.loops[i].vertex_index].co; l.data[i].uv = (c[u] * uv + .13 * k, c[v] * uv + .31 * k)
        p.use_smooth = smooth
    o.select_set(False); return o
def box(m, s, at, rot=None, bevel=.003, uv=1.6):
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1); bmesh.ops.scale(bm, vec=s, verts=bm.verts); bmesh.ops.transform(bm, matrix=Matrix.Translation(at) @ (rot or Matrix()), verts=bm.verts); return add(bm, m, uv, False, bevel)
def rod(m, A, B, r, r2=None, n=28, caps=True):
    A, B = Vector(A), Vector(B); d = B - A; bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=caps, segments=n, radius1=r, radius2=r if r2 is None else r2, depth=d.length); bmesh.ops.transform(bm, matrix=Matrix.Translation((A + B) / 2) @ d.to_track_quat('Z', 'Y').to_matrix().to_4x4(), verts=bm.verts); o = add(bm, m, 3, True); 
    for p in o.data.polygons: p.use_smooth = len(p.vertices) == 4
    return o
def frame(m, w, h, t, d, y, z):   # a picture frame standing up
    for s in (-1, 1): box(m, (t, d, h), (s * (w - t) / 2, y, z)); box(m, (w - 2 * t, d, t), (0, y, z + s * (h - t) / 2))
H = 1.42
frame(WOOD, .34, .34, .036, .055, -.115, H); box(IRON, (.27, .01, .27), (0, -.125, H), bevel=0); frame(WOOD, .30, .30, .03, .03, -.158, H)   # the back, and the plate holder in it
frame(WOOD, .235, .255, .028, .028, .155, H); box(WOOD, (.185, .012, .205), (0, .158, H)); box(WOOD, (.135, .012, .135), (0, .170, H), bevel=.004)
# the bellows: ten folds, from the wide end to the narrow
bm = bmesh.new(); N = 24; rings = []
for i in range(N + 1):
    f = i / N; w = (.268 + (.182 - .268) * f) / 2 - (.013 if i % 2 else 0); y = -.088 + .230 * f; c = .018; rings.append([bm.verts.new((x, y, H + z)) for x, z in ((-w + c, -w), (w - c, -w), (w, -w + c), (w, w - c), (w - c, w), (-w + c, w), (-w, w - c), (-w, -w + c))])
for p, q in zip(rings, rings[1:]):
    for k in range(8): bm.faces.new((p[k], p[(k + 1) % 8], q[(k + 1) % 8], q[k]))
bmesh.ops.recalc_face_normals(bm, faces=bm.faces); add(bm, HIDE, 4)
# the lens: a flange with four screws, the barrel, the hood, and the glass
Y = .176; rod(BRASS, (0, Y, H), (0, Y + .007, H), .060); rod(BRASS, (0, Y, H), (0, Y + .050, H), .043); rod(DULL, (0, Y + .050, H), (0, Y + .058, H), .047); rod(BRASS, (0, Y + .058, H), (0, Y + .100, H), .045, .049, caps=False); rod(BRASS, (0, Y + .098, H), (0, Y + .108, H), .053, .053, caps=False); rod(DULL, (0, Y + .108, H), (0, Y + .098, H), .046, .049, caps=False)
bm = bmesh.new(); bmesh.ops.create_circle(bm, segments=40, radius=.053); o_ = bmesh.ops.create_circle(bm, segments=40, radius=.046)['verts']; bmesh.ops.bridge_loops(bm, edges=bm.edges); bmesh.ops.transform(bm, matrix=Matrix.Translation((0, Y + .108, H)) @ Matrix.Rotation(-math.pi / 2, 4, 'X'), verts=bm.verts); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); add(bm, BRASS, 3)
bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=40, v_segments=20, radius=.075); bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.z < .058], context='VERTS'); bmesh.ops.transform(bm, matrix=Matrix.Translation((0, Y + .018, H)) @ Matrix.Rotation(-math.pi / 2, 4, 'X'), verts=bm.verts); add(bm, GLASS, 3, True); rod(IRON, (0, Y + .052, H), (0, Y + .056, H), .0445)
for i in range(4): t = math.pi / 4 + i * math.pi / 2; rod(DULL, (.052 * math.cos(t), Y + .006, H + .052 * math.sin(t)), (.052 * math.cos(t), Y + .010, H + .052 * math.sin(t)), .0045, n=10)
rod(DULL, (0, Y + .034, H + .043), (0, Y + .034, H + .060), .005, n=12); rod(BRASS, (0, Y + .034, H + .058), (0, Y + .034, H + .066), .009, n=16)
# the bed it slides on, its rails and knobs, and the stays that hold the front up
z = H - .182; box(WOOD, (.27, .36, .022), (0, .02, z)); [box(BRASS, (.012, .35, .006), (s * .105, .02, z + .013), bevel=.001) for s in (-1, 1)]; rod(DULL, (-.165, .10, z), (.165, .10, z), .006, n=14)
for s in (-1, 1): rod(BRASS, (s * .150, .10, z), (s * .172, .10, z), .019, n=24); rod(BRASS, (s * .150, -.06, z), (s * .164, -.06, z), .013, n=20); box(BRASS, (.004, .018, .20), (s * .121, .155, H - .085), bevel=.001); box(BRASS, (.004, .016, .24), (s * .155, -.02, H - .085), Matrix.Rotation(s * 0 + .72, 4, 'X'), .001); rod(DULL, (s * .118, .155, H - .02), (s * .131, .155, H - .02), .010, n=18)
rod(WOOD, (0, 0, z - .012), (0, 0, z - .045), .098, .088, 36); rod(BRASS, (0, 0, z - .045), (0, 0, z - .062), .060, .060, 32)
# three legs, each two slats that become one
for i in range(3):
    t = math.pi / 2 + math.pi + i * 2 * math.pi / 3 + .0; d = Vector((math.cos(t), math.sin(t), 0)); s = Vector((-d.y, d.x, 0)); top = d * .075 + Vector((0, 0, z - .055)); foot = d * .50 + Vector((0, 0, .035)); mid = top.lerp(foot, .52); L = (foot - top).normalized(); R = Matrix((s, L.cross(s), L)).transposed().to_4x4()
    for q in (-1, 1): A, B = top + s * q * .034, mid + s * q * .017; g = (B - A).normalized(); g2 = Matrix((s, g.cross(s).normalized(), g)).transposed().to_4x4(); box(WOOD, (.015, .024, (B - A).length), (A + B) / 2, g2, .002)
    box(WOOD, (.022, .026, (foot - top.lerp(foot, .36)).length), (foot + top.lerp(foot, .36)) / 2, R, .002); box(DULL, (.056, .034, .030), mid, R, .002); rod(BRASS, mid + s * .028, mid + s * .045, .011, n=16); rod(IRON, foot, foot + L * .036, .011, .002, 12); rod(DULL, top - s * .048, top + s * .048, .008, n=14)
# the black cloth over the back of it, pushed up for the moment
bm = bmesh.new(); U, V = 56, 18; g = []
for j in range(V + 1):
    row = []; y = -.065 - .19 * (j / V)
    for i in range(U + 1):
        f = i / U * 2 - 1; e = abs(f); w = .181; fall = .31 + .018 * math.sin(i * .31 + 1) + .012 * math.sin(j * .35); fold = .013 * math.sin(j * 1.05 + i * .05) + .006 * math.sin(j * .55 - i * .12); back = max(0., (j / V - .55) / .45)
        if e < .38: x = f / .38 * w; h = H + .179 - .022 * back * back - .012 * back * math.cos(f / .38 * 4) + .0015 * math.sin(i * .45 + j * .5)
        else: k = (e - .38) / .62; x = math.copysign(w + .012 + .030 * k + fold * min(1, k * 4), f); h = H + .179 - fall * k - .022 * back * back
        row.append(bm.verts.new((x, y + fold * (.6 if e > .38 else 0) * .8, h)))
    g.append(row)
for p, q in zip(g, g[1:]):
    for k in range(U): bm.faces.new((p[k], p[k + 1], q[k + 1], q[k]))
bmesh.ops.recalc_face_normals(bm, faces=bm.faces); o = add(bm, CLOTH, 3, True); bpy.context.view_layer.objects.active = o; q = o.modifiers.new('s', 'SOLIDIFY'); q.thickness = .003; bpy.ops.object.modifier_apply(modifier='s')
for o in bpy.data.objects: o.select_set(True)
bpy.ops.object.join(); o = bpy.context.view_layer.objects.active; o.name = o.data.name = 'platecamera'; print('triangles', sum(len(p.vertices) - 2 for p in o.data.polygons))
bpy.ops.export_scene.gltf(filepath=a[0], export_format='GLB', export_image_format='JPEG', export_yup=True)
if len(a) > 1:
    S = bpy.context.scene; S.render.engine = 'BLENDER_EEVEE' if 'BLENDER_EEVEE' in {i.identifier for i in S.render.bl_rna.properties['engine'].enum_items} else 'BLENDER_EEVEE_NEXT'; S.render.resolution_x, S.render.resolution_y = 1100, 800; S.world = bpy.data.worlds.new('w'); S.world.use_nodes = True; S.world.node_tree.nodes['Background'].inputs[0].default_value = (.10, .09, .08, 1); c = bpy.data.cameras.new('c'); c.lens = 50; k = bpy.data.objects.new('c', c); S.collection.objects.link(k); S.camera = k; k.location = (1.0, 2.0, 1.75); k.rotation_euler = (Vector((0, 0, 1.10)) - k.location).to_track_quat('-Z', 'Y').to_euler()
    for at, e in (((1.6, 1.4, 2.6), 90), ((-1.8, .8, 1.8), 25)): l = bpy.data.lights.new('l', 'AREA'); l.energy = e; l.size = .8; j = bpy.data.objects.new('l', l); j.location = at; j.rotation_euler = (Vector((0, 0, 1.2)) - Vector(at)).to_track_quat('-Z', 'Y').to_euler(); S.collection.objects.link(j)
    S.render.filepath = a[1]; bpy.ops.render.render(write_still=True)
