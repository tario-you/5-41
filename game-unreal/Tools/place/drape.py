# drape.py OUT.npz [frames] : (inside Blender, no window) his blanket as cloth: it falls over a man asleep on the cot, he takes it by the top edge, throws it back to the foot and gets out. What is left lying there is the shape.
# Metres round the cot: x across it (the way out is at -x), y along it (the head at +y), z up, the tent's floor at 0. Written out in the game's own: x right, y up, z to the head
import bpy, sys, math, numpy as np
A = sys.argv[sys.argv.index('--') + 1:]; OUT = A[0]; END = int(A[1]) if len(A) > 1 else 150
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; sc.frame_start, sc.frame_end = 1, END; sc.render.fps = 25
def obj(name, v, f): m = bpy.data.meshes.new(name); m.from_pydata([tuple(map(float, q)) for q in v], [], [tuple(map(int, q)) for q in f]); m.update(); o = bpy.data.objects.new(name, m); sc.collection.objects.link(o); return o
def hard(o, out=.004, grip=12): bpy.context.view_layer.objects.active = o; o.modifiers.new('c', 'COLLISION'); o.collision.thickness_outer = out; o.collision.thickness_inner = .03; o.collision.cloth_friction = grip; o.collision.damping = .5; return o
def rod(a, b, r, n=14, m=12):
    a, b = np.array(a, float), np.array(b, float); d = b - a; d /= np.linalg.norm(d); u = np.cross(d, [0, 0, 1.0]); u /= np.linalg.norm(u); w = np.cross(d, u); v = []; f = []
    for j in range(m + 1): c = a + (b - a) * j / m; v += [c + r * (math.cos(t) * u + math.sin(t) * w) for t in np.linspace(0, 2 * math.pi, n, endpoint=False)]
    for j in range(m): f += [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for i in range(n)]
    f += [tuple(range(n))[::-1], tuple(m * n + i for i in range(n))]; return v, f
# the sack of straw: as things.py has it, flat where he sleeps, its top about .415 over the floor
n1, n2 = 34, 90; v = []; f = []
for j in range(n2 + 1):
    for i in range(n1 + 1): U, V = i / n1 * 2 - 1, j / n2 * 2 - 1; rr = max(0, 1 - abs(U) ** 7) ** .42 * max(0, 1 - abs(V) ** 16) ** .42; v.append((U * .338, V * 1.045 + .20, .365 + .012 + rr * .040 - .019 * math.exp(-(U / .55) ** 2) * min(1, 1.15 - V ** 4) * (rr > 0)))
k = len(v); v += [(x, y, .33) for x, y, z in v]; q = lambda i, j: j * (n1 + 1) + i
for j in range(n2):
    for i in range(n1): a = (q(i, j), q(i + 1, j), q(i + 1, j + 1), q(i, j + 1)); f += [a, tuple(k + t for t in a[::-1])]
rim = [q(i, 0) for i in range(n1)] + [q(n1, j) for j in range(n2)] + [q(i, n2) for i in range(n1, 0, -1)] + [q(0, j) for j in range(n2, 0, -1)]; f += [(a, k + a, k + b, b) for a, b in zip(rim, rim[1:] + rim[:1])]; hard(obj('sack', v, f))
for s in (-1, 1): hard(obj('rail', *rod((s * .345, -.87, .42), (s * .345, 1.27, .42), .021, 16, 20)))
hard(obj('floor', [(-3, -3, .012), (3, -3, .012), (3, 3, .012), (-3, 3, .012)], [(0, 1, 2, 3)]), grip=40)
# him: on his back, one knee out. Balls grown together
mb = bpy.data.metaballs.new('him'); mb.resolution = .03; mb.threshold = .5; hm = bpy.data.objects.new('him', mb); sc.collection.objects.link(hm)
def limb(a, b, r0, r1, n=9):
    for t in np.linspace(0, 1, n): e = mb.elements.new(); e.co = tuple(np.array(a) * (1 - t) + np.array(b) * t); e.radius = 1.45 * (r0 * (1 - t) + r1 * t)
limb((0, .72, .50), (.01, .22, .49), .125, .115); limb((-.12, .70, .49), (-.2, .30, .47), .05, .045); limb((.13, .70, .49), (.21, .32, .47), .05, .045); limb((-.08, .12, .49), (-.17, -.30, .535), .085, .062); limb((-.17, -.30, .535), (-.10, -.70, .475), .058, .042); limb((.09, .12, .49), (.13, -.30, .49), .085, .062); limb((.13, -.30, .49), (.13, -.72, .475), .056, .042); limb((-.10, -.72, .48), (-.12, -.76, .57), .042, .035, 4); limb((.13, -.74, .48), (.16, -.78, .57), .042, .035, 4)
dg = bpy.context.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(hm.evaluated_get(dg)); him = bpy.data.objects.new('body', me); sc.collection.objects.link(him); bpy.data.objects.remove(hm); hard(him, grip=6)
up, out = 46, 74   # he starts to throw it back; he is out
for fr, z, s in ((up + 4, 0, 1), (out, -.34, .55)): him.location.z = z; him.scale.z = s; him.keyframe_insert('location', index=2, frame=fr); him.keyframe_insert('scale', index=2, frame=fr)
# the blanket: 1.50 by 1.96, lying in the air over him, a little askew
NX, NY = 80, 104; WX, WY = 1.50, 1.96; v = []; f = []; c, s = math.cos(.03), math.sin(.03)
for j in range(NY + 1):
    for i in range(NX + 1): x, y = (i / NX - .5) * WX - .10, (j / NY - .5) * WY - .10; v.append((x * c - y * s, x * s + y * c, .70 + .004 * math.sin(x * 9 + y * 5)))
for j in range(NY):
    for i in range(NX): a = j * (NX + 1) + i; f.append((a, a + 1, a + NX + 2, a + NX + 1))
b = obj('wool', v, f); bpy.context.view_layer.objects.active = b
# two hands' worth of the top edge
hold = b.vertex_groups.new(name='hold'); hands = [((-.40, .84), (-.30, .10, .78), (-.22, -.16, .53)), ((.12, .86), (.14, .26, .76), (.18, .06, .52))]; P0 = np.array(v); per = {}
for h, ((gx, gy), top, end) in enumerate(hands):
    d = np.hypot(P0[:, 0] - gx, P0[:, 1] - gy); ix = [int(i) for i in np.where(d < .055)[0]]; hold.add(ix, .97, 'REPLACE'); g = b.vertex_groups.new(name=f'h{h}'); g.add(ix, 1, 'REPLACE'); e = bpy.data.objects.new(f'hand{h}', None); sc.collection.objects.link(e); e.location = (gx, gy, .70); bpy.context.view_layer.update(); m = b.modifiers.new(f'k{h}', 'HOOK'); m.object = e; m.vertex_group = f'h{h}'; m.falloff_type = 'NONE'; m.matrix_inverse = e.matrix_world.inverted(); per[h] = e
    e.keyframe_insert('location', frame=1); e.location = (gx, gy, .60); e.keyframe_insert('location', frame=up - 2)
    e.location = ((gx + top[0]) / 2 - .02, (gy + top[1]) / 2 + .04, .80); e.keyframe_insert('location', frame=(up + out) // 2 - 3); e.location = top; e.keyframe_insert('location', frame=out - 6); e.location = end; e.keyframe_insert('location', frame=out + 5)
m = b.modifiers.new('cloth', 'CLOTH'); S = m.settings; S.quality = 9; S.mass = .45; S.tension_stiffness = S.compression_stiffness = 34; S.shear_stiffness = 20; S.bending_stiffness = float(A[2]) if len(A) > 2 else 40; S.tension_damping = S.compression_damping = 12; S.shear_damping = 9; S.bending_damping = 2.0; S.air_damping = 1.6; S.vertex_group_mass = 'hold'; S.pin_stiffness = 0
for fr, k_ in ((1, 0), (up - 3, 0), (up, 12), (out + 3, 12), (out + 7, 0)): S.pin_stiffness = k_; S.keyframe_insert('pin_stiffness', frame=fr)
C = m.collision_settings; C.collision_quality = 5; C.distance_min = .004; C.use_self_collision = True; C.self_distance_min = .006; C.self_friction = 9; C.friction = 14; m.point_cache.frame_start = 1; m.point_cache.frame_end = END
keep = {}; import time; t0 = time.time()
for fr in range(1, END + 1):
    sc.frame_set(fr)
    if fr in (up - 2, (up + out) // 2, out, END) or fr % 25 == 0:
        e = b.evaluated_get(bpy.context.evaluated_depsgraph_get()); q = np.empty(len(e.data.vertices) * 3, np.float32); e.data.vertices.foreach_get('co', q); q = q.reshape(-1, 3); keep[f'f{fr}'] = q; print('541| frame', fr, 'x %.2f %.2f y %.2f %.2f z %.2f %.2f' % (q[:, 0].min(), q[:, 0].max(), q[:, 1].min(), q[:, 1].max(), q[:, 2].min(), q[:, 2].max()), '%.0f s' % (time.time() - t0), flush=True)
np.savez(OUT, nx=NX, ny=NY, wx=WX, wy=WY, last=keep[f'f{END}'], **keep)
