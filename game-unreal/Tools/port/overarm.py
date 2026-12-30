# overarm.py : (Blender, no window) a soldier's coat, folded once and hung over somebody's forearm: x along the arm, z up, the arm's own axis through 0. Metres. -> pack/props/coat/coat.glb
import bpy, bmesh, math, os, random
from mathutils import Vector, noise
OUT = '/tmp/541/541u/pack/props/coat/coat.glb'; TEX = '../sleep-of-nations/public/assets/tex/'
bpy.ops.wm.read_factory_settings(use_empty=True); S = bpy.context.scene; S.frame_end = 70; D = bpy.data; link = S.collection.objects.link
def active(o): bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o
# what it hangs over
bpy.ops.mesh.primitive_cylinder_add(vertices=40, radius=.047, depth=.9, rotation=(0, math.pi / 2, 0)); arm = bpy.context.object; arm.modifiers.new('c', 'COLLISION'); arm.collision.thickness_outer = .004; arm.collision.cloth_friction = 40
def sheet(name, x0, x1, front, back, lift, nx, skew=0.):   # a piece of cloth lying flat over the arm: y- is the front, towards whoever is being given it
    ny = int(nx * (front + back) / (x1 - x0)); me = D.meshes.new(name); v = []; f = []
    for j in range(ny + 1):
        for i in range(nx + 1):
            u, w = i / nx, j / ny; x = x0 + (x1 - x0) * u; y = -front + (front + back) * w; v.append((x + skew * y, y, .056 + lift + .006 * noise.noise(Vector((x * 9, y * 7, lift * 90)))))
    for j in range(ny):
        for i in range(nx): a = j * (nx + 1) + i; f.append((a, a + 1, a + nx + 2, a + nx + 1))
    me.from_pydata(v, [], f); uv = me.uv_layers.new(name='UVMap')
    for p in me.polygons:
        for l in p.loop_indices: c = v[me.loops[l].vertex_index]; uv.data[l].uv = (c[0] / .34, c[1] / .34)
    o = D.objects.new(name, me); link(o); g = o.vertex_groups.new(name='pin'); [g.add([i], max(0, 1 - abs(c[1]) / .05) * .9, 'REPLACE') for i, c in enumerate(v) if abs(c[1]) < .05]
    m = o.modifiers.new('cloth', 'CLOTH'); q = m.settings; q.quality = 9; q.mass = .55; q.tension_stiffness = q.compression_stiffness = 38; q.shear_stiffness = 14; q.bending_stiffness = 2.4; q.air_damping = 2.5; q.vertex_group_mass = 'pin'; q.pin_stiffness = .6; m.collision_settings.use_self_collision = name != 'sleeve'; q.bending_stiffness = 14 if name == 'sleeve' else 1.6; m.collision_settings.self_distance_min = .006; m.collision_settings.distance_min = .006; m.collision_settings.collision_quality = 4
    return o
def settle(o):
    m = o.modifiers['cloth']; m.point_cache.frame_end = 70
    for f in range(1, 71): S.frame_set(f)
    active(o); bpy.ops.object.modifier_apply(modifier='cloth')
# one after another, each on top of the last: the lining side, the coat's body, one sleeve
L = []
for name, a in (('inner', (-.205, .185, .46, .50, 0, 26, .05)), ('body', (-.215, .205, .56, .42, .012, 28, -.03)), ('sleeve', (.045, .178, .50, .20, .030, 9, -.05))):
    o = sheet(name, *a); settle(o); m = o.modifiers.new('c', 'COLLISION'); o.collision.thickness_outer = .007; o.collision.cloth_friction = 30; L.append(o)
def wool(name, k, rough=.96):
    m = D.materials.new(name); m.use_nodes = True; n = m.node_tree; b = n.nodes['Principled BSDF']; b.inputs['Roughness'].default_value = rough
    im = D.images.new(name + '_c', 512, 512); src = D.images.load(TEX + 'poly_wool_herringbone_diff.jpg'); src.scale(512, 512); px = list(src.pixels); mean = sum(px[0::4]) / (len(px) / 4); out = [0] * len(px)
    for i in range(0, len(px), 4): t = max(.35, min(1.7, 1 + 1.5 * ((px[i] + px[i + 1] + px[i + 2]) / 3 / mean - 1))); out[i], out[i + 1], out[i + 2], out[i + 3] = k[0] * t, k[1] * t, k[2] * t, 1
    im.pixels = out; im.file_format = 'PNG'; im.pack(); t = n.nodes.new('ShaderNodeTexImage'); t.image = im; n.links.new(t.outputs[0], b.inputs['Base Color'])
    nr = D.images.load(TEX + 'poly_wool_herringbone_nor.jpg'); nr.scale(512, 512); nr.colorspace_settings.name = 'Non-Color'; nr.pack(); t2 = n.nodes.new('ShaderNodeTexImage'); t2.image = nr; nm = n.nodes.new('ShaderNodeNormalMap'); nm.inputs['Strength'].default_value = .8; n.links.new(t2.outputs[0], nm.inputs['Color']); n.links.new(nm.outputs[0], b.inputs['Normal']); return m
out_ = wool('coat_wool', (.265, .355, .51)); lin = wool('coat_lining', (.30, .29, .27)); brass = D.materials.new('coat_brass'); brass.use_nodes = True; bb = brass.node_tree.nodes['Principled BSDF']; bb.inputs['Base Color'].default_value = (.42, .29, .11, 1); bb.inputs['Metallic'].default_value = 1; bb.inputs['Roughness'].default_value = .42
for o, th in zip(L, (.012, .019, .024)):
    o.modifiers.clear(); active(o); m = o.modifiers.new('s', 'SOLIDIFY'); m.thickness = th; m.offset = 1; m.use_even_offset = False; bpy.ops.object.modifier_apply(modifier='s'); m = o.modifiers.new('b', 'BEVEL'); m.width = th * .42; m.segments = 2; m.limit_method = 'ANGLE'; m.angle_limit = math.radians(50); bpy.ops.object.modifier_apply(modifier='b'); m = o.modifiers.new('u', 'SUBSURF'); m.levels = 1; bpy.ops.object.modifier_apply(modifier='u')
    me = o.data; vn = [v.normal.copy() for v in me.vertices]
    for v, k in zip(me.vertices, vn): p = v.co; dn = max(0, min(1, (-p.z - .02) / .34)); wd = 0 if o.name == 'inner' else (.011 if o.name == 'body' else .005) * dn * (math.sin(p.x * (31 if o.name == 'body' else 62) + 1.7 * noise.noise(p * 4) + .8) + .45 * math.sin(p.x * 71 + 2)); p += k * wd; v.co = p + k * (.0035 * noise.noise(p * 13) + .0014 * noise.noise(p * 41))
    me.materials.append(lin if o.name == 'inner' else out_); [setattr(p, 'use_smooth', True) for p in me.polygons]
# the buttons down one edge of the front, and the cuff's two: laid on whatever cloth is there
dg = bpy.context.evaluated_depsgraph_get(); B = []
def button(o, x, z, r=.0115):
    ok, p, n, _ = o.ray_cast(Vector((x, -.6, z)), Vector((0, 1, 0)))
    if not ok: print('no cloth at', x, z); return
    bpy.ops.mesh.primitive_uv_sphere_add(segments=20, ring_count=10, radius=r, location=p + n * .001); b = bpy.context.object; b.scale = (1, 1, .42); b.rotation_mode = 'QUATERNION'; b.rotation_quaternion = n.to_track_quat('Z', 'Y'); b.data.materials.append(brass); [setattr(q, 'use_smooth', True) for q in b.data.polygons]; B.append(b)
for z in (-.11, -.21, -.31, -.41): button(L[1], -.165, z)
for x in (.085, .115): button(L[2], x, -.415, .0085)
D.objects.remove(arm); bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in L + B]; bpy.context.view_layer.objects.active = L[1]; bpy.ops.object.transform_apply(location=True, rotation=True, scale=True); bpy.ops.object.join(); o = bpy.context.object; o.name = o.data.name = 'coat'
xs = [v.co for v in o.data.vertices]; print('541| coat', len(o.data.polygons), 'faces', [round(min(c[i] for c in xs), 3) for i in range(3)], [round(max(c[i] for c in xs), 3) for i in range(3)])
bpy.ops.export_scene.gltf(filepath=OUT, export_format='GLB', use_selection=True, export_yup=True, export_apply=True)
# and a look at it
S.render.engine = 'CYCLES'; S.cycles.samples = 24; S.cycles.device = 'CPU'; S.render.threads_mode = 'FIXED'; S.render.threads = 3; S.render.resolution_x, S.render.resolution_y = 1100, 620; w = D.worlds.new('w'); S.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.05, .055, .065, 1)
c = D.objects.new('cam', D.cameras.new('cam')); link(c); S.camera = c; c.location = (.10, -1.15, .42); c.rotation_euler = (Vector((0, 0, -.2)) - c.location).to_track_quat('-Z', 'Y').to_euler(); c.data.lens = 38
for p, e, k in (((-1.2, -1.3, 1.6), 60, (1, .86, .66)), ((1.6, -.4, .6), 22, (.7, .83, 1))): l = D.lights.new('l', 'AREA'); l.energy = e; l.size = .6; l.color = k; q = D.objects.new('l', l); link(q); q.location = p; q.rotation_euler = (Vector((0, 0, -.2)) - q.location).to_track_quat('-Z', 'Y').to_euler()
S.render.filepath = '/tmp/541/541u/cast/coat5.png'; bpy.ops.render.render(write_still=True)
