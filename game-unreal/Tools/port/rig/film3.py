# film3.py : the soldier's room from outside, through his window, as she sees it over the river. Made by mk3.py out of film.py; do not edit here
# film.py OUT CAM FRAMES|all [W H] [samples] [subframes] : the night room and the move, filmed. The body comes from done.npz (Unreal's solver), nothing here moves by itself
import bpy, sys, os, json, math, time, numpy as np
from mathutils import Matrix
A = sys.argv[sys.argv.index('--')+1:]; B = '/tmp/541/541u/faces/rig/'; sys.path.insert(0, B); from body import *; from pieces import *; from mathutils import Vector
OUT, CAM = A[0], A[1]; W_, H_ = (int(A[3]), int(A[4])) if len(A) > 4 else (1280, 720); SM = int(A[5]) if len(A) > 5 else 32; SUB = int(A[6]) if len(A) > 6 else 1; ENG = os.environ.get('ENG', 'eevee')
RT = '../'; TEX = RT+'sleep-of-nations/public/assets/tex/'; MDL = RT+'sleep-of-nations/public/assets/mdl/'; ART = RT+'five-forty-one/Art/people/soldier_Military_Male_05_'
F = np.load(B+'three.npz'); P, R, pawn = F['P'], F['R'], F['pawn']; N = len(P); FR = list(range(N)) if A[2] == 'all' else [int(x) for x in A[2].split(',')]; TT, BT, BY = 75.5, 76.9, 34; RF = ref()
C = lambda v: np.asarray(v, float) @ np.diag([1., -1., 1.]) / 100; V3 = lambda v: Vector(C(v))
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
def nd(m, k, **a):
    n = m.node_tree.nodes.new('ShaderNode'+k)
    for x, y in a.items(): setattr(n, x, y)
    return n
def img(m, f, data=False): t = nd(m, 'TexImage'); t.image = bpy.data.images.load(f, check_existing=True); t.image.colorspace_settings.name = 'Non-Color' if data else 'sRGB'; return t
def mat(n, col=(.5, .5, .5), rough=.6, tex=None, scale=1., tint=None, bump=1., metal=0., coat=0.):   # tex: one of the photographed surfaces, laid on from all sides
    m = bpy.data.materials.new(n); m.use_nodes = True; L = m.node_tree.links; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (*col, 1); b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal; b.inputs['Coat Weight'].default_value = coat; b.inputs['Coat Roughness'].default_value = .35; b.inputs['Specular IOR Level'].default_value = .5 if metal else .3
    if tex:
        co = nd(m, 'TexCoord'); mp = nd(m, 'Mapping'); mp.inputs['Scale'].default_value = (scale,)*3; L.new(co.outputs['Object'], mp.inputs[0]); o = {}
        for k in ('diff', 'arm', 'nor'): t = img(m, f'{TEX}{tex}_{k}.jpg', k != 'diff'); t.projection = 'BOX'; t.projection_blend = .2; L.new(mp.outputs[0], t.inputs[0]); o[k] = t.outputs[0]
        mx = nd(m, 'Mix', data_type='RGBA', blend_type='MULTIPLY'); mx.inputs[0].default_value = 1; L.new(o['diff'], mx.inputs[6]); mx.inputs[7].default_value = (*(tint or (1, 1, 1)), 1); L.new(mx.outputs[2], b.inputs['Base Color']); sp = nd(m, 'SeparateColor'); L.new(o['arm'], sp.inputs[0]); mr = nd(m, 'MapRange'); mr.inputs[3].default_value = rough*.6; mr.inputs[4].default_value = min(1, rough*1.4); L.new(sp.outputs[1], mr.inputs[0]); L.new(mr.outputs[0], b.inputs['Roughness']); nm = nd(m, 'NormalMap'); nm.inputs[0].default_value = bump; L.new(o['nor'], nm.inputs[1]); L.new(nm.outputs[0], b.inputs['Normal'])
    return m
def mesh(n, v, f, m, smooth=True, bevel=0):
    d = bpy.data.meshes.new(n); d.from_pydata(C(v).tolist(), [], np.asarray(f)[:, ::-1].tolist()); d.update(); d.polygons.foreach_set('use_smooth', [smooth]*len(d.polygons)); d.materials.append(m); o = bpy.data.objects.new(n, d); sc.collection.objects.link(o)
    if bevel: q = o.modifiers.new('b', 'BEVEL'); q.width = bevel/100; q.segments = 3
    return o
def box(n, a, b, m, bevel=.3):
    a, b = np.minimum(a, b).astype(float), np.maximum(a, b).astype(float); v = np.array([(x, y, z) for x in (a[0], b[0]) for y in (a[1], b[1]) for z in (a[2], b[2])]); return mesh(n, v, [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)], m, False, bevel)
# the man: his points joined where the picture is cut, twice as fine twice, and the fine skin still through the points he was made with
key = np.round(V0, 3); _, first, inv = np.unique(key, axis=0, return_index=True, return_inverse=True); inv = inv.reshape(-1); TU = np.load(B+'tunic.npz'); V0 = TU['V']; U0 = V0[first]; tri = inv[TU['weld'][T]]; good = (tri[:, 0] != tri[:, 1]) & (tri[:, 1] != tri[:, 2]) & (tri[:, 0] != tri[:, 2]); tri, uv, mt, bare = tri[good][:, ::-1], TU['uv'][good][:, ::-1], MAT[good], TU['bare'][good]
def surface(n, soft, nor, rough, col2=None):
    m = bpy.data.materials.new(n); m.use_nodes = True; L = m.node_tree.links; b = m.node_tree.nodes['Principled BSDF']; c = img(m, ART+'colour4.png'); L.new(c.outputs[0], b.inputs['Base Color']); t = img(m, ART+'normal2.png', True); nm = nd(m, 'NormalMap'); nm.inputs[0].default_value = nor; L.new(t.outputs[0], nm.inputs[1]); L.new(nm.outputs[0], b.inputs['Normal']); b.inputs['Roughness'].default_value = rough; b.inputs['Specular IOR Level'].default_value = .4 if soft else .25
    if soft: b.inputs['Subsurface Weight'].default_value = soft; b.inputs['Subsurface Radius'].default_value = (1, .32, .18); b.inputs['Subsurface Scale'].default_value = .006; at_ = nd(m, 'Attribute', attribute_name='lip'); ey = nd(m, 'Attribute', attribute_name='eye'); bw = nd(m, 'RGBToBW'); L.new(c.outputs[0], bw.inputs[0]); dk = nd(m, 'MapRange'); dk.inputs[1].default_value = .10; dk.inputs[2].default_value = .03; L.new(bw.outputs[0], dk.inputs[0]); ne = nd(m, 'Math', operation='MULTIPLY_ADD'); ne.inputs[1].default_value = -1; ne.inputs[2].default_value = 1; L.new(ey.outputs['Fac'], ne.inputs[0]); dd = nd(m, 'Math', operation='MULTIPLY'); L.new(dk.outputs[0], dd.inputs[0]); L.new(ne.outputs[0], dd.inputs[1]); mx_ = nd(m, 'Math', operation='MAXIMUM'); L.new(dd.outputs[0], mx_.inputs[0]); L.new(at_.outputs['Fac'], mx_.inputs[1]); r1 = nd(m, 'MapRange'); r1.inputs[3].default_value = rough; r1.inputs[4].default_value = .92; L.new(mx_.outputs[0], r1.inputs[0]); L.new(r1.outputs[0], b.inputs['Roughness']); r2 = nd(m, 'MapRange'); r2.inputs[3].default_value = .34; r2.inputs[4].default_value = .04; L.new(mx_.outputs[0], r2.inputs[0]); L.new(r2.outputs[0], b.inputs['Specular IOR Level'])
    else:   # wool: the weave over the folds of the coat
        co = nd(m, 'TexCoord'); mp = nd(m, 'Mapping'); mp.inputs['Scale'].default_value = (26, 26, 26); L.new(co.outputs['UV'], mp.inputs[0]); w = img(m, TEX+'poly_wool_herringbone_diff.jpg'); L.new(mp.outputs[0], w.inputs[0]); bw = nd(m, 'RGBToBW'); L.new(w.outputs[0], bw.inputs[0]); mr = nd(m, 'MapRange'); mr.inputs[1].default_value = .02; mr.inputs[2].default_value = .35; mr.inputs[3].default_value = .72; mr.inputs[4].default_value = 1.25; L.new(bw.outputs[0], mr.inputs[0]); mx = nd(m, 'Mix', data_type='RGBA', blend_type='MULTIPLY'); mx.inputs[0].default_value = 1; L.new(c.outputs[0], mx.inputs[6]); L.new(mr.outputs[0], mx.inputs[7]); m2 = nd(m, 'Mix', data_type='RGBA', blend_type='MULTIPLY'); m2.inputs[0].default_value = 1; L.new(mx.outputs[2], m2.inputs[6]); m2.inputs[7].default_value = (*(col2 or (1, 1, 1)), 1); L.new(m2.outputs[2], b.inputs['Base Color']); b.inputs['Sheen Weight'].default_value = 0; b.inputs['Specular IOR Level'].default_value = .08
    return m
skinny = np.array(['Hand' in n or 'Finger' in n or 'Neck' in n or 'Head' in n or (n.startswith('Bip01 ') and len(n) > 7 and n[7] != ' ' and n[6] in 'RLM') for n in NAMES]); own = JJ[first][:, 0]; sk = skinny[own]; cu = uv.mean(1); cloth = ~((cu[:, 0] > .5) | (cu[:, 1] < .1)) | ~sk[tri].any(1)
# bare: hands (at the foot of the picture's left half) and head (its right half)
from_neck = sk[tri].sum(1) >= 2; hp = np.array([n.endswith('Hand') or 'Finger' in n for n in NAMES])[own][tri].sum(1) >= 2; mi = np.where(bare, 0, 1); nb = len(U0); U0 = np.concatenate([U0, TU['bv']]); tri = np.concatenate([tri, TU['bt'][:, ::-1]+nb]); uv = np.concatenate([uv, np.zeros((len(TU['bt']), 3, 2))+.01]); mi = np.concatenate([mi, np.full(len(TU['bt']), 2)])
me = bpy.data.meshes.new('man'); me.from_pydata(C(U0).tolist(), [], tri.tolist()); me.update(); me.polygons.foreach_set('use_smooth', [True]*len(me.polygons)); [me.materials.append(x) for x in (surface('skin', .16, .8, .52), surface('coat', 0, .55, .97, (1.15, .98, .74)), mat('brass', (.36, .23, .085), .42, metal=1.))]; me.polygons.foreach_set('material_index', mi.astype(np.int32)); LIPB = [i for i, n in enumerate(NAMES) if 'Lip' in n or 'Mouth' in n]; EYEB = [i for i, n in enumerate(NAMES) if n in ('Bip01 REye', 'Bip01 LEye')]
for an, bs in (('lip', LIPB), ('eye', EYEB)): w_ = (KK[first]*np.isin(JJ[first], bs)).sum(1); w_ = np.clip(w_*(1.6 if an == 'lip' else 1), 0, 1); me.attributes.new(an, 'FLOAT', 'POINT').data.foreach_set('value', np.concatenate([w_, np.zeros(len(TU['bv']))]).astype(np.float32))
me.uv_layers.new().data.foreach_set('uv', uv.reshape(-1).astype(np.float32)); man = bpy.data.objects.new('man', me); sc.collection.objects.link(man); ss = man.modifiers.new('fine', 'SUBSURF'); ss.levels = ss.render_levels = 2; ss.boundary_smooth = 'PRESERVE_CORNERS'; ss.use_limit_surface = False
def setco(o, v): o.data.vertices.foreach_set('co', C(v).reshape(-1).astype(np.float32)); o.data.update()
U1 = U0.copy()
for k in range(7):
    setco(man, U1); dg = bpy.context.evaluated_depsgraph_get(); dg.update(); e = man.evaluated_get(dg); q = e.to_mesh(); a = np.empty(len(q.vertices)*3, np.float32); q.vertices.foreach_get('co', a); a = a.reshape(-1, 3)[:len(U0)] @ np.diag([1., -1, 1])*100; e.to_mesh_clear(); err = U0-a; U1 = U1+err*.8
print('fine skin off the points it goes through, mm', round(float(np.abs(err).max()*10), 2), 'middle', round(float(np.abs(err).mean()*10), 3), 'points', len(U0))
J1, K1 = np.concatenate([JJ[first], TU['bj']]), np.concatenate([KK[first], TU['bk']])
def skin1(p, r): L = r @ np.swapaxes(RF.R, -1, -2); t = p - np.einsum('bij,bj->bi', L, RF.p); return sum(K1[:, k:k+1]*(np.einsum('nij,nj->ni', L[J1[:, k]], U1) + t[J1[:, k]]) for k in range(6))
from hair import grow
hb = IX['Bip01 Head']; HS = np.load(B+'hair.npz')['S']; hairo = grow(bpy, sc, 'hair', C(HS.reshape(-1, 3)).reshape(HS.shape), (.030, .019, .012))
# the room
top = mat('table', tex='wood_table_worn', scale=1.0, rough=.86, tint=(.46, .47, .43), bump=.7); oak = mat('oak', (.10, .045, .02), .5, coat=.1); lightw = mat('light', tex='wood_table_worn', scale=2.3, rough=.85, tint=(2.5, 2.9, 2.75), bump=.5); darkw = mat('dark', tex='wood_table_worn', scale=2.3, rough=.85, tint=(.20, .15, .11), bump=.5); white = mat('white', (.56, .39, .21), .55, coat=.06); black = mat('black', (.026, .015, .010), .5, coat=.08); wall = mat('wall', tex='plaster_grey_04', scale=.55, rough=.95, tint=(.62, .60, .50), bump=.8); paint = mat('paint', (.20, .19, .16), .55); floor = mat('floor', tex='dark_wooden_planks', scale=.6, rough=.7, tint=(.6, .45, .35))
box('top', (-82, 19, TT-3.6), (74, 104, TT), top, .5); [box(f'leg{i}', (x, y, 0), (x+6, y+6, TT-3.6), oak) for i, (x, y) in enumerate(((-78, 24), (64, 24), (-78, 94), (64, 94)))]; box('apron', (-74, 25, TT-13), (68, 27, TT-3.6), oak)
box('rim', (-22, BY, TT), (22, BY+44, BT-.05), darkw, .35)
for i in range(8):
    for j in range(8): box(f'sq{i}{j}', (-20+5*i, BY+2+5*j, BT-.3), (-15+5*i, BY+7+5*j, BT), darkw if (i+j) % 2 else lightw, .02)
def piece(prof, m): v, f = lathe(prof, 40); o = mesh('piece', v, f, m); q = o.modifiers.new('s', 'SUBSURF'); q.levels = q.render_levels = 1; return o, v
for L_, m in ((WHITE, white), (BLACK, black)):
    for n, pr, at in L_: o, v = piece(pr, m); o.location = C((*at, BT)); 
pwn, PV = piece(PAWN, white)
WX = 86.; y0, y1, z0, z1 = -87., 73., 75., 205.   # the window in the wall on his left
OUTW = mat('outw', tex='plaster_grey_04', scale=.8, rough=.95, tint=(.52, .54, .58), bump=1.); LEDGE = mat('ledge', tex='plaster_grey_04', scale=2.2, rough=.9, tint=(.85, .85, .82), bump=.6)
box('w1', (WX, -90, 0), (WX+14, y0, 270), wall, 0); box('w2', (WX, y1, 0), (WX+14, 260, 270), wall, 0); box('w3', (WX, y0, 0), (WX+14, y1, z0), wall, 0); box('w4', (WX, y0, z1), (WX+14, y1, 270), wall, 0); box('back', (-37, -90, 0), (WX+14, -76, 270), wall, 0); box('back2', (-260, -90, 0), (-127, -76, 270), wall, 0); box('back3', (-127, -90, 206), (-37, -76, 270), wall, 0); box('far', (-274, -90, 0), (-260, 260, 270), mat('farw', tex='plaster_grey_04', scale=.55, rough=.95, tint=(.40, .34, .25), bump=.7), 0); box('skirt', (-260, -76, 0), (-257.5, 260, 14), paint, .3); box('rail', (-260, -76, 176), (-257, 260, 180), oak, .4); [box('hook', (-257, y_-1, 172), (-252, y_+1, 174), oak, .3) for y_ in (-30, -6, 18, 42)]; [box('front', (WX+10, a_, 0), (WX+16, b_, 420), OUTW, 0) for a_, b_ in ((-400, y0), (y1, 400))]; box('front', (WX+10, y0, -200), (WX+16, y1, z0-3), OUTW, 0); box('front', (WX+10, y0, z1), (WX+16, y1, 420), OUTW, 0); box('ledge', (WX+8, y0-9, z0-9), (WX+27, y1+9, z0-3), LEDGE, .8); box('head', (WX+15, y0-12, z1), (WX+20, y1+12, z1+15), LEDGE, .8); [box('jamb', (WX+15, a_, z0-3), (WX+20, b_, z1), LEDGE, .8) for a_, b_ in ((y0-12, y0), (y1, y1+12))]; box('floor', (-260, -90, -2), (WX+14, 260, 0), floor, 0)
box('sill', (WX-7, y0-5, z0-3), (WX+12, y1+5, z0), paint, .4)
for a, b in (((y0, z0), (y0+5, z1)), ((y1-5, z0), (y1, z1)), ((y0, z0), (y1, z0+5)), ((y0, z1-5), (y1, z1))): box('fr', (WX+5, a[0], a[1]), (WX+10, b[0], b[1]), paint, .3)
ym = (y0+y1)/2; box('mull', (WX+5, ym-2.5, z0+2), (WX+10, ym+2.5, z1-2), paint, .3); [box('sash', *q, paint, .3) for q in (((WX+4.6, y0-.5, z0-.5), (WX+10.4, y1+.5, z0+5)), ((WX+4.6, y0-.5, z1-5), (WX+10.4, y1+.5, z1+.5)), ((WX+4.8, y0-.5, z0+4), (WX+10.2, y0+5, z1-4)), ((WX+4.8, y1-5, z0+4), (WX+10.2, y1+.5, z1-4)))]; [box('bar', (WX+6, y0, z), (WX+9, y1, z+2.4), paint, .2) for z in (z0+38, z0+75)]
for a, b in (((y0-7, z0-3), (y0, z1+7)), ((y1, z0-3), (y1+7, z1+7)), ((y0-7, z1), (y1+7, z1+7))): box('case', (WX-2, a[0], a[1]), (WX, b[0], b[1]), paint, .3)
def glow(n, col, e): m = bpy.data.materials.new(n); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Emission Color'].default_value = (*col, 1); b.inputs['Emission Strength'].default_value = e; b.inputs['Base Color'].default_value = (0, 0, 0, 1); return m
def gltf(n, at, turn=0, size=1.):
    k = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=f'{MDL}{n}/{n}.gltf'); new = [o for o in bpy.data.objects if o not in k]; e = bpy.data.objects.new(n, None); sc.collection.objects.link(e)
    for o in new:
        if o.parent is None: o.parent = e
    e.location = C(at); e.rotation_euler = (0, 0, math.radians(turn)); e.scale = (size,)*3; bpy.context.view_layer.update(); return new
LX, LY = 42., 97.; import tinlamp; lampo, fz = tinlamp.make(bpy, sc, C, mesh, mat, lathe, (LX, LY, TT)); print('flame at', round(fz, 1))
box('seat', (-22, -24, 43.5), (22, 20, 46.5), oak, .8); [box('post', (x-2, -28, 0), (x+2, -24.5, 101), oak, .8) for x in (-19.5, 19.5)]; [box('slat', (-19, -27.4, z), (19, -25.4, z+7.5), oak, .6) for z in (60, 76, 92)]; [box('cleg', (x-2, 14, 0), (x+2, 18, 44), oak, .6) for x in (-19.5, 19.5)]
def lamp(kind, at, to, col, e, size, **a):
    l = bpy.data.lights.new('l', kind); l.energy = e; l.color = col; o = bpy.data.objects.new('l', l); sc.collection.objects.link(o); o.location = C(at)
    if kind == 'AREA': l.size = size/100
    else: l.shadow_soft_size = size/100
    if to is not None: o.rotation_euler = (V3(to)-o.location).to_track_quat('-Z', 'Y').to_euler()
    [setattr(l, k, v) for k, v in a.items()]; return o
lamp('POINT', (LX, LY, fz+.5), None, (1, .60, .27), 46, 2.4); lamp('AREA', (-18, 132, 132), (-12, 30, 92), (1, .68, .40), 10, 70); lamp('AREA', (1500, -300, 1150), (WX, 0, 150), (.46, .60, 1), 4700, 700); lamp('AREA', (900, 100, 60), (WX, 0, 140), (.40, .55, 1), 130, 900);   # the moon, and the sky and river giving some of it back
lamp('AREA', (18, 96, 128), (-104, -18, 162), (1, .62, .32), 5.5, 36, spread=1.1); lamp('AREA', (-190, 120, 210), (-10, 20, 90), (.66, .72, .86), 4.0, 140)
sc.world = bpy.data.worlds.new('w'); sc.world.use_nodes = True; sc.world.node_tree.nodes['Background'].inputs[0].default_value = (.010, .012, .018, 1)
PHI, EPS, DIST, SEE = (float(x) for x in os.environ.get('VIEW', '-5.5,5.5,4000,170').split(',')); AIM = np.array([float(x) for x in os.environ.get('AIM', '93,-1,132').split(',')])
_e, _p = math.radians(EPS), math.radians(PHI); CAMS = {'G': (tuple(AIM+DIST*np.array([math.cos(_p)*math.cos(_e), math.sin(_p)*math.cos(_e), math.sin(_e)])), tuple(AIM), 36*DIST/SEE, 8, (0, 9, 120))}
at, to, mm, fst, foc = CAMS[CAM]; cam = bpy.data.cameras.new('c'); co = bpy.data.objects.new('c', cam); sc.collection.objects.link(co); sc.camera = co; co.location = C(at); cam.lens = mm; co.rotation_euler = (V3(to)-co.location).to_track_quat('-Z', 'Y').to_euler(); cam.dof.use_dof = False; cam.clip_end = 200; cam.dof.aperture_fstop = fst; cam.dof.focus_distance = (V3(foc)-co.location).length; cam.clip_start = 5

PPL = RT+'five-forty-one/Art/people/'; WK = B+'own/'
def cloth(n, c, r=None, nm=None, rough=.9, soft=0., tint=None):
    m = bpy.data.materials.new(n); m.use_nodes = True; L = m.node_tree.links; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Roughness'].default_value = rough; b.inputs['Specular IOR Level'].default_value = .3
    if isinstance(c, str):
        t = img(m, c); o_ = t.outputs[0]
        if tint: mx = nd(m, 'Mix', data_type='RGBA', blend_type='MULTIPLY'); mx.inputs[0].default_value = 1; L.new(o_, mx.inputs[6]); mx.inputs[7].default_value = (*tint, 1); o_ = mx.outputs[2]
        L.new(o_, b.inputs['Base Color'])
    else: b.inputs['Base Color'].default_value = (*c, 1)
    if r: t = img(m, r, True); L.new(t.outputs[0], b.inputs['Roughness'])
    if nm: t = img(m, nm, True); k_ = nd(m, 'NormalMap'); L.new(t.outputs[0], k_.inputs[1]); L.new(k_.outputs[0], b.inputs['Normal'])
    if soft: b.inputs['Subsurface Weight'].default_value = soft; b.inputs['Subsurface Radius'].default_value = (1, .32, .18); b.inputs['Subsurface Scale'].default_value = .004
    return m
g_ = PPL+'cook_Gardener_Male_01_'; s_ = PPL+'suit_Medical_Male_03_'; k3 = lambda n: [f'{WK}T_{n}_{w}.png' for w in ('colour', 'rough', 'normal')]
FLAT = {'sole_shoes': (.0065, .006, .0055, .42), 'lace_shoes': (.030, .028, .027, .55), 'linen': (.430, .385, .300, .90), 'braces': (.060, .038, .024, .62), 'button': (.340, .290, .210, .38), 'horn': (.028, .019, .013, .38), 'fur': (.034, .021, .013, .80), 'dress': (.600, .580, .540, .80), 'tie': (.024, .010, .012, .46)}; KIT = {'feet_bare': 'skin', 'feet_shoes': 'shoes', 'feet_boots': 'boots', 'sock': 'sock', 'legs': f"legs_{F['state']}", 'shirt': 'shirt', 'arms': 'arms', 'vest': 'vest', 'coat': 'coat'}
def slot(n):
    if n in FLAT: return cloth('o_'+n, FLAT[n][:3], rough=FLAT[n][3])
    if n in KIT: return cloth('o_'+n, *k3(KIT[n]))
    if n == 'handsfine': return cloth('o_hands', s_+'colour.png', None, s_+'normal.png', .5, .12)
    return cloth('o_'+n, g_+'colour.png', None, g_+'normal.png', .52 if n == 'body' else .7, .14 if n == 'body' else 0)
OF, OM, OU, OV = F['F'], F['FM'], F['UV'], F['V']; key_ = np.round(OV[0], 2); _, fi_, in_ = np.unique(key_, axis=0, return_index=True, return_inverse=True); in_ = in_.reshape(-1); OT = in_[OF]; gd_ = (OT[:, 0] != OT[:, 1]) & (OT[:, 1] != OT[:, 2]) & (OT[:, 0] != OT[:, 2]) & ~np.isin(OM, [i for i, x in enumerate(F['mats']) if any(y in str(x) for y in ('feet', 'sole', 'lace', 'sock'))]); OT, OM, OU = OT[gd_][:, ::-1], OM[gd_], OU[gd_][:, ::-1]
ome = bpy.data.meshes.new('orderly'); ome.from_pydata(C(OV[0][fi_]).tolist(), [], OT.tolist()); ome.update(); ome.polygons.foreach_set('use_smooth', [True]*len(ome.polygons)); [ome.materials.append(slot(str(x))) for x in F['mats']]; ome.polygons.foreach_set('material_index', OM.astype(np.int32)); uu = OU.copy(); ome.uv_layers.new().data.foreach_set('uv', uu.reshape(-1).astype(np.float32)); orde = bpy.data.objects.new('orderly', ome); sc.collection.objects.link(orde)
q_ = orde.modifiers.new('s', 'SUBSURF'); q_.levels = q_.render_levels = 1
k_ = set(bpy.data.objects); bpy.ops.import_scene.fbx(filepath=WK+'lantern2/lantern.fbx'); lan = [o for o in bpy.data.objects if o not in k_]; HOLD = bpy.data.objects.new('hold', None); sc.collection.objects.link(HOLD)
for o in lan:
    if o.type != 'MESH': continue
    o.data = o.data.copy(); o.data.transform(o.matrix_world); o.parent = None; o.matrix_world = Matrix(); o.parent = HOLD
    for i_, m_ in enumerate(o.data.materials):
        k_ = m_.name.split('.')[0]; T_ = WK+'lantern2/textures/wooden_lantern_01_'
        if k_ == 'wood': o.data.materials[i_] = cloth('l_wood', T_+'diff_1k.jpg', None, T_+'nor_gl_1k.jpg', .8)
        elif k_ == 'flame': o.data.materials[i_] = glow('l_flame', (1, .52, .16), 26.)
        elif k_ == 'glass':
            m = bpy.data.materials.new('l_glass'); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); a_, b_, c_, d_ = (nt.nodes.new('ShaderNode'+x) for x in ('OutputMaterial', 'MixShader', 'BsdfTransparent', 'BsdfGlossy')); c_.inputs[0].default_value = (.95, .93, .86, 1); d_.inputs['Roughness'].default_value = .08; b_.inputs[0].default_value = .06; nt.links.new(c_.outputs[0], b_.inputs[1]); nt.links.new(d_.outputs[0], b_.inputs[2]); nt.links.new(b_.outputs[0], a_.inputs[0]); o.data.materials[i_] = m
        else: o.data.materials[i_] = mat('l_'+k_, (.05, .047, .045) if k_ == 'iron' else (.42, .27, .10), .45, metal=1.)
    print('lantern', len(o.data.vertices), [round(x*100, 1) for x in o.dimensions], [m.name for m in o.data.materials])
ll = lamp('POINT', (0, 0, 14.5), None, (1, .60, .27), 26, 2.2); ll.parent = HOLD
sc.render.resolution_x, sc.render.resolution_y = W_, H_; sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'; sc.view_settings.exposure = float(os.environ.get('EXP', .6))
if ENG in ('cycles', 'cpu'):
    sc.render.engine = 'CYCLES'; pr = bpy.context.preferences.addons['cycles'].preferences; pr.compute_device_type = 'METAL'; pr.get_devices(); [setattr(d, 'use', (d.type != 'CPU') == (ENG == 'cycles')) for d in pr.devices]; sc.cycles.device = 'GPU' if ENG == 'cycles' else 'CPU'; pr.compute_device_type = 'METAL' if ENG == 'cycles' else 'NONE'; (setattr(sc.render, 'use_simplify', True), setattr(sc.cycles, 'texture_limit_render', '2048'), setattr(sc.render, 'simplify_subdivision_render', 6)) if os.environ.get('TEXL') else None; sc.cycles.samples = SM; sc.cycles.use_denoising = True; sc.cycles.denoiser = 'OPENIMAGEDENOISE'; sc.cycles.max_bounces = int(os.environ.get('BNC', 5)); sc.cycles.caustics_reflective = sc.cycles.caustics_refractive = False; sc.cycles.use_adaptive_sampling = True; sc.cycles.adaptive_threshold = float(os.environ.get('THR', .03)); sc.cycles.adaptive_min_samples = int(os.environ.get('MINS', 0)); sc.render.use_persistent_data = os.environ.get('PERS', '1') == '1'
else:
    es = [e.identifier for e in bpy.types.RenderSettings.bl_rna.properties['engine'].enum_items]; sc.render.engine = 'BLENDER_EEVEE_NEXT' if 'BLENDER_EEVEE_NEXT' in es else 'BLENDER_EEVEE'; sc.eevee.taa_render_samples = SM; sc.eevee.use_raytracing = True; sc.eevee.use_shadows = True; sc.eevee.shadow_ray_count = 2; sc.eevee.shadow_step_count = 8
sc.render.image_settings.file_format = 'PNG'; sc.render.image_settings.compression = 15; os.makedirs(os.path.dirname(OUT) or '.', exist_ok=True)
[setattr(q_, 'use_limit_surface', False) for o_ in bpy.data.objects for q_ in o_.modifiers if q_.type == 'SUBSURF']   # the exact limit surface costs 3 GB a body and shows nothing
# all the pictures of the move in the file itself, so that what moves is blurred as a camera blurs it
if A[2] != 'all': FR = FR
PP = [skin1(P[k], R[k]) for k in range(N)]; setco(man, PP[0]); man.shape_key_add(name='0'); KS = me.shape_keys; KS.use_relative = False
for k in range(N): kb = man.shape_key_add(name=f'p{k}', from_mix=False); kb.data.foreach_set('co', C(PP[k]).reshape(-1).astype(np.float32)); kb.interpolation = 'KEY_LINEAR'
fr = [kb.frame for kb in KS.key_blocks][1:]
for k in range(N): KS.eval_time = fr[k]; KS.keyframe_insert('eval_time', frame=k)
from mathutils import Matrix
M_ = np.diag([1., -1., 1.])
setco(pwn, PV); pwn.rotation_mode = 'QUATERNION'; last = None
for k in range(N):
    f = pawn[k]; q = Matrix((M_ @ f[3:].reshape(3, 3) @ M_).tolist()).to_quaternion(); q = -q if last is not None and q.dot(last) < 0 else q; last = q; pwn.location = C(f[:3]); pwn.rotation_quaternion = q; pwn.keyframe_insert('location', frame=k); pwn.keyframe_insert('rotation_quaternion', frame=k)
KFR = range(N)
orde.shape_key_add(name='0'); OK = ome.shape_keys; OK.use_relative = False
for k in KFR: kb = orde.shape_key_add(name=f'o{k}', from_mix=False); kb.data.foreach_set('co', C(OV[k][fi_]).reshape(-1).astype(np.float32)); kb.interpolation = 'KEY_LINEAR'
fo = [kb.frame for kb in OK.key_blocks][1:]
for k in KFR: OK.eval_time = fo[k]; OK.keyframe_insert('eval_time', frame=k)
HOLD.rotation_mode = 'QUATERNION'; last = None
for k in KFR: q = Matrix((M_ @ F['LR'][k] @ M_).tolist()).to_quaternion(); q = -q if last is not None and q.dot(last) < 0 else q; last = q; HOLD.location = C(F['LP'][k]); HOLD.rotation_quaternion = q; HOLD.keyframe_insert('location', frame=k); HOLD.keyframe_insert('rotation_quaternion', frame=k)
hairo.rotation_mode = 'QUATERNION'; last = None
for k in range(N):
    L_ = R[k][hb] @ RF.R[hb].T; t_ = P[k][hb]-L_ @ RF.p[hb]; q = Matrix((M_ @ L_ @ M_).tolist()).to_quaternion(); q = -q if last is not None and q.dot(last) < 0 else q; last = q; hairo.location = C(t_); hairo.rotation_quaternion = q; hairo.keyframe_insert('location', frame=k); hairo.keyframe_insert('rotation_quaternion', frame=k)
def curves(a):
    if hasattr(a, 'fcurves'): return a.fcurves
    return [c for l in a.layers for s_ in l.strips for b_ in s_.channelbags for c in b_.fcurves]
for a in (KS.animation_data.action, pwn.animation_data.action, hairo.animation_data.action, OK.animation_data.action, HOLD.animation_data.action):
    for c in curves(a):
        for kp in c.keyframe_points: kp.interpolation = 'LINEAR'
sc.render.use_motion_blur = True; sc.render.motion_blur_shutter = .5; sc.render.fps = 30
sc.render.use_persistent_data = os.environ.get('PERS', '1') == '1'
if A[2] == 'all' or ':' in os.environ.get('RUN', ''):   # one go: what is loaded stays loaded
    r = os.environ.get('RUN', f'0:{N-1}').split(':'); sc.frame_start, sc.frame_end = int(r[0]), int(r[1]); sc.render.filepath = OUT+'###'; sc.render.use_overwrite = False; sc.render.use_placeholder = False; T0 = [time.time()]
    bpy.app.handlers.render_write.append(lambda *x: (print('picture', sc.frame_current, round(time.time()-T0[0], 2), 's', flush=True), T0.__setitem__(0, time.time()))); bpy.ops.render.render(animation=True); FR = []
for f in FR:
    fn = f'{OUT}{f:03d}.png'
    if os.path.exists(fn) and A[2] == 'all': continue
    t0 = time.time(); sc.frame_set(f); sc.render.filepath = fn; bpy.ops.render.render(write_still=True); print('picture', f, round(time.time()-t0, 2), 's', flush=True)
