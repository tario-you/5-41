# prop.py POSES.json : one more pose of our own, made from the lying one: propped up on his hands, looking down at himself. Run it after poses.mjs
import json, math, sys
F = sys.argv[1]; D = json.load(open(F)); B = D['bones']; L = D['poses']['lie']; UP = {'Pelvis': 20, 'Spine2': 44, 'Head': 62, 'L UpperArm': 44, 'R UpperArm': 44, 'L Forearm': 44, 'R Forearm': 44, 'L Hand': 44, 'R Hand': 44, 'LEye': 62, 'REye': 62}
def turn(q, deg):   # about the line through his hips, from left to right
    a = math.radians(deg) / 2; s, c = math.sin(a), math.cos(a); x, y, z, w = q; return [c * x + s * w, c * y - s * z, c * z + s * y, c * w - s * x]
out = []
for r in L['frames']:
    r = list(r)
    for i, b in enumerate(B):
        if b in UP: r[i * 4:i * 4 + 4] = [round(v, 5) for v in turn(r[i * 4:i * 4 + 4], UP[b])]
    out.append(r)
D['poses']['prop'] = {**L, 'frames': out}; json.dump(D, open(F, 'w'), separators=(',', ':')); f = out[0]; print('spine', f[4:8], 'was', L['frames'][0][4:8], len(D['poses']), 'poses')
