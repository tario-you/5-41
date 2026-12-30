# dash.py FILM... : dashes the graphics chip leaves: a block of 16 by 2 dots darker than the picture before AND after it, and than its four neighbours, which agree among themselves. (A thing that moves fails the last test)
import sys, subprocess, numpy as np
for f in sys.argv[1:]:
    w, h = map(int, subprocess.check_output(['ffprobe','-v','error','-select_streams','v:0','-show_entries','stream=width,height','-of','csv=p=0',f]).decode().strip().split(',')[:2]); p = subprocess.Popen(['ffmpeg','-v','error','-i',f,'-f','rawvideo','-pix_fmt','rgb24','-'], stdout=subprocess.PIPE); K = []; n = 0; out = []
    while True:
        b = p.stdout.read(w * h * 3)
        if len(b) < w * h * 3: break
        a = np.frombuffer(b, np.uint8).reshape(h, w, 3); K.append(a[:h//2*2, :w//16*16].reshape(h//2, 2, w//16, 16, 3).astype(np.float32).mean((1, 3))); K = K[-3:]
        if len(K) == 3:
            m = K[1][2:-2, 1:-1]; N = np.stack([K[1][:-4, 1:-1], K[1][4:, 1:-1], K[1][2:-2, :-2], K[1][2:-2, 2:]]); t = np.minimum(K[0], K[2])[2:-2, 1:-1] - m; same = (N.max(0) - N.min(0)).max(2) < np.maximum(6, .25 * N.mean(0).max(2)); d = same & (((N.min(0) - m) > 5) & (t > 5)).any(2)
            for y, x in zip(*np.where(d)): out.append((n - 1, int(y) * 2 + 4, int(x) * 16 + 16, round(float((N.min(0) - m)[y, x].max()))))
        n += 1
    print(f.split('/')[-1], n, 'pictures,', len(out), 'dashes', out[:14], flush=True)
