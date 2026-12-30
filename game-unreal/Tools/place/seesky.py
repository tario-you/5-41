# /// script
# dependencies = ["numpy","opencv-python-headless"]
# ///
# seesky.py OUT.jpg A.hdr B.hdr ... : what each sky looks like, seen all round, one under another, with its numbers
import sys, cv2, numpy as np
rows = []
for f in sys.argv[2:]:
    a = cv2.imread(f, cv2.IMREAD_UNCHANGED)[..., ::-1].astype(np.float32); h, w = a.shape[:2]; l = a @ np.array([.2126, .7152, .0722], np.float32); k = np.unravel_index(l.argmax(), l.shape); up = a[:h // 2]; hz = a[int(h * .46):h // 2].mean((0, 1)); zen = a[:h // 8].mean((0, 1))
    print(f.split('/')[-1], (w, h), 'max %.0f' % l.max(), 'sun at u %.3f, up %.0f deg' % (k[1] / w, 90 - 180 * k[0] / h), 'half', up.mean((0, 1)).round(3), 'horizon', hz.round(3), 'top', zen.round(3))
    b = a / max(1e-6, np.percentile(l[:h // 2], 60)) * .35; b = b * (1 + b / 16) / (1 + b); b = np.clip(b, 0, 1) ** (1 / 2.2); b = cv2.resize(b, (1600, 800), interpolation=cv2.INTER_AREA)[100:470]; b = (b * 255).astype(np.uint8).copy(); cv2.putText(b, f.split('/')[-1], (12, 30), 0, .8, (255, 255, 255), 2); rows.append(b)
cv2.imwrite(sys.argv[1], np.vstack(rows)[..., ::-1], [cv2.IMWRITE_JPEG_QUALITY, 88])
