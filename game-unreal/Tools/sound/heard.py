"""heard.py : for every sound in Art/sound, how loud it is (LUFS, its loudest 0.4 s), how long it is and for how many seconds it is really heard (until it stays 26 dB under its own top). Writes Tools/sound/heard.json, which mix.py works with."""
import collections, glob, json, os, re, sys, warnings; warnings.filterwarnings('ignore'); from pathlib import Path; import numpy as np, soundfile as sf; from scipy.signal import lfilter
G = Path(__file__).resolve().parents[2]; O = {}
def kw(x, r):   # the ear's weighting of BS.1770
    f0, g, q = 1681.974450955533, 3.999843853973347, .7071752369554196; K = np.tan(np.pi * f0 / r); Vh = 10 ** (g / 20); Vb = Vh ** .4996667741545416; a0 = 1 + K / q + K * K; x = lfilter([(Vh + Vb * K / q + K * K) / a0, 2 * (K * K - Vh) / a0, (Vh - Vb * K / q + K * K) / a0], [1, 2 * (K * K - 1) / a0, (1 - K / q + K * K) / a0], x, axis=0)
    f0, q = 38.13547087602444, .5003270373238773; K = np.tan(np.pi * f0 / r); a0 = 1 + K / q + K * K; return lfilter([1, -2, 1], [1, 2 * (K * K - 1) / a0, (1 - K / q + K * K) / a0], x, axis=0)
if __name__ == '__main__':
    for f in sorted(glob.glob(str(G / 'Art/sound/*.wav'))):
        x, r = sf.read(f, always_2d=True); x = np.repeat(x, 2, 1) if x.shape[1] == 1 else x; k = Path(f).stem; h = int(.02 * r); e = np.array([np.abs(x[i:i + h]).max() for i in range(0, len(x), h)]); a = np.where(e > e.max() * 10 ** (-26 / 20))[0]
        y = (kw(np.pad(x, ((0, max(0, int(.5 * r) - len(x))), (0, 0))), r) ** 2).sum(1); c = np.concatenate([[0], np.cumsum(y)]); w = int(.4 * r); O[k] = [round(float(-.691 + 10 * np.log10(max((c[w:] - c[:-w]).max() / w, 1e-12))), 1), round(len(x) / r, 2), round((a[-1] + 1) * .02, 2)]
    (G / 'Tools/sound/heard.json').write_text(json.dumps(O)); by = collections.defaultdict(list); [by[k if k.startswith(('loop', 'music')) else re.sub(r'\d$', '', k)].append(v) for k, v in O.items()]
    for b, v in by.items(): print(f'{b:14}{len(v)}x {np.mean([q[0] for q in v]):6.1f} LUFS, {np.mean([q[1] for q in v]):5.1f} s long, heard {np.mean([q[2] for q in v]):5.1f} s')
