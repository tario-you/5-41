# draw.py : a take on his body as a quick grey film, no Unreal: is it a man who walks? blender -b -t 2 -P draw.py -- TAKE.json BODY.npz OUTDIR VIEW [step]    VIEW: room, feet, side, front
import bpy, sys, json, os, math, numpy as np
from mathutils import Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from kin import *
a = sys.argv[sys.argv.index('--') + 1:]; T = json.load(open(a[0])); Z = np.load(a[1]); out, view = a[2], a[3]; step = int(a[4]) if len(a) > 4 else 1; S = T['scene']; os.makedirs(out, exist_ok=True); B = Body(S['body']); L = np.array(T['local'])
p, q = B.world(L[..., :3], N(L[..., 3:])); name = lambda x: x.replace('-', '').replace('_', '').replace(' ', ''); at = {name(b): i for i, b in enumerate(B.names)}; mp = np.array([at.get(name(str(b)), 0) for b in Z['bones']]); K = np.where(Z['K'] >= 0, mp[np.maximum(Z['K'], 0)], 0); W = Z['W']; P0 = Z['P'].astype(float)
def skin(k): d = qm(q[k], qi(B.q0)); return sum(W[:, j:j + 1] * (qr(d[K[:, j]], P0 - B.p0[K[:, j]]) + p[k][K[:, j]]) for j in range(4))
bl = lambda v: v * np.array([.01, -.01, .01]); bpy.ops.wm.read_factory_settings(use_empty=True); C = bpy.context.scene.collection
def mesh(n, V, F, col):
    m = bpy.data.meshes.new(n); m.from_pydata([tuple(v) for v in V], [], [tuple(int(x) for x in f) for f in F]); m.update(); o = bpy.data.objects.new(n, m); C.objects.link(o); o.color = (*col, 1); [setattr(f, 'use_smooth', n == 'man') for f in m.polygons]; return o
def box(n, lo, hi, col): lo, hi = bl(np.array(lo, float)), bl(np.array(hi, float)); V = [(x, y, z) for x in (lo[0], hi[0]) for y in (lo[1], hi[1]) for z in (lo[2], hi[2])]; return mesh(n, V, [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)], col)
man = mesh('man', bl(skin(0)), Z['F'], (.62, .56, .48)); [box(b['name'], b['lo'], b['hi'], b.get('col', (.4, .4, .42))) for b in S.get('boxes', [])]
DYE = dict(body=(.55, .38, .29), arms=(.55, .38, .29), handsfine=(.55, .38, .29), feet_bare=(.55, .38, .29), hair=(.10, .08, .07), legs=(.27, .22, .16), shirt=(.62, .57, .46), linen=(.66, .61, .50), braces=(.12, .07, .04), button=(.5, .45, .35), vest=(.19, .14, .10), horn=(.05, .04, .03), coat=(.07, .07, .09), fur=(.16, .10, .06), dress=(.85, .83, .8), tie=(.14, .04, .06), sock=(.16, .16, .19)); INK = 'FM' in Z and 'top' in a   # "top" as the last word: every cloth in its own colour
if INK:
    for m in Z['mats']: k = str(m).split('.')[0]; x = bpy.data.materials.new(k); x.diffuse_color = (*DYE.get(k, (.10, .07, .05)), 1); man.data.materials.append(x)
    man.data.polygons.foreach_set('material_index', [int(x) for x in Z['FM']])
for i in range(-9, 4): box(f'line{i}', [-150, i * 50 - .4, -.2], [150, i * 50 + .4, .05], (.3, .3, .3))
lamp = box('lamp', [-6, -6, 0], [6, 6, S['lamp']['tall'] - 6], (.9, .6, .2)) if 'lamp' in T else None; LV = np.array([v.co[:] for v in lamp.data.vertices]) * [100, -100, 100] if lamp else None
R = bpy.context.scene; R.render.engine = 'BLENDER_WORKBENCH'; R.display.shading.light = 'STUDIO'; R.display.shading.color_type = 'MATERIAL' if INK else 'OBJECT'; R.display.shading.show_cavity = True; R.display.shading.show_shadows = True; R.display.shading.background_type = 'VIEWPORT'; R.display.shading.background_color = (.2, .21, .23); R.world = bpy.data.worlds.new('w'); R.render.resolution_x, R.render.resolution_y = 640, 360; R.render.image_settings.file_format = 'JPEG'
cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); C.objects.link(cam); R.camera = cam; cam.data.clip_start = .02; v = S['views'].get(view) or dict(room=dict(eye=[420, -150, 120], to=[0, -110, 88], lens=32), feet=dict(eye=[150, -60, 14], to=[0, -90, 16], lens=35)).get(view)
for k in range(0, T['n'], step):
    man.data.vertices.foreach_set('co', bl(skin(k)).astype(np.float32).ravel()); man.data.update()
    if lamp: lp = np.array(T['lamp'][k]); lamp.data.vertices.foreach_set('co', bl(qr(lp[3:], LV) + lp[:3]).astype(np.float32).ravel()); lamp.data.update()
    hx = np.array([T['hips'][k][0], T['hips'][k][1], 0]); eye, to = (np.array(v[x], float) + (hx * v.get('goes', 0)) for x in ('eye', 'to')); cam.data.lens = v['lens'] if 'lens' in v else 18 / (math.tan(math.radians(v['fov']) / 2) * 16 / 9); e, o = bl(eye), bl(to); cam.location = e; cam.rotation_euler = Vector(o - e).to_track_quat('-Z', 'Y').to_euler(); R.render.filepath = f'{out}/{k:04d}.jpg'; bpy.ops.render.render(write_still=True)
print('DRAWN', T['n'] // step)
