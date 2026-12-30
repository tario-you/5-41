# /// script
# dependencies = ["numpy","opencv-python-headless"]
# ///
# smoke.py OUTDIR : what the far smoke is torn with. smoke_n.png: R big billows, G small ones, B smaller still, each repeating
import sys, cv2, numpy as np; N = 512; R = np.random.default_rng(7); fx, fy = np.meshgrid(np.fft.rfftfreq(N, 1 / N), np.fft.fftfreq(N, 1 / N)); f = np.hypot(fx, fy)
def nz(lo, p): q = np.fft.rfft2(R.normal(size=(N, N))) * np.where(f >= lo, 1 / np.maximum(f, 1) ** p, 0); r = np.fft.irfft2(q, s=(N, N)); r /= r.std(); return r
def billow(lo): a = sum(np.abs(nz(lo * 2 ** i, 2.4)) * .55 ** i for i in range(4)); a = 1 - (a - a.min()) / np.ptp(a); return np.argsort(np.argsort(a.ravel())).reshape(N, N) / N ** 2
cv2.imwrite(sys.argv[1] + '/smoke_n.png', (np.dstack([billow(12), billow(6), billow(2)]) * 255).astype(np.uint8))
