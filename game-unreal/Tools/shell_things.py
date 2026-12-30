# /// script
# dependencies = ["numpy","scipy","pillow"]
# ///
# shell_things.py OUTDIR [LOOK.jpg] : the shell he fills all day and the one that lands on you, made here out of numbers: turned steel under worn paint, a copper band, a brass fuse, its lot number through a stencil, and the chalk.
# Until 12-28, 9:55 AM it was a cylinder in one flat colour, and he has it in front of his face for three minutes. Same size, same place, same names (/Game/Props/shellbody, fuse, shelldrawn1-6, dud, dudclean). Metres, y up, standing on 0, the chalk faces +z. For Tools/shell_in.py
import sys, os; here = os.path.dirname(os.path.abspath(__file__)); OUT = sys.argv[1]; LOOK = sys.argv[2] if len(sys.argv) > 2 else ''; sys.argv = ['things.py', OUT, 'none']; exec(open(here + '/place/things.py').read().split("want = lambda")[0]); from PIL import Image, ImageDraw, ImageFont; import io
def out(h, name, *a): global O; O = f'{OUT}/{name}'; os.makedirs(O, exist_ok=True); h.save(name, *a)
N = 2048; g = np.random.default_rng(541)
# ---- its outline, foot to nose: (radius, height)
k = np.linspace(0, 1, 26); og = np.stack([.095 * np.cos(k * 1.2) ** .8, .40 + k * .2], -1)
foot = [(.0820, 0), (.0885, .0008), (.0908, .0032), (.0916, .0080), (.0944, .0300), (.0950, .0400), (.0950, .0580), (.0941, .0596), (.0941, .0606)]; band = [(.0974, .0610), (.0983, .0622), (.0983, .0682), (.0972, .0692), (.0972, .0708), (.0983, .0718), (.0983, .0782), (.0972, .0792), (.0972, .0808), (.0983, .0818), (.0983, .0874), (.0974, .0887)]
side = [(.0941, .0892), (.0941, .0903), (.0950, .0920)] + [(.0950, y) for y in np.linspace(.12, .36, 9)] + [(.0953, .3705), (.0953, .3990)] ; lip = [(.0418, .6018), (.0404, .6032), (.0310, .6034), (.0291, .6020)]
P = np.array(foot + band + side + og.tolist()[1:] + lip); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; long = d[-1]; V = .02 + .96 * d / long; at = lambda y: np.interp(y, P[:, 1], V); round_ = 2 * pi * .095; px, py = round_ / N, long / .96 / N   # how much of it one point of the picture is, in metres
def turned(p, v, n=96): p = np.asarray(p, float); a = np.linspace(0, 1, n + 1); q = np.stack([-p[:, None, 0] * np.sin(2 * pi * a), np.broadcast_to(p[:, None, 1], (len(p), n + 1)), -p[:, None, 0] * np.cos(2 * pi * a)], -1); return q, grid(len(p), n + 1), np.stack(np.broadcast_arrays(a[None], np.asarray(v)[:, None]), -1)
def body(o, sc=1.0):
    o.add(*[x if i else x * sc for i, x in enumerate(turned(P, V))]); q, i, u = turned([(0, .0016), (.030, .0016), (.0315, 0), (.0820, 0)], [.002, .008, .009, .020]); o.add(q * sc, i[:, ::-1], u)   # its foot
    z = np.arange(41); t = np.stack([.0291 - .0007 * (z % 2), .6020 - z * .0012], -1); q, i, u = turned(np.r_[t, [[.0284, .5530]], [[.0284, .5200]], [[0, .5200]]], np.linspace(.985, .998, 44), 64); o.add(q * sc, i, u); return o   # and the thread the fuse goes into
def fuse(o, sc=1.0, up=0.0, m=0):
    p = [(.0290, -.0110), (.0290, -.0062), (.0352, -.0060), (.0360, -.0050), (.0360, .0046), (.0352, .0058), (.0330, .0060), (.0330, .0068), (.0342, .0072), (.0342, .0150), (.0332, .0158), (.0326, .0158), (.0326, .0166), (.0334, .0172), (.0322, .0240), (.0310, .0248), (.0304, .0248), (.0304, .0256), (.0312, .0262)] + [(.0312 - .0128 * q ** .9, .0262 + .0245 * q) for q in np.linspace(.08, 1, 9)] + [(.0176, .0512), (.0176, .0524)] + [(.0184 * np.cos(q), .0530 + .0150 * np.sin(q)) for q in np.linspace(.05, pi / 2, 9)]
    q, i, u = turned(p, np.linspace(0, .08, len(p)), 72); q = q.copy(); a = np.arctan2(q[..., 0], q[..., 2]); milled = (np.abs(q[..., 1]) < .0052) & (np.hypot(q[..., 0], q[..., 2]) > .0355); ring = (q[..., 1] > .0072) & (q[..., 1] < .0150); w = 1 - milled * (.018 * (np.arange(73) % 2)) - ring * .010 * (np.abs(((a / (2 * pi) * 24) % 1) - .5) < .10); q[..., 0] *= w; q[..., 2] *= w
    o.add((q + [0, up, 0]) * sc, i, u * [.22, 1.0], (0, .4, 0, 0), m); return o
o = Heap(); body(o); out(o, 'shellbody', 38, 1e-9); [out(o, f'shelldrawn{i}', 38, 1e-9) for i in range(1, 7)]; o = Heap(); fuse(o); out(o, 'fuse', 38, 1e-9)
for n in ('dud', 'dudclean'): o = Heap(); body(o, 1.5); fuse(o, 1.5, .60, 1); out(o, n, 38, 1e-9)
# ---- its skin. x goes once round it (.5 is where the chalk is), y from foot to nose, foot at the top of the picture as the game wants it
f32 = np.float32; pn = lambda sx, sy, s=0: (lambda z: (z - z.mean()) / z.std())(gf(np.random.default_rng(541 + s).normal(size=(N, N)).astype(f32), (sy, sx), mode=('nearest', 'wrap'))); st = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1)); mix = lambda a, b, t: a * (1 - t) + b * t
row = (np.arange(N) + .5) / N; Y = np.interp(row, V, P[:, 1])[:, None].astype(f32); X = ((np.arange(N) + .5) / N)[None].astype(f32); big, mid, fine, dust = pn(120, 90, 1), pn(26, 22, 2), pn(5, 5, 3), pn(1.1, 1.1, 4); streak = pn(2.2, 60, 5); brush = pn(70, 1.6, 6); lathe_ = np.random.default_rng(9).normal(size=(N, 1)).astype(f32); lathe_ = gf(lathe_, (.8, 0)); lathe_ /= lathe_.std()
near = lambda y, w: np.exp(-((Y - y) / w) ** 2); cu = ((Y > .0606) & (Y < .0889)).astype(f32); edge = near(.0035, .0045) * 1.5 + near(.0600, .0035) * .9 + near(.0905, .0032) * .9 + near(.385, .016) * .55 + near(.6015, .006) * 1.6 + near(.30, .09) * .12
chip = st(1.86, 2.08, fine * .62 + mid * .72 + dust * .20 + edge * 1.25 - .28); rim = st(1.68, 1.90, fine * .62 + mid * .72 + dust * .20 + edge * 1.25 - .28) - chip; chip *= 1 - cu; rim = np.clip(rim, 0, 1) * (1 - cu)
# scratches: where it has been dragged, stood against others, and turned round in his hands
im = Image.new('F', (N * 2, N), 0); dr = ImageDraw.Draw(im); q = np.random.default_rng(77)
for i in range(430):
    x, y = q.uniform(0, N), q.uniform(N * .13, N * .97); a = q.choice([q.normal(0, .10), q.normal(pi / 2, .16), q.uniform(0, pi)], p=[.45, .35, .2]); l = q.lognormal(3.6, .85); w = float(q.choice([1, 1, 1, 2])); t = np.linspace(-.5, .5, 9); b = q.normal(0, .10); pts = [(x + np.cos(a + b * z) * l * z, y + np.sin(a + b * z) * l * z) for z in t]; dr.line(pts, fill=float(q.uniform(.25, 1)), width=int(w)); dr.line([(p_[0] + N, p_[1]) for p_ in pts], fill=float(q.uniform(.25, 1)), width=int(w))
sc_ = np.asarray(im, f32); sc_ = np.maximum(sc_[:, :N], sc_[:, N:]); sc_ = gf(sc_, .55) * (.55 + .45 * st(-.6, .8, fine)) * (1 - .8 * cu)
# what they pour in, where it ran over: cream, and set hard
run_ = np.zeros((N, N), f32); q = np.random.default_rng(12)
for i in range(15):
    x = q.uniform(0, 1); wd = q.uniform(.0016, .0042) / round_; end = .600 - q.gamma(2.0, .020); wander = np.interp(row, np.linspace(0, 1, 60), gf(q.normal(size=60), 2)) [:, None] * .0022; dx = np.abs((X - x - wander + .5) % 1 - .5); taper = np.clip((Y - end) / .010, 0, 1) ** .5; blob = np.exp(-(((Y - end) / .0042) ** 2 + (dx / (wd * 1.25)) ** 2)); run_ = np.maximum(run_, np.maximum(st(1.0, .55, dx / (wd * (.55 + .45 * taper))) * taper * (Y > end), st(.35, .6, blob)))
run_ = np.maximum(run_, st(.5, 1.0, near(.600, .0050) + .35 * fine * near(.600, .012))); run_ *= .93 + .07 * st(-1, 1, fine)
# through a stencil, in the yellow of the time
def words(text, size, x, y, tall=1.0, cuts=True):   # x, y: its middle. The bridges a stencil needs are left out of each letter
    F = ImageFont.truetype(here + '/../Content/Fonts/Besley-Bold.ttf', 400); W_, H_ = int(F.getlength(text)) + 60, 520; i = Image.new('L', (W_, H_), 0); D = ImageDraw.Draw(i); cx = 30
    for ch in text:
        w = F.getlength(ch); D.text((cx, 40), ch, 255, font=F)
        if cuts and ch not in ' .-1I': D.rectangle((cx + w * .5 - 11, 0, cx + w * .5 + 11, H_), 0)
        cx += w
    a = np.asarray(i, f32) / 255; b = np.argwhere(a > .5); a = a[b[:, 0].min():b[:, 0].max() + 1, b[:, 1].min():b[:, 1].max() + 1]; h = int(size / py); w = int(size * tall * a.shape[1] / a.shape[0] / px); a = np.asarray(Image.fromarray(a).resize((w, h), Image.LANCZOS)); m = np.zeros((N, N), f32); r0 = int(at(y) * N - h / 2); c0 = int(x * N - w / 2); m[r0:r0 + h, np.arange(c0, c0 + w) % N] = a[::-1]; return np.clip(m, 0, 1)
ink = np.maximum.reduce([words('WORKS No.4', .0150, .13, .1200), words('LOT 5-41', .0150, .13, .1450), words('5-41', .0520, .985, .285), words('H.E.', .0230, .985, .222), words('19 LB', .0120, .985, .190)])
ink = np.clip(ink * st(-1.75, -.55, fine * .6 + mid * .55 + dust * .35) * (1 - .55 * st(.55, 1, ink * 0 + st(.6, 1.6, big))), 0, 1) + .10 * gf(ink, 5) * st(.2, 1.4, dust)   # thin where the brush was dry, and a little under the edge
# ---- all of it on top of each other: colour, how rough, how much metal, how high
rgb = lambda *a: np.array(a, f32)[None, None]; steel = rgb(.205, .192, .172) * (1 + .10 * mid[..., None]) * (1 - .22 * st(.4, 1.8, fine * .5 + mid)[..., None] * rgb(.35, .75, 1.0)); prime = rgb(.150, .046, .024); paint = rgb(.058, .0545, .0245) * (1 + .10 * big + .06 * mid + .010 * brush + .03 * streak)[..., None]
C = paint * (1 - .30 * st(.10, .0, Y) - .10 * st(.2, 1.8, streak))[..., None]; Ro = .52 + .012 * brush + .05 * fine + .06 * big; M = np.zeros((N, N), f32); H = lathe_ * .13e-5 + brush * .28e-5 + dust * .35e-5 + fine * .5e-5
C = mix(C, rgb(.50, .345, .085), (ink * .92)[..., None]); Ro = mix(Ro, .60, ink); H = H + ink * 2.5e-5
hold = st(.5, 1.7, big * .5 + mid * .5 + near(.29, .10) * 1.3); Ro = Ro - .13 * hold; C = C * (1 - .12 * hold)[..., None]                                      # polished by hands
C = mix(C, prime, rim[..., None]); Ro = mix(Ro, .72, rim); C = mix(C, steel, chip[..., None]); Ro = mix(Ro, .40 + .10 * fine, chip); M = np.maximum(M, chip); H = H - 9e-5 * chip - 4e-5 * rim
s_ = np.clip(sc_ * 1.25, 0, 1); C = mix(C, mix(paint * 1.9 + .03, steel, st(.55, .8, s_)[..., None]), (s_ * .85)[..., None]); M = np.maximum(M, st(.6, .85, s_)); Ro = mix(Ro, .42, s_ * .6); H = H - 5e-5 * s_
copper = rgb(.440, .150, .070) * (1 + .10 * mid + .16 * lathe_)[..., None]; dull = st(-.5, 1.3, mid * .7 + fine * .5 + np.exp(-((Y - .0700) / .0011) ** 2) * 2 + np.exp(-((Y - .0800) / .0011) ** 2) * 2); copper = mix(copper, rgb(.085, .040, .022), (dull * .72)[..., None]); C = mix(C, copper, cu[..., None]); M = mix(M, 1 - .35 * dull, cu); Ro = mix(Ro, .27 + .26 * dull + .03 * lathe_, cu); H = mix(H, lathe_ * 1.6e-5 + fine * .8e-5, cu)
oil = st(.35, 1.5, streak * .55 + mid * .5 + st(.22, .02, Y) * 1.1); C = C * (1 - .42 * oil * (1 - .4 * cu))[..., None]; Ro = Ro - .10 * oil * (1 - cu); grime = np.clip(near(.0600, .0014) + near(.0899, .0014) + .5 * near(.3700, .0010) + .4 * near(.3990, .0010), 0, 1); C = C * (1 - .78 * grime)[..., None]; Ro = mix(Ro, .85, grime)
C = mix(C, rgb(.46, .355, .165) * (.92 + .08 * fine[..., None]), (run_ * .96)[..., None]); Ro = mix(Ro, .46, run_); M = M * (1 - run_); H = H + 5.5e-4 * gf(run_, 1.6)
AO = 1 - .55 * grime - .25 * chip; dark = (row > .984)[:, None]; C = np.where(dark[..., None], rgb(.030, .027, .024), C); Ro = np.where(dark, .55, Ro)
gy, gx = np.gradient(H, py, px); n = np.stack([-gx * 2.4, -gy * 2.4, np.ones_like(H)], -1); n /= np.linalg.norm(n, axis=-1, keepdims=True)
srgb = lambda c: np.where(c <= .0031308, 12.92 * c, 1.055 * np.maximum(c, 1e-6) ** (1 / 2.4) - .055); put8 = lambda a, name: Image.fromarray((np.clip(a, 0, 1) * 255 + .5).astype(np.uint8)).save(f'{OUT}/{name}.png', compress_level=1)
C = np.clip(C, 0, 1); Ro = np.clip(Ro, .12, .95); M = np.clip(M, 0, 1); put8(srgb(C), 'shell_c'); put8(n * .5 + .5, 'shell_n'); put8(np.stack([AO, Ro, M], -1), 'shell_m')
# ---- the chalk, stroke by stroke as he writes it, taken off the drawing the first version had: 'SORRY', and a face. It sits on what sticks up and skips what does not
def drawing(name):
    b = open(f'{here}/../Art/things/{name}.glb', 'rb').read(); L = struct.unpack('<I', b[12:16])[0]; j = json.loads(b[20:20 + L]); v = j['bufferViews'][j['images'][0]['bufferView']]; o_ = 28 + L + v.get('byteOffset', 0); return np.asarray(Image.open(io.BytesIO(b[o_:o_ + v['byteLength']])).convert('L'), f32)
plain = drawing('shellbody'); r0, r1 = int(at(.04) * N), int(at(.40) * N); marks = {}
for i in range(1, 7):
    a = np.clip((drawing(f'shelldrawn{i}') - plain) / 120, 0, 1); a = gf(a, 1.5); a = a / .55; m = np.zeros((N, N), f32); m[r0:r1] = np.asarray(Image.fromarray(a.astype(f32)).resize((N, r1 - r0), Image.BICUBIC)); tooth = st(-1.0, .9, dust * .75 + fine * .55 + brush * .30); m = np.clip(st(.18, .75, m) * (.30 + .80 * tooth), 0, 1); marks[i] = m; put8(np.asarray(Image.fromarray(m).resize((N // 2, N // 2), Image.BOX)), f'chalk{i}')
print('a shell, its skin and six stages of chalk', flush=True)
# ---- how it looks, without Unreal: lit from above and the left, three turns of it
if LOOK:
    T = []; S = 900
    for turn, mk in ((.0, 6), (.5, 0), (.80, 0)):
        yy = np.linspace(.64, -.02, S); w = int(S * .26 / .66); xx = np.linspace(-.13, .13, w); r = np.interp(yy, P[:, 1], P[:, 0], left=0, right=0)[:, None]; s = xx[None] / np.maximum(r, 1e-6); on = np.abs(s) < 1; a = np.arcsin(np.clip(s, -1, 1)); u = (.5 + a / (2 * pi) + turn) % 1; v = np.broadcast_to(at(yy)[:, None], u.shape); I = np.clip((v * N).astype(int), 0, N - 1), np.clip((u * N).astype(int), 0, N - 1)
        slope = np.interp(yy, P[:-4, 1], np.gradient(P[:-4, 0], P[:-4, 1] + np.arange(len(P) - 4) * 1e-7))[:, None].clip(-3, 3); nn = np.stack([np.sin(a), -slope * np.ones_like(a), np.cos(a)], -1); nn /= np.linalg.norm(nn, axis=-1, keepdims=True); tx = np.stack([np.cos(a), 0 * a, -np.sin(a)], -1); ty = np.cross(tx, nn); t = n[I]; nn = nn * t[..., 2:] + tx * t[..., :1] + ty * t[..., 1:2] * -1; nn /= np.linalg.norm(nn, axis=-1, keepdims=True)
        c, ro, me = C[I], Ro[I][..., None], M[I][..., None]
        if mk: q = marks[mk][I][..., None]; c = c * (1 - q) + np.array([.60, .58, .53]) * q; ro = ro * (1 - q) + .95 * q; me = me * (1 - q)
        px_ = np.zeros_like(c); vw = np.array([0, 0, 1.])
        for l, pw, tint in ((np.array([-.55, .75, .60]), 3.0, np.array([1, .86, .66])), (np.array([.9, .15, .25]), .8, np.array([.62, .78, 1]))): l = l / np.linalg.norm(l); h = l + vw; h /= np.linalg.norm(h); nl = np.clip((nn * l).sum(-1, keepdims=True), 0, 1); nh = np.clip((nn * h).sum(-1, keepdims=True), 0, 1); al = ro ** 2; D_ = al ** 2 / (pi * ((nh ** 2 * (al ** 2 - 1) + 1) ** 2)); f0 = .04 * (1 - me) + c * me; px_ += pw * tint * nl * (c * (1 - me) / pi + f0 * D_ * .25)
        px_ += (c * (1 - me) + (.04 * (1 - me) + c * me) * .8) * .10 * np.array([.8, .9, 1.0]); px_ = np.where(on[..., None], px_, .012); px_ = px_ * 1.5; px_ = px_ * (2.51 * px_ + .03) / (px_ * (2.43 * px_ + .59) + .14); T.append((np.clip(srgb(np.clip(px_, 0, 1)), 0, 1) * 255).astype(np.uint8))
    Image.fromarray(np.concatenate(T, 1)).save(LOOK, quality=90)
