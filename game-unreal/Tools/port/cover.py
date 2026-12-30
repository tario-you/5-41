# blender -b --factory-startup --python cover.py -- OUT masked:Military_Male_02:gas muffled:Military_Male_04:scarf ... : a finished soldier with his face covered, for the crowd. Starts from Art/people/soldier_NAME.fbx, so it needs no scan
import bpy, sys, os, struct, math, numpy as np
H = os.path.dirname(os.path.abspath(__file__)); A = H + '/../../Art/people/'; FIG = H + '/../../../sleep-of-nations/public/assets/fig/'; sys.path.insert(0, H + '/../../../sleep-of-nations/tools/unreal'); from pack2 import boxuv
ARG = sys.argv[sys.argv.index('--') + 1:]; OUT = ARG[0].rstrip('/') + '/'; os.makedirs(OUT, exist_ok=True); CL = {0: 'kit_cloth', 5: 'kit_cloth', 7: 'kit_cloth', 3: 'kit_leather', 4: 'kit_metal', 6: 'kit_iron', 1: 'kit_cloth', 2: 'kit_cloth'}; SHRINK = {'gas': .84, 'scarf': 1.0, 'wrap': 1.0}
def acc(name):
    b = open(f'{FIG}acc_{name}1.bin', 'rb').read(); n, ni = np.frombuffer(b, np.uint32, 2); o = 8; g = []
    for T, c, l in ((np.float32, 3, n), (np.float32, 2, n), (np.uint32, 1, ni), (np.uint8, 4, n), (np.int8, 4, n), (np.uint8, 8, n)): a = np.frombuffer(b, T, int(c * l), o); o += a.nbytes; g.append(a.reshape(-1, c))
    P, _, I, W, N, B = g; return P.astype(np.float32), N[:, :3] / 127., I.reshape(-1, 3).astype(int), W / 255., B[:, :4].astype(int), B[:, 4].astype(int)
def wrap(V, on, k, seed):   # a scarf wound over his own nose, chin and neck: laid on the outside of whatever is there, then folded. Metres, y up, z out of the face, as the other things are
    r = np.random.default_rng(seed); Q = np.stack([V[:, 0], V[:, 2], -V[:, 1]], 1)[on] / k; Q = Q[(Q[:, 1] > 1.40) & (Q[:, 1] < 1.72) & (np.abs(Q[:, 0]) < .13)]; cz = float((Q[Q[:, 1] > 1.55][:, 2].max() + Q[Q[:, 1] > 1.55][:, 2].min()) / 2); NA, NH = 80, 26; th = np.arange(NA) / NA * 2 * np.pi
    a = np.arctan2(Q[:, 0], Q[:, 2] - cz) % (2 * np.pi); d = np.hypot(Q[:, 0], Q[:, 2] - cz); lo = 1.445; top = 1.603 + .030 * np.clip(np.cos(th), 0, 1) ** 2; R_ = np.zeros((NH, NA)); Y = lo + (top - lo)[None] * (np.arange(NH) / (NH - 1))[:, None]
    for j in range(NA):
        near = np.abs((a - th[j] + np.pi) % (2 * np.pi) - np.pi) < .13; qa, qd = Q[near][:, 1], d[near]
        for i in range(NH): m = np.abs(qa - Y[i, j]) < .013; R_[i, j] = qd[m & (qd < .135)].max() if (m & (qd < .135)).any() else 0
    for i in range(NH): z = R_[i] > 0; R_[i] = np.interp(th, th[z], R_[i][z], period=2 * np.pi) if z.any() else .075
    for i in range(NH - 2, -1, -1): R_[i] = np.maximum(R_[i], R_[i + 1] - .0052)   # it hangs from the chin, it does not follow the throat
    S = R_.copy()
    for _ in range(5): S = np.maximum(R_, (np.roll(S, 1, 1) + np.roll(S, -1, 1) + 2 * S) / 4); S[1:-1] = np.maximum(R_[1:-1], (S[:-2] + S[2:] + 2 * S[1:-1]) / 4)
    u = np.arange(NH)[:, None] / (NH - 1); f = sum(A_ * np.sin(n * th[None] + p + w * u * 6.3) for n, A_, w, p in ((2, .0030, 1.3, r.uniform(0, 6)), (3, .0026, -2.1, r.uniform(0, 6)), (5, .0018, 2.6, r.uniform(0, 6)), (9, .0009, -3.0, r.uniform(0, 6)))) ; coil = .0042 * np.sin(u * 6.3 * 2.6 + .5 * np.sin(th[None] + r.uniform(0, 6))); rr = S + .0105 + f * (.5 + .5 * np.sin(u * 3.14)) + coil + .024 * np.exp(-((u - .13) / .13) ** 2); inner = S[-1:] + .001; rr = np.r_[rr, rr[-1:] - .003, inner]; Y = np.r_[Y, Y[-1:] + .0035, Y[-1:] - .004]; NH += 2
    P = np.stack([rr * np.sin(th)[None], Y, cz + rr * np.cos(th)[None]], -1).reshape(-1, 3).astype(np.float32); I = []
    for i in range(NH - 1):
        for j in range(NA): q, w, e, t = i * NA + j, i * NA + (j + 1) % NA, (i + 1) * NA + j, (i + 1) * NA + (j + 1) % NA; I += [(q, w, t), (q, t, e)]
    I = np.array(I); n = np.zeros_like(P); g = np.cross(P[I[:, 1]] - P[I[:, 0]], P[I[:, 2]] - P[I[:, 0]]); [np.add.at(n, I[:, c], g) for c in range(3)]; n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9); U = np.stack([np.arange(NA)[None].repeat(NH, 0) / NA * 2.4, -Y * 4], -1).reshape(-1, 2)[I]; seam = (U[:, :, 0].max(1) - U[:, :, 0].min(1)) > 1.2; U[seam] = np.where(U[seam][..., :1] < .6, U[seam] + [2.4, 0], U[seam]); U[..., 0] += 2; U[..., 1] -= np.floor(U[..., 1].mean())
    return P, n, I, U
for a in ARG[1:]:
    kind, name, what = a.split(':'); bpy.ops.wm.read_factory_settings(use_empty=True); bpy.context.scene.unit_settings.scale_length = .01; bpy.ops.import_scene.fbx(filepath=f'{A}soldier_{name}.fbx', automatic_bone_orientation=False, ignore_leaf_bones=False)
    ob = next(o for o in bpy.data.objects if o.type == 'MESH'); arm = next(o for o in bpy.data.objects if o.type == 'ARMATURE'); me = ob.data; V = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', V); V = V.reshape(-1, 3); hi = V.max(0) - V.min(0); up = int(np.argmax(hi)); print('SPACE', name, V.min(0).round(2), V.max(0).round(2), 'mesh scale', [round(v, 4) for v in ob.matrix_world.to_scale()], 'keys', len(me.shape_keys.key_blocks) if me.shape_keys else 0)
    k = 100. if hi.max() > 20 else 1.; heads = [g.name for g in ob.vertex_groups if g.name.replace('-', '').replace(' ', '').endswith('Bip01Head')]; chest = [g.name for g in ob.vertex_groups if g.name.replace('-', '').replace(' ', '').endswith('Spine2')]
    if SHRINK[what] != 1:   # the head goes in a little, or the nose comes through the rubber
        mats = [m.name.split('.')[0] for m in me.materials]; body = mats.index('body'); uv = me.uv_layers[0].data; sk = np.zeros(len(V), bool)
        for p in me.polygons:
            if p.material_index == body and all(uv[l].uv[0] > .5 for l in p.loop_indices): sk[list(p.vertices)] = True
        sk &= V[:, 2] > 1.50 * k; s = SHRINK[what]
        def small(X): X = X.copy(); X[sk, 0] *= s; X[sk, 2] = 1.62 * k + (X[sk, 2] - 1.62 * k) * s; X[sk, 1] = (X[sk, 1] - .02 * k) * s + .02 * k; return X
        me.vertices.foreach_set('co', small(V).reshape(-1))
        if me.shape_keys:
            for q in me.shape_keys.key_blocks: X = np.empty(len(V) * 3, np.float32); q.data.foreach_get('co', X); q.data.foreach_set('co', small(X.reshape(-1, 3)).reshape(-1))
        print('head in', int(sk.sum()))
    if what == 'wrap': mats = [m.name.split('.')[0] for m in me.materials]; on = np.zeros(len(V), bool); on[np.unique([v for p in me.polygons if p.material_index == mats.index('body') for v in p.vertices])] = True; P, N, I, U = wrap(V, on, k, sum(map(ord, name))); C = np.zeros(len(P), int)
    else: P, N, I, W, B, C = acc(what); U = boxuv(P, N, I)
    back = lambda q: np.stack([q[..., 0], -q[..., 2], q[..., 1]], -1); m2 = bpy.data.meshes.new('cover'); m2.from_pydata((back(P) * k).tolist(), [], I.tolist()); l = m2.uv_layers.new(name=me.uv_layers[0].name); l.data.foreach_set('uv', U.reshape(-1).astype(np.float32)); m2.polygons.foreach_set('use_smooth', np.ones(len(I), bool)); names = []
    for t in I[:, 0]: names.append(CL.get(int(C[t]), 'kit_cloth'))
    order = list(dict.fromkeys(names)); [m2.materials.append(next((m for m in bpy.data.materials if m.name.split('.')[0] == q), None) or bpy.data.materials.new(q)) for q in order]; m2.polygons.foreach_set('material_index', np.array([order.index(q) for q in names], np.int32)); m2.normals_split_custom_set(back(N[I].reshape(-1, 3)).tolist())
    o2 = bpy.data.objects.new('cover', m2); bpy.context.scene.collection.objects.link(o2); o2.matrix_world = ob.matrix_world.copy(); BN = {}; gh = o2.vertex_groups.new(name=heads[0]); gc = o2.vertex_groups.new(name=chest[0]); low = P[:, 1] < 1.50
    for i in range(len(P)): w = float(np.clip((P[i, 1] - 1.44) / .10, 0, 1)); w > 0 and gh.add([i], w, 'REPLACE'); w < 1 and gc.add([i], 1 - w, 'REPLACE')
    bpy.ops.object.select_all(action='DESELECT'); o2.select_set(True); ob.select_set(True); bpy.context.view_layer.objects.active = ob; bpy.ops.object.join(); ob.name = ob.data.name = f'{kind}_{name}'
    bpy.ops.object.select_all(action='DESELECT'); arm.select_set(True); ob.select_set(True); bpy.context.view_layer.objects.active = arm; f = f'{OUT}{kind}_{name}.fbx'
    bpy.ops.export_scene.fbx(filepath=f, use_selection=True, object_types={'ARMATURE', 'MESH'}, add_leaf_bones=False, bake_anim=False, mesh_smooth_type='FACE', use_mesh_modifiers=False, use_tspace=False, path_mode='STRIP')
    for q in ('colour', 'mask', 'mask2', 'normal'):   # the same pictures as the man he was
        t = f'{OUT}{kind}_{name}_{q}.png'; os.path.lexists(t) or os.path.exists(f'{A}soldier_{name}_{q}.png') and os.link(f'{A}soldier_{name}_{q}.png', t)
    print('MADE', kind, name, what, len(ob.data.vertices), 'points', [m.name for m in ob.data.materials], 'keys', len(ob.data.shape_keys.key_blocks) if ob.data.shape_keys else 0)
