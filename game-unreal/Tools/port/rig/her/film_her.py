# film_her.py OUT CAM FRAMES|all [W H] [samples] : the woman at her window over the river, filmed. The body comes from look.npz (Unreal's solver)
import bpy, sys, os, json, math, time, numpy as np
A = sys.argv[sys.argv.index('--')+1:]; B = '/tmp/541/541u/faces/her/'; sys.path.insert(0, B); from body import *; from pieces import *; from mathutils import Vector
OUT, CAM = A[0], A[1]; W_, H_ = (int(A[3]), int(A[4])) if len(A) > 4 else (1280, 720); SM = int(A[5]) if len(A) > 5 else 32; SUB = int(A[6]) if len(A) > 6 else 1; ENG = os.environ.get('ENG', 'eevee')
RT = '../'; TEX = RT+'sleep-of-nations/public/assets/tex/'; MDL = RT+'sleep-of-nations/public/assets/mdl/'; ART = RT+'five-forty-one/Art/people/soldier_Military_Male_05_'
PPL = RT+'five-forty-one/Art/people/'
def LAID(n):   # the glasses put down on the table beside the board
    a, p = math.radians(-62), math.radians(-7.2); Rz = np.array([[math.cos(a), -math.sin(a), 0], [math.sin(a), math.cos(a), 0], [0, 0, 1.]]); Rx = np.array([[1, 0, 0], [0, math.cos(p), -math.sin(p)], [0, math.sin(p), math.cos(p)]]); return np.repeat(np.array([[27., 47., 79.0+1.19]]), n, 0), np.repeat((Rz@Rx)[None], n, 0)
MV = os.environ.get('MOVE', 'look'); SF = '' if MV == 'look' else '_'+MV; F = np.load(B+MV+'.npz'); P, R = F['P'], F['R']; N = len(P); GC, GR = (F['c'], F['Rg']) if MV == 'look' else LAID(N); 
def late(X, turns=False):   # her first moment, the hand still on the pawn, lasts half a second longer: its 13 pictures become 28
    t = np.concatenate([np.arange(28)*13/28., np.arange(13, len(X))]); i = np.floor(t).astype(int).clip(0, len(X)-2); f = (t-i).reshape((-1,)+(1,)*(X.ndim-1)); Y = X[i]*(1-f)+X[i+1]*f
    if turns: u, _, w = np.linalg.svd(Y); Y = u @ w
    return Y
if MV == 'look': P, R, GC, GR = late(P), late(R, True), late(GC), late(GR, True); N = len(P)
FR = list(range(N)) if A[2] == 'all' else [int(x) for x in A[2].split(',')]; TT, BT, BY = 79.0, 80.4, 34; RF = ref()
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
ATT = {'lip': [i for i, n in enumerate(NAMES) if 'Lip' in n or 'Mouth' in n], 'eye': [i for i, n in enumerate(NAMES) if n in ('Bip01 REye', 'Bip01 LEye')]}
key = np.round(V0, 3); _, first, inv = np.unique(key, axis=0, return_index=True, return_inverse=True); inv = inv.reshape(-1); U0 = V0[first]; tri = inv[T]; good = (tri[:, 0] != tri[:, 1]) & (tri[:, 1] != tri[:, 2]) & (tri[:, 0] != tri[:, 2]); tri, uv, mt = tri[good][:, ::-1], D['uv'][good][:, ::-1].astype(float), MAT[good]
def base(n, f, nor, k, rough, spec, tint=(1, 1, 1)):
    m = bpy.data.materials.new(n); m.use_nodes = True; L = m.node_tree.links; b = m.node_tree.nodes['Principled BSDF']; c = img(m, f); mx = nd(m, 'Mix', data_type='RGBA', blend_type='MULTIPLY'); mx.inputs[0].default_value = 1; L.new(c.outputs[0], mx.inputs[6]); mx.inputs[7].default_value = (*tint, 1); L.new(mx.outputs[2], b.inputs['Base Color']); t = img(m, nor, True); nm = nd(m, 'NormalMap'); nm.inputs[0].default_value = k; L.new(t.outputs[0], nm.inputs[1]); L.new(nm.outputs[0], b.inputs['Normal']); b.inputs['Roughness'].default_value = rough; b.inputs['Specular IOR Level'].default_value = spec; return m, b, c
def soft(b, w=.16): b.inputs['Subsurface Weight'].default_value = w; b.inputs['Subsurface Radius'].default_value = (1, .32, .18); b.inputs['Subsurface Scale'].default_value = .0035
mh, b, c = base('head', B+'head_colour.png', PPL+'workwoman_Female_Adult_07_normal.png', .7, .5, .3); soft(b); L = mh.node_tree.links; at_ = nd(mh, 'Attribute', attribute_name='lip'); ey = nd(mh, 'Attribute', attribute_name='eye'); bw = nd(mh, 'RGBToBW'); L.new(c.outputs[0], bw.inputs[0]); dk = nd(mh, 'MapRange'); dk.inputs[1].default_value = .10; dk.inputs[2].default_value = .03; L.new(bw.outputs[0], dk.inputs[0]); ne = nd(mh, 'Math', operation='SUBTRACT'); ne.inputs[0].default_value = 1; L.new(ey.outputs['Fac'], ne.inputs[1]); dd = nd(mh, 'Math', operation='MULTIPLY'); L.new(dk.outputs[0], dd.inputs[0]); L.new(ne.outputs[0], dd.inputs[1]); mx_ = nd(mh, 'Math', operation='MAXIMUM'); L.new(dd.outputs[0], mx_.inputs[0]); hl = nd(mh, 'Math', operation='MULTIPLY'); hl.inputs[1].default_value = .55; L.new(at_.outputs['Fac'], hl.inputs[0]); L.new(hl.outputs[0], mx_.inputs[1]); r1 = nd(mh, 'MapRange'); r1.inputs[3].default_value = .52; r1.inputs[4].default_value = .92; L.new(mx_.outputs[0], r1.inputs[0]); eyr = nd(mh, 'Mix'); eyr.inputs[3].default_value = .12; L.new(ey.outputs['Fac'], eyr.inputs[0]); L.new(r1.outputs[0], eyr.inputs[2]); L.new(eyr.outputs[0], b.inputs['Roughness']); r2 = nd(mh, 'MapRange'); r2.inputs[3].default_value = .32; r2.inputs[4].default_value = .04; L.new(mx_.outputs[0], r2.inputs[0]); L.new(r2.outputs[0], b.inputs['Specular IOR Level']); es_ = nd(mh, 'MapRange'); es_.inputs[3].default_value = .16; es_.inputs[4].default_value = 0; L.new(ey.outputs['Fac'], es_.inputs[0]); L.new(es_.outputs[0], b.inputs['Subsurface Weight']); src = b.inputs['Base Color'].links[0].from_socket; em_ = nd(mh, 'Mix', data_type='RGBA', blend_type='MULTIPLY'); em_.inputs[7].default_value = (.46, .47, .50, 1); L.new(src, em_.inputs[6]); L.new(ey.outputs['Fac'], em_.inputs[0]); L.new(em_.outputs[2], b.inputs['Base Color'])
TINT = (1.0, .945, .83); mb, b, c = base('blouse', B+'her_colour.png', B+'her_normal.png', .85, .93, .10, TINT); b.inputs['Subsurface Weight'].default_value = .05; b.inputs['Subsurface Radius'].default_value = (1, .8, .6); b.inputs['Subsurface Scale'].default_value = .004
ml = bpy.data.materials.new('lash'); ml.use_nodes = True; L = ml.node_tree.links; b = ml.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (.012, .007, .004, 1); b.inputs['Roughness'].default_value = .8; b.inputs['Specular IOR Level'].default_value = .05; c = img(ml, PPL+'workwoman_Female_Adult_07_colour.png'); L.new(c.outputs[1], b.inputs['Alpha']); ml.surface_render_method = 'DITHERED'
mhd, b, c = base('hand', B+'her_colour.png', B+'her_normal.png', .7, .55, .3, (1.0, .95, .90)); soft(b)
lin = mat('linen', (.459*TINT[0], .410*TINT[1], .320*TINT[2]), .93); lin.node_tree.nodes['Principled BSDF'].inputs['Specular IOR Level'].default_value = .1; brass = mat('brass', (.52, .33, .11), .34, metal=1.); pearl = mat('pearl', (.62, .57, .47), .32, coat=.3)
MATL = [mh, mb, ml, lin, pearl, mat('cameo', (.42, .15, .08), .4, coat=.4), mat('gold', (.60, .40, .15), .30, metal=1.), mhd]
me = bpy.data.meshes.new('she'); me.from_pydata(C(U0).tolist(), [], tri.tolist()); me.update(); me.polygons.foreach_set('use_smooth', [True]*len(me.polygons)); [me.materials.append(x) for x in MATL]; me.polygons.foreach_set('material_index', mt.astype(np.int32))
for an, bs in ATT.items(): me.attributes.new(an, 'FLOAT', 'POINT').data.foreach_set('value', np.clip((KK[first]*np.isin(JJ[first], bs)).sum(1)*(1.6 if an == 'lip' else 1), 0, 1).astype(np.float32))
me.uv_layers.new().data.foreach_set('uv', uv.reshape(-1).astype(np.float32)); she = bpy.data.objects.new('she', me); sc.collection.objects.link(she); ss = she.modifiers.new('fine', 'SUBSURF'); ss.levels = ss.render_levels = 2; ss.boundary_smooth = 'PRESERVE_CORNERS'; ss.use_limit_surface = False
def setco(o, v): o.data.vertices.foreach_set('co', C(v).reshape(-1).astype(np.float32)); o.data.update()
U1 = U0.copy()
for k in range(7):
    setco(she, U1); dg = bpy.context.evaluated_depsgraph_get(); dg.update(); e = she.evaluated_get(dg); q = e.to_mesh(); a = np.empty(len(q.vertices)*3, np.float32); q.vertices.foreach_get('co', a); a = a.reshape(-1, 3)[:len(U0)] @ np.diag([1., -1, 1])*100; e.to_mesh_clear(); err = U0-a; U1 = U1+err*.8
print('fine skin off the points it goes through, mm', round(float(np.abs(err).max()*10), 2), 'middle', round(float(np.abs(err).mean()*10), 3), 'points', len(U0)); J1, K1 = JJ[first], KK[first]
def skin1(p, r): L = r @ np.swapaxes(RF.R, -1, -2); t = p - np.einsum('bij,bj->bi', L, RF.p); return sum(K1[:, k:k+1]*(np.einsum('nij,nj->ni', L[J1[:, k]], U1) + t[J1[:, k]]) for k in range(6))
# her hair, carried by the head
from hair import grow
hb = IX['Bip01 Head']; Q = np.load(B+'updo.npz'); hx = bpy.data.objects.new('hx', None); sc.collection.objects.link(hx); HC = (.046, .0215, .0105)
for n, r_ in (('comb', .0125), ('bun', .0125), ('wisps', .007)): S_ = Q[n]; o = grow(bpy, sc, n, C(S_.reshape(-1, 3)).reshape(S_.shape), HC, r=r_, rough=.42, spec=.35, vary=2.1); o.parent = hx
mesh('core', Q['core_v'], Q['core_t'], mat('core', (.020, .010, .005), .95)).parent = hx
# the shawl: Blender's own cloth has let it fall on her (shawl_sim.py); here it only gets its stitches and its fringe
SQ_ = np.load(B+f'shawl{SF}.npz'); SV, NA, NS = SQ_['v'], int(SQ_['NA']), int(SQ_['NS']); SV = late(SV) if MV == 'look' else SV; RS = np.load(B+f'shawl_in{SF}.npz')['rest'].reshape(NA, NS, 3); FRG = 5
vl = np.concatenate([np.zeros((NA, 1)), np.cumsum(np.linalg.norm(np.diff(RS, axis=1), axis=2), 1)], 1); ul = np.r_[0, np.cumsum(np.linalg.norm(np.diff(RS[:, NS//2], axis=0), axis=1))]; g = np.arange(NA*NS).reshape(NA, NS); qd = np.stack([g[:-1, :-1], g[1:, :-1], g[1:, 1:], g[:-1, 1:]], -1); ij = np.stack(np.meshgrid(np.arange(NA-1), np.arange(NS-1), indexing='ij'), -1).reshape(-1, 2); qd = qd.reshape(-1, 4)
kn = bpy.data.materials.new('knit'); kn.use_nodes = True; L = kn.node_tree.links; b = kn.node_tree.nodes['Principled BSDF']; c = img(kn, B+'knit_colour.png'); mx = nd(kn, 'Mix', data_type='RGBA', blend_type='MULTIPLY'); mx.inputs[0].default_value = 1; L.new(c.outputs[0], mx.inputs[6]); mx.inputs[7].default_value = (.030, .051, .130, 1); L.new(mx.outputs[2], b.inputs['Base Color']); t = img(kn, B+'knit_normal.png', True); nm = nd(kn, 'NormalMap'); nm.inputs[0].default_value = .9; L.new(t.outputs[0], nm.inputs[1]); L.new(nm.outputs[0], b.inputs['Normal']); b.inputs['Roughness'].default_value = .97; b.inputs['Specular IOR Level'].default_value = .08; b.inputs['Sheen Weight'].default_value = .12; b.inputs['Sheen Roughness'].default_value = .6; b.inputs['Sheen Tint'].default_value = (.4, .5, .8, 1)
fg = bpy.data.materials.new('fringe'); fg.use_nodes = True; L = fg.node_tree.links; b = fg.node_tree.nodes['Principled BSDF']; c = img(fg, B+'fringe.png'); mx = nd(fg, 'Mix', data_type='RGBA', blend_type='MULTIPLY'); mx.inputs[0].default_value = 1; L.new(c.outputs[0], mx.inputs[6]); mx.inputs[7].default_value = (.030, .051, .130, 1); L.new(mx.outputs[2], b.inputs['Base Color']); L.new(c.outputs[1], b.inputs['Alpha']); b.inputs['Roughness'].default_value = .97; b.inputs['Specular IOR Level'].default_value = .08; fg.surface_render_method = 'DITHERED'
sm_ = bpy.data.meshes.new('shawl'); sm_.from_pydata(C(SV[0]).tolist(), [], qd[:, ::-1].tolist()); sm_.update(); sm_.polygons.foreach_set('use_smooth', [True]*len(qd)); [sm_.materials.append(x) for x in (kn, fg)]; fr_i = ij[:, 1] >= NS-1-FRG; sm_.polygons.foreach_set('material_index', fr_i.astype(np.int32)); uvq = []
for (i, j), fr__ in zip(ij, fr_i): uvq += [((ul[i_]/5.0, -vl[i_, j_]/5.0) if not fr__ else (ul[i_]/11., 1-(j_-(NS-1-FRG))/FRG*.995)) for i_, j_ in ((i, j), (i+1, j), (i+1, j+1), (i, j+1))][::-1]
sm_.uv_layers.new().data.foreach_set('uv', np.array(uvq, np.float32).reshape(-1)); shawl = bpy.data.objects.new('shawl', sm_); sc.collection.objects.link(shawl); q = shawl.modifiers.new('fine', 'SUBSURF'); q.levels = q.render_levels = 1
# the glasses in her hands: brass and mother-of-pearl
gx = bpy.data.objects.new('gx', None); sc.collection.objects.link(gx); glass = mat('lens', (.004, .005, .008), .04); gb = glass.node_tree.nodes['Principled BSDF']; gb.inputs['Specular IOR Level'].default_value = 0; gb.inputs['Roughness'].default_value = 1; lw_ = nd(glass, 'LayerWeight'); lw_.inputs[0].default_value = .35; rp = nd(glass, 'ValToRGB'); rp.color_ramp.elements[0].color = (.002, .003, .005, 1); rp.color_ramp.elements[1].color = (.050, .042, .060, 1); glass.node_tree.links.new(lw_.outputs[1], rp.inputs[0]); glass.node_tree.links.new(rp.outputs[0], gb.inputs['Emission Color']); gb.inputs['Emission Strength'].default_value = 1; mop = mat('mop', (.60, .58, .54), .24, coat=.6)
def turned(prof, x, m, n=48): v, f = lathe(prof, n); o = mesh('g', v@np.array([[1, 0, 0], [0, 0, 1], [0, 1, 0.]]).T+np.array([x, 0, 0]), f[:, ::-1], m); o.parent = gx; return o
RC = 3.7; YC = 7.06-RC; cap = [(1.70*q, YC+math.sqrt(RC*RC-(1.70*q)**2)) for q in np.linspace(.001, 1, 12)]
for s_ in (-1, 1):
    x = s_*3.05; turned([(.86, .12), (.95, 0), (1.15, 0), (1.17, .08), (1.17, .50), (1.12, .62), (1.02, .70), (1.02, .84)], x, brass); turned([(1.03, .82), (1.07, 1.6), (1.32, 3.5), (1.70, 5.95), (1.80, 6.35)], x, mop); turned([(1.79, 6.28), (1.94, 6.36), (1.99, 6.46), (1.99, 6.80), (1.94, 6.88), (1.80, 6.88), (1.72, 6.80), (1.70, 6.5)], x, brass); turned([(.001, .16), (.9, .14)], x, glass); turned(cap, x, glass); turned([(1.085, 1.62), (1.14, 1.65), (1.14, 1.80), (1.11, 1.84)], x, brass)
for y in (1.75, 4.95): o = box('br', (-2.1, y, -.16), (2.1, y+.62, .16), brass, .08); o.parent = gx
turned([(.001, 1.5), (.24, 1.5), (.24, 5.5), (.001, 5.55)], 0, brass); wh = turned([(.001, 2.9), (.80, 2.9), (.90, 2.98), (.90, 3.92), (.80, 4.0), (.001, 4.0)], 0, brass, 26); wh.data.polygons.foreach_set('use_smooth', [False]*len(wh.data.polygons))
spark = mat('spark', (0, 0, 0), 1.); spark.node_tree.nodes['Principled BSDF'].inputs['Emission Color'].default_value = (1, .50, .15, 1); spark.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = 6; bar_ = mat('sbar', (0, 0, 0), 1.)
def pane(): o = mesh('pane', np.array([(-.17, .012, -.22), (.17, .012, -.22), (.17, .012, .22), (-.17, .012, .22)]), [(0, 1, 2, 3), (3, 2, 1, 0)], spark, False); q = [mesh('b', np.array([(a[0], .02, a[1]), (b[0], .02, a[1]), (b[0], .02, b[1]), (a[0], .02, b[1])]), [(0, 1, 2, 3), (3, 2, 1, 0)], bar_, False) for a, b in (((-.018, -.23), (.018, .23)), ((-.18, .05), (.18, .08)))]; [setattr(z, 'parent', o) for z in q]; return o
panes = {s_: pane() for s_ in (-1, 1)}
# the table, the same game seen from the other side: black before her
top = mat('table', tex='wood_table_worn', scale=1.0, rough=.86, tint=(.46, .47, .43), bump=.7); oak = mat('oak', (.10, .045, .02), .5, coat=.1); lightw = mat('light', tex='wood_table_worn', scale=2.3, rough=.85, tint=(2.5, 2.9, 2.75), bump=.5); darkw = mat('dark', tex='wood_table_worn', scale=2.3, rough=.85, tint=(.20, .15, .11), bump=.5); white = mat('white', (.56, .39, .21), .55, coat=.06); black = mat('black', (.026, .015, .010), .5, coat=.08); paint = mat('paint', (.20, .19, .16), .55); cream = mat('cream', (.30, .28, .22), .6)
box('top', (-74, 19, TT-3.6), (74, 100, TT), top, .5); box('rim', (-22, BY, TT), (22, BY+44, BT-.05), darkw, .35)
for i in range(8):
    for j in range(8): box(f'sq{i}{j}', (-20+5*i, BY+2+5*j, BT-.3), (-15+5*i, BY+7+5*j, BT), darkw if (i+j) % 2 else lightw, .02)
def piece(prof, m): v, f = lathe(prof, 40); o = mesh('piece', v, f, m); q = o.modifiers.new('s', 'SUBSURF'); q.levels = q.render_levels = 1; return o, v
for L_, m in ((WHITE, white), (BLACK, black)):
    for n, pr, at in L_:
        if MV == 'turns' and tuple(at) == (17.5, 68.5): continue
        o, v = piece(pr, m); o.location = C((-at[0], 2*BY+44-at[1], BT))
pwn, PV = piece(PAWN, white); pwn.location = C((7.5, 2*BY+44-48.5, BT))
# her room behind her: papered wall over a painted board, a door, a chair of bent beech; the window is where we stand
wy = -165.; pm = bpy.data.materials.new('paper'); pm.use_nodes = True; b = pm.node_tree.nodes['Principled BSDF']; tx = img(pm, B+'wallpaper.png'); pm.node_tree.links.new(tx.outputs[0], b.inputs['Base Color']); b.inputs['Roughness'].default_value = .95; b.inputs['Specular IOR Level'].default_value = .1
w = mesh('wall', np.array([(-580., wy, 88), (190, wy, 88), (190, wy, 290), (-580, wy, 290)]), [(0, 1, 2, 3)], pm, False); w.data.uv_layers.new().data.foreach_set('uv', np.array([(x/26, z/26) for x, z in [(-580, 88), (190, 88), (190, 290), (-580, 290)]][::-1], np.float32).reshape(-1))
box('dado', (-580, wy-4, 0), (190, wy+1.6, 86), cream, 0); box('rail', (-580, wy, 84), (190, wy+3.6, 89), cream, .5); [box('panel', (x, wy+1, 16), (x+40, wy+2.6, 76), cream, .5) for x in range(-570, 180, 50)]; sidew = mesh('side', np.array([(190., wy, 0), (190, 110, 0), (190, 110, 290), (190, wy, 290)]), [(0, 1, 2, 3)], pm, False); box('floor', (-580, wy, -2), (190, 130, 0), oak, 0); box('ceiling', (-580, wy, 270), (190, 130, 274), cream, 0)
dx0, dx1 = -132., -50.; box('door', (dx0, wy, 0), (dx1, wy+3, 208), cream, .3); [box('dframe', a, b_, cream, .5) for a, b_ in (((dx0-9, wy, 0), (dx0, wy+6, 217)), ((dx1, wy, 0), (dx1+9, wy+6, 217)), ((dx0-9, wy, 208), (dx1+9, wy+6, 217)))]
for x0_, x1_ in ((dx0+9, dx0+37), (dx1-37, dx1-9)):
    for z0_, z1_ in ((14, 84), (100, 196)): box('dp', (x0_, wy+2, z0_), (x1_, wy+4.2, z1_), cream, .9)
knob, kf = lathe([(.001, 0), (1.2, 0), (1.2, .8), (1.0, 2.2), (2.3, 3.4), (2.9, 4.8), (2.3, 6.1), (.001, 6.6)], 24); mesh('knob', knob@np.array([[1, 0, 0], [0, 0, 1], [0, 1, 0.]]).T+np.array([dx1-6, wy+3, 101]), kf[:, ::-1], brass)
def tube(pts, r, m):
    c_ = bpy.data.curves.new('t', 'CURVE'); c_.dimensions = '3D'; c_.bevel_depth = r/100; c_.bevel_resolution = 5; s_ = c_.splines.new('BEZIER'); s_.bezier_points.add(len(pts)-1)
    for bp, q in zip(s_.bezier_points, pts): bp.co = C(q); bp.handle_left_type = bp.handle_right_type = 'AUTO'
    c_.materials.append(m); o = bpy.data.objects.new('t', c_); sc.collection.objects.link(o); return o
bent_ = mat('bent', (.060, .022, .010), .42, coat=.2); cy = -28.; CH = 3.8 if MV == 'turns' else -4.2; tube([(-21.5, cy, 0), (-19.5, cy+4, 25+CH), (-18.5, cy+5, 46+CH), (-19.5, cy, 70+CH), (-15, cy-5, 87+CH), (0, cy-7, 92+CH), (15, cy-5, 87+CH), (19.5, cy, 70+CH), (18.5, cy+5, 46+CH), (19.5, cy+4, 25+CH), (21.5, cy, 0)], 1.5, bent_); tube([(-12, cy+5, 46+CH), (-12.2, cy+2, 60+CH), (-10.5, cy-2, 73+CH), (0, cy-5, 80+CH), (10.5, cy-2, 73+CH), (12.2, cy+2, 60+CH), (12, cy+5, 46+CH)], 1.2, bent_); box('seat', (-20, cy+2, 43.8+CH), (20, cy+42, 46.2+CH), bent_, 1.)
def gltf(n, at, turn=0, size=1.):
    k = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=f'{MDL}{n}/{n}.gltf'); new = [o for o in bpy.data.objects if o not in k]; e = bpy.data.objects.new(n, None); sc.collection.objects.link(e)
    for o in new:
        if o.parent is None: o.parent = e
    e.location = C(at); e.rotation_euler = (0, 0, math.radians(turn)); e.scale = (size,)*3; bpy.context.view_layer.update(); return new
LX, LY = -40., 50.; lampo = gltf('vintage_oil_lamp', (LX, LY, TT), 200, .60); fl = next(o for o in lampo if 'flame' in o.name); fz = sum((fl.matrix_world @ Vector(c)).z for c in fl.bound_box)/8*100; [bpy.data.objects.remove(o, do_unlink=True) for o in [o for o in lampo if o.type == 'MESH' and ('flame' in o.name or 'glass' in o.name)]]; lampo = [o for o in list(bpy.data.objects) if o.type == 'MESH' and 'vintage_oil' in o.name]
sys.path.append('/tmp/541/541u/faces/rig/'); import tinlamp, bmesh
for o in lampo:
    bm = bmesh.new(); bm.from_mesh(o.data); W4 = o.matrix_world; bmesh.ops.delete(bm, geom=[v for v in bm.verts if (W4 @ v.co).z*100 > TT+24.2], context='VERTS'); bm.to_mesh(o.data); bm.free()
_, fz = tinlamp.top(bpy, C, mesh, mat, lathe, (LX, LY, TT), 22.0, 1.12, 1., 55); print('her flame at', round(fz, 1))
for o in lampo:
    if o.type != 'MESH': continue
    for m in o.data.materials:
        if 'glass' in m.name:
            n = m.node_tree; n.nodes.clear(); o_ = n.nodes.new('ShaderNodeOutputMaterial'); mx = n.nodes.new('ShaderNodeMixShader'); tr = n.nodes.new('ShaderNodeBsdfTransparent'); gl = n.nodes.new('ShaderNodeBsdfGlossy'); gl.inputs['Roughness'].default_value = .05; gl.inputs['Color'].default_value = (.8, .8, .8, 1); fr_ = n.nodes.new('ShaderNodeLayerWeight'); fr_.inputs[0].default_value = .25; n.links.new(fr_.outputs[1], mx.inputs[0]); n.links.new(tr.outputs[0], mx.inputs[1]); n.links.new(gl.outputs[0], mx.inputs[2]); n.links.new(mx.outputs[0], o_.inputs[0]); m.surface_render_method = 'BLENDED'
        if 'flame' in m.name:
            n = m.node_tree; n.nodes.clear(); o_ = n.nodes.new('ShaderNodeOutputMaterial'); e_ = n.nodes.new('ShaderNodeEmission'); e_.inputs[0].default_value = (1, .55, .16, 1); e_.inputs[1].default_value = 14; n.links.new(e_.outputs[0], o_.inputs[0])
def lamp(kind, at, to, col, e, size, **a):
    l = bpy.data.lights.new('l', kind); l.energy = e; l.color = col; o = bpy.data.objects.new('l', l); sc.collection.objects.link(o); o.location = C(at)
    if kind == 'AREA': l.size = size/100
    else: l.shadow_soft_size = size/100
    if to is not None: o.rotation_euler = (V3(to)-o.location).to_track_quat('-Z', 'Y').to_euler()
    [setattr(l, k, v) for k, v in a.items()]; return o
lamp('POINT', (LX, LY, fz+.5), None, (1, .60, .27), 24, 2.4); lamp('SPOT', (-46, 100, 118), (-2.5, 53.5, 82.6), (1, .70, .40), float(os.environ.get('PWNL', 9)), 2.0, spot_size=math.radians(7.5), spot_blend=.8); lamp('AREA', (-34, 100, 99), (0, 28, 106), (1, .68, .38), 5.2, 24); lamp('AREA', (70, 200, 190), (0, 14, 106), (.62, .74, 1), 22, 80); lamp('AREA', (-46, -62, 196), (0, 14, 118), (1, .74, .48), 17, 40); lamp('AREA', (120, -50, 150), (6, 0, 110), (.60, .72, 1), 7, 60); lamp('AREA', (-60, -40, 235), (-170, wy, 120), (1, .70, .42), 30, 90)
box('post', (WXP, 112, 60), (WXP+5.5, 118, 230), paint, .4) if (WXP := float(os.environ.get('POST', 0))) else None
sc.world = bpy.data.worlds.new('w'); sc.world.use_nodes = True; sc.world.node_tree.nodes['Background'].inputs[0].default_value = (.008, .010, .015, 1)
CAMS = {'T': ((98, 150, 126), (0, 41, 97), 50, 4, (0, 42, 96)), 'W': ((110, 152, 122), (-4, 30, 101), 54, 3.2, (2, 31, 108)), 'C': ((110, 152, 122), (-1, 29, 107), 100, 4, (2, 31, 108)), 'S': ((130, 40, 118), (0, 14, 102), 45, 8, (0, 14, 110)), 'H': ((26, 74, 104), (0, 22, 101), 45, 8, (0, 20, 104))}
at, to, mm, fst, foc = CAMS[CAM]; cam = bpy.data.cameras.new('c'); co = bpy.data.objects.new('c', cam); sc.collection.objects.link(co); sc.camera = co; co.location = C(at); cam.lens = mm; co.rotation_euler = (V3(to)-co.location).to_track_quat('-Z', 'Y').to_euler(); cam.dof.use_dof = True; cam.dof.aperture_fstop = fst; cam.dof.focus_distance = (V3(foc)-co.location).length; cam.clip_start = .02
sc.render.resolution_x, sc.render.resolution_y = W_, H_; sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'; sc.view_settings.exposure = float(os.environ.get('EXP', .6))
if ENG in ('cycles', 'cpu'):
    sc.render.engine = 'CYCLES'; pr = bpy.context.preferences.addons['cycles'].preferences; pr.compute_device_type = 'METAL'; pr.get_devices(); [setattr(d, 'use', (d.type != 'CPU') == (ENG == 'cycles')) for d in pr.devices]; sc.cycles.device = 'GPU' if ENG == 'cycles' else 'CPU'; pr.compute_device_type = 'METAL' if ENG == 'cycles' else 'NONE'; (setattr(sc.render, 'use_simplify', True), setattr(sc.cycles, 'texture_limit_render', '2048'), setattr(sc.render, 'simplify_subdivision_render', 6)) if ENG == 'cycles' or os.environ.get('TEXL') else None; sc.cycles.samples = SM; sc.cycles.use_denoising = True; sc.cycles.denoiser = 'OPENIMAGEDENOISE'; sc.cycles.max_bounces = int(os.environ.get('BNC', 5)); sc.cycles.caustics_reflective = sc.cycles.caustics_refractive = False; sc.cycles.use_adaptive_sampling = True; sc.cycles.adaptive_threshold = float(os.environ.get('THR', .03)); sc.cycles.adaptive_min_samples = int(os.environ.get('MINS', 0)); sc.render.use_persistent_data = os.environ.get('PERS', '1') == '1'
else:
    es = [e.identifier for e in bpy.types.RenderSettings.bl_rna.properties['engine'].enum_items]; sc.render.engine = 'BLENDER_EEVEE_NEXT' if 'BLENDER_EEVEE_NEXT' in es else 'BLENDER_EEVEE'; sc.eevee.taa_render_samples = SM; sc.eevee.use_raytracing = True; sc.eevee.use_shadows = True; sc.eevee.shadow_ray_count = 2; sc.eevee.shadow_step_count = 8
sc.render.image_settings.file_format = 'PNG'; sc.render.image_settings.compression = 15; os.makedirs(os.path.dirname(OUT) or '.', exist_ok=True)
[setattr(q_, 'use_limit_surface', False) for o_ in bpy.data.objects for q_ in o_.modifiers if q_.type == 'SUBSURF']   # the exact limit surface costs 3 GB a body and shows nothing
KF = list(range(N)) if (A[2] == 'all' or ':' in os.environ.get('RUN', '')) else sorted({x for f in FR for x in (max(0, f-1), f, min(N-1, f+1))})
ARM_ = np.isin(J1[:, 0], [i for i, n in enumerate(NAMES) if 'Forearm' in n or 'UpperArm' in n])
def lies(v): v = v.copy(); on = (v[:, 1] > 19) & (np.abs(v[:, 0]) < 74) & ARM_ & (v[:, 2] > TT-4); bd = (np.abs(v[:, 0]) < 22) & (v[:, 1] > 34); f = np.where(bd, BT, TT)+.08; d = v[:, 2]-f; v[:, 2] = np.where(on & (d < .5), f+np.where(d > -.5, (d+.5)**2/2, 0), v[:, 2]); return v   # a sleeve lies flat on the wood
from dent import dent
OWN1 = np.array(NAMES)[J1[np.arange(len(J1)), K1.argmax(1)]]; SKP = ((7.5, 63.5), (-17.5, 43.5)) if MV == 'turns' else ((-2.5, 53.5),); PP = [lies(dent(skin1(P[k], R[k]), OWN1, P[k], IX, SKP)[0]) for k in KF]; setco(she, PP[0]); she.shape_key_add(name='0'); KS = me.shape_keys; KS.use_relative = False
for k, v in zip(KF, PP): kb = she.shape_key_add(name=f'p{k}', from_mix=False); kb.data.foreach_set('co', C(v).reshape(-1).astype(np.float32)); kb.interpolation = 'KEY_LINEAR'
fr = [kb.frame for kb in KS.key_blocks][1:]
for f_, k in zip(fr, KF): KS.eval_time = f_; KS.keyframe_insert('eval_time', frame=k)
shawl.shape_key_add(name='0'); KS2 = sm_.shape_keys; KS2.use_relative = False
for k in KF: kb = shawl.shape_key_add(name=f'p{k}', from_mix=False); kb.data.foreach_set('co', C(SV[k]).reshape(-1).astype(np.float32)); kb.interpolation = 'KEY_LINEAR'
for f_, k in zip([kb.frame for kb in KS2.key_blocks][1:], KF): KS2.eval_time = f_; KS2.keyframe_insert('eval_time', frame=k)
from mathutils import Matrix
M_ = np.diag([1., -1., 1.])
def carry(o, Ls, ts):
    o.rotation_mode = 'QUATERNION'; last = None
    for k in KF: q = Matrix((M_ @ Ls[k] @ M_).tolist()).to_quaternion(); q = -q if last is not None and q.dot(last) < 0 else q; last = q; o.location = C(ts[k]); o.rotation_quaternion = q; o.keyframe_insert('location', frame=k); o.keyframe_insert('rotation_quaternion', frame=k)
LH = [R[k][hb] @ RF.R[hb].T for k in range(N)]; carry(hx, LH, [P[k][hb]-LH[k] @ RF.p[hb] for k in range(N)]); carry(gx, GR, GC)
if MV == 'turns': bsh, _ = piece(PAWN, black); [carry(o, F[k_][:, 3:].reshape(-1, 3, 3), F[k_][:, :3]) for o, k_ in ((pwn, 'pawn'), (bsh, 'bishop'))]
CP = np.array(CAMS[CAM][0], float); WN = np.array([0, 3400., 90.])   # his window in her front glasses: where a round glass throws it to us
for s_, o in panes.items():
    Ls, ts = {}, {}
    for k in KF:
        c0 = GC[k]+GR[k]@np.array([s_*3.05, YC, 0]); u = CP-c0; w = WN-c0; h_ = u/np.linalg.norm(u)+w/np.linalg.norm(w); h_ /= np.linalg.norm(h_); l_ = GR[k].T@h_; rr = math.hypot(l_[0], l_[2])*RC; ax = np.cross([0, 1., 0], h_); an = math.asin(min(1, np.linalg.norm(ax))); K_ = np.array([[0, -ax[2], ax[1]], [ax[2], 0, -ax[0]], [-ax[1], ax[0], 0]])/max(np.linalg.norm(ax), 1e-9); Ls[k] = np.eye(3)+math.sin(an)*K_+(1-math.cos(an))*K_@K_; ts[k] = c0+h_*(RC+.01); on = l_[1] > 0 and rr < 1.56; o.scale = (1, 1, 1) if on else (1e-4,)*3; o.keyframe_insert('scale', frame=k)
    carry(o, Ls, ts); print('window in the glass', s_, 'picture', KF[len(KF)//2], 'off the middle', round(rr, 2))
def curves(a):
    if hasattr(a, 'fcurves'): return a.fcurves
    return [c for l in a.layers for s_ in l.strips for b_ in s_.channelbags for c in b_.fcurves]
for a in [KS.animation_data.action, KS2.animation_data.action, hx.animation_data.action, gx.animation_data.action]+[o.animation_data.action for o in list(panes.values())+([pwn, bsh] if MV == 'turns' else [])]:
    for c in curves(a):
        for kp in c.keyframe_points: kp.interpolation = 'LINEAR'
BO = [float(x) for x in os.environ.get('CUT', '').split(',') if x]; sc.render.use_border = sc.render.use_crop_to_border = bool(BO); [setattr(sc.render, 'border_'+k, v) for k, v in zip(('min_x', 'max_x', 'min_y', 'max_y'), BO)]; sc.render.use_motion_blur = True; sc.render.motion_blur_shutter = .5; sc.render.fps = 30; sc.render.use_persistent_data = os.environ.get('PERS', '1') == '1'
if A[2] == 'all' or ':' in os.environ.get('RUN', ''):
    r = os.environ.get('RUN', f'0:{N-1}').split(':'); sc.frame_start, sc.frame_end = int(r[0]), int(r[1]); sc.render.filepath = OUT+'###'; sc.render.use_overwrite = False; sc.render.use_placeholder = False; T0 = [time.time()]
    bpy.app.handlers.render_write.append(lambda *x: (print('picture', sc.frame_current, round(time.time()-T0[0], 2), 's', flush=True), T0.__setitem__(0, time.time()))); bpy.ops.render.render(animation=True); FR = []
for f in FR: t0 = time.time(); sc.frame_set(f); sc.render.filepath = f'{OUT}{f:03d}.png'; bpy.ops.render.render(write_still=True); print('picture', f, round(time.time()-t0, 2), 's', flush=True)
