# fbm.py : Art/look/fbm.png, four sheets of the cloud the blood at the edge of his sight is drawn from, eight cells across and without a seam, made once.
# Worked out anew for every point of his screen it took the graphics chip 3.7 milliseconds of a frame (12-28, 6:22 AM); read from here it is four looks into a picture
import numpy as np, subprocess, os
N, C = 512, 8; y, x = np.mgrid[0:N, 0:N] / N * C; out = []
def cloud(px, py, cells, seed):
    g = np.random.default_rng(seed).random((cells, cells)); i, j = np.floor(px).astype(int), np.floor(py).astype(int); f, h = px - i, py - j; f, h = f * f * (3 - 2 * f), h * h * (3 - 2 * h)
    a = lambda u, v: g[v % cells, u % cells]; return (a(i, j) * (1 - f) + a(i + 1, j) * f) * (1 - h) + (a(i, j + 1) * (1 - f) + a(i + 1, j + 1) * f) * h
for k in range(4): out.append(sum(.5 ** (o + 1) * cloud(x * 2 ** o + .37 * o * C, y * 2 ** o + .61 * o * C, C * 2 ** o, 541 + 17 * k + o) for o in range(4)))
A = np.clip(np.stack(out, -1), 0, 1); print('from', A.min().round(3), 'to', A.max().round(3), 'middle', A.mean().round(3), 'seam', np.abs(A[:, 0] - A[:, -1]).max().round(3))
p = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../Art/look/fbm.png')
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgba', '-s', f'{N}x{N}', '-i', '-', p], input=(A * 255).round().astype(np.uint8).tobytes(), check=True); print(os.path.getsize(p))
