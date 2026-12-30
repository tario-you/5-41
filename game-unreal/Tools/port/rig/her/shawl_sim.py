# shawl_sim.py : Blender's own cloth lets the shawl fall on her and go with her, on the processor -> shawl.npz
import bpy, numpy as np, time, sys, os; MV = os.environ.get('MOVE', 'look'); SF = '' if MV == 'look' else '_'+MV
B = '/tmp/541/541u/faces/her/'; Q = np.load(B+f'shawl_in{SF}.npz'); NA, NS = int(Q['NA']), int(Q['NS']); BD, tri = Q['body'], Q['tri']; PRE = 150; N = len(BD); C = lambda v: np.asarray(v, float)@np.diag([.01, -.01, .01]); K = 10.   # ten times as large: the solver is steadier so
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
sc = bpy.context.scene; sc.frame_start, sc.frame_end = 0, PRE+N; sc.render.fps = 30; sc.gravity = (0, 0, -9.81*K*.55)
def keyed(name, faces, first, frames, at):
    me = bpy.data.meshes.new(name); me.from_pydata((C(first)*K).tolist(), [], faces.tolist()); me.update(); o = bpy.data.objects.new(name, me); sc.collection.objects.link(o); o.shape_key_add(name='0'); KS = me.shape_keys; KS.use_relative = False
    for k, v in enumerate(frames): kb = o.shape_key_add(name=f'p{k}', from_mix=False); kb.data.foreach_set('co', (C(v)*K).reshape(-1).astype(np.float32)); kb.interpolation = 'KEY_LINEAR'
    for kb, f in zip(list(KS.key_blocks)[1:], at): KS.eval_time = kb.frame; KS.keyframe_insert('eval_time', frame=f)
    act = KS.animation_data.action; fc = act.fcurves if hasattr(act, 'fcurves') else [c for l in act.layers for s in l.strips for b in s.channelbags for c in b.fcurves]; [setattr(p, 'interpolation', 'LINEAR') for c in fc for p in c.keyframe_points]; return o
body = keyed('body', tri[:, ::-1], BD[0], BD, range(PRE, PRE+N)); cm = body.modifiers.new('c', 'COLLISION'); body.collision.thickness_outer = .035; body.collision.thickness_inner = .15; body.collision.cloth_friction = 60; body.collision.damping = .6
t = bpy.data.meshes.new('t'); t.from_pydata((C([(-74, 19, 79.0), (74, 19, 79.0), (74, 100, 79.0), (-74, 100, 79.0)])*K).tolist(), [], [(0, 1, 2, 3)]); to = bpy.data.objects.new('t', t); sc.collection.objects.link(to); to.modifiers.new('c', 'COLLISION'); to.collision.thickness_outer = .03
g = np.arange(NA*NS).reshape(NA, NS); quad = np.stack([g[:-1, :-1], g[:-1, 1:], g[1:, 1:], g[1:, :-1]], -1).reshape(-1, 4); x, rest, fr, hold_ = Q['x'], Q['rest'], Q['guide'], Q['hold']
s = keyed('shawl', quad, x, fr, range(PRE, PRE+N)); vg = s.vertex_groups.new(name='pin'); [vg.add([i], float(w), 'REPLACE') for i, w in enumerate(hold_) if w > .01]; rk = s.shape_key_add(name='rest', from_mix=False); rk.data.foreach_set('co', (C(rest)*K*1.03).reshape(-1).astype(np.float32))
m = s.modifiers.new('cloth', 'CLOTH'); c = m.settings; c.quality = 9; c.mass = .5; c.air_damping = 2.; c.tension_stiffness = c.compression_stiffness = 12; c.shear_stiffness = 4; c.bending_stiffness = 1.2; c.tension_damping = c.compression_damping = 12; c.shear_damping = 8; c.bending_damping = 2.; c.vertex_group_mass = 'pin'; c.pin_stiffness = 1.; c.rest_shape_key = rk; m.collision_settings.collision_quality = 5; m.collision_settings.distance_min = .035; m.collision_settings.use_self_collision = True; m.collision_settings.self_distance_min = .03; m.point_cache.frame_start, m.point_cache.frame_end = 0, PRE+N
out = []; t0 = time.time()
for f in range(PRE+N):
    sc.frame_set(f); e = s.evaluated_get(bpy.context.evaluated_depsgraph_get()); q = e.to_mesh(); a = np.empty(len(q.vertices)*3, np.float32); q.vertices.foreach_get('co', a); e.to_mesh_clear(); a = a.reshape(-1, 3)/K@np.diag([100, -100, 100.])
    if f >= PRE: out.append(a)
    if f % 30 == 0: print('shawl picture', f-PRE, round(time.time()-t0, 1), 's', flush=True)
np.savez(B+f'shawl_raw{SF}.npz', v=np.stack(out).astype(np.float32), NA=NA, NS=NS); print('shawl done', len(out), round(time.time()-t0, 1), 's')
