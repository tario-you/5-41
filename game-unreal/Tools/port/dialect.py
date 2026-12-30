# /// script
# requires-python = ">=3.12"
# dependencies = ["numpy", "soundfile"]
# ///
"""dialect.py : a few speakers from Google's UK and Ireland English Dialect recordings (OpenSLR 83, CC BY-SA 4.0), only the clips wanted, out of zips of up to 800 MB"""
import csv, io, json, random, sys, urllib.request, zipfile, collections, concurrent.futures as cf
import numpy as np, soundfile as sf
OUT = '/tmp/541/fish/dia'
class Far(io.RawIOBase):   # a file far away, read a piece at a time
    def __init__(s, u): s.u, s.p = u, 0; s.n = int(urllib.request.urlopen(urllib.request.Request(u, method='HEAD'), timeout=30).headers['Content-Length'])
    def seekable(s): return True
    def readable(s): return True
    def tell(s): return s.p
    def seek(s, o, w=0): s.p = o if w == 0 else s.p + o if w == 1 else s.n + o; return s.p
    def readinto(s, b):
        if s.p >= s.n: return 0
        e = min(s.n, s.p + max(len(b), 1)); d = urllib.request.urlopen(urllib.request.Request(s.u, headers={'Range': f'bytes={s.p}-{e - 1}'}), timeout=60).read(); b[:len(d)] = d; s.p += len(d); return len(d)
def f0(y, r):
    y = y[::max(1, r // 16000)]; r = r // max(1, r // 16000); n, h = int(.04 * r), int(.01 * r); f = np.lib.stride_tricks.sliding_window_view(y, n)[::h] * np.hanning(n); e = 20 * np.log10(np.sqrt((f ** 2).mean(1)) + 1e-7); ac = np.fft.irfft(np.abs(np.fft.rfft(f, 2 * n)) ** 2)[:, :n]; lo, hi = int(r / 420), int(r / 65); k = ac[:, lo:hi].argmax(1) + lo; v = (e > e.max() - 25) & (ac[np.arange(len(k)), k] > .5 * ac[:, 0]); p = r / k[v]
    return float(np.median(p)) if v.sum() > 5 else 0, float(np.std(12 * np.log2(p / np.median(p)))) if v.sum() > 5 else 0, float(np.percentile(e, 95) - np.percentile(e, 5))
def one(kind):
    z = zipfile.ZipFile(io.BufferedReader(Far(f'https://www.openslr.org/resources/83/{kind}.zip'), 1 << 20)); N = z.namelist(); idx = [n for n in N if n.endswith('.csv')]; wav = {n.rsplit('/', 1)[-1][:-4]: n for n in N if n.endswith('.wav')}; words = {}
    for n in idx:
        for r in csv.reader(io.StringIO(z.read(n).decode('utf8'))): words[r[1].strip()] = r[2].strip()
    who = collections.defaultdict(list); [who['_'.join(k.split('_')[:2])].append(k) for k in wav]; rows = []; random.seed(5)
    for s, ks in sorted(who.items()):
        good = sorted((k for k in ks if 55 < len(words.get(k, '')) < 110), key=lambda k: -z.getinfo(wav[k]).file_size / max(1, len(words[k])))[len(ks) // 3:]   # not the slowest readers' slowest lines
        for k in random.sample(good, min(2, len(good))):
            y, r = sf.read(io.BytesIO(z.read(wav[k])), dtype='float32'); y = y if y.ndim == 1 else y.mean(1); m, sp, snr = f0(y, r); sf.write(f'{OUT}/{k}.flac', y, r); rows.append(dict(kind=kind, who=s, clip=k, secs=round(len(y) / r, 1), f0=round(m), lively=round(sp, 2), clean=round(snr), pace=round(len(words[k]) / (len(y) / r), 1), words=words[k]))
    return kind, {s: len(k) for s, k in who.items()}, rows
R = []
with cf.ThreadPoolExecutor(4) as ex:
    for kind, n, rows in ex.map(one, sys.argv[1:]): print(kind, len(n), 'speakers'); R += rows
json.dump(R, open(f'{OUT}/index.json', 'w')); [print(f"{r['who']:11} {r['clip'][-8:]} {r['secs']:5} s  f0 {r['f0']:4} lively {r['lively']:5} clean {r['clean']:3} pace {r['pace']:5} {r['words'][:60]}") for r in R]
