# fall.py OUT.npz CANDLES.json row0|row1|row2|pillow [frames] : (inside Blender, no window) what lies on the bed of the richest man there is, as cloth: a quilt for each row, fifteen metres wide, let fall over the ones asleep in it, its top turned back; or a pillow, blown up and slept on.
# Blender's own axes: x across the bed, y towards the head, z up, the mattress at 0. bedding.py makes it thick and turns it round
import bpy, sys, math, json, time, numpy as np
A = sys.argv[sys.argv.index('--') + 1:]; OUT, CAND, WHAT = A[:3]; END = int(A[3]) if len(A) > 3 else 84; q = np.random.default_rng(sum(map(ord, WHAT)))
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; sc.frame_start, sc.frame_end = 1, END; sc.render.fps = 25; t0 = time.time()
def obj(name, v, f): m = bpy.data.meshes.new(name); m.from_pydata([tuple(map(float, p)) for p in v], [], [tuple(map(int, p)) for p in f]); m.update(); o = bpy.data.objects.new(name, m); sc.collection.objects.link(o); return o
def hard(o, out=.006, grip=8): bpy.context.view_layer.objects.active = o; o.modifiers.new('c', 'COLLISION'); o.collision.thickness_outer = out; o.collision.thickness_inner = .04; o.collision.cloth_friction = grip; o.collision.damping = .6; return o
def grown(name, limbs, res=.034):   # balls grown together
    mb = bpy.data.metaballs.new(name); mb.resolution = res; mb.threshold = .5; hm = bpy.data.objects.new(name, mb); sc.collection.objects.link(hm)
    for a, b, r0, r1, n in limbs:
        for t in np.linspace(0, 1, n): e = mb.elements.new(); e.co = tuple(np.array(a, float) * (1 - t) + np.array(b, float) * t); e.radius = 1.45 * (r0 * (1 - t) + r1 * t)
    dg = bpy.context.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(hm.evaluated_get(dg)); o = bpy.data.objects.new(name + '_', me); sc.collection.objects.link(o); bpy.data.objects.remove(hm); return o
def cloth(o, mass, stretch, bend, self_=True, pressure=None, shrink=0.0, quality=7):
    bpy.context.view_layer.objects.active = o; m = o.modifiers.new('cloth', 'CLOTH'); S = m.settings; S.quality = quality; S.mass = mass; S.tension_stiffness = S.compression_stiffness = stretch; S.shear_stiffness = stretch * .5; S.bending_stiffness = bend; S.tension_damping = S.compression_damping = 10; S.shear_damping = 8; S.bending_damping = 1.2; S.air_damping = 1.8; S.shrink_min = shrink
    if pressure is not None: S.use_pressure = True; S.uniform_pressure_force = pressure
    C = m.collision_settings; C.collision_quality = 4; C.distance_min = .006; C.use_self_collision = self_; C.self_distance_min = .008; C.self_friction = 7; C.friction = 10; m.point_cache.frame_start = 1; m.point_cache.frame_end = END; return m
def play(o, extra):
    for fr in range(1, END + 1):
        sc.frame_set(fr)
        if fr % 12 == 0 or fr == END: e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()); p = np.empty(len(e.data.vertices) * 3, np.float32); e.data.vertices.foreach_get('co', p); p = p.reshape(-1, 3); print('541| frame', fr, 'z %.2f %.2f, x %.2f %.2f, y %.2f %.2f' % (p[:, 2].min(), p[:, 2].max(), p[:, 0].min(), p[:, 0].max(), p[:, 1].min(), p[:, 1].max()), '%.0f s' % (time.time() - t0), flush=True)
    np.savez(OUT, p=p, **extra)
def block(name, x, y, z0, z1): v = [(sx * x, sy * y, z) for z in (z0, z1) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; return hard(obj(name, v, [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]), grip=14)
block('mattress', 7.50, 6.34, -.70, 0); block('frame', 7.76, 6.56, -.70, -.16); hard(obj('floor', [(-9, -9, -.69), (9, -9, -.69), (9, 9, -.69), (-9, 9, -.69)], [(0, 1, 2, 3)]), grip=14)
if WHAT.startswith('row'):
    r = int(WHAT[3]); Y = [4.55, .85, -2.85][r]; xs = [s[0] for s in json.load(open(CAND))['sleepers'] if abs(s[1] - Y) < .3]
    for k, x in enumerate(sorted(xs)):   # on their backs, a leg out here and there. The game lays them down with the head at Y + .44 and the soles at Y - 1.2
        a, b = q.uniform(.07, .16, 2); kn = q.uniform(0, .10) * (q.random() < .4); j = q.uniform(-.02, .02); L = [((j, .06, .125), (0, -.36, .115), .135, .125, 9), ((-.22, .04, .08), (-.25, -.44, .07), .046, .040, 7), ((.22, .04, .08), (.25, -.44, .07), .046, .040, 7), ((-.085, -.42, .105), (-a - .02, -.82, .095 + kn), .085, .062, 7), ((-a - .02, -.82, .095 + kn), (-a, -1.20, .07), .058, .044, 7), ((.085, -.42, .105), (b + .02, -.82, .095), .085, .062, 7), ((b + .02, -.82, .095), (b, -1.20, .07), .058, .044, 7), ((-a, -1.22, .07), (-a - .05, -1.27, .20), .042, .036, 4), ((b, -1.22, .07), (b + .05, -1.27, .20), .042, .036, 4)]
        o = grown(f'one{k}', L); o.location = (x, Y, 0); hard(o, grip=6)
    if r == 0: hard(grown('him', [((0, 3.68, .11), (0, 3.55, .115), .13, .12, 4)] + [t for k in (-1, 1) for t in (((k * .09, 3.53, .11), (k * .41, 3.25, .135), .085, .064, 8), ((k * .41, 3.25, .135), (-k * .07, 3.15, .075), .058, .044, 8))]), grip=6)   # the man himself, sitting with his legs crossed: a chessboard is laid down in front of him
    W, H, BACK, C = 15.6, 2.93 if r == 0 else 2.78, .40, .042; e = .075; T0 = Y - .02; n = int(W * (1 + e) / C) + 1; s = np.linspace(-.5, .5, n); x = s * W; wave = sum(a * np.sin(2 * math.pi * x / l + p) for a, l, p in zip((.030, .034, .026), (.93, .61, .41), q.uniform(0, 6.28, 3))); m = int((H + BACK) / C) + 1; v = np.linspace(0, H + BACK, m)   # more cloth than bed, so it has to go somewhere
    y = np.where(v < H, T0 - H + v, T0 - (v - H)); z = np.where(v < H, .40, .40 + np.minimum((v - H) / .05, 1) * .045); P = np.stack([np.broadcast_to(x, (m, n)), np.broadcast_to(y[:, None], (m, n)) + .018 * np.sin(x * 3.1 + q.uniform(0, 6)) , z[:, None] + wave[None] * np.where(v < H, 1, 1)[:, None]], -1); P[..., 1] += .012 * np.sin(2 * math.pi * v / .7)[:, None]
    for _ in range(9): an, l = q.uniform(0, math.pi), q.uniform(.35, 1.1); P[..., 2] += .011 * np.sin(2 * math.pi * (P[..., 0] * math.cos(an) + P[..., 1] * math.sin(an)) / l + q.uniform(0, 6.28))   # nobody has made this bed
    F = [(j * n + i, j * n + i + 1, (j + 1) * n + i + 1, (j + 1) * n + i) for j in range(m - 1) for i in range(n - 1)]; o = obj('quilt', P.reshape(-1, 3), F); print('541|', WHAT, len(xs), 'asleep,', m, 'by', n, 'points', flush=True); cloth(o, .55, 26, 3.2); play(o, dict(n=n, m=m, W=W * (1 + e), H=H + BACK, Y=Y))
else:
    n, m = 60, 40; W, H = .86, .56; u, v = np.meshgrid(np.linspace(-1, 1, n), np.linspace(-1, 1, m)); d = np.clip(1 - np.maximum(np.abs(u), np.abs(v)) ** 6, 0, 1); top = np.stack([u * W / 2, v * H / 2, .10 + .055 * d], -1).reshape(-1, 3); bot = np.stack([u * W / 2, v * H / 2, .10 - .055 * d], -1).reshape(-1, 3); rim = (np.maximum(np.abs(u), np.abs(v)) > .9999).ravel(); ix = np.arange(n * m); low = np.where(rim, ix, -1); k = n * m; add = []
    for i in range(n * m):
        if not rim[i]: low[i] = k; k += 1; add.append(bot[i])
    F = [(j * n + i, j * n + i + 1, (j + 1) * n + i + 1, (j + 1) * n + i) for j in range(m - 1) for i in range(n - 1)]; F += [tuple(int(low[t]) for t in f[::-1]) for f in F]; o = obj('pillow', np.r_[top, np.array(add)], F); cloth(o, .35, 22, .55, self_=False, pressure=float(A[4]) if len(A) > 4 else 60, quality=10)
    h = grown('head', [((0, -.05, 0), (0, .09, .005), .100, .092, 5), ((0, -.20, -.01), (0, -.10, -.01), .062, .062, 4)], .02); h.location = (0, .0, .55); h.keyframe_insert('location', frame=1); h.keyframe_insert('location', frame=int(END * .35)); h.location = (0, 0, .155); h.keyframe_insert('location', frame=int(END * .75)); hard(h, grip=14); print('541| pillow', len(o.data.vertices), 'points', flush=True); play(o, dict(n=n, m=m, W=W, H=H, low=low))
