# round3.py RAW OUT [W H] : a square picture made the round one of opera glasses: soft black rim, the edge a little unsharp and darker, a thin colour fringe, a faint gleam of brass inside the tube
import sys, numpy as np; from PIL import Image, ImageFilter
def sway(k):   # her breath: the picture drifts by a pixel or two behind the glass, never fast
    t = k/30.; return 1.5*np.sin(2*np.pi*.27*t+.6)+.55*np.sin(2*np.pi*.71*t+2.), 1.2*np.sin(2*np.pi*.23*t+1.9)+.5*np.sin(2*np.pi*.83*t+.3)
def make(raw, k=0, W=1280, H=720):
    d = int(round(H*.965)); s_ = W/1280.; D_ = d*157/150.; im = Image.open(raw).convert('RGB'); n = im.size[0]; dx, dy = sway(k); m0 = (D_-d)/2; f = n/D_; box = ((m0+dx*s_)*f, (m0+dy*s_)*f, (m0+dx*s_+d)*f, (m0+dy*s_+d)*f); a = np.asarray(im.resize((d, d), Image.LANCZOS, box=box), float)/255; im = Image.fromarray((a*255).astype(np.uint8)); bl = np.asarray(im.filter(ImageFilter.GaussianBlur(d*.0045)), float)/255
    y, x = np.mgrid[0:d, 0:d]; r = np.hypot(x-(d-1)/2, y-(d-1)/2)/(d/2); w = np.clip((r-.72)/.28, 0, 1)[..., None]**1.5; a = a*(1-w)+bl*w
    def zoom(ch, q): e = d*(1-1/q)/2; return np.asarray(Image.fromarray(ch.astype(np.float32), 'F').transform((d, d), Image.EXTENT, (e, e, d-e, d-e), Image.BICUBIC), float)
    a = np.stack([zoom(a[..., 0], 1.0030), a[..., 1], zoom(a[..., 2], .9972)], 2).clip(0, 1); a = a+np.array([.010, .012, .017])*np.clip((r-.55)/.45, 0, 1)[..., None]   # stray light in the tube: the rim stays a circle also over black
    a *= (1-.34*np.clip((r-.45)/.55, 0, 1)**2.2)[..., None]; m = np.clip((.982-r)/.026, 0, 1); m = (m*m*(3-2*m))[..., None]; th = np.arctan2(y-(d-1)/2, x-(d-1)/2); g = np.exp(-((r-.990)/.006)**2)*(.022+.06*np.clip(np.cos(th-2.5), 0, 1)**2); a = a*m+g[..., None]*np.array([1, .66, .34])
    o = np.zeros((H, W, 3)); x0, y0 = (W-d)//2, (H-d)//2; o[y0:y0+d, x0:x0+d] = a; return Image.fromarray((o.clip(0, 1)*255+np.random.default_rng(k).uniform(0, 1, o.shape)).clip(0, 255).astype(np.uint8))
if __name__ == '__main__': make(sys.argv[1], int(sys.argv[3]) if len(sys.argv) > 3 else 0).save(sys.argv[2])
