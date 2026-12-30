# gate.py [poses.json] : two postures for Content/Data/poses.json, safe to run twice. "gate": sits on the ground with his back against a wall, the left leg straight out, the right knee up, hands on his thighs, breathing. "gateweak": the same man eleven minutes later, sunk, his head on one side, his hands on the ground.
# A joint's turn is seen from the whole body (FFFAnimProxy::Take), x to his left, y up, z the way he faces. Put him with Y = 0: the posture sits on the ground by itself. "sit" is made for a chair, 36 cm lower his shins stood in the earth (12-29)
import json, math, sys
p = sys.argv[1] if len(sys.argv) > 1 else 'Content/Data/poses.json'; D = json.load(open(p))
def q(x=0, y=0, z=0):   # degrees: x bends him forward (a leg: minus lifts it to the front), z tips him to his right, y turns him to his left; x first
    def m(a, b): ax, ay, az, aw = a; bx, by, bz, bw = b; return (aw * bx + ax * bw + ay * bz - az * by, aw * by - ax * bz + ay * bw + az * bx, aw * bz + ax * by - ay * bx + az * bw, aw * bw - ax * bx - ay * by - az * bz)
    h = lambda a: (math.sin(math.radians(a) / 2), math.cos(math.radians(a) / 2)); X, Y, Z = h(x), h(y), h(z); return m((0, Y[0], 0, Y[1]), m((0, 0, Z[0], Z[1]), (X[0], 0, 0, X[1])))
def frames(n, how):
    F = []
    for i in range(n):
        a = i / n; b = .5 - .5 * math.cos(2 * math.pi * min(1, a / .42)) if a < .42 else 0; b = math.sin(math.pi * a / .38) ** 2 if a < .19 else (math.cos(math.pi * (a - .19) / 1.1) ** 2 if a < .74 else 0)   # in quickly, out slowly, and then nothing for a while
        f = [v for name in ('hips', 'spine', 'head', 'armL', 'foreL', 'armR', 'foreR', 'thighL', 'shinL', 'thighR', 'shinR', 'handL', 'handR', 'footL', 'footR') for v in how(b)[name]]; e = how(b)['head']; F.append([round(v, 5) for v in [*f, *e, *e, 0, how(b)['up'], 0]])
    return F
def gate(b): return dict(up=.133, hips=q(-20), spine=q(-13 - 2.2 * b, 0, 1.5), head=q(3 - 1.0 * b), armL=q(-13 - 1.5 * b, 0, 9 + 1.2 * b), foreL=q(-58, -22), armR=q(-15 - 1.5 * b, 0, -9 - 1.2 * b), foreR=q(-66, 20), thighL=q(-90, 9), shinL=q(-91, 9), thighR=q(-114, -9), shinR=q(-65, -8), handL=q(-72, -26), handR=q(-80, 22), footL=q(-66, 26), footR=q(-3, -12))
def weak(b): return dict(up=.132, hips=q(-27), spine=q(-9 - 1.3 * b, 0, 6), head=q(17 - .7 * b, 6, 15), armL=q(3 - b, 0, 13 + .6 * b), foreL=q(-14, 0, 9), armR=q(-4 - b, 0, -8 - .6 * b), foreR=q(-24, 8, -4), thighL=q(-91, 13), shinL=q(-91.5, 13), thighR=q(-99, -15), shinR=q(-82, -19), handL=q(-34, 0, 6), handR=q(-44, 8, -4), footL=q(-58, 36), footR=q(-34, -34))
D['poses']['gate'] = dict(fps=5, armed=False, hip=.95, frames=frames(20, gate)); D['poses']['gateweak'] = dict(fps=5, armed=False, hip=.95, frames=frames(14, weak)); json.dump(D, open(p, 'w'), separators=(',', ':')); print('gate, gateweak:', len(D['poses']), 'postures')
