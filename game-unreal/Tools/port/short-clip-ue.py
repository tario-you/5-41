# short-clip-ue.py OUT.json IDLE.json [NAME-IN-IT=NAME-OUT...] : the same as short-clip.py, for Unreal's own recorded people carried onto our bodies (Tools/moves.py), as short-idle.py writes them down
import json, sys, numpy as np
B = ['Spine', 'Spine1', 'Spine2', 'Neck', 'Head', 'LClavicle', 'RClavicle']
def mat(q): x, y, z, w = (q / np.linalg.norm(q, axis=1, keepdims=True)).T; return np.stack([1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w), 2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w), 2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)], 1).reshape(-1, 3, 3)
O = {}; names = dict(a.split('=') for a in sys.argv[3:])
for n, b in json.load(open(sys.argv[2])).items():
    I = {x.replace('Bip01', '').replace('-', '').replace(' ', ''): i for i, x in enumerate(b['bones'])}
    for s, r in b['runs'].items():
        A = np.array(r['frames'], float); left = (A[:, I['LUpperArm'], :3] - A[:, I['RUpperArm'], :3]).mean(0); ahead = (A[:, I['LToe0'], :3] - A[:, I['LFoot'], :3]).mean(0); assert left[0] > 20 and ahead[1] > 3, (left, ahead)   # x to his left, y ahead
        mid = len(A) // 2; row = []
        for j in B: M = mat(A[:, I[j], 3:7]); D = M @ M[mid].T; row.append(np.degrees(np.stack([np.arctan2(-D[:, 0, 1], D[:, 1, 1]), np.arcsin(np.clip(D[:, 2, 1], -1, 1)), np.arctan2(-D[:, 2, 0], D[:, 2, 2])], 1)))
        P = A[:, I['Head'], :3] - A[:, I['Pelvis'], :3]; K = np.concatenate(row + [P - P[mid]], 1); O[names.get(s, s)] = dict(n=len(K), k=K.round(3).tolist())
json.dump(O, open(sys.argv[1], 'w'), separators=(',', ':')); print(list(O), [v['n'] for v in O.values()])
