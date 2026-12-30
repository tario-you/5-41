# same.py SHOT SECS FILM ... : every picture of a finished film against a fresh drawing of the same moment; prints blocks of 16 by 2 dots that are darker in the film than drawn
import sys, subprocess, os, numpy as np
O = '/tmp/541/541u/place/short/t'; a = sys.argv[1:]
for s, L, f in zip(a[::3], a[1::3], a[2::3]):
    p = subprocess.Popen(['ffmpeg','-v','error','-i',f,'-f','rawvideo','-pix_fmt','rgb24','-'], stdout=subprocess.PIPE); d = subprocess.Popen([O + '/filmg', s, '1280', '720', '30', L], stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, env={**os.environ, 'ONCE': '1', 'REST': os.environ.get('REST', '30')}); n = 0; bad = []; Z = 1280 * 720 * 3; g = lambda b: np.frombuffer(b, np.uint8).reshape(360, 2, 80, 16, 3).astype(np.float32).mean((1, 3))
    while True:
        x, y = p.stdout.read(Z), d.stdout.read(Z)
        if len(x) < Z or len(y) < Z: break
        e = (g(y) - g(x)).max(2)
        for r, c in zip(*np.where(e > 7)): bad.append((n, int(r) * 2, int(c) * 16, round(float(e[r, c]))))
        n += 1
    print(s, n, 'pictures compared;', len(bad), 'blocks darker in the film', 'worst', max((b[3] for b in bad), default=0), sorted(bad, key=lambda b: -b[3])[:6], flush=True)
