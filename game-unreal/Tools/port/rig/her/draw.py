# draw.py : a small picture of a body from its numbers, on the processor alone
import numpy as np
from PIL import Image
def draw(V, T, UV, img, at, to, mm, w=420, h=520, light=(-.5, .7, .6)):
    at, to = np.array(at, float), np.array(to, float); f = to-at; f /= np.linalg.norm(f); r = np.cross(f, [0, 0, 1.]); r /= np.linalg.norm(r); u = np.cross(r, f); d = V-at; z = d@f; k = mm/36*w; p = np.stack([w/2+(d@r)/z*k, h/2-(d@u)/z*k], 1); tx = np.asarray(img.convert('RGB')).astype(np.float32)/255; S = tx.shape[0]
    fn = np.cross(V[T[:, 1]]-V[T[:, 0]], V[T[:, 2]]-V[T[:, 0]]); key = np.round(V, 3); _, inv = np.unique(key, axis=0, return_inverse=True); inv = inv.reshape(-1); s = np.zeros((inv.max()+1, 3)); [np.add.at(s, inv[T[:, i]], fn) for i in range(3)]; vn = s[inv]; vn /= np.maximum(np.linalg.norm(vn, axis=1, keepdims=True), 1e-9); L = np.array(light)/np.linalg.norm(light); Z = np.full((h, w), 1e9); O = np.full((h, w, 3), .12); sg = -1 if (vn[V[:, 1] > V[:, 1].max()-3]@[0, 1, 0]).mean() < 0 else 1
    for i, t in enumerate(T):
        a, b, c = p[t]; x0, x1 = int(max(0, np.floor(min(a[0], b[0], c[0])))), int(min(w-1, np.ceil(max(a[0], b[0], c[0])))); y0, y1 = int(max(0, np.floor(min(a[1], b[1], c[1])))), int(min(h-1, np.ceil(max(a[1], b[1], c[1]))))
        if x1 < x0 or y1 < y0 or z[t].min() < 1: continue
        D = (b[0]-a[0])*(c[1]-a[1])-(c[0]-a[0])*(b[1]-a[1]); 
        if abs(D) < 1e-9: continue
        X, Y = np.meshgrid(np.arange(x0, x1+1)+.5, np.arange(y0, y1+1)+.5); m1 = ((X-a[0])*(c[1]-a[1])-(c[0]-a[0])*(Y-a[1]))/D; m2 = ((b[0]-a[0])*(Y-a[1])-(X-a[0])*(b[1]-a[1]))/D; m0 = 1-m1-m2; zz = m0*z[t[0]]+m1*z[t[1]]+m2*z[t[2]]; ok = (m0 >= -1e-6) & (m1 >= -1e-6) & (m2 >= -1e-6) & (zz < Z[y0:y1+1, x0:x1+1])
        if not ok.any(): continue
        W = np.stack([m0[ok], m1[ok], m2[ok]], 1); uv = W@UV[i]; n = W@vn[t]*sg; n /= np.linalg.norm(n, axis=1, keepdims=True); col = tx[((1-uv[:, 1])*S).astype(int) % S, (uv[:, 0]*S).astype(int) % S]; sh = .30+.95*np.clip(n@L, 0, 1)+.18*np.clip(-n@np.array([L[0], 0, 0]), 0, 1); Z[y0:y1+1, x0:x1+1][ok] = zz[ok]; O[y0:y1+1, x0:x1+1][ok] = (col**2.2*sh[:, None]*1.25).clip(0, 1)**(1/2.2)
    return Image.fromarray((O*255).astype(np.uint8))
if __name__ == '__main__':
    import glob, os, sys; from PIL import ImageDraw
    ART = sys.argv[1]; L = sorted(glob.glob('cand/*.npz')); o = Image.new('RGB', (420*6, 520*2))
    for k, f in enumerate(L):
        D = np.load(f, allow_pickle=True); n = os.path.basename(f)[:-4]; ok = np.array([x in ('body', 'hair') for x in D['mats']])[D['mat']]; V = D['v'].astype(float); B = [str(b) for b in D['bones']]; e = D['head'][B.index('Bip01 REye')]; i = draw(V, D['t'][ok], D['uv'][ok].astype(float), Image.open(f'{ART}/{n}_colour.png').resize((2048, 2048)), (e[0]-28, 85, e[2]+4), (0, 0, e[2]-3), 62); ImageDraw.Draw(i).text((6, 4), n, fill=(255, 220, 120)); o.paste(i, (420*(k % 6), 520*(k//6)))
    o.save('look/cand.jpg', quality=90); print(len(L))
