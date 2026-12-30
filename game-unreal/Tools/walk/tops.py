# tops.py ORDERLY_H.fbx OUTDIR : what he wears above the trousers, three times, each a part of its own on his bones: top_bare (collarless linen shirt, sleeves rolled, braces), top_boots (the same and a waistcoat), top_shoes (a dark coat with a fur collar).
# Cut from other men of the same pack: their bones are his to the last digit, so shape and weights come over as they are. The arms and hands go with the top. He himself keeps head, hair and trousers: OUTDIR/orderly.fbx. tops.blend is for paint.py
# /opt/homebrew/bin/blender -b --factory-startup -t 2 -P Tools/walk/tops.py -- feet/orderly_h.fbx feet/tops
import bpy, bmesh, sys, os, math, random
from mathutils import Vector, Matrix, noise
from mathutils.bvhtree import BVHTree
A = sys.argv[sys.argv.index('--') + 1:]; ART = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../Art/people/'); OUT = A[1]; os.makedirs(OUT, exist_ok=True); say = lambda *a: print('TOPS', *a); random.seed(5)
sm = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(min(1, max(0, (x - a) / (b - a)))); bpy.ops.wm.read_factory_settings(use_empty=True); scene = bpy.context.scene
def body(f):
    old = set(bpy.data.objects); bpy.ops.import_scene.fbx(filepath=f, use_anim=False); new = [o for o in bpy.data.objects if o not in old]; R = next(o for o in new if o.type == 'ARMATURE'); R.data.pose_position = 'REST'; bpy.context.view_layer.update(); return R, next(o for o in new if o.type == 'MESH')
class Cloth:   # points in the room, weights by bone, faces, their place in the picture, and what each face is
    def __init__(s): s.P, s.W, s.F, s.U, s.M = [], [], [], [], []
    def add(s, P, W, F, U, m): n = len(s.P); s.P += [p.copy() for p in P]; s.W += W; s.F += [[n + i for i in f] for f in F]; s.U += U; s.M += [m] * len(F)
    def tree(s, only=None): return BVHTree.FromPolygons(s.P, [f for f, m in zip(s.F, s.M) if only is None or m in only])
def pieces(o, table):   # the pieces of a man's cloth that lie in these windows of his picture: {name: [(u0, u1, v0, v1), ...]}; coordinates doubled, his cloth lies in the lower left quarter
    M = o.matrix_world; me = o.data; uv = me.uv_layers.active.data; names = {g.index: g.name for g in o.vertex_groups}; out = {}
    for k, wins in table.items():
        fs = [f for f in me.polygons if (k == 'slacks' or (M @ me.vertices[f.vertices[0]].co).z > .4) and me.materials[f.material_index].name.split('.')[0] == 'body' and any(all(a - .0015 <= uv[l].uv.x <= b + .0015 and c - .0015 <= uv[l].uv.y <= d + .0015 for l in f.loop_indices) for a, b, c, d in wins)]
        key = {}; ids = []; F = []
        for f in fs:
            q = []
            for v in f.vertices: h = tuple(round(x, 5) for x in me.vertices[v].co); key.setdefault(h, len(ids)); key[h] == len(ids) and ids.append(v); q.append(key[h])
            F.append(q)
        out[k] = ([M @ me.vertices[v].co for v in ids], [{names[g.group]: g.weight for g in me.vertices[v].groups if g.weight > 1e-4} for v in ids], F, [[uv[l].uv * 2 for l in f.loop_indices] for f in fs])
    return out
def normals(P, F):
    N = [Vector() for _ in P]
    for f in F:
        a, b, c = (P[i] for i in f[:3]); n = (b - a).cross(c - a)
        for i in f: N[i] += n
    return [n.normalized() if n.length > 1e-12 else Vector((0, 0, 1)) for n in N]
def near(P, W, q, k=4):   # weights of the nearest points
    kd = near.kd.get(id(P))
    if kd is None: kd = __import__('mathutils').kdtree.KDTree(len(P)); [kd.insert(p, i) for i, p in enumerate(P)]; kd.balance(); near.kd[id(P)] = kd
    w = {}
    for _, i, d in kd.find_n(q, k):
        for b, x in W[i].items(): w[b] = w.get(b, 0) + x / (d + .003)
    t = sum(w.values()); return {b: x / t for b, x in w.items()}
near.kd = {}
def on(P, W, F, q, i):   # weights of the very spot of cloth: what lies on face i goes where the face goes
    from mathutils.interpolate import poly_3d_calc
    w = {}
    for v, x in zip(F[i], poly_3d_calc([P[v] for v in F[i]], q)):
        for b, y in W[v].items(): w[b] = w.get(b, 0) + x * y
    t = sum(w.values()) or 1; return {b: x / t for b, x in w.items()}
R, him = body(A[0]); g = him.data; uv = g.uv_layers.active.data; b = bmesh.new(); b.from_mesh(g); lay = b.loops.layers.uv.active; mats = [m.name.split('.')[0] for m in g.materials]
gone = [f for f in b.faces if (mats[f.material_index] == 'body' and max(l[lay].uv.x for l in f.loops) < .5) or mats[f.material_index] in ('hands', 'cuff')]; bmesh.ops.delete(b, geom=gone, context='FACES'); bmesh.ops.delete(b, geom=[v for v in b.verts if not v.link_faces], context='VERTS'); b.to_mesh(g); b.free(); say('off him:', len(gone), 'faces; left', len(g.polygons))
M = him.matrix_world; LEG = [M @ v.co for v in g.vertices]; LF = [f for f in g.polygons if mats[f.material_index] == 'legs']; LT = BVHTree.FromPolygons(LEG, [list(f.vertices) for f in LF]); LFV = [tuple(f.vertices) for f in LF]; LEGI = sorted({v for f in LF for v in f.vertices}); LW = [{him.vertex_groups[x.group].name: x.weight for x in v.groups if x.weight > 1e-4} for v in g.vertices]; MID = Vector((0, .008, 0)); BELT, HIPS, K = 1.005, .845, 96
# ---- the shirt
_, o = body(ART + 'clerk_Male_Adult_08.fbx'); S = pieces(o, {'shirt': [(.178, .322, .082, .477), (.004, .137, .158, .274), (.364, .495, .158, .274), (.024, .119, .137, .156), (.381, .476, .137, .156)], 'arms': [(.005, .12, .006, .1355), (.38, .495, .006, .1355)], 'under': [(.218, .282, .009, .057)]}); [bpy.data.objects.remove(x, do_unlink=True) for x in list(bpy.data.objects) if x not in (him, R)]
P, W, F, U = S['shirt']; way = lambda a: Vector((math.sin(a), -math.cos(a), 0)); torso = [f for f in F if all(abs(P[i].x) < .185 for i in f)]; T0 = BVHTree.FromPolygons(P, torso)
def far(T, a, z, h=.6): x = T.ray_cast(MID + way(a) * h + Vector((0, 0, z)), -way(a)); return (x[0] - MID - Vector((0, 0, z))).length if x[0] else None
def even(v): n = len(v); v = [next(v[(i + s_ * d) % n] for d in range(n) for s_ in (1, -1) if v[(i + s_ * d) % n]) for i in range(n)]; return [(v[i - 1] + 2 * v[i] + v[(i + 1) % n]) / 4 for i in range(n)]
AN = [2 * math.pi * (k + .5) / K for k in range(K)]; R0 = [far(LT, a, HIPS - .0005) + .0004 for a in AN]; R1 = [min(x * .885, y) for x, y in zip(even(even(even([far(T0, a, BELT) for a in AN]))), R0)]; say('round the hips', [round(100 * x, 1) for x in (min(R0), max(R0))], 'round the waist', [round(100 * x, 1) for x in (min(R1), max(R1))])
def wide(a, z): f = (a / (2 * math.pi) * K - .5) % K; i = int(f); q = lambda R_: R_[i] * (1 - f + i) + R_[(i + 1) % K] * (f - i); return q(R0) + (q(R1) - q(R0)) * sm(HIPS, BELT, z)
rows = [HIPS - .012, HIPS] + [HIPS + (BELT - HIPS) * k / 6 for k in range(1, 7)] + [BELT - .001, BELT - .03]; VW = [MID + way(a) * (far(LT, a, z) - .0022 if k == 0 else wide(a, z) - (.0035 if k > 7 else 0)) + Vector((0, 0, z)) for k, z in enumerate(rows) for a in AN]; FW = [[k * K + i, k * K + (i + 1) % K, (k + 1) * K + (i + 1) % K, (k + 1) * K + i] for k in range(9) for i in range(K)]   # his trousers up to the waist, as they were worn; the pack ends them under the jacket
def cloth_at(q, side):   # the same cloth, mirrored at the hip: where in the picture
    z = HIPS - (min(q.z, BELT) - HIPS) * .42 - .004; d = Vector((q.x - MID.x, q.y - MID.y, 0)); d.x = side * max(abs(d.x), .02); d.normalize(); e = MID + d * .6 + Vector((0, 0, z)); h = LT.ray_cast(e, -d); h = h if h[0] else LT.find_nearest(MID + d * .12 + Vector((0, 0, z))); f = LF[h[2]]; from mathutils.geometry import barycentric_transform as bt; a, b_, c = (LEG[v] for v in f.vertices[:3]); l = f.loop_indices; u3 = [Vector((*uv0[x], 0)) for x in l[:3]]; o_ = bt(h[0], a, b_, c, *u3); return Vector((o_.x, o_.y))
uv0 = {l: tuple(g.uv_layers.active.data[l].uv) for f in LF for l in f.loop_indices}; UW = [[cloth_at(VW[v], 1 if sum(VW[x].x for x in f) > 0 else -1) for v in f] for f in FW]
me = bpy.data.meshes.new('waist'); me.from_pydata(VW, [], FW); wo = bpy.data.objects.new('waist', me); scene.collection.objects.link(wo); l_ = me.uv_layers.new(name=g.uv_layers.active.name); x_ = 0
for u in UW:
    for q in u: l_.data[x_].uv = q; x_ += 1
me.materials.append(next(m for m in g.materials if m.name.split('.')[0] == 'legs')); me.polygons.foreach_set('use_smooth', [True] * len(FW))
LP, LQ = [LEG[v] for v in LEGI], [LW[v] for v in LEGI]
RW = []
for i, q in enumerate(VW):
    h = LT.find_nearest(Vector((q.x, q.y, min(q.z, HIPS)))); a, b_ = on(LEG, LW, LFV, h[0], h[2]), near(P, W, q); t = sm(HIPS, .93, q.z)
    RW.append({n: a.get(n, 0) * (1 - t) + b_.get(n, 0) * t for n in set(a) | set(b_)})
    for n, x in RW[-1].items(): x > 1e-4 and (wo.vertex_groups.get(n) or wo.vertex_groups.new(name=n)).add([i], x, 'REPLACE')
b = bmesh.new(); b.from_mesh(g); k_ = next(i for i, m in enumerate(g.materials) if m.name.split('.')[0] == 'legs'); Mi = M.inverted(); gf = [f for f in b.faces if f.material_index == k_]; bmesh.ops.bisect_plane(b, geom=gf + list({e for f in gf for e in f.edges}) + list({v for f in gf for v in f.verts}), dist=1e-6, plane_co=Mi @ Vector((0, 0, HIPS)), plane_no=(M.transposed().to_3x3() @ Vector((0, 0, 1))).normalized(), clear_outer=True); bmesh.ops.delete(b, geom=[v for v in b.verts if not v.link_faces], context='VERTS'); b.to_mesh(g); b.free()
bpy.ops.object.select_all(action='DESELECT'); wo.parent = him.parent; wo.matrix_parent_inverse = Matrix(); wo.matrix_world = Matrix(); wo.select_set(True); him.select_set(True); bpy.context.view_layer.objects.active = him; bpy.ops.object.join(); g = him.data
k_ = next(i for i, m in enumerate(g.materials) if m.name.split('.')[0] == 'legs'); fs = [f for f in g.polygons if f.material_index == k_]; ids = sorted({v for f in fs for v in f.vertices}); at = {v: i for i, v in enumerate(ids)}; ul = g.uv_layers.active.data; gn = {x.index: x.name for x in him.vertex_groups}; WM = him.matrix_world
BREECHES = ([WM @ g.vertices[v].co for v in ids], [{gn[x.group]: x.weight for x in g.vertices[v].groups if x.weight > 1e-4} for v in ids], [[at[v] for v in f.vertices] for f in fs], [[ul[l].uv.copy() for l in f.loop_indices] for f in fs])   # they go with the shirt; under the coat he has long ones
b = bmesh.new(); b.from_mesh(g); bmesh.ops.delete(b, geom=[f for f in b.faces if f.material_index == k_], context='FACES'); bmesh.ops.delete(b, geom=[v for v in b.verts if not v.link_faces], context='VERTS'); b.to_mesh(g); b.free()
for p in P:   # tucked in, and full above the waist
    if abs(p.x) < .30 and p.z < 1.10:
        d = Vector((p.x - MID.x, p.y - MID.y, 0)); a = math.atan2(d.x, -d.y) % (2 * math.pi); rr = d.length
        if p.z < BELT + .030: p -= d.normalized() * max(0, rr - wide(a, min(max(p.z, HIPS), BELT)) + (.008 if p.z < BELT + .004 else .004))
        else: p += d.normalized() * .008 * math.exp(-((p.z - 1.060) / .022) ** 2)
corner = set()
for i, f in enumerate(F):
    m = sum((P[k] for k in f), Vector()) / len(f)
    if m.z > 1.34 and m.y < .02 and .015 < abs(m.x) < .10:
        d = Vector((m.x * .5, m.y - .02, .02)).normalized(); h = T0.ray_cast(m - d * .0012, -d, .016); h[0] and corner.add(i)
say('corners of a collar', len(corner)); low = list(corner) + [f for f in range(len(F)) if all(P[i].z < .955 and abs(P[i].x) < .30 for i in F[f])]; F = [f for i, f in enumerate(F) if i not in set(low)]; U = [u for i, u in enumerate(U) if i not in set(low)]; S['shirt'] = (P, W, F, U)
def loops(P, F, ok):   # open edges, joined to rings
    use = {}
    for f in F:
        for a, b in zip(f, f[1:] + f[:1]): use[(min(a, b), max(a, b))] = use.get((min(a, b), max(a, b)), 0) + 1
    nx = {}
    for (a, b), k in use.items():
        if k == 1 and ok(P[a]) and ok(P[b]): nx.setdefault(a, []).append(b); nx.setdefault(b, []).append(a)
    out = []; seen = set()
    for s in nx:
        if s in seen: continue
        r = [s]; seen.add(s)
        while True:
            q = [x for x in nx[r[-1]] if x not in seen]
            if not q: break
            r.append(q[0]); seen.add(q[0])
        out.append(r)
    return sorted(out, key=len, reverse=True)
def disc(at, n, r, h):   # a button
    u = n.orthogonal().normalized(); v = n.cross(u); K = 14; V = [at + (u * math.cos(2 * math.pi * k / K) + v * math.sin(2 * math.pi * k / K)) * r * q + n * z for q, z in ((1, 0), (1, h), (.72, h * .75)) for k in range(K)]; return V, [[j * K + k, j * K + (k + 1) % K, (j + 1) * K + (k + 1) % K, (j + 1) * K + k] for j in (0, 1) for k in range(K)] + [[2 * K + k for k in range(K)]]
HOSE = BVHTree.FromPolygons(LEG + VW, [list(f) for f in LFV] + [[len(LEG) + i for i in f] for f in FW[:7 * K]])
HP, HW, HF = LEG + VW, LW + RW, [list(f) for f in LFV] + [[len(LEG) + i for i in f] for f in FW[:7 * K]]
def clear(p, by, lo=.70, hi=1.03):   # what is worn over the trousers stays outside them
    if lo < p.z < hi and abs(p.x) < .30:
        d = Vector((p.x - MID.x, p.y - MID.y, 0)).normalized(); h = HOSE.ray_cast(MID + d * .6 + Vector((0, 0, p.z)), -d)
        if h[0]: s_ = (Vector((p.x, p.y, 0)) - Vector((h[0].x, h[0].y, 0))).dot(d); p += d * max(0, by - s_)
def dressed(waistcoat):
    C = Cloth(); C.add(*BREECHES, 'legs_boots' if waistcoat else 'legs_bare'); C.add(*S['shirt'], 'shirt'); C.add(*S['arms'], 'arms'); C.add(*S['under'], 'linen'); P, W, F, U = S['shirt']; TP, TW, TF = P + VW, W + RW, [f for f in F if all(abs(P[i].x) < .24 for i in f)] + [[len(P) + i for i in f] for f in FW[:7 * K]]; T = BVHTree.FromPolygons(TP, TF); flat = lambda F: [[Vector((0, 0))] * len(f) for f in F]; hint = lambda q: Vector((q.x * .5, q.y - .01, .02 if q.z < 1.40 else .3)).normalized()
    neck = loops(P, F, lambda p: p.z > 1.36 and abs(p.x) < .16); say('open edges at the neck', [(len(r), round(min(P[i].z for i in r), 3), round(max(P[i].z for i in r), 3), round(max(abs(P[i].x) for i in r), 3)) for r in neck[:4]])
    if neck:   # the band where a collar would be buttoned on
        r = sorted([i for i in neck[0] if P[i].z > 1.452], key=lambda i: math.atan2(P[i].x, -P[i].y) % (2 * math.pi)); m = sum((P[i] for i in r), Vector()) / len(r); n = len(r); V = []
        for k, up, inn in ((0, 0, .000), (1, .010, .0010), (2, .019, .0030), (3, .0185, .0055), (4, .002, .0050)):
            for i in r: d = Vector((P[i].x - m.x, P[i].y - m.y, 0)).normalized(); V.append(P[i] + Vector((0, 0, up)) - d * inn)
        Fc = [[j * n + k, j * n + k + 1, (j + 1) * n + k + 1, (j + 1) * n + k] for j in range(4) for k in range(n - 1)]; C.add(V, [near(P, W, v) for v in V], Fc, flat(Fc), 'linen')
    if not waistcoat:   # braces: over either shoulder, together between the shoulder blades, and down
        for sg in (1, -1):
            cols = []; hub = Vector((0, .012, 1.36)); N_ = 60   # looked for from outside, edge by edge, so that it lies on the shirt everywhere
            for k in range(N_ + 1):
                f = k / N_
                if f < .42: x, z, d = .080 + .018 * sm(.4, 1, f / .42), .985 + (1.36 - .985) * f / .42, Vector((0, 1, 0))
                elif f < .58: a = math.pi * (f - .42) / .16; x, z, d = .098, 1.36, Vector((0, math.cos(a), -math.sin(a)))
                else: e = (f - .58) / .42; x, z, d = .092 * (1 - sm(0, .62, e)) + .006 + .040 * sm(.66, 1, e), 1.36 - (1.36 - .985) * e, Vector((0, -1, 0))
                row = []
                for w_ in (-.0135, -.0045, .0045, .0135): q = Vector((sg * x + w_, hub.y, z)); h = T.ray_cast(q - d * .5, d); row.append((h[0], h[1] if h[1].dot(d) < 0 else -h[1], on(TP, TW, TF, h[0], h[2])) if h[0] else None)
                if all(row): cols.append(row)
            V = [q[0] + q[1] * .0045 for c in cols for q in c]; Fc = [[4 * a + k, 4 * a + k + 1, 4 * a + k + 5, 4 * a + k + 4] for a in range(len(cols) - 1) for k in range(3)]; C.add(V, [q[2] for c in cols for q in c], Fc, flat(Fc), 'braces'); fine = [(c[1][0] + c[2][0]) / 2 for c in cols]; ends = (1, len(fine) - 2)
            for e in ends: q = cols[e][1]; V, Fc = disc(fine[e] + q[1] * .0052, q[1], .0068, .0022); C.add(V, [q[2]] * len(V), Fc, flat(Fc), 'button')
    for z in (1.425, 1.345, 1.265, 1.185) if not waistcoat else (1.425, 1.36):   # the shirt's own buttons
        h = T.ray_cast(Vector((.0, -.30, z)), Vector((0, 1, 0)))
        if h[0]: n = h[1] if h[1].y < 0 else -h[1]; V, Fc = disc(h[0] + n * .0006, n, .0052, .0018); C.add(V, [on(TP, TW, TF, h[0], h[2])] * len(V), Fc, flat(Fc), 'button')
    return C
def finer(P, W, F, U, times=2):   # every face in four, shape unchanged: two cloths that lie on each other then bend alike
    for _ in range(times):
        P, W = list(P), list(W); mid = {}; F2, U2 = [], []
        def put_(ids): n = len(ids); P.append(sum((P[i] for i in ids), Vector()) / n); w = {}; [w.__setitem__(b, w.get(b, 0) + x / n) for i in ids for b, x in W[i].items()]; W.append(w); return len(P) - 1
        for f, u in zip(F, U):
            n = len(f); e = [mid.get(k) if (k := (min(f[i], f[(i + 1) % n]), max(f[i], f[(i + 1) % n]))) in mid else mid.setdefault(k, put_(k)) for i in range(n)]; c = put_(f); uc = sum(u, Vector((0, 0))) / n; ue = [(u[i] + u[(i + 1) % n]) / 2 for i in range(n)]
            for i in range(n): F2.append([f[i], e[i], c, e[i - 1]]); U2.append([u[i], ue[i], uc, ue[i - 1]])
        F, U = F2, U2
    return P, W, F, U
def vest(C):
    i_ = [i for i, m in enumerate(C.M) if m == 'shirt']; ids = sorted({v for i in i_ for v in C.F[i]}); at = {v: i for i, v in enumerate(ids)}; fine = finer([C.P[v] for v in ids], [C.W[v] for v in ids], [[at[v] for v in C.F[i]] for i in i_], [C.U[i] for i in i_]); C.F, C.U, C.M = ([x for m, x in zip(C.M, l_) if m != 'shirt'] for l_ in (C.F, C.U, list(C.M))); C.add(*fine, 'shirt'); SP, SW, SF = fine[:3]; STREE = BVHTree.FromPolygons(SP, SF)
    _, o = body(ART + 'suit_Business_Male_04.fbx'); V = pieces(o, {'vest': [(.174, .326, .27, .448), (.155, .231, .091, .272), (.271, .345, .091, .272), (.205, .295, .019, .031)]})['vest']; [bpy.data.objects.remove(x, do_unlink=True) for x in list(bpy.data.objects) if x not in (him, R) and x.name not in KEEP]; P, W, F, U = V; bad = {i for i, f in enumerate(F) if all((P[k].y < .0 and P[k].z > 1.40 and abs(P[k].x) < .080) or P[k].z > 1.474 for k in f)}; F = [f for i, f in enumerate(F) if i not in bad]; U = [u for i, u in enumerate(U) if i not in bad]; T = BVHTree.FromPolygons(C.P + VW, [f for f, m in zip(C.F, C.M) if m == 'shirt'] + [[len(C.P) + i for i in f] for f in FW[:7 * K]]); N = normals(P, F)
    for i, p in enumerate(P):   # over the shirt everywhere, by at least four millimetres
        h = T.find_nearest(p); d = Vector((p.x, p.y - .01, 0)).normalized(); n = N[i] if N[i].dot(d) > -.2 else -N[i]; p += n * .004
        for _ in range(3):
            h = T.find_nearest(p); m = h[1] if h[1].dot(n) > 0 else -h[1]; s = (p - h[0]).dot(m)
            if s < .004: p += m * (.004 - s)
        clear(p, .017)
    P, W, F, U = finer(P, W, F, U)
    for p in P:   # and once more between, now that it is finer
        d = Vector((p.x, p.y - .01, 0)).normalized(); h = T.find_nearest(p); m = h[1] if h[1].dot(d) > 0 else -h[1]; s = (p - h[0]).dot(m); p += m * max(0, .003 - s)
    def rides(p): h = STREE.find_nearest(p); return on(SP, SW, SF, h[0], h[2])
    W = [rides(p) if p.z > BELT else on(HP, HW, HF, *(lambda h: (h[0], h[2]))(HOSE.find_nearest(p))) for p in P]   # it bends as the shirt and the trousers under it do
    n0 = len(P); N = normals(P, F); P2 = [p - n * .0026 for p, n in zip(P, N)]; use = {}
    for f in F:
        for a, b in zip(f, f[1:] + f[:1]): use.setdefault((min(a, b), max(a, b)), []).append((a, b))
    rim = [v[0] for v in use.values() if len(v) == 1]; F2 = F + [[n0 + i for i in f[::-1]] for f in F] + [[b, a, n0 + a, n0 + b] for a, b in rim]; U2 = U + [u[::-1] for u in U] + [[Vector((.31, .20))] * 4 for _ in rim]; C.add(P + P2, W + W, F2, U2, 'vest'); T = BVHTree.FromPolygons(P, F)
    from mathutils.kdtree import KDTree
    e = KDTree(3 * len(rim)); [e.insert(P[a] + (P[b] - P[a]) * t, 0) for a, b in rim for t in (0, .33, .67)]; e.balance()   # the shirt that nobody can see under it is left out, so it cannot come through when he bends; at the edges it goes on underneath
    for i in {i for f, m in zip(C.F, C.M) if m == 'shirt' for i in f}:
        q = C.P[i]
        if abs(q.x) < .24 and q.z < 1.47: h = T.find_nearest(q); d = Vector((h[0].x, h[0].y - .01, 0)).normalized(); m = h[1] if h[1].dot(d) > 0 else -h[1]; s_ = (q - h[0]).dot(m); e.find(h[0])[2] > .004 and (h[0] - q).length < .03 and s_ > -.0065 and q.__iadd__(-m * (s_ + .0065))
    def hid(q): h = T.find_nearest(q); return h[0] is not None and h[3] < .03 and e.find(h[0])[2] > .030 and abs(q.x) < .185
    gone = {i for i, (f, m) in enumerate(zip(C.F, C.M)) if m == 'shirt' and all(hid(C.P[v]) for v in f)}; say('shirt left out under the waistcoat', len(gone), 'of', C.M.count('shirt')); C.F, C.U, C.M = ([x for i, x in enumerate(l_) if i not in gone] for l_ in (C.F, C.U, C.M))
    for z in (1.235, 1.175, 1.115, 1.055, .995, .94):
        h = T.ray_cast(Vector((.004, -.30, z)), Vector((0, 1, 0)))
        if h[0]: n = h[1] if h[1].y < 0 else -h[1]; Vb, Fc = disc(h[0] + n * .0006, n, .0072, .0024); C.add(Vb, [near(P, W, v) for v in Vb], Fc, [[Vector((0, 0))] * len(f) for f in Fc], 'horn')
    return C
def coat():
    _, o = body(ART + 'suit_Medical_Male_03.fbx'); S3 = pieces(o, {'coat': [(.173, .327, .06, .497), (.005, .139, .0915, .276), (.361, .495, .0915, .276), (.159, .194, .255, .482), (.306, .341, .255, .482)], 'fur': [(.154, .172, .083, .214), (.328, .346, .083, .214)], 'dress': [(.23, .27, .193, .271), (.337, .363, .229, .295), (.137, .163, .23, .296), (.035, .108, .077, .09), (.392, .465, .077, .09)], 'tie': [(.27, .309, .003, .031), (.193, .313, .033, .058)], 'slacks': [(-.001, .148, .278, .501), (.352, .501, .278, .501)], 'handsfine': [(.006, .111, .006, .072), (.389, .495, .006, .072)]}); [bpy.data.objects.remove(x, do_unlink=True) for x in list(bpy.data.objects) if x not in (him, R) and x.name not in KEEP]
    C = Cloth(); say('coat', {k: len(v[2]) for k, v in S3.items()})
    for k in ('coat', 'fur'):
        for p in S3[k][0]:   # longer, and it falls a little wider
            if p.z < .95 and abs(p.x) < .40: q = (.95 - p.z) / .33; p.z = .95 - (.95 - p.z) * 1.28; p.x *= 1 + .05 * q; p.y = .01 + (p.y - .01) * (1 + .06 * q)
            clear(p, .022, .45)
    P, W, F, U = S3['slacks']; ok = [i for i, f in enumerate(F) if all(P[k].z < 1.02 for k in f)]; S3['slacks'] = (P, W, [F[i] for i in ok], [U[i] for i in ok])
    for i in {i for f in S3['slacks'][2] for i in f}: P[i].z += .030 * (1 - sm(.04, .30, P[i].z))   # they end over the laces, not over the heel
    P, W, F, U = S3['fur']; N = normals(P, F); T0 = BVHTree.FromPolygons(S3['coat'][0], S3['coat'][2])
    for i, p in enumerate(P): d = Vector((p.x * .6, p.y - .02, .35 if p.z > 1.44 else .05)).normalized(); n = N[i] if N[i].dot(d) > 0 else -N[i]; p += n * (.006 + .004 * noise.noise(p * 40))
    for k, m in (('slacks', 'slacks'), ('coat', 'coat'), ('fur', 'fur'), ('dress', 'dress'), ('tie', 'tie'), ('handsfine', 'handsfine')): C.add(*S3[k], m)
    N = normals(P, F); V, Wv, Fc = [], [], []; area = []   # hairs: thin blades, lying down and outwards as a pelt does
    for f in F:
        for t in range(1, len(f) - 1): a, b, c_ = P[f[0]], P[f[t]], P[f[t + 1]]; area.append(((b - a).cross(c_ - a).length / 2, f[0], f[t], f[t + 1]))
    total = sum(x[0] for x in area); say('fur over', round(total * 1e4), 'cm2')
    for s_, i, j, k in area:
        for _ in range(int(s_ / total * 15000 + random.random())):
            a, b = random.random(), random.random(); a, b = (1 - a, 1 - b) if a + b > 1 else (a, b); q = P[i] * (1 - a - b) + P[j] * a + P[k] * b; n = (N[i] * (1 - a - b) + N[j] * a + N[k] * b).normalized(); d = Vector((q.x * .6, q.y - .02, .35 if q.z > 1.44 else .05)).normalized(); n = n if n.dot(d) > 0 else -n
            down = Vector((0, 0, -1)) - n * n.z * -1; down = down.normalized() if down.length > .05 else n.orthogonal().normalized(); way = (n * .62 + down * (.55 + .3 * noise.noise(q * 30)) + Vector((random.gauss(0, .22), random.gauss(0, .22), random.gauss(0, .22)))).normalized(); L = random.uniform(.010, .019); s = way.cross(n).normalized() * random.uniform(.0007, .0012); m = q + way * L * .55; e = q + way * L - n * L * .18; z = len(V); V += [q - s - n * .001, q + s - n * .001, m + s * .7, m - s * .7, e]; w = near(P, W, q, 2); Wv += [w] * 5; Fc += [[z, z + 1, z + 2, z + 3], [z + 3, z + 2, z + 4]]
    C.add(V, Wv, Fc, [[Vector((0, 0))] * len(f) for f in Fc], 'fur'); T = BVHTree.FromPolygons(S3['coat'][0], S3['coat'][2])
    return C
KEEP = set()
def put(C, name):
    m = bpy.data.meshes.new(name); m.from_pydata(C.P, [], C.F); o = bpy.data.objects.new(name, m); scene.collection.objects.link(o); order = list(dict.fromkeys(C.M)); [m.materials.append(bpy.data.materials.get(k) or bpy.data.materials.new(k)) for k in order]; m.polygons.foreach_set('material_index', [order.index(k) for k in C.M]); m.polygons.foreach_set('use_smooth', [True] * len(C.F)); l = m.uv_layers.new(name='uv'); j = 0
    for u, k in zip(C.U, C.M):
        for q in u: l.data[j].uv = q * .5 if k == 'handsfine' else q; j += 1
    for i, w in enumerate(C.W):
        for n, x in w.items(): (o.vertex_groups.get(n) or o.vertex_groups.new(name=n)).add([i], x, 'REPLACE')
    b = bmesh.new(); b.from_mesh(m); C_ = b.faces.layers.int.get('x'); own = [f for f in b.faces if order[f.material_index] in ('linen', 'braces', 'button', 'horn')]
    for f in own:   # what was made here looks outwards
        d = f.calc_center_median(); d = Vector((d.x * .4, d.y - .01, .25 if d.z > 1.44 else 0)); f.normal.dot(d) < 0 and order[f.material_index] in ('braces',) and f.normal_flip()
    b.to_mesh(m); b.free(); o.parent = R; o.matrix_parent_inverse = R.matrix_world.inverted(); md = o.modifiers.new('bones', 'ARMATURE'); md.object = R; KEEP.add(name); say(name, len(m.vertices), 'points', len(m.polygons), 'faces', order); return o
def write(o, name): bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); R.select_set(True); bpy.context.view_layer.objects.active = R; R.data.pose_position = 'POSE'; bpy.ops.export_scene.fbx(filepath=f'{OUT}/{name}.fbx', use_selection=True, add_leaf_bones=False, bake_anim=False, mesh_smooth_type='FACE', use_mesh_modifiers=False, object_types={'ARMATURE', 'MESH'}, use_tspace=False); R.data.pose_position = 'REST'
for k in ('hands', 'cuff', 'legs'):   # went with the arms
    i = next((i for i, m in enumerate(g.materials) if m.name.split('.')[0] == k), None)
    if i is not None: him.active_material_index = i; bpy.context.view_layer.objects.active = him; bpy.ops.object.material_slot_remove()
KEEP.add(him.name); him.name = him.data.name = 'orderly'; KEEP.add('orderly'); write(him, 'orderly')
def part(C, k):   # one cloth by itself, for paint.py
    fs = [i for i, m in enumerate(C.M) if m == k]; ids = sorted({v for i in fs for v in C.F[i]}); at = {v: i for i, v in enumerate(ids)}; m = bpy.data.meshes.new(k + '_part'); m.from_pydata([C.P[v] for v in ids], [], [[at[v] for v in C.F[i]] for i in fs]); o = bpy.data.objects.new(k + '_part', m); scene.collection.objects.link(o); l = m.uv_layers.new(name='UVMap'); j = 0; m.materials.append(bpy.data.materials.new(k + '_paint')); m.polygons.foreach_set('use_smooth', [True] * len(fs)); KEEP.add(o.name)
    for i in fs:
        for q in C.U[i]: l.data[j].uv = q; j += 1
for n, C, ks in (('top_bare', dressed(False), ('shirt', 'arms')), ('top_boots', vest(dressed(True)), ('vest',)), ('top_shoes', coat(), ('coat', 'slacks'))): write(put(C, n), n); [part(C, k) for k in ks]
bpy.ops.wm.save_as_mainfile(filepath=f'{OUT}/tops.blend')
