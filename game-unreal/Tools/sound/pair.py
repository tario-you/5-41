"""pair.py OUT.png OLD.wav NEW.wav : two mixes of the same stretch, one over the other, to one scale: how loud it is, and which pitches it is made of, over time."""
import sys, numpy as np, soundfile as sf; from scipy.signal import stft; from PIL import Image, ImageDraw, ImageFont
W, H, EH, L = 1400, 280, 80, 70; im = Image.new('RGB', (W + L + 20, 2 * (H + EH + 66) + 30), (17, 18, 22)); d = ImageDraw.Draw(im); F, f2 = (ImageFont.truetype('/System/Library/Fonts/Helvetica.ttc', s) for s in (24, 15)); ramp = np.array([(12, 12, 20), (50, 25, 90), (150, 45, 95), (235, 110, 60), (255, 235, 170)], float); ed = np.geomspace(30, 16000, H + 1)
for n, (f, name) in enumerate(zip(sys.argv[2:4], ('Before: computed', 'Now: cut from recordings'))):
    x, r = sf.read(f, always_2d=True); x = x.mean(1); sec = len(x) / r; Y = 10 + n * (H + EH + 66); d.text((L, Y), name, font=F, fill=(240, 240, 240)); Y += 34; hop = int(len(x) / W)
    for i in range(W): v = np.clip(1 + 20 * np.log10(np.abs(x[i * hop:(i + 1) * hop]).max() + 1e-9) / 45, 0, 1); d.line((L + i, Y + EH, L + i, Y + EH - v * EH), fill=(120, 170, 220))
    Y += EH + 6; q, _, Z = stft(x, r, nperseg=4096, noverlap=4096 - hop); P = np.abs(Z)[:, :W] ** 2 * q[:, None]; ix = np.searchsorted(q, ed); M = np.stack([P[a:max(b, a + 1)].mean(0) for a, b in zip(ix[:-1], ix[1:])])[::-1]; M = 10 * np.log10(M + 1e-12); M = np.clip((M - M.max() + 50) / 50, 0, 1) * 4; k = np.minimum(M.astype(int), 3); c = ramp[k] + (ramp[k + 1] - ramp[k]) * (M - k)[..., None]; im.paste(Image.fromarray(c.astype(np.uint8)), (L, Y))
    for hz, s in ((60, '60 Hz'), (250, '250'), (1000, '1 kHz'), (4000, '4 kHz'), (12000, '12 kHz')): y = Y + H - H * np.log(hz / 30) / np.log(16000 / 30); d.text((8, y - 8), s, font=f2, fill=(170, 170, 170)); d.line((L - 6, y, L, y), fill=(170, 170, 170))
    for t in range(0, int(sec) + 1, 5): d.text((L + min(t / sec * W, W - 26), Y + H + 2), f'{t} s', font=f2, fill=(170, 170, 170))
im.save(sys.argv[1])
