# short-clip.py : how somebody really moved, out of a recorded clip on our own skeleton (Bip01; Microsoft Rocketbox, Assets/Animations, MIT). Only what a close picture sees: three joints of the back, neck, head, the two shoulders.
#   /opt/homebrew/bin/blender -b --factory-startup -P Tools/port/short-clip.py -- OUT.json CLIP.fbx...
# Each joint thirty times a second as (round, up, over) in degrees, turned from how it stood in the middle of the clip, seen in the room and along the body's own axes (x to his left, y ahead, z up): the same three that "bear" takes (FFKin.cpp), so no pose of theirs comes along, only the movement. And where the head goes, in cm, against the hips.
import bpy, sys, json, os, math
from mathutils import Matrix, Vector
B = ['Spine', 'Spine1', 'Spine2', 'Neck', 'Head', 'L Clavicle', 'R Clavicle']
def read(path):
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.fbx(filepath=path, use_anim=True, ignore_leaf_bones=False); A = next(o for o in bpy.data.objects if o.type == 'ARMATURE'); S = bpy.context.scene
    act = A.animation_data and A.animation_data.action; assert act, 'no movement in ' + path; a, b = act.frame_range; fps = S.render.fps / S.render.fps_base; name = lambda q: next((x for x in A.pose.bones if x.name.replace('_', ' ').split(':')[-1] in ('Bip01 ' + q, 'Bip02 ' + q)), None)
    J = [name(q) for q in B]; assert all(J), [q for q, j in zip(B, J) if not j]; hip = name('Pelvis') or J[0].parent; arm = [name('L UpperArm'), name('R UpperArm')]; n = int(round((b - a) / fps * 30)) + 1; M = []; P = []; X = []
    for i in range(n):
        f = a + i * fps / 30; S.frame_set(int(math.floor(f)), subframe=f - math.floor(f)); w = A.matrix_world; M.append([(w @ j.matrix).to_3x3().normalized() for j in J]); h = (w @ hip.matrix).translation; P.append((w @ J[4].matrix).translation - h); X.append((w @ arm[0].matrix).translation - (w @ arm[1].matrix).translation)
    left = sum(X, Vector()) / n; left.z = 0; left.normalize(); up = Vector((0, 0, 1)); ahead = left.cross(up); toe = name('L Toe0'); foot = name('L Foot')
    if toe and foot and ((A.matrix_world @ toe.matrix).translation - (A.matrix_world @ foot.matrix).translation).dot(ahead) < 0: raise SystemExit(path + ': he would walk backwards')
    Bs = Matrix((left, ahead, up)); size = max(1e-6, abs(sum((p.z for p in P)) / n)); cm = 1 if size > 20 else 100   # (rows: a vector of the room in his own three)
    mid = n // 2; out = []
    for i in range(n):
        row = []
        for k in range(7): D = Bs @ (M[i][k] @ M[mid][k].inverted()) @ Bs.transposed(); up_ = math.asin(max(-1, min(1, D[2][1]))); row += [math.atan2(-D[0][1], D[1][1]), up_, math.atan2(-D[2][0], D[2][2])]   # D = round(z) up(x) over(y)
        out.append([round(math.degrees(v), 3) for v in row] + [round(v * cm, 3) for v in Bs @ (P[i] - P[mid])])
    return dict(n=n, k=out)
if __name__ == '__main__':
    Q = sys.argv[sys.argv.index('--') + 1:]; O = {}
    for p in Q[1:]:
        try: O[os.path.splitext(os.path.basename(p))[0]] = read(p); print('541|', os.path.basename(p), O[os.path.splitext(os.path.basename(p))[0]]['n'], 'pictures')
        except (AssertionError, StopIteration) as e: print('541| not taken:', os.path.basename(p), e)
    json.dump(O, open(Q[0], 'w'), separators=(',', ':')); print('541| written', Q[0], len(O))
