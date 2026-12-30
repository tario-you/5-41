# blender -b --factory-startup --python heads.py -- OUT NAME=BASE+DONOR ... : a finished soldier with another man's scanned head, for a crowd nobody takes for one another
# Every body we have has the same bones, the same face shapes and its head in the same quarter of its picture, so a head goes across whole. The eyes land on the soldier's eye bones, the skull stays inside his helmet and the neck inside his collar; what shows of the face is the other man's, untouched
import bpy, bmesh, sys, os, json, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
H = os.path.dirname(os.path.abspath(__file__)); A = H + '/../../Art/people/'; ARG = sys.argv[sys.argv.index('--') + 1:]; OUT = ARG[0].rstrip('/') + '/'; os.makedirs(OUT, exist_ok=True)
plain = lambda n: n.replace('-', '').replace(' ', '').replace('_', '')
def load(n):
    before = set(bpy.data.objects); bpy.ops.import_scene.fbx(filepath=f'{A}{n}.fbx', automatic_bone_orientation=False, ignore_leaf_bones=False, use_anim=False); new = [o for o in bpy.data.objects if o not in before]
    return next(o for o in new if o.type == 'MESH'), next(o for o in new if o.type == 'ARMATURE')
def pts(d, n): a = np.empty(n * 3, np.float32); d.foreach_get('co', a); return a.reshape(-1, 3)
def slot(me, n): q = [m.name.split('.')[0] for m in me.materials]; return q.index(n) if n in q else -1
def eye(ob, arm, s): b = next(b for b in arm.data.bones if plain(b.name).endswith('Bip01' + s + 'Eye')); return np.array(ob.matrix_world.inverted() @ arm.matrix_world @ b.head_local)
def head_faces(ob, V, k):   # the lower right quarter of the picture: head, neck, mouth, eyeballs
    me = ob.data; body = slot(me, 'body'); uv = me.uv_layers[0].data
    return [p.index for p in me.polygons if p.material_index == body and all(uv[l].uv[0] > .5 and uv[l].uv[1] < .5 for l in p.loop_indices) and V[list(p.vertices)][:, 2].min() > 1.33 * k]
def mask(bm, bm_slot, mid, cm):   # everybody on the grey side wore the same gas mask, and nobody has a face behind one. It is carved in one piece with his helmet: that piece comes off, the helmet alone goes on (helmet below)
    seen, off = set(), []
    for f0 in bm.faces:
        if f0.index in seen or bm_slot[f0.material_index][:4] != 'kit_': continue
        part, todo, low = [], [f0], 1e9; seen.add(f0.index)
        while todo:
            f = todo.pop(); part.append(f)
            for v in f.verts:
                low = min(low, v.co.z)
                for g in v.link_faces:
                    if g.index not in seen and bm_slot[g.material_index][:4] == 'kit_': seen.add(g.index); todo.append(g)
        if low > mid[2] - 18 * cm: off += part
    print('  helmet and mask off', len(off)); return off
def helmet(ob, k, head):   # sleep-of-nations/tools/bake-figures.mjs acc_crest
    b = open(H + '/../../../sleep-of-nations/public/assets/fig/acc_crest1.bin', 'rb').read(); n, ni = np.frombuffer(b, np.uint32, 2); o = 8; g = []
    for T, c, l in ((np.float32, 3, n), (np.float32, 2, n), (np.uint32, 1, ni), (np.uint8, 4, n), (np.int8, 4, n)): q = np.frombuffer(b, T, int(c * l), o); o += q.nbytes; g.append(q.reshape(-1, c))
    P, N, I = g[0].astype(np.float32), g[4][:, :3] / 127., g[2].reshape(-1, 3).astype(int); back = lambda q: np.stack([q[..., 0], -q[..., 2], q[..., 1]], -1); sys.path.insert(0, H + '/../../../sleep-of-nations/tools/unreal'); from pack2 import boxuv
    me = ob.data; m = bpy.data.meshes.new('crest'); m.from_pydata((back(P) * k).tolist(), [], I.tolist()); l = m.uv_layers.new(name=me.uv_layers[0].name); l.data.foreach_set('uv', boxuv(P, N, I).reshape(-1).astype(np.float32)); m.materials.append(me.materials[slot(me, 'kit_metal')]); m.polygons.foreach_set('use_smooth', np.ones(len(I), bool)); m.normals_split_custom_set(back(N[I].reshape(-1, 3)).tolist())
    h = bpy.data.objects.new('crest', m); bpy.context.scene.collection.objects.link(h); h.matrix_world = ob.matrix_world.copy(); h.vertex_groups.new(name=head).add(list(range(len(P))), 1, 'REPLACE'); return h
CAPPED = ('man_Wood_Male_01', 'official_Pilot_Male_01', 'official_Pilot_Male_02', 'official_Security_Male_01')   # these came with a cap on
def islands(me, F):   # the head's faces by the pieces they form in the picture, the face itself first
    uv = me.uv_layers[0].data; par = {}
    def find(q):
        while par.setdefault(q, q) != q: par[q] = par[par[q]]; q = par[q]
        return q
    key = lambda l: (round(uv[l].uv[0], 5), round(uv[l].uv[1], 5)); G = {}
    for f in F: k = [find(key(l)) for l in me.polygons[f].loop_indices]; [par.__setitem__(find(k[0]), find(q)) for q in k[1:]]
    for f in F: G.setdefault(find(key(me.polygons[f].loop_start)), []).append(f)
    return sorted(G.values(), key=len, reverse=True)
for a in ARG[1:]:
    name, rest = a.split('='); base, donor, *how = rest.split('+'); BARE = 'bare' in how;   # bare: his helmet comes off, so his skull stays as it was scanned and the helmet is a thing of its own (helmets/NAME.fbx), which soldiers.py puts beside him
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.context.scene.unit_settings.scale_length = .01
    # ---- the other man's head, as numbers
    do, da = load(donor); dm = do.data; DV = pts(dm.vertices, len(dm.vertices)); k = 100. if np.ptp(DV, 0).max() > 20 else 1.; cm = k / 100; F = head_faces(do, DV, k); dl, dr = eye(do, da, 'L'), eye(do, da, 'R'); IS = islands(dm, F); at_ = lambda g: DV[[v for f in g for v in dm.polygons[f].vertices]]; balls = [g for g in IS[1:] if np.ptp(at_(g), 0).max() < 4.5 * cm and min(np.linalg.norm((at_(g).min(0) + at_(g).max(0)) / 2 - e) for e in (dl, dr)) < 1.6 * cm]
    if donor in CAPPED: off = [g for g in IS[1:] if g not in balls and at_(g)[:, 2].max() > (dl[2] + 2 * cm)]; F = [f for f in F if f not in {q for g in off for q in g}]; print('cap off', sum(map(len, off)))
    used = sorted({v for f in F for v in dm.polygons[f].vertices}); new = {v: i for i, v in enumerate(used)}
    P0 = DV[used]; faces = [[new[v] for v in dm.polygons[f].vertices] for f in F]; loops = [l for f in F for l in dm.polygons[f].loop_indices]; uvs = np.array([dm.uv_layers[0].data[l].uv[:] for l in loops], np.float32); nor = np.array([dm.corner_normals[l].vector[:] for l in loops], np.float32)
    keys = [(q.name, pts(q.data, len(dm.vertices))[used]) for q in dm.shape_keys.key_blocks] if dm.shape_keys else []; W = [[(do.vertex_groups[g.group].name, g.weight) for g in dm.vertices[v].groups if g.weight > .001] for v in used]
    ball = np.zeros(len(used), int); bf = {f for g in balls for f in g}; du = np.zeros(2)
    if bf:   # everybody's eyes lie in one place of the picture and the surface looks for them there: whoever has his elsewhere gets them moved, and headpics.py moves the painted ones
        lo = np.array([dm.uv_layers[0].data[l].uv[:] for f in bf for l in dm.polygons[f].loop_indices]).min(0); du = np.array([.6040, .0050]) - lo; du = du if np.abs(du).max() > .004 else du * 0; u0 = 0
        for f, idx in zip(F, faces):
            if f in bf: ball[idx] = 1; uvs[u0:u0 + len(idx)] += du
            u0 += len(idx)
    json.dump(dict(eye=du.tolist()), open(f'{OUT}{name}.json', 'w'))
    for i in np.flatnonzero(ball): ball[i] = 1 if np.linalg.norm(P0[i] - dl) < np.linalg.norm(P0[i] - dr) else 2
    if donor in CAPPED:   # and what the cap had covered is closed again, in the colour of the edge
        E = {}; u0 = 0
        for idx in faces:
            for q in range(len(idx)): e = (idx[q], idx[(q + 1) % len(idx)]); E[e] = (u0 + q, u0 + (q + 1) % len(idx))
            u0 += len(idx)
        rim = [(e, l) for e, l in E.items() if (e[1], e[0]) not in E and min(P0[e[0]][2], P0[e[1]][2]) > dl[2] + 2 * cm]; print('closed with', len(rim))
        if rim:
            top = len(P0); R = P0[[e[0] for e, _ in rim]]; peak = np.array([[R[:, 0].mean(), (R[:, 1].min() + R[:, 1].max()) / 2, R[:, 2].max() + 5 * cm]], np.float32); P0 = np.r_[P0, peak]; ball = np.r_[ball, 0]; keys = [(n, np.r_[K, peak]) for n, K in keys]; W.append([(next(g for w in W for g, _ in w if plain(g).endswith('Bip01Head')), 1.0)]); used = used + [-1]
            for (i0, i1), (l0, l1) in rim: faces.append([i1, i0, top]); uvs = np.r_[uvs, uvs[[l1, l0]], [(uvs[l0] + uvs[l1]) / 2]].astype(np.float32); d = (P0[i0] + P0[i1]) / 2 - (peak[0] - [0, 0, 9 * cm]); d = d / np.linalg.norm(d); nor = np.r_[nor, nor[[l1, l0]], [d]].astype(np.float32)
    [bpy.data.objects.remove(o, do_unlink=True) for o in (do, da)]; [bpy.data.materials.remove(q) for q in list(bpy.data.materials)]   # or the soldier's own are called kit_cloth.001 and the engine finds no cloth for him
    # ---- the soldier
    ob, arm = load(base); me = ob.data; V = pts(me.vertices, len(me.vertices)); hf = head_faces(ob, V, k); bl, br = eye(ob, arm, 'L'), eye(ob, arm, 'R'); own = sorted({v for f in hf for v in me.polygons[f].vertices}); loc = {v: i for i, v in enumerate(own)}; VO = V[own]; tree = BVHTree.FromPolygons([Vector(v) for v in VO], [[loc[v] for v in me.polygons[f].vertices] for f in hf])
    mid, dmid = (bl + br) / 2, (dl + dr) / 2; s = float(np.clip(np.linalg.norm(bl - br) / np.linalg.norm(dl - dr), .97, 1.03)); X = (P0 - dmid) * s + mid; at = {1: (bl, (dl - dmid) * s + mid), 2: (br, (dr - dmid) * s + mid)}
    lids = [np.clip(1 - np.linalg.norm(X - at[w][1], axis=1) / (3.2 * cm), 0, 1) ** .5 * (ball == 0) for w in (1, 2)]
    for w in (1, 2): X[ball == w] += at[w][0] - at[w][1]; X += lids[w - 1][:, None] * (at[w][0] - at[w][1])   # an eyeball sits on its bone, and its lids go with it
    if 'thin' in how:   # a thin man: hollow under the cheekbones and at the temples, a narrower jaw, eyes a little deeper. The cheekbones themselves, the brow and the mouth stay where they are, and every shape of the face goes along
        Q = (X - mid) / cm; sd = np.sign(Q[:, 0]); g = lambda ax, az, sx, sz: np.exp(-((np.abs(Q[:, 0]) - ax) / sx) ** 2 - ((Q[:, 2] - az) / sz) ** 2) * (ball == 0); back = 1 if np.median(X[(np.abs(Q[:, 0]) < 1.5) & (np.abs(Q[:, 2]) < 2)][:, 1]) < X[:, 1].mean() else -1
        hollow, temple, bag = g(5.2, -4.6, 1.9, 2.3), g(6.4, 2.0, 1.6, 2.0), g(3.1, -1.9, 1.3, .8); jaw = np.clip((-5.2 - Q[:, 2]) / 3, 0, 1) * np.clip((Q[:, 2] + 13.5) / 3, 0, 1) * (ball == 0); X = X.copy(); X[:, 0] -= sd * cm * (.62 * hollow + .38 * temple) + jaw * .075 * Q[:, 0] * cm; X[:, 1] += back * cm * (.40 * hollow + .16 * bag); print('thin: most', round(float(.62 * hollow.max()), 2), 'cm')
    # skull: no further out than his own was, from above the brow; neck: inside his own neck, below the jaw
    up = VO[VO[:, 2] > mid[2] + 2 * cm]; c = np.array([mid[0], (up[:, 1].min() + up[:, 1].max()) / 2, mid[2] + 2 * cm]); moved = [0, 0]
    def far(o, d):   # the outermost hit
        t, q, o, d = 0., Vector(o), Vector(o), Vector(d)
        for _ in range(12):
            r = tree.ray_cast(q, d)
            if r[0] is None: break
            t = (r[0] - o).length; q = r[0] + d * (.02 * cm)
        return t
    for i in np.flatnonzero(ball == 0):
        z = (X[i, 2] - mid[2]) / cm
        if z > 2.6 and BARE: continue
        if z > 2.6: o, w, m, j = c, np.clip((z - 2.6) / 2.2, 0, 1), .985, 0
        elif z < -11:
            near = VO[np.abs(VO[:, 2] - X[i, 2]) < 1.2 * cm]
            if not len(near): continue
            o, w, m, j = np.array([mid[0], (near[:, 1].min() + near[:, 1].max()) / 2, X[i, 2]]), np.clip((-11 - z) / 2.5, 0, 1), .97, 1
        else: continue
        d = X[i] - o; r = np.linalg.norm(d)
        if r < 1e-6: continue
        t = far(o, d / r)
        if j == 0 and t and r > t * 1.08: w = 1   # that far out is no skull, it is the peak of the cap he used to wear: flat against his forehead, under the helmet
        if t and r > t * m: X[i] = o + d * (1 + w * (t * m / r - 1)); moved[j] += 1
    # the peak of a cap he used to wear reaches lower than that and further forward than any forehead: no further out than a finger before the root of his nose. The face looks along -y
    root = X[(ball == 0) & (np.abs(X[:, 0] - mid[0]) < 1.5 * cm) & (np.abs(X[:, 2] - mid[2] - .8 * cm) < .5 * cm)][:, 1]; fwd = -1 if len(root) and np.median(root) < c[1] else 1; lim = (min(root) if fwd < 0 else max(root)) + fwd * 1.0 * cm if len(root) else None
    if lim is not None and not BARE: out = (ball == 0) & (X[:, 2] > mid[2] + 1.2 * cm) & ((X[:, 1] - lim) * fwd > 0); X[out, 1] = lim; print('peak in', int(out.sum()))
    # ---- his own head and loose hair off, the other one on
    bm_slot = [m.name.split('.')[0] for m in me.materials]; bm = bmesh.new(); bm.from_mesh(me); bm.faces.ensure_lookup_table(); h = slot(me, 'hair'); hs = set(hf); gone = [f for f in bm.faces if f.index in hs or f.material_index == h]; gone += mask(bm, bm_slot, mid, cm) if name.startswith('enemy') else []; bmesh.ops.delete(bm, geom=list(set(gone)), context='FACES'); bm.to_mesh(me); bm.free(); me.update()
    m2 = bpy.data.meshes.new('head'); m2.from_pydata(X.tolist(), [], faces); l = m2.uv_layers.new(name=me.uv_layers[0].name); l.data.foreach_set('uv', uvs.reshape(-1)); m2.materials.append(me.materials[slot(me, 'body')]); m2.polygons.foreach_set('use_smooth', np.ones(len(faces), bool)); m2.normals_split_custom_set(nor.tolist())
    o2 = bpy.data.objects.new('head', m2); bpy.context.scene.collection.objects.link(o2); o2.matrix_world = ob.matrix_world.copy(); have = {plain(g.name): g.name for g in ob.vertex_groups}; miss = set(); G = {}
    for i, ws in enumerate(W):
        for g, w in ws:
            t = have.get(plain(g)); t or miss.add(g); t = t or g
            if t not in G: G[t] = o2.vertex_groups.new(name=t)
            G[t].add([i], w, 'REPLACE')
    for n, K in keys: q = o2.shape_key_add(name=n, from_mix=False); q.data.foreach_set('co', (X + (K - keys[0][1]) * s).astype(np.float32).reshape(-1))
    more = [helmet(ob, k, next(g.name for g in ob.vertex_groups if plain(g.name).endswith('Bip01Head')))] if name.startswith('enemy') else []
    if BARE and more:
        cap = more.pop(); cv = pts(cap.data.vertices, len(cap.data.vertices)); skull = X[(ball == 0) & (X[:, 2] > mid[2] + 4 * cm)]; mc = cv.mean(0); mc[2] = mid[2]; hw = np.array([(cap.matrix_world @ v.co)[:] for v in cap.data.vertices])
        def pokes(f):
            t = BVHTree.FromPolygons([Vector(mc + (v - mc) * f) for v in cv], [list(p.vertices) for p in cap.data.polygons]); return sum(1 for v in skull if t.ray_cast(Vector(v + (v - mc) / np.linalg.norm(v - mc) * .1 * cm), Vector((v - mc) / np.linalg.norm(v - mc)))[0] is None)
        grow = next((f for f in (1, 1.02, 1.04, 1.06, 1.08, 1.10) if pokes(f) <= pokes(1.3)), 1.10); print('helmet: skull points outside it', pokes(1), 'at its own size, after growing', grow, ':', pokes(grow), 'of', len(skull)); cap.data.vertices.foreach_set('co', (mc + (cv - mc) * grow).astype(np.float32).reshape(-1)); cap.vertex_groups.clear(); cap.name = cap.data.name = name + '_helmet'
        hw = np.array([(cap.matrix_world @ v.co)[:] for v in cap.data.vertices]); print('HELMET world', hw.min(0).round(4).tolist(), hw.max(0).round(4).tolist())
        bpy.ops.object.select_all(action='DESELECT'); cap.select_set(True); bpy.context.view_layer.objects.active = cap; bpy.ops.export_scene.fbx(filepath=(os.makedirs(OUT + 'helmets', exist_ok=True), f'{OUT}helmets/{name}.fbx')[1], use_selection=True, object_types={'MESH'}, bake_anim=False, mesh_smooth_type='FACE', use_tspace=False, path_mode='STRIP'); bpy.data.objects.remove(cap, do_unlink=True)
    bpy.ops.object.select_all(action='DESELECT'); [q.select_set(True) for q in [o2, ob] + more]; bpy.context.view_layer.objects.active = ob; bpy.ops.object.join(); ob.name = ob.data.name = name
    for q in (ob.data.shape_keys.key_blocks if ob.data.shape_keys else []): q.value = 0   # joined, one of them stood open
    bpy.ops.object.select_all(action='DESELECT'); arm.select_set(True); ob.select_set(True); bpy.context.view_layer.objects.active = arm
    bpy.ops.export_scene.fbx(filepath=f'{OUT}{name}.fbx', use_selection=True, object_types={'ARMATURE', 'MESH'}, add_leaf_bones=False, bake_anim=False, mesh_smooth_type='FACE', use_mesh_modifiers=False, use_tspace=False, path_mode='STRIP')
    n = len(ob.data.vertices); kb = ob.data.shape_keys.key_blocks if ob.data.shape_keys else []; big = max((float(np.abs(pts(q.data, n) - pts(kb[0].data, n)).max()) for q in kb), default=0)
    print('MADE', name, [m.name for m in ob.data.materials], '=', base, '+', donor, 'scale %.3f' % s, 'points', n, 'head', len(used), 'skull in', moved[0], 'neck in', moved[1], 'faces off', len(gone), 'keys', len(kb), 'largest move %.2f' % big, 'eyeballs', int((ball > 0).sum()), 'bones he lacks', sorted(miss))
