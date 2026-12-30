"""loud.py FILE.wav... : length, peak, loudness (LUFS, whole file; m: loudest 0.4 s), what share of the power is under 120 Hz and over 4 kHz, and for loops how big the step is where the end meets the beginning (1 = like any other place in it)."""
import sys, os, warnings; warnings.filterwarnings('ignore'); import numpy as np, soundfile as sf, pyloudnorm as pn
for f in sys.argv[1:]:
    x, r = sf.read(f, always_2d=True); n = len(x); m = pn.Meter(r, block_size=.4); y = np.pad(x, ((0, max(0, int(r * .5) - n)), (0, 0))); L = m.integrated_loudness(y)
    k = pn.Meter(r, block_size=.4); b = [k.integrated_loudness(y[i:i + int(.4 * r) + 1]) for i in range(0, min(len(y), r * 6) - int(.4 * r), int(.1 * r))] or [L]; M = max(b)
    s = np.abs(np.fft.rfft(x.mean(1))) ** 2; q = np.fft.rfftfreq(n, 1 / r); t = s[q > 20].sum() + 1e-20; j = ''
    if 'loop' in os.path.basename(f): d = np.abs(np.diff(x.mean(1))); j = f'join {abs(x[0].mean() - x[-1].mean()) / (np.percentile(d, 99) + 1e-9):.2f}'
    print(f'{os.path.basename(f)[:-4]:16}{n / r:6.2f}s pk {20 * np.log10(np.abs(x).max() + 1e-9):6.1f}  LUFS {L:6.1f} m {M:6.1f}  <120Hz {s[(q > 20) & (q < 120)].sum() / t * 100:3.0f}%  >4k {s[q > 4000].sum() / t * 100:3.0f}%  {j}')
