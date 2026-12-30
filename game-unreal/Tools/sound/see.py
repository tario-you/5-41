"""see.py OUT.png FILE.wav... : what each sound looks like: its wave (dB envelope) over its spectrum, 20 Hz to 20 kHz, on one sheet, all to the same scale (SEC=3 seconds)."""
import warnings; warnings.filterwarnings("ignore")
import os, sys, numpy as np, soundfile as sf; from PIL import Image, ImageDraw; from scipy.signal import stft
fs = sys.argv[2:]; SEC = float(os.environ.get('SEC', 3)); C = int(os.environ.get('COLS', 5)); W, H, E = 300, 130, 34; R = -(-len(fs) // C); im = Image.new('RGB', (C * (W + 8) + 8, R * (H + E + 26) + 8), (14, 14, 17)); d = ImageDraw.Draw(im)
ed = np.geomspace(20, 20000, H + 1)
for n, f in enumerate(fs):
    x, r = sf.read(f, always_2d=True); x = x.mean(1); X = 8 + n % C * (W + 8); Y = 8 + n // C * (H + E + 26); full = len(x) / r; x = x[:int(SEC * r)]; pk = np.abs(x).max() + 1e-9; N = 2048; _, _, Z = stft(np.pad(x, (0, max(0, N - len(x)))), r, nperseg=N, noverlap=N - max(64, int(SEC * r / W)), boundary=None, padded=False); P = np.abs(Z) ** 2; fr = np.arange(P.shape[0]) * r / N
    M = np.stack([P[max(1, np.searchsorted(fr, a)):max(2, np.searchsorted(fr, a)) + max(1, np.searchsorted(fr, b) - np.searchsorted(fr, a))].mean(0) for a, b in zip(ed[:-1], ed[1:])])[::-1]; M = np.nan_to_num(M); D = 10 * np.log10(M * fr[1] ** -1 + 1e-14); D -= D.max(); g = np.clip((D + 70) / 70, 0, 1)[:, :W]; rgb = np.stack([np.clip(g * 1.9, 0, 1), np.clip(g * 2 - .7, 0, 1), np.clip(.35 * np.sin(g * 3.1) + np.clip(g * 4 - 3, 0, 1), 0, 1)], -1); im.paste(Image.fromarray((rgb * 255).astype('uint8')), (X, Y + 14 + E))
    h = r * SEC / W; 
    for i in range(W):
        s = x[int(i * h):int((i + 1) * h)]
        if len(s): v = np.clip(1 + 20 * np.log10(np.abs(s).max() + 1e-9) / 60, 0, 1); d.line((X + i, Y + 14 + E, X + i, Y + 14 + E - v * E), fill=(120, 170, 220))
    d.text((X, Y), f"{os.path.basename(f)[:-4][:30]} {full:.1f}s {20*np.log10(pk):.0f}dB", fill=(230, 230, 230))
im.save(sys.argv[1])
