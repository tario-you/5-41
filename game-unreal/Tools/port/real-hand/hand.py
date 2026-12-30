# hand.py OUT MODE : the soldier's own right arm with every finger joint, posed once by angles a person has, drawn from the eye of the river shot. MODE: near (day light, four sides) or shot (EXR layers)
import bpy, sys, math, numpy as np
from mathutils import Vector as V, Quaternion as Q, Matrix as M
A = sys.argv[sys.argv.index('--')+1:]; OUT, MODE = A[0], A[1]; B = '/tmp/541/541u/faces/crowd/muffled_Military_Male_04'
C = lambda x, y, z: V((-x, -z, y))
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.fbx(filepath=B + '.fbx'); sc = bpy.context.scene
arm = next(o for o in bpy.data.objects if o.type == 'ARMATURE'); me = next(o for o in bpy.data.objects if o.type == 'MESH'); W0 = arm.matrix_world.copy()
N = ['UpperArm', 'Forearm', 'Hand'] + [f'Finger{f}{j}' for f in range(5) for j in ('', 1, 2)]; bn = {n: 'Bip01 R ' + n for n in N}
if arm.animation_data: arm.animation_data_clear()
for p in arm.pose.bones: p.matrix_basis = M.Identity(4)
bpy.context.view_layer.update(); head = {n: (W0 @ arm.data.bones[bn[n]].matrix_local).to_translation() for n in N}; rot = {n: (W0 @ arm.data.bones[bn[n]].matrix_local).to_quaternion() for n in N}
Kn = [head[f'Finger{f}'] for f in range(5)]; Wr = head['Hand']; Mid = sum(Kn[1:], V()) / 4; F0 = (Mid - Wr).normalized(); A0 = (Kn[4] - Kn[1]); A0 = (A0 - F0 * A0.dot(F0)).normalized()   # from the first finger's root to the little one's
N0 = F0.cross(A0).normalized(); th = head['Finger02'] - Wr
if N0.dot(th - F0 * th.dot(F0)) < 0 and False: N0 = -N0
# which side the palm is: the fingers as they were made are a little bent towards it
b = (head['Finger22'] - head['Finger21']).normalized() - (head['Finger21'] - head['Finger2']).normalized(); N0 = N0 if N0.dot(b) > 0 else -N0
bendax = F0.cross(N0).normalized()   # turning about it takes F0 to N0: fingers close
print('PALM', N0[:], 'AX', bendax[:])
J = {f: [head[f'Finger{f}{j}'] for j in ('', 1, 2)] for f in range(5)}
for f in J: J[f].append(J[f][2] + (J[f][2] - J[f][1]).normalized() * (.024 if f else .027))
def ang(f): # bend as it was made, against the back of the hand
    o = []; p = F0
    for j in range(3): d = (J[f][j+1] - J[f][j]).normalized(); e = (d - bendax * d.dot(bendax)).normalized(); a = math.degrees(math.atan2(p.cross(e).dot(bendax), p.dot(e))); o.append(a); p = e
    return o
print('MADE', {f: [round(x) for x in ang(f)] for f in range(1, 5)})
# the hand: how far each joint is bent. A person: root 0-90, middle 0-110, end 0-70
WANT = {1: (46, 52, 24), 2: (57, 60, 30), 3: (66, 68, 34), 4: (70, 66, 32)}; SPREAD = {1: 3, 2: 0, 3: -2, 4: -5}
G = {f: [] for f in range(5)}
for f in range(1, 5):
    m = ang(f); s = 0
    for j in range(3): s += WANT[f][j] - m[j]; G[f].append(Q(bendax, math.radians(s)) @ Q(N0, math.radians(SPREAD[f])))
def chain(f): o = [J[f][0].copy()]; [o.append(o[-1] + G[f][j] @ (J[f][j+1] - J[f][j])) for j in range(3)]; return o
P1, P2 = chain(1), chain(2); d1 = (P1[3] - P1[2]).normalized(); pad = G[1][2] @ N0; pad = (pad - d1 * pad.dot(d1)).normalized(); tip1 = P1[3] - d1 * .006
want = tip1 + pad * .0175   # the thumb's end inside, its pad on the stick, the stick on the finger's pad
G[0] = [Q(), Q(), Q()]
LIM = [math.radians(48), math.radians(40), math.radians(35)]
for it in range(60):
    for j in (0, 1, 2):
        o = chain(0); a, c = (o[3] - o[j]).normalized(), (want - o[j]).normalized(); q = a.rotation_difference(c); ax, an = q.to_axis_angle(); q = Q(ax, min(an, .08))
        for k in range(j, 3): G[0][k] = q @ G[0][k]
        base = G[0][j-1] if j else Q(); l = base.inverted() @ G[0][j]; x, n = l.to_axis_angle(); n = (n + math.pi) % (2*math.pi) - math.pi
        if abs(n) > LIM[j]: l2 = Q(x, math.copysign(LIM[j], n)); fix = base @ l2 @ G[0][j].inverted(); [G[0].__setitem__(k, fix @ G[0][k]) for k in range(j, 3)]
o = chain(0); print('THUMB off by mm', round((o[3] - want).length * 1000, 1), [round(math.degrees((( (G[0][j-1] if j else Q()).inverted() @ G[0][j]).angle + math.pi) % (2*math.pi) - math.pi)) for j in range(3)])
# where the arm is, in the river shot's metres (right, up, away)
S, E, Wt = C(-.17, -.44, 2.60), C(.080, -.500, 2.735), C(.078, -.250, 2.80)
La, Lb = (head['Forearm'] - head['UpperArm']).length, (Wr - head['Forearm']).length; E = S + (E - S).normalized() * La; Wt = E + (Wt - E).normalized() * Lb
Fw, Nw = C(-.20, .94, .26).normalized(), C(-.90, -.02, .42).normalized(); Nw = (Nw - Fw * Nw.dot(Fw)).normalized()
def frame(a, b): c = a.cross(b); return M((a, b, c)).transposed()
D = (frame(Fw, Nw) @ frame(F0, N0).transposed()).to_quaternion(); fo = (Wt - E).normalized(); print('WRIST bent', round(math.degrees(fo.angle(Fw)), 1), 'degrees')
Qu = (head['Forearm'] - head['UpperArm']).rotation_difference(E - S); d0 = Qu @ (Wr - head['Forearm']); Qf = d0.rotation_difference(Wt - E) @ Qu
r = D @ Qf.inverted(); tw = 2 * math.atan2(V((r.x, r.y, r.z)).dot(fo), r.w); tw = (tw + math.pi) % (2 * math.pi) - math.pi; print('FOREARM turned', round(math.degrees(tw))); Qf = Q(fo, tw * .75) @ Qf; Qu = Q((E - S).normalized(), tw * .15) @ Qu
Pos = {'UpperArm': S, 'Forearm': E, 'Hand': Wt}; Rt = {'UpperArm': Qu, 'Forearm': Qf, 'Hand': D}
for f in range(5):
    o = chain(f)
    for j in range(3): n = f'Finger{f}{("", 1, 2)[j]}'; Pos[n] = Wt + D @ (o[j] - Wr); Rt[n] = D @ G[f][j]
inv = W0.inverted(); sl = W0.to_scale()
for n in N:
    pb = arm.pose.bones[bn[n]]; m = M.Translation(Pos[n]) @ (Rt[n] @ rot[n]).to_matrix().to_4x4() @ M.Diagonal((*sl, 1)); pb.matrix = inv @ m; bpy.context.view_layer.update()
stick = Wt + D @ (tip1 + pad * .0085 - Wr); up = C(-.16, .96, -.10).normalized(); top = stick + up * .030; print('TOP', [round(v, 4) for v in (-top.x, top.z, -top.y)], 'STICK', [round(v, 4) for v in (-stick.x, stick.z, -stick.y)])
# only the arm stays
keep = {me.vertex_groups[bn[n]].index for n in N if bn[n] in me.vertex_groups}
import bmesh; bm = bmesh.new(); bm.from_mesh(me.data); dl = bm.verts.layers.deform.active; bmesh.ops.delete(bm, geom=[v for v in bm.verts if sum(w for g, w in v[dl].items() if g in keep) < .5], context='VERTS'); 
for v in bm.verts:   # only the arm's own joints pull at it, or the cut edge hangs on a shoulder that has stayed where it was
    d = v[dl]
    for g in [g for g in d.keys() if g not in keep]: del d[g]
    t_ = sum(d.values()) or 1
    for g in list(d.keys()): d[g] = d[g] / t_
bm.to_mesh(me.data)
for p in me.data.polygons: p.use_smooth = True
s = me.modifiers.new('S', 'SUBSURF'); s.levels = s.render_levels = 2
mt = bpy.data.materials.new('skin'); mt.use_nodes = True; nt = mt.node_tree; bs = nt.nodes['Principled BSDF']; im = nt.nodes.new('ShaderNodeTexImage'); im.image = bpy.data.images.load(B + '_colour.png'); nt.links.new(im.outputs[0], bs.inputs['Base Color']); nm = nt.nodes.new('ShaderNodeTexImage'); nm.image = bpy.data.images.load(B + '_normal.png'); nm.image.colorspace_settings.name = 'Non-Color'; nn = nt.nodes.new('ShaderNodeNormalMap'); nt.links.new(nm.outputs[0], nn.inputs['Color']); nt.links.new(nn.outputs[0], bs.inputs['Normal']); bs.inputs['Roughness'].default_value = .62; bs.inputs['Subsurface Weight'].default_value = .12; bs.inputs['Subsurface Radius'].default_value = (.012, .004, .002)
for i, sl_ in enumerate(me.material_slots):
    if sl_.material and sl_.material.name.startswith('body'): sl_.material = mt
bpy.ops.mesh.primitive_cylinder_add(radius=.00115, depth=.046, location=stick + up * .007, rotation=up.to_track_quat('Z', 'Y').to_euler(), vertices=8); st = bpy.context.object; w = bpy.data.materials.new('wood'); w.use_nodes = True; w.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (.55, .36, .18, 1); st.data.materials.append(w)
sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = 48; sc.cycles.use_denoising = True; sc.render.threads_mode = 'FIXED'; sc.render.threads = 3; sc.render.film_transparent = True; sc.view_settings.view_transform = 'Standard'
wd = bpy.data.worlds.new('w'); sc.world = wd; wd.use_nodes = True; bg = wd.node_tree.nodes['Background']
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); sc.camera = cam; cam.data.sensor_fit = 'HORIZONTAL'; cam.data.clip_start = .01
def light(p, e, r, col): l = bpy.data.lights.new('l', 'POINT'); l.energy = e; l.shadow_soft_size = r; l.color = col; o = bpy.data.objects.new('l', l); o.location = p; sc.collection.objects.link(o); return o
if MODE == 'near':
    sc.render.resolution_x = sc.render.resolution_y = 460; bg.inputs[0].default_value = (.5, .55, .6, 1); bg.inputs[1].default_value = .6; sc.render.film_transparent = False; sc.cycles.samples = 24; ce = Wt + D @ (Mid + N0 * .03 + F0 * .01 - Wr); light(ce + V((.4, .5, .6)), 12, .1, (1, .95, .9)); cam.data.angle = math.radians(24)
    for i, w_ in enumerate((C(0, .05, -1), C(-1, .1, -.3), C(.9, .1, -.6), C(-.3, .1, 1))): cam.location = ce + w_.normalized() * .62; cam.rotation_euler = (ce - cam.location).to_track_quat('-Z', 'Y').to_euler(); sc.render.filepath = f'{OUT}{i}.png'; bpy.ops.render.render(write_still=True)
if MODE == 'shot':
    sc.render.resolution_x, sc.render.resolution_y = 1280, 720; cam.data.angle = math.radians(32); cam.location = (0, 0, 0); cam.rotation_euler = C(0, math.sin(-.045), math.cos(.045)).to_track_quat('-Z', 'Y').to_euler()
    sc.render.image_settings.file_format = 'OPEN_EXR'; sc.render.image_settings.color_depth = '32'; sc.render.image_settings.color_mode = 'RGBA'; sc.cycles.samples = 160
    bg.inputs[1].default_value = 0; l = light(top + C(0, .034, 0), .30, .014, (1, .50, .17)); 
    def go(n): sc.render.filepath = f'{OUT}{n}.exr'; bpy.ops.render.render(write_still=True); i = bpy.data.images.load(sc.render.filepath); a = np.empty(1280*720*4, np.float32); i.pixels.foreach_get(a); np.save(f'{OUT}{n}.npy', a.reshape(720, 1280, 4)[::-1])
    l2 = light(top + C(-.06, .05, -.24), .10, .05, (1, .46, .15)); go('fire'); l.hide_render = l2.hide_render = True; bg.inputs[0].default_value = (.35, .55, 1, 1); bg.inputs[1].default_value = .02; go('night')
