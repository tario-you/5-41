# Two garments, two dyes. The first pass split them by height, which left torn hems; every garment is its own patch of the texture, so split them by patch.
#   <Blender's own python> hem.py NAME...     (needs ImageMagick; edits public/assets/ppl/NAME_m.png and the brightness means in NAME.ppl)
import json, os, struct, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from brow import D, load, save, lin, blur1
ROLLED = {'Male_Adult_06', 'Pyjama_01', 'Pyjama_02', 'Pyjama_03'}; Y = np.array([.2126, .7152, .0722], np.float32)
for n in sys.argv[1:]:
    b = open(D + n + '.ppl', 'rb').read(); l = struct.unpack('<I', b[:4])[0]; h = json.loads(b[4:4 + l]); B = 4 + l; L = h['lods'][0]
    if not h['mode'].startswith('legs'): print(n, 'mode', h['mode'], 'left alone'); continue
    I = np.frombuffer(b, np.uint16, L['i'][1], B + L['i'][0]); U = np.frombuffer(b, np.uint16, L['uv'][1], B + L['uv'][0]).reshape(-1, 2) / 65535; P = np.frombuffer(b, np.float32, L['p'][1], B + L['p'][0]).reshape(-1, 3)
    mk = load(D + n + '_m.png'); Hh, Ww = mk.shape[:2]; im = load(D + n + '_c.jpg'); s = im.shape[0] // Hh; c = lin(im.reshape(Hh, s, Ww, s, 3).mean((1, 3))); lu = c @ Y; ch = c / np.maximum(c.sum(2, keepdims=True), 1e-4)
    T = np.concatenate([I[p[1]:p[1] + p[2]] for p in L['parts'] if p[0] == 'body']).reshape(-1, 3); par = np.arange(L['n'])
    def f(a):
        while par[a] != a: par[a] = par[par[a]]; a = par[a]
        return a
    for t in T: a = f(t[0]); par[f(t[1])] = a; par[f(t[2])] = a
    isl = np.zeros((Hh, Ww), np.int32); xy = np.stack([U[:, 0] * Ww, (1 - U[:, 1]) * Hh], 1)
    for t in T: # paint each patch with its number, a little past its edge
        q = xy[t]; k = f(t[0]) + 1; x0, y0 = np.floor(q.min(0) - 3).astype(int).clip(0); x1, y1 = np.ceil(q.max(0) + 4).astype(int); gx, gy = np.meshgrid(np.arange(x0, min(x1, Ww)) + .5, np.arange(y0, min(y1, Hh)) + .5); d = (q[1, 0] - q[0, 0]) * (q[2, 1] - q[0, 1]) - (q[2, 0] - q[0, 0]) * (q[1, 1] - q[0, 1])
        if abs(d) < 1e-6: continue
        e = 2.5 * np.sqrt(((q - np.roll(q, 1, 0)) ** 2).sum(1)).max() / abs(d); u = ((gx - q[0, 0]) * (q[2, 1] - q[0, 1]) - (q[2, 0] - q[0, 0]) * (gy - q[0, 1])) / d; v = ((q[1, 0] - q[0, 0]) * (gy - q[0, 1]) - (gx - q[0, 0]) * (q[1, 1] - q[0, 1])) / d; r = isl[y0:min(y1, Hh), x0:min(x1, Ww)]; inn = (u > -1e-3) & (v > -1e-3) & (u + v < 1.001); r[inn] = k; o = (u > -e) & (v > -e) & (u + v < 1 + e) & (r == 0); r[o] = k
    for _ in range(14): # and out into the padding, so nothing bleeds in from far away
        for ax, st in ((0, 1), (0, -1), (1, 1), (1, -1)): q = np.roll(isl, st, ax); isl = np.where(isl == 0, q, isl)
    isl[:int(Hh * .2) - 2] = 0; isl[:, Ww // 2:] = 0; R, G, S = (mk[..., i] > .5 for i in range(3)); hand = S & (lu > np.percentile(lu[S], 50)); hsk = np.median(ch[hand], 0); hl = np.median(lu[hand]); skin = (np.linalg.norm(ch - hsk, axis=2) < .085) & (lu > hl * .25); out = []
    for k in np.unique(isl)[1:]:
        m = isl == k; r, g, sk = (m & R).sum(), (m & G).sum(), (m & S).sum()
        if r + g < 60: continue
        if sk and sk < .45 * (r + g + sk): bad = m & S & ~skin; S[bad] = False; (R if r > g else G)[bad] = True
        if sk and n in ROLLED: S |= m & (np.linalg.norm(ch - hsk, axis=2) < .10) & (lu > hl * .12) # one sleeve pushed up
        up = r > g; (G if up else R)[m] = False; (R if up else G)[m & ~S & ~((mk.sum(2) < .4) & m)] = True; R &= ~(m & S); G &= ~(m & S); out.append(f"{'top' if up else 'legs'}:{r}/{g}/{sk}")
    M = np.stack([R, G, S], 2).astype(np.float32); W = Ww // 2; w0 = int(Hh * .2); sm = np.stack([blur1(blur1(M[..., i], 1.1, 0), 1.1, 1) for i in range(3)], 2); mk[w0:, :W] = sm[w0:, :W]; save(mk, D + n + '_m.png'); In = (isl > 0); In[:w0] = False; In[:, W:] = False; mean = list(h['mean']); old = mean[:2]; mean[0] = round(float(lu[R & In].mean()), 4) if (R & In).any() else mean[0]; mean[1] = round(float(lu[G & In].mean()), 4) if (G & In).any() else mean[1]; h['mean'] = mean
    j = json.dumps(h, separators=(',', ':')).encode(); j += b' ' * (-(len(j) + 4) % 16); open(D + n + '.ppl', 'wb').write(struct.pack('<I', len(j)) + j + b[B:]); print(n, out, 'mean', old, '->', mean[:2])
