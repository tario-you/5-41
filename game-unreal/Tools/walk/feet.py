# feet.py OUTDIR HUMAN.fbx : the orderly without his lower legs, and three pairs of them on the same bones: bare, worn boots with a hole, fine shoes.
# /opt/homebrew/bin/blender -b --factory-startup -t 2 -P Tools/walk/feet.py -- OUTDIR HUMAN.fbx     (HUMAN.fbx: Unreal's own human body, from body.py)
import bpy, bmesh, sys, os, math, numpy as np
from mathutils import Vector, Matrix, noise
from mathutils.bvhtree import BVHTree
A = sys.argv[sys.argv.index('--') + 1:]; OUT, HUMAN = A[0], A[1]; ART = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../Art/people/'); HEM = .335; os.makedirs(OUT, exist_ok=True); say = lambda *a: print('FEET', *a)
def clean(): bpy.ops.wm.read_factory_settings(use_empty=True)
def body(f):   # his mesh in the room's measure, and his bones standing
    old = set(bpy.data.objects); bpy.ops.import_scene.fbx(filepath=f, use_anim=False); new = [o for o in bpy.data.objects if o not in old]; R = next(o for o in new if o.type == 'ARMATURE'); R.data.pose_position = 'REST'; bpy.context.view_layer.update(); return R, next(o for o in new if o.type == 'MESH')
def pick(o): bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o
def bone(R, n): return R.matrix_world @ next(b for b in R.data.bones if b.name.replace('_', ' ').replace('-', ' ') == n.replace('_', ' ')).head_local
def grid(o, keep):   # points and weights of the part of a mesh that is kept, in the room
    M = o.matrix_world; names = {g.index: g.name for g in o.vertex_groups}; P = [M @ v.co for v in o.data.vertices]; W = [{names[g.group]: g.weight for g in v.groups if g.weight > 1e-4} for v in o.data.vertices]; use = [keep(p) for p in P]; F = [f for f in o.data.polygons if all(use[i] for i in f.vertices)]; ids = sorted({i for f in F for i in f.vertices}); at = {j: k for k, j in enumerate(ids)}; uv = o.data.uv_layers.active
    return [P[i] for i in ids], [W[i] for i in ids], [[at[i] for i in f.vertices] for f in F], [[uv.data[l].uv.copy() for l in f.loop_indices] for f in F] if uv else None
def make(name, P, W, F, UV=None, mat=None):
    m = bpy.data.meshes.new(name); m.from_pydata(P, [], F); o = bpy.data.objects.new(name, m); bpy.context.scene.collection.objects.link(o); m.polygons.foreach_set('use_smooth', [True] * len(F))
    for i, w in enumerate(W):
        for n, x in w.items(): (o.vertex_groups.get(n) or o.vertex_groups.new(name=n)).add([i], x, 'REPLACE')
    if UV:
        l = m.uv_layers.new(name='UVMap'); k = 0
        for f in UV:
            for q in f: l.data[k].uv = q; k += 1
    m.materials.append(bpy.data.materials.get(mat or name) or bpy.data.materials.new(mat or name)); return o
sm = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(min(1, max(0, (x - a) / (b - a))))
clean(); R, him = body(ART + 'cook_Gardener_Male_01.fbx'); J = {(s, k): bone(R, f'Bip01 {s} {n}') for s in 'LR' for k, n in (('knee', 'Calf'), ('ankle', 'Foot'), ('toe', 'Toe0'))}; bn = {k: next(b.name for b in R.data.bones if b.name.replace('_', ' ').replace('-', ' ') == k) for k in [f'Bip01 {s} {n}' for s in 'LR' for n in ('Calf', 'Foot', 'Toe0', 'Thigh')]}
# ---- him, cut off under the hem; and how wide the hem is, for what stands in it
P, W, F, UV = grid(him, lambda p: p.z < .55 and abs(p.x) < .3); hem = {s: [p for p in P if HEM - .01 < p.z < HEM + .045 and (p.x > 0) == (s == 'L')] for s in 'LR'}; say('hem', {s: (len(h), round(min(p.x for p in h), 3), round(max(p.x for p in h), 3), round(min(p.y for p in h), 3), round(max(p.y for p in h), 3)) for s, h in hem.items()})
pick(him); b = bmesh.new(); b.from_mesh(him.data); M = him.matrix_world; gone = [v for v in b.verts if (M @ v.co).z < HEM and abs((M @ v.co).x) < .3]; bmesh.ops.delete(b, geom=gone, context='VERTS'); b.to_mesh(him.data); b.free(); say('cut away', len(gone), 'points')
def export(objs, name):
    him.name = 'orderly'; him.data.name = 'orderly'
    if objs != [him]:   # one body of feet out of copies of its parts, so that Unreal gets one thing with one name; the parts stay for paint.py
        cp = []
        for o in objs: c = o.copy(); c.data = o.data.copy(); bpy.context.scene.collection.objects.link(c); c.data.uv_layers or c.data.uv_layers.new(name='UVMap'); cp.append(c)
        bpy.ops.object.select_all(action='DESELECT'); [c.select_set(True) for c in cp]; bpy.context.view_layer.objects.active = cp[0]; len(cp) > 1 and bpy.ops.object.join(); one = bpy.context.view_layer.objects.active; [setattr(o, 'name', o.name + '_part') for o in bpy.data.objects if o.name == name and o is not one]; one.name = name; one.data.name = name; objs = [one]
    bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in objs + [R]]; bpy.context.view_layer.objects.active = R
    for o in objs:
        if o is not him: o.parent = R; o.matrix_parent_inverse = R.matrix_world.inverted(); md = o.modifiers.new('bones', 'ARMATURE'); md.object = R
    R.data.pose_position = 'POSE'; bpy.ops.export_scene.fbx(filepath=f'{OUT}/{name}.fbx', use_selection=True, add_leaf_bones=False, bake_anim=False, mesh_smooth_type='FACE', use_mesh_modifiers=False, object_types={'ARMATURE', 'MESH'}, use_tspace=False); R.data.pose_position = 'REST'; say(name, sum(len(o.data.vertices) for o in objs), 'points,', sum(len(o.data.polygons) for o in objs), 'faces')
    if objs != [him]: bpy.data.objects.remove(objs[0], do_unlink=True)
export([him], 'orderly')
# ---- the bare foot: a real one, put on his ankle and on the floor
H, human = body(HUMAN); hj = {(s, k): bone(H, n + ('_l' if s == 'L' else '_r')) for s in 'LR' for k, n in (('knee', 'calf'), ('ankle', 'foot'), ('toe', 'ball'))}; HP, HW, HF, HUV = grid(human, lambda p: p.z < .46 and abs(p.x) < .35); side = [('L' if p.x > 0 else 'R') for p in HP]; LEN = {}
bare = []; tilt = {}; fit = 1.14   # hers is 22.6 cm long; a man's foot is 26
for s in 'LR':
    foot = [p for p, q in zip(HP, side) if q == s and p.z < .05]; a = hj[(s, 'toe')] - hj[(s, 'ankle')]; b_ = J[(s, 'toe')] - J[(s, 'ankle')]; turn = math.atan2(b_.y, b_.x) - math.atan2(a.y, a.x); tilt[s] = turn * .8; LEN[s] = (min(p.y for p in foot), max(p.y for p in foot)); say(s, 'foot', round((LEN[s][1] - LEN[s][0]) * 100, 1), 'cm long, turned out by another', round(math.degrees(abs(tilt[s])), 1))
low = min(p.z for p in HP)
for p, s in zip(HP, side):
    h = hj[(s, 'ankle')]; q = Matrix.Rotation(tilt[s], 3, 'Z') @ Vector((p.x - h.x, p.y - h.y, 0)) * fit; an, kn = J[(s, 'ankle')], J[(s, 'knee')]; hk = hj[(s, 'knee')]; ax_h = Matrix.Rotation(tilt[s], 3, 'Z') @ Vector((hk.x - h.x, hk.y - h.y, 0)) * fit; up = max(0, (p.z - h.z) / (hk.z - h.z)); hz = (h.z - low) * fit; z = (p.z - low) * fit if p.z < h.z else hz + (p.z - h.z) * (kn.z - hz) / (hk.z - h.z)
    ring = hem[s]; c = Vector(((min(x.x for x in ring) + max(x.x for x in ring)) / 2, (min(x.y for x in ring) + max(x.y for x in ring)) / 2, 0)); hr = min(max(x.x for x in ring) - min(x.x for x in ring), max(x.y for x in ring) - min(x.y for x in ring)) / 2 - .014; q -= ax_h * up; axis = Vector((an.x, an.y + .012, 0)).lerp(Vector((kn.x, kn.y, 0)), up); thin = 1 - .06 * sm(.20, .40, z); v = Vector((axis.x + q.x * thin, axis.y + q.y * thin, 0)); k = sm(.20, .33, z); v = v + (c - axis - Vector((0, .006, 0))) * k; d = v - c; r_ = d.length; v = v.lerp(c + d * (min(r_, hr * (1 - .38 * sm(.35, .45, z))) / max(r_, 1e-6)), k); bare.append(Vector((v.x, v.y, z)))
def ours(w, s):
    o = {}
    for n, x in w.items(): k = 'Toe0' if ('toe' in n or n.startswith('ball')) else 'Foot' if n.startswith(('foot', 'ankle')) else 'Calf'; o[bn[f'Bip01 {s} {k}']] = o.get(bn[f'Bip01 {s} {k}'], 0) + x
    t = sum(o.values()) or 1; return {k: x / t for k, x in o.items()} or {bn[f'Bip01 {s} Calf']: 1}
BW = [ours(w, s) for w, s in zip(HW, side)]; gx = lambda f: [Vector(((q.x), q.y)) for q in f]
us = [q for f in HUV for q in f]; u0, u1, v0, v1 = min(q.x for q in us), max(q.x for q in us), min(q.y for q in us), max(q.y for q in us); BUV = [[Vector(((q.x - u0) / (u1 - u0), (q.y - v0) / (v1 - v0))) for q in f] for f in HUV]; say('its skin lies in', [round(x, 3) for x in (u0, u1, v0, v1)], 'of the whole body\'s picture')
o = make('feet_bare', bare, BW, HF, BUV); say('bare sole at', round(min(p.z for p in bare) * 100, 2), 'cm; box', [round(f(getattr(p, a) for p in bare if p.x > 0) * 100, 1) for a in 'xyz' for f in (min, max)]); export([o], 'feet_bare'); bareT = BVHTree.FromPolygons(bare, HF)
bpy.data.objects.remove(H, do_unlink=True)
# ---- boots and shoes: the soldier's boot, finer, with a sole, a heel and laces of its own
R2, sol = body(ART + 'soldier_Military_Male_04.fbx'); SP, SW, SF, SUV = grid(sol, lambda p: p.z < .24 and abs(p.x) < .3); J2 = {s: bone(R2, f'Bip01 {s} Foot') for s in 'LR'}; SP = [p + (J[('L' if p.x > 0 else 'R', 'ankle')] - J2['L' if p.x > 0 else 'R']) * Vector((1, 1, 0)).x for p in SP] if False else [p + Vector(((J[(q, 'ankle')] - J2[q]).x, (J[(q, 'ankle')] - J2[q]).y, 0)) for p in SP for q in ['L' if p.x > 0 else 'R']]
[bpy.data.objects.remove(o, do_unlink=True) for o in (sol, R2)]; say('boot from the soldier', len(SP), 'points, his ankle was off by', [round((J[(q, 'ankle')] - J2[q]).length * 100, 2) for q in 'LR'], 'cm')
def finer(P, F, W, cut, levels=2):   # one side, cut along `cut` (a point and a normal), welded, rounded; edges of the sole stay edges
    o = make('w', P, W, F); pick(o); b = bmesh.new(); b.from_mesh(o.data); bmesh.ops.remove_doubles(b, verts=b.verts, dist=.0008); lay = b.edges.layers.float.get('crease_edge') or b.edges.layers.float.new('crease_edge')
    for e in b.edges:
        z = max(v.co.z for v in e.verts)
        if len(e.link_faces) == 2 and z < .03 and e.calc_face_angle(0) > math.radians(38): e[lay] = .75
    b.to_mesh(o.data); b.free(); m = o.modifiers.new('s', 'SUBSURF'); m.levels = levels; bpy.ops.object.modifier_apply(modifier='s'); b = bmesh.new(); b.from_mesh(o.data); bmesh.ops.bisect_plane(b, geom=b.verts[:] + b.edges[:] + b.faces[:], plane_co=cut[0], plane_no=cut[1], clear_outer=True); b.to_mesh(o.data); b.free(); o.data.update(); return o
def skinof(o, T, n):   # each point goes with the bones of the nearest point of the coarse boot
    kd = __import__('mathutils').kdtree.KDTree(len(T)); [kd.insert(p, i) for i, p in enumerate(T)]; kd.balance(); o.vertex_groups.clear()
    for v in o.data.vertices:
        w = {}; hit = kd.find_n(v.co, 6)
        for _, i, d in hit:
            for k, x in n[i].items(): w[k] = w.get(k, 0) + x / (d + .004)
        t = sum(w.values())
        for k, x in w.items(): (o.vertex_groups.get(k) or o.vertex_groups.new(name=k)).add([v.index], x / t, 'REPLACE')
def tube(P, r, n=7):   # a lace
    V, F = [], []
    for i, p in enumerate(P):
        d = (P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]).normalized(); u = d.cross(Vector((0, 0, 1))).normalized() if abs(d.z) < .95 else Vector((1, 0, 0)); v = d.cross(u); V += [p + (u * math.cos(a) + v * math.sin(a) * .7) * r for a in [2 * math.pi * k / n for k in range(n)]]
        if i: F += [[(i - 1) * n + k, (i - 1) * n + (k + 1) % n, i * n + (k + 1) % n, i * n + k] for k in range(n)]
    return V, F
def shoe(kind):
    fine = kind == 'shoes'; parts = []; WHOLE = {}; HIGH = .0165   # the heel of the black shoes
    for s in 'LR':
        sg = 1 if s == 'L' else -1; ids = [i for i, p in enumerate(SP) if (p.x > 0) == (s == 'L')]; at = {j: k for k, j in enumerate(ids)}; P1 = [SP[i].copy() for i in ids]; W1 = [{k: x for k, x in SW[i].items() if k in bn.values()} or {bn[f'Bip01 {s} Foot']: 1} for i in ids]; F1 = [[at[i] for i in f] for f in SF if all(i in at for i in f)]; an, to = J[(s, 'ankle')], J[(s, 'toe')]; fw = Vector((to.x - an.x, to.y - an.y, 0)).normalized(); rt = Vector((-fw.y, fw.x, 0))   # along the foot, and across it
        if fine:
            for p in P1:
                q = p - an; u, v = q.dot(fw), q.dot(rt); k = sm(.06, .21, u); v *= 1 - .07 - .16 * k; u *= 1 + .045 * k; z = p.z * (1 - .10 * k); p.x, p.y, p.z = an.x + fw.x * u + rt.x * v, an.y + fw.y * u + rt.y * v, z
        cut = (Vector((an.x, an.y, .087)), (Vector((0, 0, 1)) - fw * .42).normalized()) if fine else (Vector((an.x, an.y, .150)), (Vector((0, 0, 1)) + fw * .10).normalized()); o = finer(P1, F1, W1, cut); V = o.data.vertices
        for v in V:   # it lies along the foot; then the wear: dents, and folds where it bends
            q = v.co - an; u, w_ = q.dot(fw), q.dot(rt); z = v.co.z; nr = v.normal; h = bareT.find_nearest(v.co)
            if h[0]: v.co = v.co.lerp(h[0] + h[1] * (.0046 if fine else .0075), sm(.026, .060, z) * (.93 if fine else .45) * (1 - (.75 if fine else .9) * sm(.10, .17, u)))
            if not fine: fold = math.exp(-((u - .115) / .030) ** 2) * sm(.025, .05, z); v.co += nr * (.0016 * math.sin(u * 420 + 2.4 * noise.noise(v.co * 40)) * fold + .0022 * noise.noise(v.co * 28 + Vector((s == 'L', 3, 1))) * sm(.024, .055, z) - .003 * math.exp(-((z - .115) / .02) ** 2) * (1 if noise.noise(v.co * 18) > 0 else .3))
            else: v.co += nr * .0005 * math.sin(u * 300) * math.exp(-((u - .118) / .016) ** 2) * sm(.03, .05, z)
            if z < .006: v.co.z = max(v.co.z, .0035)
        nb = {}   # its upper edge, evened out
        for e in o.data.edges: a_, b_ = e.vertices; nb.setdefault(a_, []).append(b_); nb.setdefault(b_, []).append(a_)
        use = {}
        for f in o.data.polygons:
            for ek in f.edge_keys: use[ek] = use.get(ek, 0) + 1
        rim = {}
        for (a_, b_), k in use.items():
            if k == 1: rim.setdefault(a_, []).append(b_); rim.setdefault(b_, []).append(a_)
        for _ in range(14):
            new = {i: V[i].co * .4 + (V[j[0]].co + V[j[1]].co) * .3 for i, j in rim.items() if len(j) == 2}
            for i, c_ in new.items(): V[i].co = c_
            near = {j for i in rim for j in nb[i] if j not in rim}
            for i in near: V[i].co = V[i].co * .5 + sum((V[j].co for j in nb[i]), Vector()) / len(nb[i]) * .5
        if not fine:   # nothing stands off the shaft at its upper edge
            ax_ = [v.co for v in V if .112 < v.co.z < .130]; m_ = sum(ax_, Vector()) / len(ax_); far = {}
            for c_ in ax_: k = round(math.atan2(c_.y - m_.y, c_.x - m_.x) * 6); far[k] = max(far.get(k, 0), math.hypot(c_.x - m_.x, c_.y - m_.y))
            for v in V:
                if v.co.z > .126: d_ = Vector((v.co.x - m_.x, v.co.y - m_.y, 0)); lim = far.get(round(math.atan2(d_.y, d_.x) * 6), max(far.values())) * 1.03; v.co -= d_ * max(0, 1 - lim / max(d_.length, 1e-6))
        if not fine:   # the toe cap stands as high as a stiffened one does; the bought shoe slopes to its tip like an empty one
            CAP = [(0, .050), (.010, .060), (.020, .0665), (.035, .070), (.050, .069), (.060, .066), (.068, .068), (.085, .072), (.10, .072)]; tip = max((v.co - an).dot(fw) for v in V); top_ = {}
            for v in V: k = int((tip - (v.co - an).dot(fw)) / .006); top_[k] = max(top_.get(k, 0), v.co.z)
            top_ = {k: sum(top_.get(k + d, x) for d in (-1, 0, 1)) / 3 for k, x in top_.items()}
            for v in V:
                b_ = tip - (v.co - an).dot(fw)
                if b_ < .10 and v.co.z > .010: k = b_ / .006 - .5; i = max(0, int(math.floor(k))); have = top_[i] + (top_.get(i + 1, top_[i]) - top_[i]) * min(1, max(0, k - i)); j = max(q for q in range(len(CAP) - 1) if CAP[q][0] <= max(b_, 0)); want = CAP[j][1] + (CAP[j + 1][1] - CAP[j][1]) * (b_ - CAP[j][0]) / (CAP[j + 1][0] - CAP[j][0]); v.co.z = .010 + (v.co.z - .010) * (1 + (max(1, (want - .010) / (have - .010)) - 1) * (1 - sm(.075, .10, b_)))
        o.data.update(); T = BVHTree.FromPolygons([v.co.copy() for v in V], [list(f.vertices) for f in o.data.polygons])
        if not fine:   # the holes: the right boot is open at the front, the big toe and the next one look out; the left one by the big toe on the inside and by the little toes on the outside, so that one is seen from either side
            spots = [(.160, .038 * sg, .029, .0180), (.174, -.027 * sg, .030, .0175)] if s == 'L' else []; WHOLE[s] = ([v.co.copy() for v in V], [list(f.vertices) for f in o.data.polygons]); b = bmesh.new(); b.from_mesh(o.data); dead = []
            for u, w_, z, r in spots:
                c = an + fw * u + rt * w_; c.z = z; h = T.find_nearest(c); c = h[0]
                dead += [f for f in b.faces if (f.calc_center_median() - c).length * (1 + .55 * noise.noise(f.calc_center_median() * 170)) < r]
            if s == 'R':
                for f in b.faces:
                    c = f.calc_center_median(); u, w_ = (c - an).dot(fw), (c - an).dot(rt) * sg; edge = tip - .043 + 1.25 * max(0, w_ - .009) + .8 * max(0, -.030 - w_) + .011 * noise.noise(c * 95) + .006 * noise.noise(c * 240) + .75 * max(0, c.z - .043)
                    if u > edge and c.z > .0125: dead.append(f)
            bmesh.ops.delete(b, geom=list(set(dead)), context='FACES'); b.to_mesh(o.data); b.free()
        skinof(o, P1, W1); pick(o); m = o.modifiers.new('t', 'SOLIDIFY'); m.thickness = .0022; m.offset = -1; m.use_rim = True; bpy.ops.object.modifier_apply(modifier='t'); parts.append(o)
        hull = [p_ for p_ in (v.co - an for v in o.data.vertices) if p_.z + an.z < .017]; pts = [(p_.dot(fw), p_.dot(rt)) for p_ in hull]; mu = (min(x for x, _ in pts) + max(x for x, _ in pts)) / 2; out_ = []; tall, lip = (.0075, .0016) if fine else (.0085, .0006)
        for k in range(96):   # its outline from above, a little wider than the leather
            a_ = 2 * math.pi * k / 96; d = (math.cos(a_), math.sin(a_)); r_ = max((x - mu) * d[0] + y * d[1] for x, y in pts); out_.append((a_, r_))
        ring = []
        for k in range(96):   # the hull again, out of how far it reaches each way
            a_, r_ = out_[k]; dr = (out_[(k + 1) % 96][1] - out_[k - 1][1]) / (2 * 2 * math.pi / 96); x = mu + r_ * math.cos(a_) - dr * math.sin(a_); y = r_ * math.sin(a_) + dr * math.cos(a_); waist = math.exp(-((x - .035) / .032) ** 2); y *= 1 - (.16 if y * sg < 0 else .07) * waist; c0 = Vector((x - mu, y, 0)); c0 *= 1 + lip / max(c0.length, .01); ring.append((mu + c0.x, c0.y))
        heel = .016 if fine else .030; Vs, Fs = [], []
        def slab(R_, z0, z1, spring):
            b0 = len(Vs); n_ = len(R_)
            for zz in (z1, z1, z0, z0):
                for x, y in R_: Vs.append(an * 1 + fw * x + rt * y - Vector((0, 0, an.z)) + Vector((0, 0, zz + spring(x))))
            Fs.extend([[b0 + n_ * j + k, b0 + n_ * j + (k + 1) % n_, b0 + n_ * (j + 1) + (k + 1) % n_, b0 + n_ * (j + 1) + k] for j in (1,) for k in range(n_)]); Fs.append([b0 + k for k in range(n_)]); Fs.append([b0 + n_ * 3 + k for k in reversed(range(n_))])
        toe_up = lambda x: .010 * sm(.13, .215, x) ** 2; arch = lambda x: HIGH * (1 - sm(.018, .094, x)) if fine else .0075 * sm(heel - .004, heel + .001, x) * (1 - sm(.055, .095, x))   # hollow between heel and ball
        for v in o.data.vertices:
            u = (v.co - an).dot(fw); v.co.z += (toe_up(u) + (.0050 + HIGH * (1 - sm(.018, .094, u)) if fine else .006)) * (1 - sm(.0, .075 if fine else .06, v.co.z - .01))
        spring = lambda x: toe_up(x) + arch(x)
        if not fine:   # the leather as it was before the holes, for the toes to press against
            for c_ in WHOLE[s][0]: c_.z += (toe_up((c_ - an).dot(fw)) + .006) * (1 - sm(.0, .06, c_.z - .01))
            WHOLE[s] = BVHTree.FromPolygons(*WHOLE[s])
        if fine:   # the sole keeps close under the leather all the way to the toe
            low_ = {}
            for v in o.data.vertices: k = round((v.co - an).dot(fw) / .006); low_[k] = min(low_.get(k, 9), v.co.z)
            ks = sorted(k for k in low_ if low_[k] < .05); ball = min(low_[k] for k in ks if k * .006 > .06); under = {k: max(low_[j] for j in ks if abs(j - k) <= 1) for k in ks}; under = {k: sum(under[j] for j in ks if abs(j - k) <= 2) / sum(1 for j in ks if abs(j - k) <= 2) for k in ks}
            def spring(x): f = min(max(x / .006, ks[0]), ks[-1]); i = int(math.floor(f)); a_, b_ = under.get(i, under[ks[0]]), under.get(i + 1, under[ks[-1]]); return max(0, (a_ + (b_ - a_) * (f - i) - ball) * sm(.012, .030, x) + arch(x) * (1 - sm(.012, .030, x)))
            for v in o.data.vertices: v.co.z += tall - .0030 - ball
        slab(ring, 0, tall, spring); hy = [max((y for x, y in ring if abs(x - heel) < .008 and y * q > 0), key=abs, default=.03 * q) for q in (1, -1)]; back = [(x, y) if x <= heel else (heel, max(hy[1], min(hy[0], y))) for x, y in ring]; mid_ = (min(x for x, _ in back) + heel) / 2; slab([(mid_ + (x - mid_) * .95, y * .94) for x, y in back], 0, HIGH + .002, lambda x: 0) if fine else slab(back, 0, tall + .0065, lambda x: 0)
        so = make('wsole', Vs, [{}] * len(Vs), Fs); so.data.polygons.foreach_set('use_smooth', [False] * len(Fs)); skinof(so, P1, W1); parts.append(so)
        T = BVHTree.FromPolygons([v.co.copy() for v in o.data.vertices], [list(f.vertices) for f in o.data.polygons]) if fine else T; rows = 5 if fine else 6; eye = []   # eyelets and laces
        for k in range(rows):
            u = (.100 - .0125 * k) if fine else (.098 - .0135 * k); zz = .4; g = .0115 + .0008 * k if fine else .013
            for w_ in (-g, g): h = T.ray_cast(an + fw * u + rt * w_ + Vector((0, 0, zz)), Vector((0, 0, -1))); eye.append((h[0], h[1]) if h[0] and h[1].z > .3 and h[0].z > .03 else None)
        L_ = []
        for k in range(rows):
            a, c = eye[2 * k], eye[2 * k + 1]
            if not a or not c: continue
            def run(x, y, lift):
                pts = [];
                for i in range(9): f = i / 8; p = x[0].lerp(y[0], f); h = T.ray_cast(p + Vector((0, 0, .05)), Vector((0, 0, -1))) if fine else T.find_nearest(p); pts.append((h[0] if h[0] else p) + h[1] * (.0013 + lift * math.sin(math.pi * f)))
                return pts
            if fine or k == 0: L_.append(run(a, c, .0016 if fine else .0006))
            if not fine and k + 1 < rows and eye[2 * k + 2] and eye[2 * k + 3]: L_ += [run(a, eye[2 * k + 3], .0010), run(c, eye[2 * k + 2], .0024)]
        good = [k for k in range(rows) if eye[2 * k] and eye[2 * k + 1]]; top = eye[2 * good[-1]:2 * good[-1] + 2] if good else [None]
        if all(top):   # the bow: two loops and two ends, hanging
            m0 = (top[0][0] + top[1][0]) / 2 + (top[0][1] + top[1][1]) * .0015
            for sgn in (-1, 1):
                for loop in (True, False): r_ = (.027 if loop else .031) if fine else (.020 if loop else .028); pts = []; [pts.append(m0 + rt * sgn * (r_ * math.sin(math.pi * i / 10 * (1 if loop else .5))) + fw * (.010 * (i / 10) if loop else .018 * i / 10) + Vector((0, 0, .003 * math.sin(math.pi * i / 10)))) for i in range(11)]; pts = [(lambda h, p: h[0] + h[1] * max(.0014, min(.004, (p - h[0]).length)))((lambda q: q if fine and q[0] and q[1].z > .25 else T.find_nearest(p))(T.ray_cast(p + Vector((0, 0, .05)), Vector((0, 0, -1)))), p) for p in pts]; L_.append(pts)
        VV, FF = [], []
        for l in L_: v, f = tube(l, .0018 if fine else .0014); FF += [[i + len(VV) for i in q] for q in f]; VV += v
        if VV: o = make('lace', VV, [{}] * len(VV), FF); skinof(o, P1, W1); parts.append(o)
    # the foot in it: bare in the boots, a stocking in the shoes; nothing of it comes through the leather
    S_ = [BVHTree.FromPolygons([v.co.copy() for v in o.data.vertices], [list(f.vertices) for f in o.data.polygons]) for o in parts if not o.name.startswith(('lace', 'wsole'))]; nor = make('n', bare, [{}] * len(bare), HF); N_ = [v.normal.copy() for v in nor.data.vertices]; bpy.data.objects.remove(nor, do_unlink=True); leg = []; cx = {}
    for i, p in enumerate(bare):
        s = side[i]; an = J[(s, 'ankle')]; fw = Vector((J[(s, 'toe')].x - an.x, J[(s, 'toe')].y - an.y, 0)).normalized(); q = p.copy() + (N_[i] * .0018 if fine else Vector((0, 0, 0))); t = .094 if fine else .165
        if not fine and s == 'R' and p.y < -.112 and abs(p.x) < .1505:   # the big toe that looks out: turned a little outwards and down, so that its nail is seen from the side
            r_ = sm(.112, .140, -p.y) * (1 - sm(.1470, .1505, abs(p.x))); c_ = Vector((-.1345, -.135, .017)); e = q - c_; o_ = Vector((fw.y, -fw.x, 0)); f_, w_, z_ = e.dot(fw), e.dot(o_), e.z; h_ = math.radians(42) * r_; w_, z_ = w_ * math.cos(h_) + z_ * math.sin(h_), z_ * math.cos(h_) - w_ * math.sin(h_); h_ = math.radians(17) * r_; f_, z_ = f_ * math.cos(h_) + z_ * math.sin(h_), z_ * math.cos(h_) - f_ * math.sin(h_); q = c_ + fw * f_ + o_ * w_ + Vector((0, 0, z_ + .003 * r_))
        if p.z < t: d = q - an; k = 1 - sm(t - .05, t, p.z); q = q + fw * (d.dot(fw) * k * (-.045 if fine or d.dot(fw) < 0 else .068 if s == 'R' else .08)) + Vector((0, 0, (.008 if fine else .011) * k)); rs = Vector((-fw.y, fw.x, 0)) * (1 if s == 'L' else -1); out = not fine and s == 'R' and (q - an).dot(fw) > tip - .062 and (q - an).dot(rs) < .012; q.z += toe_up((q - an).dot(fw)) * k * (.55 if s == 'R' else 1) if not fine else 0; mid = Vector((an.x, an.y, 0)) + fw * min(max((q - an).dot(fw), -.03), .15); mid.z = max(.02, min(q.z, .16)); way = q - mid; h = S_[0 if s == 'L' else 1].ray_cast(mid, way.normalized()) if way.length > 1e-5 and not out else (None,); w0 = (WHOLE[s].ray_cast(mid, way.normalized())[0] if way.length > 1e-5 else None) if not fine and not h[0] and s == 'L' else None; q = mid + way.normalized() * min(way.length, max(.002, (h[0] - mid).length - .0042)) if h[0] else mid + way.normalized() * min(way.length, (w0 - mid).length - .0012) if w0 else q   # in a hole: as far as the leather went; the two toes that look out at the front keep their own shape
        leg.append(q)
    keep = [i for i, f in enumerate(HF) if not fine or min(leg[v].z for v in f) < .165]; L2 = make('sock' if fine else 'feet_bare', leg, BW, [HF[i] for i in keep], [BUV[i] for i in keep] if BUV and len(BUV) == len(HF) else BUV); parts.append(L2)   # with the shoes he wears long trousers: no stocking above the ankle
    for o in parts:
        if o.name.startswith('wsole'): o.name = 'sole'; o.data.materials.clear(); o.data.materials.append(bpy.data.materials.get('sole_' + kind) or bpy.data.materials.new('sole_' + kind)); continue
        if o.name.startswith('w'): o.name = 'leather'; o.data.materials.clear(); o.data.materials.append(bpy.data.materials.get('feet_' + kind) or bpy.data.materials.new('feet_' + kind))
        if o.name.startswith('lace'): o.data.materials.clear(); o.data.materials.append(bpy.data.materials.get('lace_' + kind) or bpy.data.materials.new('lace_' + kind))
        if o.name.startswith('sock'): o.data.materials.clear(); o.data.materials.append(bpy.data.materials.get('sock') or bpy.data.materials.new('sock'))
    bpy.ops.object.select_all(action='DESELECT'); lt = [o for o in parts if o.name.startswith('leather')]; [o.select_set(True) for o in lt]; bpy.context.view_layer.objects.active = lt[0]; bpy.ops.object.join(); o = lt[0]; parts = [o] + [q for q in parts if q not in lt]; pick(o); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=math.radians(60), island_margin=.006); bpy.ops.object.mode_set(mode='OBJECT'); o.data.polygons.foreach_set('use_smooth', [True] * len(o.data.polygons)); say(kind, 'points', [(q.name, len(q.data.vertices)) for q in parts], 'lowest', round(min(v.co.z for v in o.data.vertices) * 100, 2), 'cm'); export(parts, 'feet_' + kind); return parts
boots, shoes = shoe('boots'), shoe('shoes')
bpy.ops.wm.save_as_mainfile(filepath=f'{OUT}/feet.blend')
