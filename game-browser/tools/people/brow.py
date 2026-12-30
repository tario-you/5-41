# The hard hats came off, but the shadow they cast is painted into the skin. Finds that line across each forehead and lifts what is above it.
#   <Blender's own python> brow.py NAME...     (needs ImageMagick; edits public/assets/ppl/NAME_c.jpg, _cs.jpg and _m.png)
import subprocess, sys, os
import numpy as np
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../public/assets/ppl/')
def load(f):
    w, h = map(int, subprocess.check_output(['magick', 'identify', '-format', '%w %h', f]).split()); return np.frombuffer(subprocess.check_output(['magick', f, '-depth', '8', 'rgb:-']), np.uint8).reshape(h, w, 3).astype(np.float32) / 255
def save(a, f, *o): subprocess.run(['magick', '-size', f'{a.shape[1]}x{a.shape[0]}', '-depth', '8', 'rgb:-', *o, f], input=(np.clip(a, 0, 1) * 255 + .5).astype(np.uint8).tobytes(), check=True)
lin = lambda c: np.where(c < .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4); enc = lambda c: np.where(c < .0031308, c * 12.92, 1.055 * np.clip(c, 0, 9) ** (1 / 2.4) - .055)
ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
def blur1(a, s, ax=0): r = int(s * 3); k = np.exp(-.5 * (np.arange(-r, r + 1) / s) ** 2); k /= k.sum(); return np.apply_along_axis(lambda v: np.convolve(np.pad(v, r, 'edge'), k, 'valid'), ax, a)
FALL = {'Construction_Male_02': (420, 700)}
for n in sys.argv[1:] if __name__ == '__main__' else []:
    im = load(D + n + '_c.jpg'); H = lin(im[0:2048, 2048:4096]); lum = H @ np.array([.2126, .7152, .0722], np.float32); L = np.log(lum + .004); y0, y1 = 880, 1090
    c = np.cumsum(np.pad(L, ((1, 0), (0, 0))), 0); m = lambda a, b: (c[y0 + b:y1 + b] - c[y0 + a:y1 + a]) / (b - a); E = blur1(m(3, 18) - m(-18, -3), 14, 1); X = np.arange(2048); Y = np.arange(y0, y1); E[(np.abs(X[None] - 1024) < 380) & (Y[:, None] > 1000)] = -1 # not the eyebrows
    S = np.zeros_like(E); B = np.zeros(E.shape, int); S[:, 0] = E[:, 0]                              # the brightest continuous step from one side to the other
    for x in range(1, 2048):
        q = np.stack([np.pad(S[:, x - 1], (2, 2), constant_values=-1e9)[k:k + E.shape[0]] - .02 * abs(k - 2) for k in range(5)]); b = q.argmax(0); S[:, x] = E[:, x] + q.max(0); B[:, x] = np.arange(E.shape[0]) + b - 2
    p = np.zeros(2048, int); p[-1] = S[:, -1].argmax()
    for x in range(2047, 0, -1): p[x - 1] = B[p[x], x]
    line = blur1((p + y0).astype(np.float32), 5); r = np.stack([[(H[int(line[x]) + 9:int(line[x]) + 36, x, k].mean() + .002) / (H[int(line[x]) - 36:int(line[x]) - 9, x, k].mean() + .002) for k in range(3)] for x in range(2048)]); r = np.clip(np.exp(blur1(np.log(r), 34)), 1, 2.1)
    t = line[None] - np.arange(2048)[:, None]; T0, T1 = FALL.get(n, (190, 430)); w = ss(-4, 4, t) * (1 - ss(T0, T1, t)); H2 = H * (1 + (r[None] - 1) * w[..., None]); im[0:2048, 2048:4096] = enc(H2); print(n, 'line', line[[300, 700, 1024, 1350, 1750]].round(), 'lift at centre', r[1024].round(2)); save(im, D + n + '_c.jpg', '-quality', '93')
    mk = load(D + n + '_m.png'); s = mk.shape[1] / 4096; h2, w2 = int(2048 * s), int(2048 * s); M = mk[0:h2, w2:w2 * 2]; l2 = (H2 @ np.array([.2126, .7152, .0722], np.float32)).reshape(h2, int(1 / s), w2, int(1 / s)).mean((1, 3)); yy, xx = np.mgrid[0:h2, 0:w2] / s; skin = np.median(l2[int(980 * s):int(1010 * s), int(960 * s):int(1090 * s)]); fore = (np.abs(xx - 1024) < 470) & (yy < 1010) & (yy > 640)
    if n == 'Construction_Male_03': g = np.where(fore & (blur1(blur1(l2, 2, 0), 2, 1) > skin * .36), 0, M[..., 1]); g = blur1(blur1(g, 1.5, 0), 1.5, 1); M[..., 2] = np.clip(M[..., 2] + M[..., 1] - g, 0, 1); M[..., 1] = g; mk[0:h2, w2:w2 * 2] = M; save(mk, D + n + '_m.png')
    subprocess.run(['magick', D + n + '_c.jpg', '-resize', '1024x640!', '-quality', '90', D + n + '_cs.jpg'], check=True)
