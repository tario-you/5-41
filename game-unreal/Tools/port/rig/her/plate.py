# plate.py CROPS PLATE OUT CUT N : lays the rendered part of each picture on one whole picture of the still room, soft at the edges
import sys, numpy as np; from PIL import Image
D, PL, OUT, CUT, N = sys.argv[1:6]; import os; os.makedirs(OUT, exist_ok=True); p = np.asarray(Image.open(PL).convert('RGB'), float); H, W = p.shape[:2]; a, b, c, d = (float(x) for x in CUT.split(',')); worst = 0
for k in range(int(N)):
    i = Image.open(f'{D}/{k:03d}.png').convert('RGB'); w, h = i.size; x0 = int(round(a*W)); y0 = H-int(round(d*H)); x0, y0 = min(x0, W-w), min(y0, H-h); q = np.asarray(i, float); yy, xx = np.mgrid[0:h, 0:w]; e = np.minimum.reduce([xx, w-1-xx, yy, np.where(y0+h >= H-1, 99, h-1-yy)]); m = np.clip(e/14, 0, 1)[..., None]; m = m*m*(3-2*m); o = p.copy(); r = o[y0:y0+h, x0:x0+w]; ed = (e < 14) & (e > 2); worst = max(worst, float(np.abs(q-r).mean(2)[ed].mean())); o[y0:y0+h, x0:x0+w] = r*(1-m)+q*m; Image.fromarray((o+.5).clip(0, 255).astype(np.uint8)).save(f'{OUT}/{k:03d}.png')
print('pictures', N, 'edge against the room, worst mean of 255:', round(worst, 2))
