# tick.py OUT.png : mattress ticking, the blue stripes of every army bed: 1 repeat = 90 cm. Woven, slept on, washed too seldom
import sys, numpy as np, cv2
N = 1024; R = np.random.default_rng(5); x, y = np.meshgrid(np.arange(N) / N, np.arange(N) / N)
def noise(a, b, g=1.0): f = np.fft.fft2(R.standard_normal((N, N))); u, v = np.fft.fftfreq(N)[None] * N, np.fft.fftfreq(N)[:, None] * N; n = np.real(np.fft.ifft2(f * np.exp(-((u * a) ** 2 + (v * b) ** 2) * 2))); return n / n.std() * g
col = np.ones((N, N, 3)) * np.array([.50, .455, .37]); u = (x * 18 + noise(.02, .10, .012)) % 1; blue = np.array([.060, .085, .135]); w = lambda c, h: 1 / (1 + np.exp((np.abs(u - c) - h) / .008))
s = np.clip(w(.5, .10) + w(.32, .022) + w(.68, .022), 0, 1) * np.clip(.80 + noise(.004, .02, .10), .3, 1); col = col * (1 - s[..., None]) + blue * s[..., None]
col *= (1 + .055 * np.sin((x + y) * 2 * np.pi * 256) + noise(.0008, .006, .05) + noise(.006, .0008, .05))[..., None]; wash = np.clip(noise(.05, .12) * .5 + .4, 0, 1); col *= (1 - .22 * wash)[..., None]
sweat = np.clip(noise(.10, .16) - .7, 0, 1.2); e = np.exp(-((sweat - .12) / .05) ** 2); col = col * (1 - .35 * np.clip(sweat, 0, 1) - .22 * e)[..., None] + np.array([.10, .070, .030]) * (.30 * np.clip(sweat, 0, 1) + .12 * e)[..., None]
cv2.imwrite(sys.argv[1], (np.clip(col, 0, 1) ** (1 / 2.2) * 255 + .5).astype(np.uint8)[..., ::-1])
