# /// script
# requires-python = ">=3.11"
# dependencies = ["numpy", "pillow"]
# ///
"""headpics.py OUT NAME=BASE+DONOR[:size] ... : the pictures for a soldier with another man's head (heads.py): the head's quarter from the one, uniform, hands and boots from the other, and his hands in the colour of his new face"""
import os, sys, json, numpy as np
from PIL import Image
Image.MAX_IMAGE_PIXELS = None; A = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../Art/people/'); OUT = sys.argv[1].rstrip('/') + '/'
def pic(n, *w):
    f = next(f'{A}{n}_{x}.png' for x in w if os.path.exists(f'{A}{n}_{x}.png')); return Image.open(f)
def cheek(a): H = a.shape[0]; q = np.concatenate([a[int(H * .62):int(H * .66), int(H * x):int(H * (x + .035)), :3].reshape(-1, 3) for x in (.685, .78)]); return np.median(q.astype(np.float32), 0)
for s in sys.argv[2:]:
    n, r = s.split('='); r, size = (r.split(':') + ['4096'])[:2]; b, d = r.split('+')[:2]; size = int(size); M = {}; j = f'{OUT}{n}.json'; du = json.load(open(j))['eye'] if os.path.exists(j) else [0, 0]
    for w, names in (('mask2', ('mask2', 'mask')), ('normal', ('normal',)), ('colour2', ('colour2', 'colour'))):
        x = pic(b, *names); y = pic(d, *(('colour',) if w == 'colour2' else names)); H = 4096; mode = 'RGBA' if 'A' in x.mode or 'A' in y.mode else 'RGB'; x, y = (np.asarray(q.convert(mode).resize((H, H), 1) if q.size != (H, H) else q.convert(mode)).copy() for q in (x, y)); M[w] = x
        if w == 'colour2':
            k = np.clip(cheek(y) / np.maximum(cheek(x), 1), .3, 3.2); skin = M['mask2'][:, :H // 2, 2:3].astype(np.float32) / 255; skin[:H // 2] = 0; c = x[:, :H // 2, :3].astype(np.float32); x[:, :H // 2, :3] = np.clip(c * (1 + skin * (k - 1)), 0, 255)
        if any(du): u0, u1, v0, v1 = (int(q * H) for q in (.600, .664, .001, .067)); du_, dv_ = int(round(du[0] * H)), int(round(du[1] * H)); y[H - v1:H - v0, u0:u1] = y[H - v1 + dv_:H - v0 + dv_, u0 - du_:u1 - du_].copy()   # his eyes, to where everybody has them
        x[H // 2:, H // 2:] = y[H // 2:, H // 2:]; im = Image.fromarray(x, mode); (im.resize((size, size), 1) if size != H else im).save(f'{OUT}{n}_{w}.png', compress_level=3)
    print(n, 'hands times', k.round(2), size)
