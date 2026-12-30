# look.py : one picture of a take as the film's own camera sees it: his skin moved by the take, real cloth, real lantern, the scene's lights. No Unreal, no graphics chip.
# blender -b --factory-startup -t 3 -P look.py -- SCENE.json TAKE.json MAN.npz FEET VIEW PICTURE OUT.png [SAMPLES] [TEXTUREFOLDER]
import bpy, sys, json, math, os, numpy as np
from mathutils import Vector
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); from kin import *
a = sys.argv[sys.argv.index('--') + 1:]; J, T, Z = json.load(open(a[0])), json.load(open(a[1])), np.load(a[2], allow_pickle=True); FEET, VIEW, k, OUT = a[3], a[4], int(a[5]), a[6]; SAM = int(a[7]) if len(a) > 7 else 24; D = os.path.dirname(os.path.abspath(a[0])) + '/'; TX = a[8] if len(a) > 8 else D + 'feet'
B = Body(T['scene']['body']); L = np.array(T['local'][k:k + 1]); p, q = B.world(L[..., :3], N(L[..., 3:])); nm = lambda x: x.replace('-', '').replace('_', '').replace(' ', ''); at = {nm(b): i for i, b in enumerate(B.names)}; mp = np.array([at.get(nm(str(b)), 0) for b in Z['bones']]); K = np.where(Z['K'] >= 0, mp[np.maximum(Z['K'], 0)], 0); W = Z['W']; P0 = Z['P'].astype(float); d = qm(q[0], qi(B.q0)); P = sum(W[:, j:j + 1] * (qr(d[K[:, j]], P0 - B.p0[K[:, j]]) + p[0][K[:, j]]) for j in range(4))
bl = lambda v: np.asarray(v, float) * np.array([.01, -.01, .01]); bpy.ops.wm.read_factory_settings(use_empty=True); S = bpy.context.scene; C = S.collection
def paint(n, col=None, rough=.8, tex=None, nor=None, metal=0):
    m = bpy.data.materials.new(n); m.use_nodes = True; t = m.node_tree; b = next(x for x in t.nodes if x.type == 'BSDF_PRINCIPLED'); b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal
    if col: b.inputs['Base Color'].default_value = (*col, 1)
    if tex: x = t.nodes.new('ShaderNodeTexImage'); x.image = bpy.data.images.load(tex, check_existing=True); t.links.new(x.outputs[0], b.inputs['Base Color'])
    if nor:   # Unreal's relief has its green the other way round
        x = t.nodes.new('ShaderNodeTexImage'); x.image = bpy.data.images.load(nor, check_existing=True); x.image.colorspace_settings.name = 'Non-Color'; s = t.nodes.new('ShaderNodeSeparateColor'); c = t.nodes.new('ShaderNodeCombineColor'); i = t.nodes.new('ShaderNodeMath'); i.operation = 'SUBTRACT'; i.inputs[0].default_value = 1; y = t.nodes.new('ShaderNodeNormalMap')
        for f, g in ((x.outputs[0], s.inputs[0]), (s.outputs[0], c.inputs[0]), (s.outputs[1], i.inputs[1]), (i.outputs[0], c.inputs[1]), (s.outputs[2], c.inputs[2]), (c.outputs[0], y.inputs['Color']), (y.outputs[0], b.inputs['Normal'])): t.links.new(f, g)
    return m
flat = {'linen': (.430, .385, .300, .90), 'braces': (.060, .038, .024, .62), 'button': (.340, .290, .210, .38), 'horn': (.028, .019, .013, .38), 'fur': (.034, .021, .013, .80), 'dress': (.600, .580, .540, .80), 'tie': (.024, .010, .012, .46), 'sole_boots': (.034, .023, .015, .82), 'sole_shoes': (.0065, .006, .0055, .42), 'lace_boots': (.052, .038, .024, .86), 'lace_shoes': (.030, .028, .027, .55)}
kit = {'feet_bare': 'skin', 'feet_boots': 'boots', 'feet_shoes': 'shoes', 'sock': 'sock', 'legs': 'legs_' + FEET, 'legs_bare': 'legs_bare', 'legs_boots': 'legs_boots', 'slacks': 'slacks', 'shirt': 'shirt', 'arms': 'arms', 'vest': 'vest', 'coat': 'coat'}; MEN = os.path.join(HERE, '../../Art/people/')
def stuff(n):
    n = n.split('.')[0]
    if n in flat: return paint(n, flat[n][:3], flat[n][3])
    if n in kit:
        f = f'{TX}/T_{kit[n]}_'; f = f if os.path.exists(f + 'colour.png') else f'{D}feet/T_{kit[n]}_'; return paint(n, tex=f + 'colour.png', nor=f + 'normal.png', rough=.35 if n == 'feet_shoes' else .75)
    return paint(n, tex=MEN + ('suit_Medical_Male_03' if n == 'handsfine' else 'cook_Gardener_Male_01') + '_colour.png', rough=.6)
TOP = float(os.environ.get('BELOW', 999)); ON = (P0[:, 2][Z['F']] < TOP).all(1)   # BELOW=40: only his feet, for a quick look
m = bpy.data.meshes.new('man'); m.from_pydata([tuple(v) for v in bl(P)], [], [tuple(int(x) for x in f) for f in Z['F'][ON]]); u = m.uv_layers.new(name='UVMap'); u.data.foreach_set('uv', Z['UV'][ON].astype(np.float32).ravel()); [m.materials.append(stuff(str(x))) for x in Z['mats']]; m.polygons.foreach_set('material_index', [int(x) for x in Z['FM'][ON]]); m.polygons.foreach_set('use_smooth', [True] * len(m.polygons)); m.update(); C.objects.link(bpy.data.objects.new('man', m))
looks = {}
for s in J.get('slabs', []):
    c = [x / 2 for x in s['cm']]; key = json.dumps([s.get('of'), s.get('tint')]); col = tuple(min(1, x) * .5 for x in s['tint']) if s.get('tint') else (.13, .085, .05) if s.get('of') == 'MI_board' else (.22, .17, .11); mt = looks.get(key) or looks.setdefault(key, paint('w', col, .85)); V = np.array([(x, y, z) for x in (-c[0], c[0]) for y in (-c[1], c[1]) for z in (-c[2], c[2])]); w = math.radians(s.get('rot', [0, 0, 0])[1]); V = np.stack([V[:, 0] * math.cos(w) - V[:, 1] * math.sin(w), V[:, 0] * math.sin(w) + V[:, 1] * math.cos(w), V[:, 2]], 1) + np.array(s['at'])
    g = bpy.data.meshes.new('s'); g.from_pydata([tuple(v) for v in bl(V)], [], [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]); g.materials.append(mt); C.objects.link(bpy.data.objects.new('s', g))
lp = np.array(T['lamp'][k] if 'lamp' in T else T['props']['lamp'][k], float); old = set(bpy.data.objects); 'lamp' in T and bpy.ops.import_scene.fbx(filepath=D + 'lantern2/lantern.fbx'); LT = D + 'lantern2/textures/wooden_lantern_01_'; put = {}
def shine(n):
    y = bpy.data.materials.new(n); y.use_nodes = True; t = y.node_tree; t.nodes.clear(); w = t.nodes.new('ShaderNodeOutputMaterial'); e = t.nodes.new('ShaderNodeEmission'); e.inputs[0].default_value = (1, .62, .28, 1); e.inputs[1].default_value = 40 if n == 'flame' else 1.4
    if n == 'flame': t.links.new(e.outputs[0], w.inputs[0]); return y
    r = t.nodes.new('ShaderNodeBsdfTransparent'); b = t.nodes.new('ShaderNodeAddShader'); t.links.new(r.outputs[0], b.inputs[0]); t.links.new(e.outputs[0], b.inputs[1]); t.links.new(b.outputs[0], w.inputs[0]); return y
for o in [o for o in bpy.data.objects if o not in old and o.type == 'MESH']:
    V = np.array([tuple(o.matrix_world @ v.co) for v in o.data.vertices]) * [100, -100, 100]; o.parent = None; o.matrix_world.identity(); V = qr(np.tile(lp[3:], (len(V), 1)), V * J['lamp'].get('size', 1)) + lp[:3]; o.data.vertices.foreach_set('co', bl(V).astype(np.float32).ravel()); o.data.update(); o.visible_shadow = False
    for i, x in enumerate(o.data.materials):
        n = x.name.split('.')[0]
        if n not in put: put[n] = shine(n) if n in ('glass', 'flame') else paint(n, tex=LT + 'diff_1k.jpg', rough=.6) if n == 'wood' else paint(n, (.10, .095, .09) if n == 'iron' else (.42, .27, .09), .42, metal=.8)
        o.data.materials[i] = put[n]
if J.get('set'):   # what stands round him and what he carries (can.py), each in one plain colour
    G = np.load(J['set']); lin_ = lambda c: tuple(float(x) for x in np.where(c / 255 <= .04045, c / 255 / 12.92, ((c / 255 + .055) / 1.055) ** 2.4))
    for i, w in enumerate(G['who']):
        w = str(w); V, c = G[f'v{i}'].astype(float), G['col'][i]; pr = T['props'].get('lamp' if w == 'glass' else w)
        if w == 'glass': continue
        if pr is not None: V = np.array(pr[k][:3]) + qr(np.tile(N(np.array(pr[k][3:], float)), (len(V), 1)), V)
        hot = w == 'lamp' and c[0] > 250; g = bpy.data.meshes.new('set'); g.from_pydata([tuple(v) for v in bl(V)], [], [tuple(int(x) for x in f) for f in G[f'f{i}']]); g.materials.append(shine('flame') if hot else paint('set', lin_(c), .35 if w in ('can', 'lamp') else .75, metal=.85 if w == 'can' else 0)); len(V) > 60 and g.polygons.foreach_set('use_smooth', [True] * len(g.polygons)); g.update(); o = bpy.data.objects.new('set', g); C.objects.link(o)
        if hot: o.visible_shadow = False
        if len(V) > 60: y = o.modifiers.new('e', 'EDGE_SPLIT'); y.split_angle = math.radians(50)
X = 4 * math.pi * float(os.environ.get('EXPOSE', .0125))   # candela to watts, so that the picture is about as bright as the game's
for l in J['lights']:
    pos = qr(lp[None, 3:], np.array([l['at']], float))[0] + lp[:3] if l.get('on') == 'lamp' else np.array(l['at'], float); e = bpy.data.lights.new('l', 'SPOT' if 'to' in l else 'POINT'); e.energy = l['cd'] * X; e.color = l['col']; e.shadow_soft_size = l.get('soft', 3) * .01; e.use_shadow = l.get('shadow', 1) > 0; o = bpy.data.objects.new('l', e); C.objects.link(o); o.location = bl(pos)
    if 'to' in l: e.spot_size = 2 * math.radians(l.get('outer', 38)); e.spot_blend = 1 - l.get('inner', 20) / l.get('outer', 38); o.rotation_euler = (Vector(bl(l['to'])) - Vector(bl(pos))).to_track_quat('-Z', 'Y').to_euler()
S.world = bpy.data.worlds.new('w'); S.world.use_nodes = True; S.world.node_tree.nodes['Background'].inputs[0].default_value = (.02, .025, .04, 1)
v = J['views'][VIEW]; h = T['hips'][k]; hx = np.array([h[0], h[1], 0]) * v.get('goes', 0); e, o = Vector(bl(np.array(v['eye']) + hx)), Vector(bl(np.array(v['to']) + hx)); cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); C.objects.link(cam); S.camera = cam; cam.location = e; cam.rotation_euler = (o - e).to_track_quat('-Z', 'Y').to_euler(); cam.data.clip_start = .02; cam.data.lens = 18 / (math.tan(math.radians(v['fov']) / 2) * 16 / 9)
S.render.engine = 'CYCLES'; S.cycles.device = 'CPU'; S.cycles.samples = SAM; S.cycles.use_denoising = True; S.render.resolution_x, S.render.resolution_y = [int(x) for x in os.environ.get('SIZE', '960x540').split('x')]; S.view_settings.view_transform = 'AgX'; S.render.filepath = OUT; bpy.ops.render.render(write_still=True); print('LOOK', OUT)
