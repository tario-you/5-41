# /// script
# requires-python = ">=3.11"
# dependencies = ["numpy", "pillow", "scipy"]
# ///
"""spilt.py [-dry] [-look FILE] : whoever painted the scanned cap black took dark hairs of the face for cap: Bram had two torn black patches for eyebrows, with coat dye and wool on them, to be seen by everybody he spoke to (12-28, 7:16 PM).
Every piece of cap that is not the cap becomes skin and hair again, in NAME_colour2.png and in NAME_mask2.png. The scan (sleep-of-nations/public/assets/ppl) is grey in the same places, but its hairs are still there as light and dark: their pattern is laid in, and the colour comes over the edge from the skin around (Poisson). Run after plain.py, wear.py and palms.py; a second run finds nothing."""
import sys, os, glob, numpy as np
from PIL import Image
from scipy import ndimage as nd, sparse as sp
from scipy.sparse.linalg import spsolve
Image.MAX_IMAGE_PIXELS = None; H_ = os.path.dirname(os.path.abspath(__file__)); A = H_ + '/../../Art/people/'; P = H_ + '/../../../sleep-of-nations/public/assets/ppl/'; dry = '-dry' in sys.argv; look = sys.argv[sys.argv.index('-look') + 1] if '-look' in sys.argv else None; rows = []
def heal(box, org, big):   # inside big: the hairs of org, the colours of box at its edge
    out = box.copy(); Lo = np.log(org @ np.array([.3, .59, .11], np.float32) + 8); grey = nd.binary_opening(np.ptp(org, 2) < 22, iterations=2); band = nd.binary_dilation(grey, iterations=3) & ~nd.binary_erosion(grey, iterations=3); lab, k = nd.label(big)
    fine = lambda q: q - nd.gaussian_filter(q, 5); L0 = np.log(box @ np.array([.3, .59, .11], np.float32) + 8); near_ = nd.binary_dilation(big, iterations=26) & ~nd.binary_dilation(big, iterations=6) & (box.mean(2) > 40); inn_ = nd.binary_erosion(grey, iterations=4) & big; gain = float(np.clip(fine(L0)[near_].std() / max(fine(Lo)[inn_].std(), 1e-3), 1, 4)) if inn_.any() and near_.any() else 1.; heal.gain = gain   # (the grey step had washed them out)
    for i, w in enumerate(nd.find_objects(lab), 1):
        w = tuple(slice(max(0, t.start - 2), t.stop + 2) for t in w); r = lab[w] == i; h, wd = r.shape; edge = np.zeros_like(r); edge[0] = edge[-1] = True; edge[:, 0] = edge[:, -1] = True; r &= ~edge; idx = -np.ones(r.shape, int); idx[r] = np.arange(r.sum()); y, x = np.nonzero(r); N = len(y)
        if not N: continue
        b = np.log(box[w] + 8); B = np.zeros((N, 3)); I, J, V = [np.arange(N)], [np.arange(N)], [np.full(N, 4.)]; lo, bd, gr = Lo[w], band[w], grey[w]
        for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)):
            yy, xx = y + dy, x + dx; g = np.where(bd[y, x] | bd[yy, xx], 0, (lo[y, x] - lo[yy, xx]) * np.where(gr[y, x] & gr[yy, xx], gain, 1)); B += g[:, None]; q_ = idx[yy, xx]; ins = q_ >= 0; I.append(np.arange(N)[ins]); J.append(q_[ins]); V.append(np.full(ins.sum(), -1.)); B[~ins] += b[yy[~ins], xx[~ins]]
        M = sp.csc_matrix((np.concatenate(V), (np.concatenate(I), np.concatenate(J))), shape=(N, N)); Z = spsolve(M, B); t = out[w]; t[y, x] = np.clip(np.exp(Z) - 8, 0, 255); out[w] = t
    return out
for f in sorted(sum((glob.glob(A + k + '_Military_*_colour2.png') for k in ('soldier', 'enemy', 'masked', 'muffled')), [])):
    n = os.path.basename(f)[:-12]; scan = P + n.split('_', 1)[1] + '_c.jpg'
    if not os.path.exists(scan): continue
    m = np.asarray(Image.open(f'{A}{n}_mask2.png').convert('RGBA')).copy(); S = m.shape[0]; y0, y1, x0 = int(.5 * S), int(.70 * S), S // 2; part = m[y0:y1, x0:]; cap = part[..., 0] > 100
    core = nd.binary_opening(np.pad(cap, 20, mode='edge'), nd.generate_binary_structure(2, 1), iterations=14)[20:-20, 20:-20]; true = nd.binary_dilation(core, iterations=6) & cap; Y = np.arange(y0, y1)[:, None]; spill = cap & ~true & (Y > .56 * S)
    lab, k = nd.label(spill); size = nd.sum(spill, lab, range(1, k + 1)); touch = nd.maximum(nd.binary_dilation(true, iterations=2), lab, range(1, k + 1)) if k else []
    keep = np.zeros(k + 1, bool); keep[1:] = [not t or s > 150 for s, t in zip(size, touch)]; spill = keep[lab]
    if not spill.any(): print(n, 'clean'); continue
    wide = nd.binary_dilation(spill, iterations=4) & ~nd.binary_dilation(true, iterations=2); near = nd.distance_transform_edt(wide | cap, return_distances=False, return_indices=True); fixed = part.copy(); fixed[wide] = part[near[0], near[1]][wide]; m[y0:y1, x0:] = fixed
    im = Image.open(f).convert('RGBA'); c = np.asarray(im).copy(); q = c.shape[0] // S; o = np.asarray(Image.open(scan).convert('RGB')); o = o[-c.shape[0] // 2:]; assert o.shape[:2] == (c.shape[0] // 2, c.shape[1]), o.shape   # the scan's lower part lies as ours does
    box = c[y0 * q:y1 * q, x0 * q:, :3].astype(np.float32); org = o[(y0 - S // 2) * q:(y1 - S // 2) * q, x0 * q:].astype(np.float32); big = np.kron(wide, np.ones((q, q), bool)); ring = nd.binary_dilation(big, iterations=10 * q) & ~np.kron(nd.binary_dilation(cap, iterations=3), np.ones((q, q), bool))
    off = np.abs(box[ring] - org[ring]).mean(); new = heal(box, org, big); print(n, 'spilt', int(spill.sum()), 'points of', S, 'in', int(keep.sum()), 'pieces, hairs times %.1f; beside them' % heal.gain, 'scan and picture differ by %.2f of 255' % off)
    if look: a, b = int(.09 * S) * q, int(.15 * S) * q; l, r = int(.15 * S) * q, int(.35 * S) * q; rows.append(np.hstack([z[a:b, l:r] for z in (box, new)]).astype(np.uint8))
    c[y0 * q:y1 * q, x0 * q:, :3] = new.astype(np.uint8)
    if not dry: Image.fromarray(c, 'RGBA').save(f, compress_level=3); Image.fromarray(m, 'RGBA').save(f'{A}{n}_mask2.png', compress_level=3)
if look and rows: Image.fromarray(np.vstack(rows)).save(look)
