"""book.py [NAME...] : the sounds of the book's first chapter, out of real recordings on this Mac like all the others (kit.py); only the barrel organ is built, pipe by pipe (organ.py, leier.py).
They go to STAGE, not into the game: Tario hears the organ first. in: cp STAGE/*.wav Art/sound, then the usual import."""
import json, sys, os, zlib; from pathlib import Path; sys.path.insert(0, str(Path(__file__).resolve().parent)); import kit; from kit import *; import make as K
STAGE = Path(os.environ.get('STAGE', '/tmp/541/541u/sound/ch01')); STAGE.mkdir(parents=True, exist_ok=True); kit.OUT = STAGE; JOBS = {}
def job(f): JOBS[f.__name__] = f; return f
def seed(s): kit.R = globals()['R'] = K.R = np.random.default_rng(zlib.crc32(s.encode()))
MORTAR = K.MORTAR; cloth = K.cloth; rms = lambda y: y / np.sqrt((y ** 2).mean() + 1e-12)
def far(x, metres, lo=60):   # what the air leaves of it
    n = len(x); F = np.fft.rfftfreq(n, 1 / SR); a = 10 ** (-(metres / 100) * (.12 * (F / 500) ** 1.1 + .28 * (F / 2000) ** 2) / 20); return hp(np.fft.irfft(np.fft.rfft(x, axis=0) * np.maximum(a, 1e-5)[:, None], n, axis=0), lo)
def wander(n, hz, d):   # the wind brings it and takes it away, d dB
    k = int(n * hz) + 4; return np.interp(np.linspace(0, k - 1, int(n * SR)), np.arange(k), R.normal(0, d, k))
def stroke(k, a=49.26, n=17.6, low=70):   # one stroke of a real tall clock, the last of its twelve, that rings out by itself; k times as fast
    x = src('i:Grandfather Clock Strike', a, a + n); x = hp(x, low / k); return hit(speed(ringing(x), k))
def ringing(x, keep=.05):   # only what rings: the clock's own ticking and the room it stands in stay behind; the blow itself is left as it is
    from scipy.signal import stft, istft; from scipy.ndimage import median_filter; o = []
    for c in range(2):
        _, _, Z = stft(x[:, c], SR, nperseg=8192, noverlap=6144); A = np.abs(Z); H = median_filter(A, (1, 17)); P_ = median_filter(A, (61, 1)); M = H ** 2 / (H ** 2 + (2.2 * P_) ** 2 + 1e-15); y = istft(Z * M, SR, nperseg=8192, noverlap=6144)[1][:len(x)]; o.append(np.pad(y, (0, len(x) - len(y))))
    y = np.stack(o, 1); i = int(np.argmax(np.abs(x).max(1) > .12 * np.abs(x).max())); w = np.clip((np.arange(len(x)) - i) / SR / keep, 0, 1)[:, None]; return x * (1 - w) + y * w

V = dict(pour=-3, k=.63, metres=150, ring=1., thud=-13, T=3.2, jet=-17, pat=-90, gal=-90, kick=-90, wool=-2, br=0, flap=-8, men=900, lp=3200)   # pat, gal, kick: the feet. Tario, 12-28: "I hate the stomping sounds". They stay out   # what was tried and measured is in the numbers
def tower(k, n, ring=1.):
    """One bell out of a real peal, the first, before the second one falls in after 0.41 s. That much of it is the recording; then every tone it was heard to have goes on from where it stands, in the same phase, and dies away as long as such a tone does in a heavy bell."""
    from scipy.signal import find_peaks; x = src('m:Bell Tower', .30, .80); x = hit(x); L = int(.40 * SR); x = x[:L]; m = x[int(.07 * SR):]; X = np.abs(np.fft.rfft(m.mean(1) * np.hanning(len(m)), 2 ** 18)); F = np.fft.rfftfreq(2 ** 18, 1 / SR); p, _ = find_peaks(X, height=X.max() * .035, distance=int(14 / F[1])); f = F[p]; f = f[(f > 200) & (f < 6500)]
    t = np.arange(len(m)) / SR; N = int(n * k * SR) + L; tt = (np.arange(N) - int(.07 * SR)) / SR; y = np.zeros((N, 2)); T60 = lambda q: 26. * (262 / q) ** 1.05 * ring   # hum longest
    A = np.concatenate([np.stack([np.exp(-6.9 * t / T60(q)) * np.cos(2 * np.pi * q * t), np.exp(-6.9 * t / T60(q)) * np.sin(2 * np.pi * q * t)], 1) for q in f], 1); C = np.linalg.lstsq(A, m, rcond=None)[0]
    for i, q in enumerate(f):
        d = R.uniform(.25, .9) * (q / 523) ** .3; w = (1 + .32 * np.cos(2 * np.pi * d * np.maximum(tt - .33, 0))) / 1.32; e = np.exp(-6.9 * np.maximum(tt, 0) / T60(q)) * w; y += (e * np.cos(2 * np.pi * q * tt))[:, None] * C[2 * i] + (e * np.sin(2 * np.pi * q * tt))[:, None] * C[2 * i + 1]   # no bell is quite round: every tone is two, and they beat
    h = int(.1 * SR); w = np.zeros(N); w[:L - h] = 1; w[L - h:L] = np.cos(np.linspace(0, np.pi / 2, h)) ** 2; full = np.zeros((N, 2)); full[:L] = x; return speed(full * w[:, None] + y * (1 - w)[:, None], k), len(f)
OSYTH = {'bell_far': (150, 1400, 2.8, -14, .44, -18), 'bell_yard': (45, 3200, 1.6, -12, .16, -13), 'bell_hill': (420, 900, 3.4, -11, .71, -17), 'bell_window': (330, 700, 3., -14, .52, -20)}   # metres, how dull its echo is, how long and how loud the field gives it back, the first wall: when and how loud
@job
def bell_far():
    """The big one at St Osyth's, on E, four times the same stroke: over the field (chapter 1), from the yard under it (2), from the hill behind the guns (11), and through the window of the kitchen, over the river (19)."""
    for f, (m, dull, back_, g, wall, wg) in OSYTH.items():
        seed('bell_far'); begin(f); n = 17.; b, c = tower(V['k'], n, V['ring']); b = b[:int(n * SR)]; b = np.pad(b, ((0, int(n * SR) - len(b)), (0, 0))); y = far(b, m, 65); y = y * db(np.clip(wander(n, .35, .4 + m / 260), -2.5, 2.5))[:, None]; w = smear(y, back_, 90, 900 + 500000 / (m + 150), src(MORTAR[1], .3))
        y = lay(n + 1, (narrow(unit(y), .5), 0, 0), (unit(w)[:int(n * SR)], .05, g), (pan(lp(unit(y), dull), -.7), wall, wg), (pan(lp(unit(y), dull * .65), .6), wall * 2.1, wg - 5))
        if f == 'bell_window': y = lp(lp(y, 1500, 1), 2600, 1); y = narrow(y, .4); y = y + smear(y, .35, 200, 2400, src('i:Lobby Conversation', 3, 5))[:len(y)] * db(-9)   # glass, and the room behind it
        give(f, hp(y, 88, 2), m={'bell_far': -22, 'bell_yard': -19, 'bell_hill': -25, 'bell_window': -27}[f], top=-6, i=.0008, o=3.5)

@job
def clocks_ours():
    """Every clock on our bank, thin, far off over the river. One of them is first and alone; the rest come in after it, each with its own pitch and its own idea of how long a stroke takes."""
    begin('clocks_ours'); n = 24.; ant = [hit(src('i:Antique Clock Strike', t - .03, t + 2.0)) for t in (24.85, 26.98, 29.08)]; ant = [hp(env(a, (0, 0), (.5, -9), (1.9, -36)), 700) for a in ant]; buoy = hp(hit(src('m:Bell Buoy')), 400); parts = []
    C = [('g', 1.52, .55, 2.35, 0, -.15), ('a', .62, 1.7, 1.75, -9, .5), ('g', 1.93, 2.35, 2.05, -5, -.6), ('b', .93, 3.1, 1.5, -10, .25), ('a', .74, 3.8, 1.42, -13, -.35), ('g', 1.28, 4.4, 2.6, -4, .7), ('b', 1.17, 5.0, 1.9, -12, -.8), ('a', .50, 5.6, 2.2, -10, .1), ('g', 2.4, 6.3, 1.32, -9, .4), ('b', .71, 7.2, 2.1, -9, -.5), ('a', .83, 8.6, 1.2, -15, .8)]
    for kind, k, t, gap, g, p in C:   # t: its first stroke, gap: from stroke to stroke
        for j in range(6):
            s = stroke(k, n=9) if kind == 'g' else speed(ant[j % 3], k) if kind == 'a' else speed(buoy, k); s = env(s, (0, 0), (1.2, -10), (3.4, -40)); at = t + j * gap + (0 if (kind, t) == ('g', .55) else R.normal(0, .025)); parts.append((pan(narrow(unit(s), .3), p), at, g + R.uniform(-1.2, .3)))
    y = lay(n, *parts); y = bell(far(y, 520, 330), 420, -4, .8); y = y * db(np.clip(wander(n, .3, 1.6), -4, 3))[:, None]; back = smear(y, 2.6, 300, 1800, src(MORTAR[0], .3)); give('clocks_ours', lay(n + 1, (unit(y), 0, 0), (unit(back)[:int(n * SR)], .08, -9), (pan(lp(unit(y), 1000), .7), .61, -19)), m=-27, top=-12, i=.01, o=4.)
    print('   the first clock strikes at', [round(.55 + j * 2.35, 2) for j in range(6)])

@job
def organ():
    """The rag cart's barrel organ, and whoever turns it is asleep: Der Leiermann, bars 3 to 30, round and round, without a seam."""
    import leier; begin('loop_organ'); y = leier.asleep(R); give('loop_organ', y, whole=-24, top=-7, loop=True)
@job
def cart():
    """The old horse and the cart by themselves: dry wood, iron tyres on a road, harness. The hooves lie low in it, on earth, uneven; it can be left out without missing the organ."""
    begin('loop_cart'); n = 41.; parts = []; g = src('m:Horse Gallop on Gravel', 6, 13); sq = [src('i:Door Wood Squeak', .05, 1.15), src('i:Barn Door Open', .2, 1.05), src('m:Door Squeak', .1, 2.3)]; lock = src('i:Combination Lock Opening')
    roll = rms(ring(lp, ring(hp, bed(speed(src('i:Bicycle Coasting') if (kit.find('i:Bicycle Coasting')) else g, .45), n, (4, 7), 1.5, (.85, 1.05)), 140), 900)); roll = ring(lp, roll, 900); grit = grains(g, n, 420, lambda u: u * (n - .1), (.015, .05), (.6, 1.4), (900, 3800), 350)
    t = .4
    while t < n - .2:   # one turn of a wheel that is not round
        s = sq[int(R.choice(3, p=[.45, .2, .35]))]; L = R.uniform(.35, .9); a = R.uniform(0, max(.01, sec(s) - L)); q = fade(speed(s[int(a * SR):int((a + L) * SR)], R.uniform(.42, .68)), .12, .22); parts.append((pan(unit(lp(hp(q, 180), 2600)), R.uniform(-.3, .3)), t, R.uniform(-13, -4))); t += R.uniform(1.25, 2.6)
    t, leg = .2, 0
    while t < n - .1:   # an old horse at a walk, on earth
        h = env(lp(hp(hit(src('m:Horse Gallop on Gravel', [8.70, 9.13, 9.60, 8.24][leg % 4] - .05, [8.70, 9.13, 9.60, 8.24][leg % 4] + .22)), 130), 1300), (0, 0), (.05, -6), (.2, -36)); parts.append((pan(unit(h), [-.15, .1, .15, -.1][leg % 4]), t, R.uniform(-17, -11))); leg += 1; t += [.52, .66, .55, .71][leg % 4] * R.uniform(.92, 1.12)
    for _ in range(11): a = R.uniform(1, 5); parts.append((pan(unit(fade(lp(hp(speed(lock[int(a * SR):int((a + .25) * SR)], R.uniform(1.1, 1.6)), 1500), 7000), .01, .08)), R.uniform(-.4, .4)), R.uniform(0, n), R.uniform(-27, -19)))
    parts.append((pan(lp(speed(src('m:Horse Snort'), .8), 3500), -.2), 17.3, -9)); y = wrap(n, *parts); y = y + unit(grit) * db(-9) + roll * db(-29); y = y + ring(lambda x: smear(x, .7, 150, 2200, src(MORTAR[1], .3))[:len(x)], y) * db(-16); give('loop_cart', y, whole=-30, top=-11, loop=True)

@job
def organ_passes():
    """The rag cart going by behind the tents, organ, horse and all, heard from inside canvas: 78 s, nearest at 41. It comes from the left and is gone to the right. (Needs organ and cart, made first.)"""
    begin('organ_passes'); o, c = [sf.read(STAGE / f'loop_{f}.wav', always_2d=True)[0] for f in ('organ', 'cart')]; n = 78.; N = int(n * SR); kit.USED['organ_passes'].update({q: q for q in json.loads((STAGE / 'made-of.json').read_text()).get('loop_cart', [])}); o = o[:N]; c = np.concatenate([c, c])[:N]; t = np.arange(N) / SR; d = np.sqrt(35 ** 2 + (1.75 * (t - 41)) ** 2) / 35; near = np.clip(1.95 - d * .95, 0, 1)[:, None]
    f = lambda x, a, b: lp(x, a) * (1 - near) + lp(x, b) * near; y = f(o, 1300, 3400) + f(c, 700, 2600) * db(-1) * near; w = db(-17 * (1 - near[:, 0])) * np.clip(t / 6, 0, 1) ** 1.5 * np.clip((n - t) / 8, 0, 1) ** 1.5 * db(np.clip(wander(n, .3, 1.2), -2.5, 2.5)); q = np.clip((t - 41) / 34, -1, 1) * .75; an = (q + 1) * np.pi / 4; give('organ_passes', narrow(y, .35) * w[:, None] * np.stack([np.cos(an), np.sin(an)], 1) * 1.414, m=-25, top=-9, i=.05, o=1.)
@job
def bird():
    """One bird, by itself, before sunrise. The loudest singer of a real wood, cut out between two silences."""
    x = src('i:Forest'); y = hp(x, 4200, 4); e = np.sqrt(uniform_filter1d((y ** 2).mean(1), int(.05 * SR))); g = e / np.percentile(e, 99); on = uniform_filter1d((g > .22).astype(float), int(.5 * SR)) > .2; ed = np.flatnonzero(np.diff(on.astype(int))); runs = [(a, b) for a, b in zip(ed[:-1], ed[1:]) if on[a + 1] and 1.2 * SR < b - a]; runs = sorted(runs, key=lambda r: -np.median(e[r[0]:r[1]]))[:3]
    for v, (a, b) in enumerate(runs): begin(f'bird{v + 1}'); src('i:Forest'); b = min(b, a + int(3.6 * SR)); z = y[a:b] * uniform_filter1d(np.clip((g[a:b] - .10) / .15, 0, 1), int(.02 * SR))[:, None]; z = speed(narrow(z, .3), [.93, .9, .96][v]); w = smear(z, 1.4, 1500, 7000, src(MORTAR[0], .3)); give(f'bird{v + 1}', lay(sec(z) + 1.6, (unit(lp(z, 8500)), .05, 0), (unit(w), .07, -14)), m=-33, top=-14, i=.03, o=.8)

@job
def murmur_low():
    """Eleven hundred men who may not talk: breath, wool, a boot moved; and out of it, held shut behind a hand, somebody who cannot help it, and then the next one."""
    begin('loop_murmur_low'); n = 47.; parts = []; who = [w for w in K.SHOUTS if kit.find('v:' + w).exists()]; P = [src('i:Sitcom Laughter 03'), src('i:Sitcom Laughter 05'), src('i:Sitcom Laughter 07'), src('i:Sitcom Laughter 01')]; own = [hp(sf.read(kit.G / f'Art/sound/{f}.wav', always_2d=True)[0], 200) for f in ('pant1', 'pant2', 'pant3', 'pant4', 'pant5', 'pant6', 'gasp1', 'gasp2', 'gasp3', 'gasp4')]
    for f in ('pant1', 'gasp1', 'gasp4'): kit.USED[kit.NOW[0]].update(json_used(f))
    for _ in range(520): s = own[R.integers(len(own))]; s = np.repeat(s, 2, 1) if s.shape[1] == 1 else s; k = R.uniform(.5, .85); d = R.random(); y = fade(lp(speed(s, k), R.uniform(700, 2600)), .15, .3); parts.append((pan(narrow(unit(y), .3), R.uniform(-.95, .95)), R.uniform(0, n), -30 + 16 * d ** 3))
    breath = wrap(n, *parts); parts = []; t = 1.5
    while t < n - 1:   # one starts, one or two near by catch it, then it is quiet again
        for j in range(int(R.integers(1, 5))):
            s = P[R.integers(4)]; L = R.uniform(.3, .95); a = R.uniform(.2, sec(s) - L - .1); y = env(s[int(a * SR):int((a + L) * SR)], (0, -14), (.03, 0), (L * .55, -5), (L, -34)); y = lp(hp(speed(y, R.uniform(.62, .86)), 170), R.uniform(800, 1700)); parts.append((pan(narrow(unit(y), .2), R.uniform(-.8, .8)), t + j * R.uniform(.25, .7), R.uniform(-15, -4)))
        t += R.uniform(1.4, 4.2)
    laugh = wrap(n, *parts); wool = wrap(n, *[(pan(cloth(R.uniform(.4, .9), R.uniform(.6, .9), 160, .7), R.uniform(-.9, .9)), R.uniform(0, n), R.uniform(-15, -3)) for _ in range(60)]); tin = env(lp(hp(speed(hit(src('m:Can Open')), .7), 500), 3000), (0, 0), (.05, -12), (.3, -40)); small = wrap(n, (pan(unit(tin), .5), 31.2, 0), (pan(unit(lp(speed(tin, .9), 1500)), .2), 33.9, -5))
    hush = rms(ring(lp, ring(hp, bed(speed(src('i:Lobby Conversation', 3, 60), .8), n, (6, 9), 2.5, (.9, 1)), 1300), 4200)); hum = rms(ring(lp, ring(hp, bed(speed(src('i:Lobby Conversation', 3, 60), .55), n, (6, 9), 2.5, (.9, 1)), 90), 300)); y = rms(breath) * db(-3) + hush * db(-3) + unit(laugh) * db(26) + unit(wool) * db(9) + unit(small) * db(4) + hum * db(-7); give('loop_murmur_low', y, whole=-33, top=-12, loop=True)
def json_used(f): import json; return {s: str(kit.find(s)) for s in json.loads((kit.G / 'Tools/sound/made-of.json').read_text()).get(f, []) if ':' in s}

IRON = lambda k, n=1.8: lay(n, (unit(env(hp(speed(hit(src('m:Clank')), k), 180), (0, 0), (.4, -10), (n, -46))), 0, -3), (unit(env(hp(speed(hit(src('u:Footstep_Metal_Catwalk_Land03')), .55 * k / .5), 120), (0, 0), (.5, -14), (n, -50))), .001, -2), (unit(env(hp(speed(hit(src('i:Coin Drop on Concrete')), .17 * k / .5), 240), (0, 0), (.6, -14), (n, -44))), .003, -15))
YARD = lambda x, g=-13: lay(sec(x) + .9, (x, 0, 0), (unit(smear(x, 1.1, 130, 2600, src(MORTAR[2], .3))) * np.abs(x).max(), .018, g), (pan(lp(x, 1800), .6), .073, -17), (pan(lp(x, 1300), -.6), .118, -20))
@job
def gate_shut():
    """An iron leaf swinging to: it groans, it meets the other one, both of them ring, and the yard has it back off three walls."""
    begin('gate_shut'); sq = src('i:Door Metal Squeak', .15, 1.35); sq = fade(glide(sq, [.62, .85, 1.15]), .1, .05); a = sec(sq) - .1; slam = env(hp(speed(hit(src('i:Slamming Metal Lid')), .82), 48), (0, 0), (.2, -6), (.9, -36)); vault = env(hp(speed(hit(src('i:Door Vault Closing', .1)), .9), 45), (0, 0), (.5, -9), (1.6, -40)); rattle = grains(src('u:Footstep_Metal_Catwalk_Land01'), .7, 9, lambda u: .6 * u ** 1.6, (.05, .12), (.5, .9), (1200, 4000), 250)
    give('gate_shut', YARD(lay(a + 2.4, (unit(lp(sq, 4500)), 0, -17), (unit(slam), a, 0), (unit(vault), a, -5), (IRON(.42, 2.2), a, -4), (unit(rattle), a + .05, -15))), m=-19, top=-4, i=.03, o=.8); print('   it meets at', round(a, 2), 's')
@job
def gate_bar():
    """The bar: iron drawn through one ring and into the next, and let fall."""
    begin('gate_bar'); s = src('i:Door Metal Squeak', 1.3, 2.4); drag = env(hp(speed(s, .7), 260), (0, -22), (.15, -3), (.75, 0), (.86, -40))[:int(.9 * SR)]; rub = grains(src('i:Door Vault Closing', .1, 2.4), .85, 46, lambda u: .8 * u, (.02, .06), (.8, 1.7), (1200, 5000), 380); give('gate_bar', YARD(lay(2.6, (unit(IRON(.8, .8)), 0, -13), (unit(drag), .06, -16), (unit(rub), .06, -11), (IRON(.58, 1.6), .92, -2), (unit(env(hp(speed(hit(src('i:Slamming Metal Lid')), 1.15), 90), (0, 0), (.08, -9), (.4, -44))), .92, -3), (IRON(.72, .9), 1.13, -14)), -16), m=-22, top=-6, i=.004, o=.7)
@job
def fists():
    """People inside, with their fists, on iron, low down. No two of them together, and never a beat: a flurry, one more, nothing, three from somebody smaller."""
    begin('loop_fists'); n = 23.; parts = []; H = [env(lp(hp(speed(hit(src('i:Slamming Metal Lid')), k), 95), 900), (0, 0), (.05, -5), (.16, -20), (.5, -52)) for k in (.95, 1.1, 1.28)]; W = [env(lp(hp(speed(hit(src('u:Footstep_Metal_Catwalk_Land05')), k), 150), 1300), (0, 0), (.08, -8), (.45, -44)) for k in (.42, .5, .6)]; soft = env(lp(hit(src('m:Door close 2', .25)), 700), (0, 0), (.06, -8), (.2, -40))
    for w, (p, k) in enumerate([(-.25, 0), (.05, 1), (.3, 2), (.12, 2)]):
        t = R.uniform(0, 1.2)
        while t < n - .3:
            for j in range(int(R.choice([1, 2, 3, 4, 6], p=[.2, .25, .28, .17, .1]))): g = R.uniform(-9, 0) - 2.5 * (w == 3); parts += [(pan(unit(H[k]), p), t, g), (pan(unit(W[k]), p), t + .001, g - 7), (pan(unit(soft), p), t, g - 6)]; t += R.uniform(.17, .42)
            t += R.uniform(.5, 2.9)
    give('loop_fists', wrap(n, *parts), whole=-28, top=-8, loop=True)

@job
def shell_tear():
    """The last shell of the war. A sheet torn from one end of the sky to the other; then it goes into the mud to its waist, and that is all. It smokes a little."""
    begin('shell_tear'); T = V['T']; e = lambda x, a, b: env(unit(x)[:int(T * SR)], (0, a), (T * .45, b), (T - .10, 0), (T, -14)); rip = unit(bed(src('i:Packing Boxes', 2.35, 4.2), T, (.55, .9), .12, (.92, 1.22), False)); shred = unit(bed(src('i:Packing Boxes', .0, 4.2), T, (.8, 1.2), .15, (1.2, 1.5), False)); j = glide(src('m:Jet Fly By', .2, 3.9), [1.05, 1., .9, .8])
    air = lay(T, (e(hp(rip, 350), -13, -4), 0, 0), (e(hp(shred, 700), -16, -6), 0, -6), (e(hp(j, 500), -26, -10), 0, V['jet'])); p = np.interp(np.linspace(0, 1, len(air)), [0, .6, 1], [-.9, -.35, .12]); an = (p + 1) * np.pi / 4; air = narrow(air, .5) * np.stack([np.cos(an), np.sin(an)], 1) * 1.414
    mud = lay(1.6, (unit(env(lp(hp(speed(hit(src('i:Jumping in Pool')), .62), 55), 1300), (0, 0), (.09, -5), (.24, -22), (.7, -52))), 0, 0), (unit(env(lp(hp(speed(hit(src('m:Door close 2', .25)), .5), 50), 420), (0, 0), (.08, -6), (.2, -36), (.4, -70))), 0, -3), (unit(env(hp(speed(hit(src('i:Canoe Paddle', 13.35, 14.6)), .7), 200), (0, 0), (.15, -10), (.5, -46))), .01, -6)); suck = env(lp(hp(speed(src('m:Bottle Pour', .3, 1.6), .5), 90), 900), (0, -12), (.3, 0), (1.1, -34), (1.3, -90))[:int(1.3 * SR)]
    clods = grains(src('m:Soccer Kick 1', .2), 2.2, 26, lambda u: .25 + 1.6 * u ** 1.4, (.03, .08), (.6, 1.1), (400, 1600), 120); smoke = env(lp(hp(src('u:steam_burst04'), 1400), 6500), (0, -30), (.5, 0), (2.2, -12), (4.2, -44)); give('shell_tear', lay(T + 5.2, (unit(air), 0, 0), (unit(lp(mud, 700)), T - .015, V['thud']), (unit(suck), T + .28, -15), (unit(clods), T + .16, -18), (unit(smoke), T + .5, -24)), m=-17, top=-4, i=.35, o=1.2); print('   into the mud at', round(T - .015, 2), 's')

@job
def thud_through_canvas():
    """The whole camp running past a tent, heard from inside it. No step is in it, not one: wool and straps, breath through open mouths, and twice somebody's whole weight against the cloth."""
    begin('thud_through_canvas'); n = 13.; amt = lambda y: env(y, (0, -30), (2.2, -12), (4.6, -2), (7, 0), (9.5, -4), (13, -30)); when = lambda u: .2 + 12.4 * (.5 + .5 * np.sign(u - .5) * abs(2 * u - 1) ** .72); g = grains(src('m:Horse Gallop on Gravel', 5, 14), n, V['men'], when, (.05, .12), (.6, 1.), (500, 1500), 110); herd = lay(n, *[(pan(speed(src('m:Horse Gallop on Gravel', 4 + .7 * q, 15 + .7 * q), .8 + .06 * q)[:int(10 * SR)], R.uniform(-.8, .8)), .4 + .23 * q + R.uniform(0, .2), R.uniform(-5, 0)) for q in range(9)]); g2 = grains(src('m:Soccer Kick 2'), n, 260, when, (.05, .12), (.6, 1.), (400, 1200), 110)
    gear = grains(src('i:Combination Lock Opening', .4, 5.8), n, 130, when, (.02, .06), (.7, 1.3), (1200, 3200), 500); wool = lay(n, *[(pan(cloth(R.uniform(.3, .6), R.uniform(.6, .9), 200), R.uniform(-.9, .9)), max(0, when(R.random()) - .2), R.uniform(-12, 0)) for _ in range(70)]); own = [sf.read(kit.G / f'Art/sound/pant{i}.wav', always_2d=True)[0] for i in range(1, 7)]; kit.USED[kit.NOW[0]].update(json_used('pant1')); own = [np.repeat(y, 2, 1) if y.shape[1] == 1 else y for y in own]
    br = lay(n, *[(pan(narrow(unit(lp(hp(speed(own[R.integers(6)], R.uniform(.75, 1.05)), 300), R.uniform(900, 2200))), .3), R.uniform(-.9, .9)), max(0, when(R.random()) - .3), R.uniform(-14, 0)) for _ in range(110)]); flap = lambda t, p, k: (pan(unit(env(lp(hp(speed(src('i:Sail Boat', 20 + 7 * k, 22.2 + 7 * k), .6), 70), 1500), (0, -30), (.25, 0), (.9, -8), (2.4, -40))), p), t, -3); body = lambda t, p: (pan(unit(env(lp(speed(hit(src('i:Packing Boxes', 4.03)), .55), 480), (0, 0), (.1, -5), (.5, -40))), p), t, -1)
    y = lay(n, (amt(unit(g)), 0, V['pat']), (amt(unit(herd)), 0, V['gal']), (amt(unit(g2)), 0, V['kick']), (amt(unit(gear)), 0, -13), (amt(unit(wool)), 0, V['wool']), (amt(unit(br)), 0, V['br'])); y = lp(hp(y, 75), V['lp'], 1); y = lay(n, (unit(y), 0, 0), (*flap(5.1, -.6, 0)[:2], V['flap']), (*body(5.35, -.6)[:2], -7), (*flap(8.0, .5, 1)[:2], V['flap']), (*body(8.2, .5)[:2], -7)); give('thud_through_canvas', y, m=-21, top=-6, i=.4, o=1.6); print('   somebody falls against the cloth at 5.35 and 8.20 s')

# ================================================================ the ward (chapter 3) and Maud's kitchen (16, 18, 19): small things, close by, in a quiet room
def rub(n, frm, a, b, k, lo, hi): x = src(frm, a, b); q = speed(x[int(R.uniform(0, max(0, sec(x) - n * k - .02)) * SR):][:int((n * k + .02) * SR)], k); return unit(lp(hp(q, lo, 3), hi))[:int(n * SR)]
SMALL = lambda x, g=-17, n=.5, dull=3800: lay(sec(x) + n, (x, 0, 0), (unit(smear(x, n, 200, dull, src(MORTAR[2], .3))) * np.abs(x).max(), .006, g))
@job
def nib():
    """A steel nib on paper, a word at a time: down strokes that bite, up strokes that hardly touch, a dot. Twelve words, none like another."""
    for v in range(12):
        begin(f'nib{v + 1}'); t, parts = .02, []; end = R.uniform(.55, 1.25)
        while t < end:
            down = R.random() < .55; n = R.uniform(.05, .12) if down else R.uniform(.04, .09); y = rub(n, 'i:Packing Boxes', 2.4, 4.1, R.uniform(1.25, 1.7), 2300 if down else 3400, 7600); parts.append((env(y, (0, -18), (n * .3, 0), (n * .8, -4), (n, -26)), t, R.uniform(-4, 0) if down else R.uniform(-15, -9))); t += n + (R.uniform(.01, .04) if R.random() < .82 else R.uniform(.09, .2))
        parts.append((env(unit(hp(speed(LOCK_(1.22), 1.9), 1800)), (0, 0), (.006, -8), (.03, -40)), end + .08, -9)); give(f'nib{v + 1}', SMALL(lay(end + .25, *parts), -20, .3), m=-41, top=-20, i=.004, o=.1)
LOCK_ = K.LOCK
@job
def strap():
    """Half a turn back of the stick in the sling: it creaks, it slips, it holds again."""
    for v in range(3): begin(f'strap{v + 1}'); a = [16.2, 24.5, 31.][v]; c = env(lp(hp(speed(src('i:Door Wood Squeak', .1 + .2 * v, 1.0 + .06 * v), .5), 260), 1800), (0, -26), (.25, -4), (.5, 0), (.62, -34)); w = env(lp(hp(speed(src('i:Sail Boat', a, a + 1.4), .9), 240), 2600), (0, -20), (.4, -8), (.6, 0), (.9, -30)); slip = env(unit(cloth(.3, .8, 300, 1.4)), (0, 0), (.25, -30)); give(f'strap{v + 1}', SMALL(lay(1.2, (unit(c), 0, -7), (unit(w), .02, -7), (slip, .52, 0), (unit(env(lp(hit(src('m:Soccer Kick 2')), 900), (0, 0), (.04, -10), (.12, -40))), .66, -9)), -18, .4), m=-32, top=-13, i=.03, o=.3)
@job
def drip():
    """A tap over a stone sink with a little water in it."""
    x = src('i:Cave Water Drops'); m = np.abs(hp(x, 700)).max(1); at = [i for i in np.where((m == maximum_filter1d(m, int(.35 * SR))) & (m > .22 * m.max()))[0] if .05 * SR < i < len(x) - .5 * SR]
    for v in range(5): begin(f'drip{v + 1}'); src('i:Cave Water Drops'); i = at[(v * 3) % len(at)]; y = env(hp(x[i - int(.012 * SR):i + int(.30 * SR)], 420), (0, 0), (.05, -3), (.14, -20), (.3, -50)); give(f'drip{v + 1}', SMALL(lay(.5, (unit(speed(y, R.uniform(.92, 1.12))), 0, 0)), -21, .35), m=-39, top=-17, i=.004, o=.2)
@job
def kettle():
    """The kettle beginning to talk to itself: first one word, then more, then all the time, and the lid joins in. It does not whistle."""
    begin('kettle'); n = 34.; w = rms(lp(hp(bed(speed(src('i:Big Waterfall'), .55), n, (5, 8), 1.6, (.9, 1.05)), 160), 850)); h = rms(lp(hp(bed(src('u:Steam_Loop02'), n, (4, 7), 1.5, (.9, 1.05)), 1500), 6000)); mut = db(np.clip(3.2 * wander(n, 3.2, 1.), -7, 5)); up = lambda a, b: db(np.interp(np.arange(len(w)) / SR, [0, 6, 18, 30, n], [a - 14, a - 6, (a + b) / 2, b, b]))   # it mutters: the simmer comes and goes three times a second, louder each time
    lid = lay(n, *[(env(lp(hp(speed(LOCK_(q), R.uniform(.9, 1.1)), 1300), 7000), (0, 0), (.015, -14), (.05, -44)), tt, R.uniform(-9, 0)) for q, tt in zip(R.choice([.51, 1.22, 3.74, 4.18], 70), n * (1 - .45 * R.random(70) ** 1.5) - .6)]); b = src('i:Bubbles'); few = lay(n, *[(env(lp(hp(speed(b[int(a * SR):int((a + .2) * SR)], .7), 200), 900), (0, -20), (.05, 0), (.25, -30)), n * R.uniform(.2, .98), R.uniform(-12, 0)) for a in R.uniform(0, sec(b) - .3, 22)])
    y = w * (up(-3, 0) * mut)[:len(w)][:, None] + h * (up(-22, -9) * mut ** .5)[:len(w)][:, None] + unit(lid) * db(4) + unit(few) * db(-3); give('kettle', narrow(y, .35), whole=-39, top=-15, i=.4, o=2.5)
@job
def tap():
    """The tap over the sink, running for a long time because she does not want to turn round."""
    begin('loop_tap'); n = 24.; a = rms(ring(lp, ring(hp, bed(src('i:Big Waterfall'), n, (4, 7), 1.5, (1.5, 1.7)), 700), 7500)); b = rms(ring(lp, ring(hp, bed(src('i:Hard Rain', 2, 30), n, (4, 7), 1.5, (.8, .95)), 350), 3200)); c = rms(ring(lp, ring(hp, bed(src('m:Bottle Pour', .3, 1.6), n, (.7, 1.1), .25, (1.3, 1.6)), 500), 2400)); y = ring(bell, ring(bell, narrow(a * db(-7) + b * db(-9) + c * db(V['pour']), .3), 620, 5, 3.), 1750, 4, 3.); give('loop_tap', y, whole=-32, top=-12, loop=True)   # (the two lifts are the stone sink)
@job
def screws():
    """Eight screws out of a lid, each let fall into a saucer; the saucer fills, so the last ones fall on others."""
    for v in range(8):
        begin(f'screw{v + 1}'); k = [1., .94, 1.07, .9, 1.12, .97, 1.04, .88][v]; ch = env(hp(speed(hit(src('m:Clank')), 1.9 * k), 1500), (0, 0), (.05, -9), (.22, -34), (.5, -60)); st = env(hp(speed(hit(src('i:Coin Drop on Concrete')), 1.25 * k), 2200), (0, 0), (.03, -8), (.2, -30)); parts = [(unit(ch), 0, -1.2 * v * .4), (unit(st), 0, -5 + .5 * v)]; t = .055
        for j in range(int(R.integers(2, 5))): parts += [(unit(speed(ch, R.uniform(.96, 1.05))), t, -9 - 5 * j), (unit(st), t, -11 - 5 * j)]; t += R.uniform(.03, .07) * .8 ** j
        parts.append((env(rub(.28, 'm:Hockey Skate', .2, 1.6, .8, 1800, 6000), (0, -20), (.1, 0), (.28, -26)), t, -25)); give(f'screw{v + 1}', SMALL(lay(.9, *parts), -19, .5), m=-33, top=-12, i=.0008, o=.3)
@job
def lid():
    """A deal lid that has been screwed down, lifted: it lets go on one side, then all of it, and is leaned against the wall."""
    begin('lid_off'); cr = env(lp(hp(speed(src('i:Door Wood Squeak', .05, 1.15), .62), 160), 3200), (0, -22), (.5, -3), (1.5, -12), (1.75, -40)); pop = env(lp(hp(speed(hit(src('m:Door open 1', .22)), .9), 130), 2600), (0, 0), (.06, -6), (.3, -36)); scr = env(lp(hp(speed(src('i:Barn Door Close', .43, 1.4), .8), 240), 2400), (0, -16), (.3, 0), (1.0, -28)); down = env(lp(hp(hit(src('m:Door close 2', .25)), 90), 1500), (0, 0), (.08, -6), (.3, -38)); give('lid_off', SMALL(lay(3.6, (unit(cr), 0, -8), (unit(pop), .62, -4), (unit(pop), 1.02, -9), (unit(scr), 1.15, -9), (unit(down), 2.55, -5), (cloth(.5, .7), 1.4, -17)), -17, .6), m=-29, top=-9, i=.05, o=.5)
@job
def sewing():
    """Unpicking: a snip, a pull, a snip. Small scissors and strong thread, twelve to the inch."""
    for v in range(5): begin(f'snip{v + 1}'); k = [1., 1.08, .93, 1.14, .97][v]; bl = env(rub(.09, 'm:Hockey Skate', .2, 1.6, 1.5 * k, 3000, 9500), (0, -16), (.06, 0), (.09, -20)); give(f'snip{v + 1}', SMALL(lay(.3, (bl, 0, -9), (unit(env(hp(speed(hit(src('i:Camera Shutter', .09, .2)), 1.4 * k), 2200), (0, 0), (.01, -9), (.05, -44))), .085, 0), (unit(env(hp(speed(LOCK_(3.74), 1.7 * k), 1800), (0, 0), (.01, -10), (.04, -44))), .087, -6)), -20, .3), m=-37, top=-15, i=.004, o=.1)
    for v in range(5): begin(f'thread{v + 1}'); n = [.34, .5, .28, .42, .6][v]; x = src('i:Packing Boxes', 2.6, 4.1); y = glide(x[:int(n * 2.2 * SR)], [1.5, 1.9, 2.5])[:int(n * SR)]; y = env(lp(hp(y, 2600, 3), 9000), (0, -18), (n * .35, -4), (n * .85, 0), (n, -30)); tick_ = grains(src('i:Combination Lock Opening', .4, 5.8), n, int(26 * n), lambda u: n * .95 * u, (.004, .012), (1.4, 2.2), (4000, 9000), 2200); give(f'thread{v + 1}', SMALL(lay(n + .1, (unit(y), 0, 0), (unit(tick_), 0, -8)), -22, .25), m=-41, top=-20, i=.01, o=.08)
@job
def tram():
    """The first tram, in the dark, one street away: iron on iron, through a window."""
    begin('tram_by'); n = 19.; a = src('m:Train Pass FX 1'); a = speed(a, .62); a = a[:int(n * SR)] if sec(a) > n else np.concatenate([a, a])[:int(n * SR)]; b = bed(speed(src('m:Train Pass FX 2'), .7), n, (3, 5), 1.2); e = lambda x, g: env(unit(x)[:int(n * SR)], (0, -46), (4, -18), (8.5, 0), (10, 0), (14, -16), (n, -48)); sing_ = env(lp(hp(speed(src('i:Door Metal Squeak', .3, 2.6), .9), 900), 3000), (0, -34), (1.2, 0), (2.5, -36)); y = lay(n, (e(lp(hp(a, 70), 900), 0), 0, 0), (e(lp(hp(b, 60), 500), 0), 0, -5), (unit(sing_), 7.6, -21)); p = np.interp(np.linspace(0, 1, len(y)), [0, .45, 1], [.7, 0, -.7]); an = (p + 1) * np.pi / 4; give('tram_by', lp(narrow(y, .3) * np.stack([np.cos(an), np.sin(an)], 1) * 1.414, 1400, 1), m=-33, top=-13, i=.3, o=1.5)

# ================================================================ the chess by post
@job
def peg():
    """A wooden man of a travelling set, set back into his board: the peg finds the hole, rubs down it, and his foot is on the wood."""
    for v in range(5):
        begin(f'peg{v + 1}'); k = [1., 1.09, .93, 1.05, .97][v]; q = hit(src('m:Door Knock', 0, .78)); q = env(lp(hp(speed(q, 3.1 * k), 420), 6500), (0, 0), (.012, -7), (.05, -30), (.09, -60)); bil = env(lp(hp(speed(hit(src(['m:Billiards 1', 'm:Billiards 2'][v % 2])), .8 * k), 900), 7000), (0, 0), (.006, -10), (.03, -44)); b = env(lp(hp(speed(hit(src('i:Barn Door Close', .43, 1.)), 2.3 * k), 260), 2200), (0, 0), (.02, -9), (.07, -44)); w = [.055, .075, .048, .066, .085][v]
        r = env(rub(w, 'i:Door Wood Squeak', .1, 1.1, 1.7 * k, 1300, 5600), (0, -14), (w * .7, 0), (w, -8)); tick = env(unit(bil), (0, 0), (.02, -30)); give(f'peg{v + 1}', SMALL(lay(w + .22, (tick, .0, -11 + R.uniform(-2, 2)), (r, .006, -17), (unit(q), w, 0), (unit(bil), w, -9), (unit(b), w, -5)), -21, .28, 3200), m=-34, top=-11, i=.0008, o=.12)

@job
def days():
    """Days going over a table, as long as the light runs: one air all the time, and the weather hurrying through it, never at even distances: birds, a shower, wind, birds again. Nothing in it begins suddenly. (One sound a day was tried, and single calls of animals: both are heard as footsteps.)"""
    begin('loop_days'); n = 44.; f_ = lambda f, lo, hi, p=(5, 8), k=(.95, 1.05): rms(ring(lp, ring(hp, bed(src(f), n, p, 1.8, k), lo), hi)); t_ = np.arange(int(n * SR)) / SR
    def comes(*A): return db(np.maximum.reduce([g - 30 * (1 - np.exp(-(((t_ - at + n / 2) % n - n / 2) / w) ** 2)) for at, w, g in A]))[:, None]
    y = f_('i:Big Waterfall', 300, 1100, (4, 6), (.55, .7)) * db(-9) + f_('m:Cave and Wind', 250, 1500) * comes((5.6, 1.6, -4), (16.8, 1.2, -2), (24.1, 1.5, -5), (33.4, 1.3, -1), (43, 1.4, -4)) + f_('i:Forest', 2200, 8000) * comes((1.6, 1.7, 0), (11.4, 2.2, 1), (20.2, 1.6, 0), (29.3, 2.3, 1), (38.4, 1.9, 0)) + f_('i:Hard Rain', 1300, 7000) * comes((8.1, 1.2, -5), (26.5, 1.5, -4), (35.7, 1., -7)) + f_('i:Ocean Surf', 300, 1600) * comes((14.2, 1.3, -6), (40.9, 1.2, -6))
    give('loop_days', narrow(y, .8), whole=-38, top=-17, loop=True)

if __name__ == '__main__':
    want = [a for a in sys.argv[1:] if a in JOBS] or list(JOBS); import json; M = {}
    for w in want: seed(w); kit.USED.clear(); begin('_'); JOBS[w](); s = kit.USED.pop('_'); M.update({k: sorted({**s, **v}) for k, v in kit.USED.items()})
    f = STAGE / 'made-of.json'; f.write_text(json.dumps({**(json.loads(f.read_text()) if f.exists() else {}), **M}, indent=0, ensure_ascii=False, sort_keys=True))
