# /// script
# requires-python = ">=3.11"
# dependencies = ["numpy", "pillow"]
# ///
"""strands.py : four women had their loose strands dyed grey and the hair painted on their heads left blonde or brown: stripes, plain to see in the bread queue (12-28, 12:11 PM). This gives the strands the colour of the head they hang from, each strand's own light and dark kept. Writes NAME_strands.png, which soldiers.py takes for the colour. The painted people of Content/Who bring pictures of their own and are not touched. The man in long johns has bits of scalp in the picture of his strands, pale spots at the back of his head in the sun: they get the colour of the hair round them"""
import os, numpy as np
from PIL import Image
Image.MAX_IMAGE_PIXELS = None; A = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../Art/people/')
for n in ('granny_Business_Female_02', 'granny_Female_Adult_11', 'granny_Female_Adult_13', 'granny_Female_Adult_14'):
    im = Image.open(f'{A}{n}_colour.png').convert('RGBA'); a = np.asarray(im).copy(); H = a.shape[0]; t = a[int(H * .375):H // 2, :H // 8]; head = a[int(H * .54):int(H * .68), int(H * .51):int(H * .60), :3].reshape(-1, 3).astype(float)
    head = np.median(head[head.sum(1) > 60], 0); s = t[..., :3].astype(float); m = t[..., 3] > 128; L = s.mean(-1); k = L / L[m].mean(); t[..., :3] = np.clip(head * (k[..., None] ** .8), 0, 255); Image.fromarray(a, 'RGBA').save(f'{A}{n}_strands.png', compress_level=3); print(n, 'strands', s[m].mean(0).round(), 'to', t[m][:, :3].mean(0).round())
n = 'undressed_Male_Adult_06'; im = Image.open(f'{A}{n}_colour.png').convert('RGBA'); a = np.asarray(im).copy(); H = a.shape[0]
for y0, y1, x0, x1 in ((.375, .5, 0, .125),):
    t = a[int(H * y0):int(H * y1), int(H * x0):int(H * x1)]; s = t[..., :3].astype(float); L = s.mean(-1); m = L > 12; hair = np.median(s[m], 0); lim = np.percentile(L[m], 50) * 1.5; skin = m & (L > lim * .8) & (s[..., 0] - s[..., 2] > 38) & (s[..., 0] / np.maximum(s[..., 1], 1) > 1.17); pale = np.asarray(Image.fromarray((skin * 255).astype(np.uint8)).resize((t.shape[1] // 8, t.shape[0] // 8), 4).resize((t.shape[1], t.shape[0]), 2)).astype(float) / 255; w = np.clip((pale - .35) / .3, 0, 1)[..., None]
    t[..., :3] = np.clip(s * (1 - w) + hair * np.clip(L / np.median(L[m]), .6, 1.35)[..., None] * w, 0, 255); print(n, 'hair', hair.round(), 'pale share %.3f' % float((w[..., 0] > .5)[m].mean()))
Image.fromarray(a, 'RGBA').save(f'{A}{n}_strands.png', compress_level=3)
