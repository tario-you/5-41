# /// script
# dependencies = ["numpy","pillow"]
# ///
# preview.py OUT.jpg FILE.glb[:yaw:pitch] ... : what a thing made by things.py or ward_things.py looks like, in a second and without Unreal. One colour a slot
import sys, json, struct, numpy as np; from PIL import Image, ImageDraw
COL = [(150, 152, 156), (112, 72, 44), (196, 150, 62), (120, 10, 10)]; W, H = 900, 620; tiles = []
for a in sys.argv[2:]:
    f, *r = a.split(':'); yaw, pit = [np.radians(float(v)) for v in (r + ['25', '25'])[:2]] if len(r) >= 2 else (np.radians(25), np.radians(25)); b = open(f, 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; j = json.loads(b[20:20 + n]); d = b[28 + n:]
    def acc(i): q = j['accessors'][i]; v = j['bufferViews'][q['bufferView']]; t = {5126: '<f4', 5125: '<u4', 5121: 'u1'}[q['componentType']]; k = {'VEC3': 3, 'VEC2': 2, 'VEC4': 4, 'SCALAR': 1}[q['type']]; return np.frombuffer(d, t, q['count'] * k, v['byteOffset']).reshape(-1, k)
    P = j['meshes'][0]['primitives']; p = acc(P[0]['attributes']['POSITION']).astype(float); p = p - (p.min(0) + p.max(0)) / 2; cy, sy, cp, sp = np.cos(yaw), np.sin(yaw), np.cos(pit), np.sin(pit); R = np.array([[1, 0, 0], [0, cp, -sp], [0, sp, cp]]) @ np.array([[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]]); q = p @ R.T; s = min(W / np.ptp(q[:, 0]), H / np.ptp(q[:, 1])) * .9
    T = np.concatenate([acc(x['indices']).reshape(-1, 3) for x in P]); m = np.concatenate([np.full(j['accessors'][x['indices']]['count'] // 3, x['material']) for x in P]); v = q[T]; nrm = np.cross(v[:, 1] - v[:, 0], v[:, 2] - v[:, 0]); nrm /= np.linalg.norm(nrm, axis=1, keepdims=True) + 1e-12; front = nrm[:, 2] > 0; lit = np.clip(nrm @ np.array([.4, .7, .6]) / 1.005, 0, 1) * .85 + .15; im = Image.new('RGB', (W, H), (52, 54, 58)); dr = ImageDraw.Draw(im)
    for k in np.argsort(v[:, :, 2].mean(1)):
        if front[k]: dr.polygon([(W / 2 + x * s, H / 2 - y * s) for x, y in v[k, :, :2]], tuple(int(c * lit[k]) for c in COL[int(m[k]) % 4]))
    dr.text((10, 8), f"{f.split('/')[-1]}  {len(T)} triangles", (230, 230, 230)); tiles.append(im)
c = 2 if len(tiles) > 1 else 1; r = -(-len(tiles) // c); S = Image.new('RGB', (W * c, H * r)); [S.paste(t, (W * (i % c), H * (i // c))) for i, t in enumerate(tiles)]; S.save(sys.argv[1], quality=88)
