# /// script
# requires-python = ">=3.11"
# dependencies = ["numpy", "pillow"]
# ///
"""plain.py : the soldiers' uniforms still wore, under the dye, the modern camouflage they were scanned in, a flag and a name tape: faint in the picture, plain to see once our own cloth was laid over it (12-28, 4:52 AM). This leaves every piece of cloth its own colour and its broad shading, nothing finer: weave and folds come from the surface. Writes NAME_colour2.png, which soldiers.py prefers"""
import glob, os, numpy as np
from concurrent.futures import ThreadPoolExecutor
from PIL import Image
A = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../Art/people/')
def one(f):
    n = os.path.basename(f)[:-11]; im = Image.open(f).convert('RGBA'); a = np.asarray(im).copy(); H = a.shape[0]; k = np.asarray(Image.open(f'{A}{n}_mask.png').convert('RGB').resize((H, H), 0))[..., 0] > 128
    body = np.zeros(k.shape, bool); body[H // 2:, :H // 2] = True; tile = np.zeros(k.shape, bool); tile[:H // 2] = True; b, t = k & body, k & tile; mean = np.median(a[b][:, :3], 0).astype(np.float32); was = a[b][:, :3].astype(np.float32).std(0).mean()
    # broad shading only: blurred over the cloth alone, so skin and boots do not bleed into it
    s = 48; lo = lambda q: np.asarray(Image.fromarray(q).resize((s, s), Image.BOX).resize((H, H), Image.BICUBIC), np.float32); w = lo(b.astype(np.float32)); out = a[..., :3].astype(np.float32)
    for c in range(3): d = lo(np.where(b, out[..., c] - mean[c], 0).astype(np.float32)) / np.maximum(w, .02); out[..., c] = np.where(b, mean[c] + np.clip(d, -.3 * mean[c], .3 * mean[c]), np.where(t, mean[c], out[..., c]))
    a[..., :3] = np.clip(out, 0, 255).astype(np.uint8); Image.fromarray(a, 'RGBA').save(f'{A}{n}_colour2.png', compress_level=3); return f'{n}: spread in the cloth {was:.1f} to {a[b][:, :3].astype(np.float32).std(0).mean():.1f} of 255' + (', and its pouches' if t.any() else '')
with ThreadPoolExecutor(4) as x: [print(l) for l in x.map(one, sorted(sum((glob.glob(A + k + '_*_colour.png') for k in ('soldier', 'enemy', 'masked', 'muffled')), [])))]
