# old.py : adds a posture to Content/Data/poses.json: "old", how the ones who have stood in line for years stand: the back bent, the head up again to see who is talking. Out of "queue"; safe to run twice. (12-28)
import json, math, sys
p = sys.argv[1] if len(sys.argv) > 1 else 'Content/Data/poses.json'; D = json.load(open(p)); q = D['poses']['queue']
def about_x(a): return (math.sin(a / 2), 0, 0, math.cos(a / 2))
def mul(a, b): ax, ay, az, aw = a; bx, by, bz, bw = b; return [aw * bx + ax * bw + ay * bz - az * by, aw * by - ax * bz + ay * bw + az * bx, aw * bz + ax * by - ay * bx + az * bw, aw * bw - ax * bx - ay * by - az * bz]
F = []
for f in q['frames']:
    f = list(f); f[4:8] = [round(v, 4) for v in mul(about_x(math.radians(14)), f[4:8])]; f[8:12] = [round(v, 4) for v in mul(about_x(math.radians(-5)), f[8:12])]; F.append(f)
D['poses']['old'] = {**q, 'frames': F}; json.dump(D, open(p, 'w'), separators=(',', ':')); print('old:', len(F), 'pictures,', len(D['poses']), 'postures')
