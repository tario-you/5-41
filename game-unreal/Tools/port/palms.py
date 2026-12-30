# /// script
# requires-python = ">=3.11"
# dependencies = ["numpy", "pillow", "scipy"]
# ///
"""palms.py [name ...] : pale palms were taken for cloth, and the uniform's dye ran over them. Closes the holes in the hands' part of the mask (NAME_mask2.png) and grows the skin round them across (NAME_colour2.png). Run after plain.py and wear.py."""
import sys, glob, os, numpy as np
from PIL import Image
from scipy import ndimage as nd
A = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../Art/people/'); want = sys.argv[1:]
for f in sorted(glob.glob(A + '*_colour2.png')):
    n = os.path.basename(f)[:-12]
    if want and not any(n.startswith(w) for w in want): continue
    m = np.asarray(Image.open(f'{A}{n}_mask2.png').convert('RGBA')).copy(); S = m.shape[0]; y0, x1 = int(.86 * S), S // 2; part = m[y0:, :x1]; skin = (part[..., 2] > 128) & (part[..., 0] < 128); boot = (part[..., 2] < 60) & (part[..., 0] < 60)
    pad = np.pad(skin, 12); full = nd.binary_fill_holes(nd.binary_closing(pad, iterations=5))[12:-12, 12:-12] & ~boot; new = nd.binary_dilation(full & ~skin, iterations=3) & full
    if not new.any(): print(n, 'no holes'); continue
    for ch, v in ((0, 0), (1, int(np.median(part[..., 1][skin]))), (2, 255), (3, 128)): c = part[..., ch]; c[new] = v
    Image.fromarray(m, 'RGBA').save(f'{A}{n}_mask2.png', compress_level=3)
    im = Image.open(f).convert('RGBA'); c = np.asarray(im).copy(); q = c.shape[0] // S; big = np.kron(nd.binary_dilation(new, iterations=3) & full, np.ones((q, q), bool)); good = np.kron(nd.binary_erosion(skin, iterations=2), np.ones((q, q), bool)) & ~big
    box = c[int(.86 * S) * q:, :x1 * q, :3].astype(np.float32); w = good.astype(np.float32); out = np.zeros_like(box); left = np.ones(w.shape, np.float32)
    for s in (6, 14, 34, 80):   # the nearest skin first, then from further off
        d = nd.gaussian_filter(w, s * q / 2); k_ = np.clip(d * 6, 0, 1) * left
        for i in range(3): out[..., i] += k_ * nd.gaussian_filter(box[..., i] * w, s * q / 2) / np.maximum(d, 1e-4)
        left -= k_
    grain = box.mean(2) - nd.gaussian_filter(box.mean(2), 3 * q); r = np.random.default_rng(541); g = nd.gaussian_filter(r.standard_normal(w.shape).astype(np.float32), .8 * q); g *= .55 * grain[good].std() / g.std(); soft = nd.gaussian_filter(big.astype(np.float32), 2 * q)[..., None]
    box = box * (1 - soft) + np.clip(out / np.maximum(1 - left, .2)[..., None] + g[..., None], 0, 255) * soft; c[int(.86 * S) * q:, :x1 * q, :3] = box.astype(np.uint8); Image.fromarray(c, 'RGBA').save(f, compress_level=3); print(n, 'closed', int(new.sum()), 'points of', S)
