# blender -b --factory-startup --python tableware.py -- PACKDIR [PICTURE.png] : what lies on a table where people sit: blotter (leather, papers, a pencil), teacup (saucer, spoon, half drunk), coffeetray (pot, milk, sugar). Metres, y up in the file, its foot at nought
import bpy, sys, math, numpy as np
from mathutils import Vector, Matrix
a = sys.argv[sys.argv.index('--') + 1:]; [bpy.data.objects.remove(o) for o in list(bpy.data.objects)]; R = np.random.default_rng(541); C = bpy.context.scene.collection
def mat(n, col, ro=.5, me=0., pix=None):
    m = bpy.data.materials.new(n); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (*col, 1); b.inputs['Roughness'].default_value = ro; b.inputs['Metallic'].default_value = me
    if pix is not None: h, w = pix.shape[:2]; i = bpy.data.images.new(n, w, h); i.pixels.foreach_set(np.dstack([np.clip(pix, 0, 1), np.ones((h, w))]).astype(np.float32).ravel()); i.pack(); t = m.node_tree.nodes.new('ShaderNodeTexImage'); t.image = i; m.node_tree.links.new(t.outputs[0], b.inputs['Base Color'])
    return m
def cloud(h, w, n): 
    s = np.zeros((h, w)); y, x = np.mgrid[0:h, 0:w]
    for k in range(n): f = 3 * 2 ** k; g = R.random((f + 1, f + 1)); u, v = x / w * f, y / h * f; i, j = u.astype(int), v.astype(int); p, q = u - i, v - j; p, q = p * p * (3 - 2 * p), q * q * (3 - 2 * q); s += ((g[j, i] * (1 - p) + g[j, i + 1] * p) * (1 - q) + (g[j + 1, i] * (1 - p) + g[j + 1, i + 1] * p) * q) * .5 ** k
    return (s - s.min()) / (s.max() - s.min())
def obj(n, V, F, m, uv=None, smooth=True):
    me = bpy.data.meshes.new(n); me.from_pydata([tuple(map(float, v)) for v in V], [], F); me.materials.append(m); o = bpy.data.objects.new(n, me); C.objects.link(o); l = me.uv_layers.new(name='UVMap')
    for p in me.polygons:
        p.use_smooth = smooth
        for i in p.loop_indices: v = me.vertices[me.loops[i].vertex_index].co; l.data[i].uv = uv(v) if uv else (v.x * 6, v.y * 6)
    return o
def curve(q, n):   # through all its points, without corners
    q = np.array(q, float); w = np.vstack([2 * q[0] - q[1], q, 2 * q[-1] - q[-2]]); o = [q[0]]
    for i in range(1, len(w) - 2):
        for t in np.arange(1, n + 1) / n: A, B, C_, D = w[i - 1:i + 3]; o.append(.5 * (2 * B + (C_ - A) * t + (2 * A - 5 * B + 4 * C_ - D) * t * t + (3 * B - A - 3 * C_ + D) * t ** 3))
    return np.array(o)
def lathe(n, prof, m, at=(0, 0, 0), k=48, cap=True, soft=0):   # a turned thing: (radius, height) from its foot, over the lip and down inside
    if soft: prof = [(max(r, 0), z) for r, z in curve(prof, soft)]
    V = [(r * math.cos(t) + at[0], r * math.sin(t) + at[1], z + at[2]) for r, z in prof for t in [2 * math.pi * j / k for j in range(k)]]; F = [(i * k + j, i * k + (j + 1) % k, (i + 1) * k + (j + 1) % k, (i + 1) * k + j) for i in range(len(prof) - 1) for j in range(k)]
    if cap: F += [tuple(reversed(range(k))), tuple(range((len(prof) - 1) * k, len(prof) * k))]
    return obj(n, V, F, m)
def box(n, s, at, m, rz=0, uv=None, bev=.0):
    x, y, z = (q / 2 for q in s); V = [(i * x, j * y, k * z) for i in (-1, 1) for j in (-1, 1) for k in (-1, 1)]; F = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]; o = obj(n, V, F, m, uv, False); bpy.context.view_layer.objects.active = o
    if bev: b = o.modifiers.new('b', 'BEVEL'); b.width = bev; b.segments = 3; bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.ops.object.modifier_apply(modifier='b')
    o.data.transform(Matrix.Translation(at) @ Matrix.Rotation(rz, 4, 'Z')); return o
def tube(n, pts, r, m, k=10):
    if len(pts) > 3: v = isinstance(r, list); c = curve([(*p, r[i] if v else r) for i, p in enumerate(pts)], 5); pts = c[:, :3]; r = [float(x) for x in c[:, 3]]
    pts = [Vector(p) for p in pts]; V, F = [], []; e = [max(p[c] for p in pts) - min(p[c] for p in pts) for c in range(3)]; N = Vector([1. if c == e.index(min(e)) else 0. for c in range(3)])   # one side for all of it, or it wrings itself
    for i, p in enumerate(pts):
        t = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized(); u = t.cross(N if abs(t.dot(N)) < .95 else Vector((1, 0, 0))).normalized(); w = t.cross(u); rr = r[i] if isinstance(r, (list, tuple)) else r; V += [p + (u * math.cos(2 * math.pi * j / k) + w * math.sin(2 * math.pi * j / k)) * rr for j in range(k)]
    F = [(i * k + j, i * k + (j + 1) % k, (i + 1) * k + (j + 1) % k, (i + 1) * k + j) for i in range(len(pts) - 1) for j in range(k)] + [tuple(range(k)), tuple(reversed(range((len(pts) - 1) * k, len(pts) * k)))]; return obj(n, V, F, m)
def typed(h=512, w=384, lines=22, head=True):   # paper somebody has typed on: too small to read, uneven, two lines struck out, the ring of a cup
    p = np.ones((h, w, 3)) * np.array([.80, .765, .66]) * (.90 + .14 * cloud(h, w, 5))[..., None]; y = h - 46
    if head: p[y - 5:y + 5, w // 2 - 70:w // 2 + 70] *= .25; y -= 34
    for q in range(lines):
        x = 34; e = w - 34 - int(R.integers(0, 150) if q % 5 == 4 else R.integers(0, 24)); y -= 17 + (9 if q % 5 == 0 else 0)
        if y < 30: break
        while x < e: n = int(R.integers(6, 34)); p[y - 3:y + 3, x:min(x + n, e)] *= .30 + .16 * R.random((6, min(x + n, e) - x))[..., None]; x += n + 7
        if q in (6, 13): p[y - 1:y + 1, 30:e] *= .2
    Y, X = np.mgrid[0:h, 0:w]; d = np.hypot(X - w * .74, Y - h * .22); p *= (1 - .30 * np.exp(-((d - 44) / 2.4) ** 2))[..., None] ** np.array([.6, 1, 1.5]); return p
flat = lambda w, d, cx=0, cy=0: (lambda v: ((v.x - cx) / w + .5, (v.y - cy) / d + .5))
def give(n, os, seen=None):
    [o.select_set(False) for o in bpy.data.objects]; [o.select_set(True) for o in os]; bpy.context.view_layer.objects.active = os[0]; bpy.ops.object.join(); o = bpy.context.view_layer.objects.active; o.name = n; o.data.name = n; [q.select_set(q is o) for q in bpy.data.objects]; bpy.ops.export_scene.gltf(filepath=f'{a[0]}/{n}/{n}.glb', export_format='GLB', export_yup=True, use_selection=True); print(n, 'triangles', sum(len(p.vertices) - 2 for p in o.data.polygons)); return o
lea = cloud(256, 256, 6)[..., None]; leather = mat('leather', (.05, .02, .012), .48, 0, np.array([.075, .030, .017]) * (.55 + .8 * lea)); pap = [mat(f'paper{i}', (.8, .76, .66), .9, 0, typed(head=i == 0)) for i in range(2)]; blot = mat('blotting', (.12, .17, .13), .95, 0, np.array([.135, .185, .145]) * (.7 + .5 * cloud(256, 256, 6)[..., None]))
wood = mat('pencil', (.42, .27, .04), .45); raw = mat('rawwood', (.55, .37, .20), .8); lead = mat('lead', (.02, .02, .02), .5, .2); china = mat('china', (.70, .68, .62), .16); gilt = mat('gilt', (.75, .50, .18), .3, 1); tea = mat('coffee', (.030, .012, .005), .08); silver = mat('silver', (.58, .55, .50), .27, 1); sugar = mat('sugar', (.80, .78, .73), .85)
B = [box('pad', (.48, .34, .006), (0, 0, .003), leather, bev=.002), box('blot', (.40, .325, .0012), (0, 0, .0065), blot, uv=flat(.4, .325))]
for i, (x, y, r) in enumerate(((-.055, .012, .05), (.045, -.004, -.09), (.052, .006, .03))):
    n = 12; V, F = [], []; k = i % 2; lift = .0074 + i * .0011
    for p in range(n + 1):
        for q in range(n + 1): u, v = p / n - .5, q / n - .5; V.append((u * .21, v * .285, lift + .010 * max(0, u + v - .62) ** 2 * 8 + .0012 * math.sin(u * 5 + i)))
    F = [(p * (n + 1) + q, (p + 1) * (n + 1) + q, (p + 1) * (n + 1) + q + 1, p * (n + 1) + q + 1) for p in range(n) for q in range(n)]; o = obj('sheet', V, F, pap[k], flat(.21, .285)); o.data.transform(Matrix.Translation((x, y, 0)) @ Matrix.Rotation(r, 4, 'Z')); B.append(o)
g = math.radians(38); d = Vector((math.cos(g), math.sin(g), 0)); s = Vector((.03, -.09, .0135)); B += [tube('pencil', [s, s + d * .14], .0036, wood, 6), tube('tip', [s - d * .012, s], [.0011, .0035], raw, 8), tube('point', [s - d * .016, s - d * .0118], [.0002, .0011], lead, 8)]; give('blotter', B)
sau = [(.028, .000), (.030, .002), (.052, .006), (.070, .013), (.0745, .0155), (.0738, .0172), (.066, .0140), (.040, .0080), (.027, .0070), (.0, .0070)]; cup = [(.020, .008), (.0215, .0085), (.021, .012), (.026, .016), (.036, .030), (.0405, .048), (.0425, .062), (.0428, .0632), (.0414, .0628), (.039, .048), (.034, .030), (.022, .018), (.0, .017)]
T = [lathe('saucer', sau, china), lathe('rim', [(.0738, .0166), (.0752, .0166), (.0746, .0178), (.0736, .0176)], gilt, cap=False), lathe('cup', cup, china), lathe('lip', [(.0427, .0618), (.0434, .0626), (.0424, .0640), (.0412, .0628)], gilt, cap=False), lathe('drunk', [(.0355, .0365), (.0, .0366)], tea), tube('ear', [(.0405, 0, .052), (.052, 0, .056), (.062, 0, .049), (.063, 0, .038), (.053, 0, .029), (.035, 0, .027)], [.0040, .0036, .0034, .0034, .0036, .0042], china), tube('spoon', [(-.030, -.050, .0165), (.0, -.056, .0165), (.035, -.058, .0205), (.070, -.057, .0225)], [.0030, .0014, .0014, .0022], silver)]
b = lathe('bowl', [(.0, .0), (.007, .0012), (.0095, .0036), (.0088, .0036), (.0, .0010)], silver, k=20); b.data.transform(Matrix.Translation((-.042, -.047, .0145)) @ Matrix.Scale(1.5, 4, (1, 0, 0))); T.append(b); give('teacup', T)
pot = [(.040, .010), (.043, .012), (.042, .020), (.058, .040), (.066, .075), (.060, .115), (.044, .150), (.037, .172), (.040, .180), (.038, .182), (.030, .190), (.014, .203), (.006, .208), (.010, .216), (.0085, .226), (.0, .229)]
K = [lathe('tray', [(.0, .000), (.165, .000), (.178, .005), (.186, .013), (.189, .0132), (.186, .0165), (.174, .0085), (.160, .0050), (.0, .0050)], silver, k=72), lathe('pot', pot, silver, soft=4), tube('spout', [(.055, 0, .062), (.082, 0, .082), (.094, 0, .118), (.112, 0, .154), (.122, 0, .160)], [.015, .0125, .0095, .0075, .0066], silver, 16), tube('grip', [(-.048, 0, .148), (-.080, 0, .156), (-.103, 0, .134), (-.104, 0, .096), (-.086, 0, .064), (-.058, 0, .054)], [.006, .0062, .0066, .0066, .006, .0055], lead, 12)]
ml = [(.020, .006), (.022, .008), (.030, .024), (.031, .042), (.024, .060), (.027, .072), (.0255, .072), (.022, .060), (.0, .055)]; K += [lathe('milk', ml, china, (.095, -.095, 0), soft=3), lathe('sugar', [(.024, .006), (.038, .022), (.041, .040), (.0395, .040), (.035, .026), (.0, .024)], china, (-.080, -.105, 0)), tube('milkear', [(.118, -.110, .062), (.134, -.121, .058), (.134, -.121, .036), (.119, -.111, .026)], .003, china)]
for i in range(9): t = i * 2.4; r = .021 * math.sqrt(i / 9); K.append(box('lump', (.012, .012, .010), (-.080 + r * math.cos(t), -.105 + r * math.sin(t), .034 + .006 * (i % 3)), sugar, t, bev=.0012))
give('coffeetray', K)
if len(a) > 1:
    O = {o.name.split('.')[0]: o for o in bpy.data.objects}; O['teacup'].location = (.33, .02, 0); O['coffeetray'].location = (.02, .42, 0); box('table', (2, 2, .02), (0, 0, -.0101), mat('t', (.10, .025, .012), .3)); S = bpy.context.scene; S.render.engine = 'BLENDER_EEVEE' if 'BLENDER_EEVEE' in {i.identifier for i in S.render.bl_rna.properties['engine'].enum_items} else 'BLENDER_EEVEE_NEXT'; S.render.resolution_x, S.render.resolution_y = 1100, 760; S.world = bpy.data.worlds.new('w'); S.world.use_nodes = True; S.world.node_tree.nodes['Background'].inputs[0].default_value = (.13, .13, .14, 1)
    k = bpy.data.objects.new('c', bpy.data.cameras.new('c')); k.data.lens = 46; k.data.clip_start = .01; C.objects.link(k); S.camera = k; k.location = (.12, -.85, .62); k.rotation_euler = (Vector((.08, .12, .03)) - k.location).to_track_quat('-Z', 'Y').to_euler(); q = bpy.data.lights.new('l', 'AREA'); q.energy = 16; q.size = .5; j = bpy.data.objects.new('l', q); j.location = (-1, .6, 1.2); j.rotation_euler = (-j.location).to_track_quat('-Z', 'Y').to_euler(); C.objects.link(j); S.render.filepath = a[1]; bpy.ops.render.render(write_still=True)
