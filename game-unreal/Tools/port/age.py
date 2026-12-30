# /// script
# requires-python = ">=3.11"
# dependencies = ["numpy", "pillow"]
# ///
"""age.py [who ...] : what a life has done to somebody, painted into a copy of their body's picture: grey in the hair, tired eyes, flour, ink, elbows gone thin.
Who gets what is in cast.json (Content/Data), under "paint". A spot is found by where it sits on the body (dump.py), not by where it lies in the picture. Out: Art/cast/WHO.png, 2048, with the hair's cut-out left as it was."""
import sys, os, json, zlib, numpy as np
from PIL import Image, ImageFilter
from concurrent.futures import ProcessPoolExecutor
H = os.path.dirname(os.path.abspath(__file__)); G = os.path.abspath(H + '/../..'); NPZ = '/tmp/541/541u/cast/npz/'; CAST = os.environ.get('CAST', G + '/Content/Data/cast.json'); OUT = G + '/Art/cast/'; N = 1024
ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
def noise(P, f, seed):   # lumps in space, so that nothing breaks at a seam of the picture
    Q = P * f + seed * 7.31; I = np.floor(Q).astype(np.int64); F = Q - I; F = F * F * (3 - 2 * F); r = 0
    for c in range(8):
        o = np.array([c & 1, c >> 1 & 1, c >> 2 & 1]); K = I + o; h = (K[..., 0] * 73856093 ^ K[..., 1] * 19349663 ^ K[..., 2] * 83492791 ^ seed * 2654435761) & 0xffffffff; h = (h ^ h >> 13) * 1274126177 & 0xffffffff; r = r + (h / 4294967295.) * np.prod(np.where(o, F, 1 - F), -1)
    return r.astype(np.float32)
def fbm(P, f, s): return (noise(P, f, s) * .5 + noise(P, f * 2.1, s + 1) * .3 + noise(P, f * 4.3, s + 2) * .2)
def lay(d):   # the picture's spots back on the body: place, which way it faces, and what it is made of
    at = np.zeros((N, N, 3), np.float32); nr = np.zeros((N, N, 3), np.float32); kd = np.full((N, N), -1, np.int8); T = np.stack([d['uv'][..., 0] * N, (1 - d['uv'][..., 1]) * N], -1); n = np.cross(d['p'][:, 1] - d['p'][:, 0], d['p'][:, 2] - d['p'][:, 0]); n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-9
    for t, p, m, k in zip(T, d['p'], n, d['body']):
        lo = np.maximum(np.floor(t.min(0)).astype(int) - 1, 0); hi = np.minimum(np.ceil(t.max(0)).astype(int) + 2, N)
        if (hi <= lo).any() or (hi - lo).max() > N * .8: continue
        x, y = np.meshgrid(np.arange(lo[0], hi[0]) + .5, np.arange(lo[1], hi[1]) + .5); a, b, c = t; D = (b[1] - c[1]) * (a[0] - c[0]) + (c[0] - b[0]) * (a[1] - c[1])
        if abs(D) < 1e-9: continue
        u = ((b[1] - c[1]) * (x - c[0]) + (c[0] - b[0]) * (y - c[1])) / D; v = ((c[1] - a[1]) * (x - c[0]) + (a[0] - c[0]) * (y - c[1])) / D; w = 1 - u - v; q = (u > -.12) & (v > -.12) & (w > -.12)
        s = np.s_[lo[1]:hi[1], lo[0]:hi[0]]; at[s][q] = (u[..., None] * p[0] + v[..., None] * p[1] + w[..., None] * p[2])[q]; nr[s][q] = m; kd[s][q] = k
    return at, nr, kd
def up(a): return np.asarray(Image.fromarray(np.clip(a, 0, 1).astype(np.float32), 'F').resize((2 * N, 2 * N), Image.BILINEAR))
def blur(a, r):
    k = np.exp(-.5 * (np.arange(-3 * r, 3 * r + 1) / r) ** 2); k /= k.sum(); f = lambda v: np.convolve(v, k, 'same'); return np.apply_along_axis(f, 1, np.apply_along_axis(f, 0, a))
def one(who, W):
    b = W['body']; A = os.environ.get('PEOPLE', G + '/Art/people/') + b; R = W['paint']; d = np.load(NPZ + b + '.npz'); J = dict(zip(d['jn'], d['jp'])); at, nr, kd = lay(d); S = zlib.crc32(who.encode()) % 9973
    im = Image.open(A + ('_colour2.png' if os.path.exists(A + '_colour2.png') else '_colour.png')).convert('RGBA').resize((2 * N, 2 * N), Image.LANCZOS); c = np.asarray(im, np.float32) / 255; al = c[..., 3:].copy(); c = c[..., :3].copy(); mk = np.asarray(Image.open(A + '_mask.png').convert('RGBA').resize((N, N), Image.BOX), np.float32) / 255
    cloth, skin = mk[..., 0] * (kd == 0), mk[..., 2] * (1 - mk[..., 0]) * (kd == 0); x, y, z = at[..., 0], at[..., 1], at[..., 2]; k = (J['Head'][2]) / 1.56; hd = J['Head']; far = lambda j: np.linalg.norm(at - J[j], axis=-1) / k; L = up(np.zeros((N, N))) + c.mean(-1); L1 = np.asarray(Image.fromarray(L, 'F').resize((N, N), Image.BOX)); front = ss(.1, .7, -nr[..., 1]); n = lambda f, s=0: fbm(at / k, f, S + s)
    eye = (J['LEye'] + J['REye']) / 2 if 'LEye' in J else hd + np.array([0, -.08, .09]) * k; face = skin * ss(hd[2] - .06 * k, hd[2], z); lit = np.median(L1[(face > .5) & (z < eye[2]) & (nr[..., 1] < -.3)]) if (face > .5).any() else .5
    def put(m, col, much=1.0): m = up(np.clip(m * much, 0, 1))[..., None]; return c * (1 - m) + np.asarray(col, np.float32) * m
    # hair: what is dark on the scalp, the brows and the chin, and the loose hair that is cut out of the picture
    dark = 1 - ss(lit * .55, lit * .86, blur(L1, 2)); crown = (kd == 0) * (1 - ss(.3, .6, mk[..., 0])) * ss(hd[2] - .03 * k, hd[2] + .01 * k, z); scalp = crown * dark * np.maximum(ss(eye[2] + .035 * k, eye[2] + .06 * k, z), ss(.02 * k, .05 * k, y - eye[1] - .02 * k)); brow = face * dark * ss(.004 * k, .010 * k, z - eye[2]) * (1 - ss(.035 * k, .045 * k, z - eye[2])); chin = face * dark * (1 - ss(eye[2] - .055 * k, eye[2] - .035 * k, z)) * (1 - ss(.11, .20, np.asarray(Image.fromarray((c[..., 0] - c[..., 1]).astype(np.float32), 'F').resize((N, N), Image.BOX)))) * (1 if R.get('beard') else 0)
    loose = (kd == 1) * 1.0; temple = ss(.045 * k, .066 * k, np.abs(x - hd[0])) * (1 - ss(eye[2] + .05 * k, eye[2] + .09 * k, z))
    if g := R.get('grey'):   # [how grey, at the temples only (0..1), the grey itself]
        a, t, col = g[0], g[1] if len(g) > 1 else 0, np.array(g[2] if len(g) > 2 else (.60, .59, .57), np.float32); m = np.clip(scalp + loose + brow * .8 + chin, 0, 1) * a * ((1 - t) + t * np.clip(temple * 1.3 + chin * .8, 0, 1)); m = m * (.72 + .55 * n(60, 3)); M = up(np.clip(m, 0, 1))[..., None]; hm = (np.clip(scalp + loose, 0, 1) > .5); base = max(float(L1[hm].mean()) if hm.any() else .2, .05); soft = np.asarray(Image.fromarray(blur(L1, 4).astype(np.float32), 'F').resize((2 * N, 2 * N), Image.BILINEAR)); tone = (np.clip(.92 + .75 * (L / (soft + .02) - 1), .45, 1.35) * np.clip(.80 + .20 * soft / base, .7, 1.06))[..., None]; c = c * (1 - M) + col * tone * M
    if v := R.get('hair'): M = up(np.clip(scalp + loose + brow * .6, 0, 1))[..., None]; hm = (np.clip(scalp + loose, 0, 1) > .5); base = max(float(L1[hm].mean()) if hm.any() else .2, .04); c = c * (1 - M) + np.clip(.45 + .55 * L / base, .3, 1.9)[..., None] * np.array(v, np.float32) * M
    if v := R.get('front'):   # [colour, how much]: what lies over his forehead has gone another colour, from the powder; behind the ears it is still his
        f = np.clip(scalp + loose, 0, 1) * (1 - ss(.045 * k, .105 * k, y - eye[1])) * (.55 + .9 * n(70, 8)) * ss(eye[2] + .02 * k, eye[2] + .05 * k, z); M = up(np.clip(f * (v[1] if len(v) > 1 else 1), 0, 1))[..., None]; hm = (np.clip(scalp + loose, 0, 1) > .5); base = max(float(L1[hm].mean()) if hm.any() else .2, .04); M = M * np.clip(1.9 - L / base, .15, 1)[..., None]; c = c * (1 - M) + np.clip(.35 + .65 * L / base, .3, 1.25)[..., None] * np.array(v[0], np.float32) * M   # (where the skin shows through, at the hair line, it stays skin: a bright rim stood there)
    if a := R.get('bare', 0):   # nothing on her lips, no black round her eyes, nothing in her ears
        fc = (face > .5) & (z < eye[2] - .02 * k) & (z > eye[2] - .05 * k) & (nr[..., 1] < -.3) & (np.abs(x - eye[0]) > .02 * k); c1 = np.dstack([np.asarray(Image.fromarray(c[..., i].astype(np.float32), 'F').resize((N, N), Image.BOX)) for i in range(3)]); tone = np.median(c1[fc], 0) if fc.any() else np.array([.6, .45, .38], np.float32)
        lip = face * np.exp(-((x - eye[0]) / (.030 * k)) ** 4 - ((z - eye[2] + .066 * k) / (.017 * k)) ** 4) * ss(.02, .10, (c1[..., 0] - c1[..., 1]) - (tone[0] - tone[1])); M = up(np.clip(lip * a, 0, 1))[..., None] * .62; c = c * (1 - M) + (c.mean(-1, keepdims=True) * .55 + tone.mean() * .45) / tone.mean() * tone * np.array([1.0, .90, .88], np.float32) * M
        lid = face * sum(np.exp(-(np.linalg.norm((at - J[e]) * np.array([1, .6, 1.25]), axis=-1) / (.021 * k)) ** 4) for e in ('LEye', 'REye') if e in J) * (1 - ss(lit * .40, lit * .80, L1)) * (1 - ss(.012 * k, .018 * k, z - eye[2])); M = up(np.clip(lid * a, 0, 1))[..., None] * .55; c = c * (1 - M) + tone * .72 * M
        ear = (1 - np.clip(scalp + loose, 0, 1)) * (kd == 0) * ss(.055 * k, .065 * k, np.abs(x - hd[0])) * np.exp(-((z - eye[2] + .040 * k) / (.022 * k)) ** 4) * ss(.12, .25, np.abs(c1 / (c1.sum(-1, keepdims=True) + 1e-3) - tone / tone.sum()).sum(-1)); c = put(ear * a, tone * .88)
    if a := R.get('age', 0):   # what the picture already has of lines, deeper; bags under the eyes; red in the cheeks and the nose
        hf = L - np.asarray(Image.fromarray(blur(L1, 5).astype(np.float32), 'F').resize((2 * N, 2 * N), Image.BILINEAR)); F = up(face * (1 - np.clip(scalp + brow, 0, 1)))[..., None]; c = c * (1 + F * a * np.clip(hf * 3.2, -.45, .12)[..., None])
        for e in ('LEye', 'REye'):
            if e in J: q = at - J[e]; m = face * np.exp(-(q[..., 0] / (.017 * k)) ** 2 - ((q[..., 2] + .015 * k) / (.0075 * k)) ** 2) * (q[..., 1] < .02 * k); c = c * (1 - up(m * .34 * a)[..., None] * np.array([.55, .95, .75], np.float32))
        nose = np.exp(-((x - eye[0]) / (.018 * k)) ** 2 - ((z - eye[2] + .037 * k) / (.016 * k)) ** 2); chk = np.exp(-((np.abs(x - eye[0]) - .037 * k) / (.017 * k)) ** 2 - ((z - eye[2] + .040 * k) / (.017 * k)) ** 2); m = face * front * (nose * .8 + chk) * (.4 + .9 * n(90, 5)); c = c * (1 - up(m * .24 * a)[..., None] * np.array([.05, .62, .55], np.float32)); c = c * (1 - up(face * ss(.52, .72, n(55, 9)) * .16 * a)[..., None] * np.array([.5, .9, 1], np.float32))
    if v := R.get('soap'):   # [side -1 or 1, how thick]: shaving soap on one half of his face, up to the cheekbone and down to the throat, with the edge the razor left and one clean stroke in it
        q = (x - eye[0]) * v[0] / k; h = (z - eye[2]) / k; m = np.clip(face * 1.6, 0, 1) * ss(-.55, -.25, -nr[..., 1]) * ss(-.002, .004, q + .006 * (n(120, 21) - .5)) * (1 - ss(-.036, -.028, h + .35 * np.clip(q - .03, 0, .05) + .012 * (n(70, 22) - .5))) * ss(-.150, -.138, h + .010 * (n(60, 23) - .5)) * (1 - np.exp(-((q - .012) / .017) ** 4 - ((h + .066) / .008) ** 4))   # (not on his lips)
        m = m * (1 - .9 * np.exp(-((q - .047) / .0075) ** 4) * (1 - ss(-.075, -.068, h)) * ss(-.125, -.118, h)); M = up(ss(.18, .42, m) * (v[1] if len(v) > 1 else 1))[..., None]; c = c * (1 - M) + np.array([.96, .955, .93], np.float32) * up(.88 + .26 * n(210, 24))[..., None] * M
    if a := R.get('stubble', 0): m = face * front * (1 - ss(eye[2] - .062 * k, eye[2] - .040 * k, z)) * ss(hd[2] - .075 * k, hd[2] - .04 * k, z) * (.6 + .6 * n(260, 2)); c = c * (1 - up(m * a * .40)[..., None] * np.array([1, .92, .80], np.float32))
    if a := R.get('plain', 0):   # a pattern woven out of the cloth: the middle value of what is around keeps the edges of lapel, tie and shirt, and loses the lines of a check (an officer in an office suit, 12-28)
        r = 25; md = np.dstack([np.asarray(Image.fromarray((np.asarray(Image.fromarray(c[..., i].astype(np.float32), 'F').resize((N, N), Image.BOX)) * 255).clip(0, 255).astype(np.uint8)).filter(ImageFilter.MedianFilter(r)).resize((2 * N, 2 * N), Image.BILINEAR), np.float32) / 255 for i in range(3)]); w_ = np.random.default_rng(S).normal(0, 1, (2 * N, 2 * N)).astype(np.float32); M = up(cloth * a)[..., None]; c = c * (1 - M) + md * (1 + .05 * w_[..., None] + .10 * (up(n(120, 6)) - .5)[..., None]) * M
    # cloth: lighter, thinner and shiny-grey where it rubs; and it goes in the same places on everybody
    el = sum(np.exp(-(far(s + 'Forearm') / .075) ** 2) * ss(-.03, .03, (y - J[s + 'Forearm'][1]) / k) for s in 'LR'); arm = [np.clip(((at - J[s + 'Forearm']) @ (J[s + 'Hand'] - J[s + 'Forearm'])) / np.sum((J[s + 'Hand'] - J[s + 'Forearm']) ** 2), -1, 2) * (np.sign(x) == np.sign(J[s + 'Hand'][0])) * (far(s + 'Hand') < .34) for s in 'LR']; cuff = sum(ss(.74, .96, t) for t in arm); fore = sum(ss(.05, .3, t) for t in arm); knee = sum(np.exp(-(far(s + 'Calf') / .095) ** 2) for s in 'LR') * front if 'LCalf' in J else 0 * z
    seam = cloth * ss(.02, .10, np.abs(L1 - blur(L1, 3)) / (blur(L1, 3) + .05))
    if a := R.get('worn', 0):
        m = cloth * np.clip(el * 1.15 + cuff * .75 + knee * .8 + seam * .5, 0, 1) * (.45 + .9 * n(38, 1)); M = up(np.clip(m * a, 0, 1))[..., None]; g = c.mean(-1, keepdims=True); c = c * (1 - M) + np.clip(g * 1.35 + .075, 0, 1) * np.array([1.04, 1, .93], np.float32) * M; c = c * (1 - up(cloth * ss(.50, .75, n(9, 7)) * .30 * a)[..., None])
    for q in R.get('on', []):   # [where, colour, how much, how coarse, how sharp]: things that have come off on them
        w, col, much = q[:3]; f = q[3] if len(q) > 3 else 26; e = q[4] if len(q) > 4 else .16; t = n(f, 11 + len(w)); belly = front * ss(J['Pelvis'][2] - .62 * k, J['Pelvis'][2] + .05 * k, z) * (1 - ss(hd[2] - .30 * k, hd[2] - .16 * k, z)) * (1 - ss(.17 * k, .27 * k, np.abs(x)))
        P_ = {'front': cloth * belly, 'chest': cloth * front * ss(J['Pelvis'][2] + .16 * k, J['Pelvis'][2] + .30 * k, z) * (1 - ss(.13 * k, .20 * k, np.abs(x))), 'sleeves': cloth * fore, 'cuffs': cloth * cuff, 'right': cloth * ss(.80, .97, arm[1]), 'hands': skin * sum(ss(.9, 1.0, t_) for t_ in arm), 'fingers': skin * ss(1.0, 1.25, arm[1]), 'face': face * (1 - np.clip(scalp, 0, 1)), 'legs': cloth * (1 - ss(J['Pelvis'][2] - .30 * k, J['Pelvis'][2] - .1 * k, z)), 'shoulders': cloth * ss(.45, .85, nr[..., 2]) * ss(hd[2] - .25 * k, hd[2] - .12 * k, z), 'all': cloth}[w]
        lim = 1 - min(much, 1) * .72; c = put(P_ * ss(lim - e, lim + e, t * .62 + P_ * .38) * min(1, much * 1.15), col)
    out = np.dstack([np.clip(c, 0, 1), al]); os.makedirs(OUT, exist_ok=True); Image.fromarray((out * 255 + .5).astype(np.uint8), 'RGBA').save(f'{OUT}{who}.png', compress_level=4); return who, b, round(float(lit), 2), int((scalp > .5).sum()), int((cloth > .5).sum())
if __name__ == '__main__':
    C = json.load(open(CAST, encoding='utf8')); P = {v['paint'].get('as', k): v for k, v in C['people'].items() if 'paint' in v and 'body' in v}; want = sys.argv[1:] or list(P); miss = {P[w]['body'] for w in want if not os.path.exists(NPZ + P[w]['body'] + '.npz')}
    if miss: os.system(f'nice blender -b --factory-startup --python "{H}/dump.py" -- {NPZ} {" ".join(miss)} 2>&1 | grep -E "DUMP|Error"')
    with ProcessPoolExecutor(4) as X:
        for r in X.map(one, want, [P[w] for w in want]): print(*r, flush=True)
