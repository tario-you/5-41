#!/usr/bin/env python3
"""make.py [NAME...] : makes the game's sounds out of real recordings that are already on this Mac (kit.py), writes them to Art/sound and what each is made of to Notes/sound.md.
NAME is a family: shot shot_far boom boom_far incoming guns wind men murmur roar ... ; none: all of them. Same numbers in, same sounds out."""
import sys, json, zlib; import kit; from kit import *
JOBS = {}
def job(f): JOBS[f.__name__] = f; return f
def seed(s): kit.R = globals()['R'] = np.random.default_rng(zlib.crc32(s.encode()))
MORTAR = ['u:MortarFirePlayer01', 'u:MortarFirePlayer02', 'u:MortarFirePlayer03']; NADE = [f'u:GrenadeLauncher_Fire_INT_JScottV{k}_01' for k in (2, 3, 5)]

@job
def shot():
    """Your own rifle. The crack is over in 30 ms; the push behind it in 150; then the field hands it back, first the near trench, then the wood behind."""
    for v in range(5):
        begin(f'shot{v + 1}'); k = [1, .94, 1.05, .97, 1.02][v]
        crack = hit(src('u:AssaultHeavy_Fire_LowAmmo_01')); crack = env(hp(speed(crack, .82 * k), 380), (0, 0), (.03, -3), (.10, -16), (.22, -50))
        snap = hit(src(['m:Hockey Shot 1', 'm:Hockey Shot 3', 'm:Baseball Bat 2', 'm:Golf Hit 2', 'm:Hockey Shot 2'][v])); snap = env(hp(speed(snap, 1.25 * k), 1800), (0, 0), (.012, -4), (.05, -30))
        lid = env(hp(hit(src('i:Slamming Metal Lid')), 900), (0, 0), (.02, -8), (.09, -30), (.2, -60))
        body = hit(src('u:FirstPersonTemplateWeaponFire02')); body = env(bell(hp(speed(body, 1.32 * k), 70), 180, -3), (0, 0), (.07, -2), (.28, -20), (.6, -45))
        push = env(lp(hit(src(NADE[v % 3])), 420), (0, 0), (.05, -2), (.14, -18), (.3, -50))
        blast = env(hp(speed(hit(src(MORTAR[v % 3])), 1.18 * k), 110), (0, 0), (.10, -7), (.3, -26), (.7, -60))
        dry = drive(unit(lay(1.2, (crack, 0, 0), (snap, 0, -5), (lid, .001, -9), (body, .002, -5), (push, .003, -7), (blast, .004, -6))), 2.6)
        far = src(MORTAR[(v + 1) % 3], .25); back = smear(env(dry, (0, 0), (.12, -14), (.3, -40)), 2.4, 160, 2600, far)
        walls = [(lp(hp(dry, 200), f), t * R.uniform(.93, 1.07), g) for t, f, g in ((.19, 3200, -22), (.36, 2200, -23), (.58, 1500, -26), (.97, 1000, -30))]; walls = [(narrow(pan(lp(smear(x, .12, 150, 4000, far), 4000), R.uniform(-.6, .6)), .8), t, g) for x, t, g in walls]
        roll = env(lp(hp(speed(src('i:Thunder Clap', 1 + v * .4, 4.5 + v * .4), 1.2), 60), 600), (0, -40), (.35, -4), (.9, 0), (2.6, -34)); give(f'shot{v + 1}', lay(3.1, (dry, 0, 0), (unit(back), .012, -13), *[(unit(x), t, g) for x, t, g in walls], (unit(roll), .25, -25)), m=-17.5, top=-2.5, i=.0005, o=.5)

@job
def shot_far():
    """The machine guns across the field, fourteen a second: a crack that outran its own report, then the report, short, so that a burst is a burst and not a hiss. Seven and eight pass close by."""
    for v in range(8):
        begin(f'shot_far{v + 1}'); k = [1, .95, 1.04, .98, 1.07, .92, 1.02, .97][v]
        crack = env(lp(hp(speed(hit(src('u:AssaultHeavy_Fire_LowAmmo_01')), 1.02 * k), 450), 9000), (0, 0), (.022, -3), (.07, -20), (.14, -50))
        thump = env(lp(hp(speed(hit(src('u:FirstPersonTemplateWeaponFire02')), 1.5 * k), 95), 1500), (0, 0), (.06, -4), (.2, -24), (.4, -50)); clap_ = env(lp(hp(hit(src(['m:Hockey Shot 1', 'm:Hockey Shot 2', 'm:Hockey Shot 3', 'm:Golf Hit 2'][v % 4])), 700), 7000), (0, 0), (.05, -8), (.25, -26), (.5, -50))
        gap = R.uniform(.030, .055); dry = drive(unit(lay(.8, (crack, 0, 0), (thump, gap, -8), (clap_, 0, -8))), 1.8); back = smear(dry, .75, 180, 1700, src(MORTAR[v % 3], .3)); parts = [(dry, 0, 0), (unit(back), .03, -17)]
        if v > 5: by = src('m:Jet Fly By', 1.0, 2.6); by = fade(glide(by, [9, 8, 5.5, 5]), .004, .05); parts += [(pan(unit(hp(by, 1500)), [-.7, .7][v - 6]), 0, -12), (env(hp(hit(src('m:Baseball Bat 2')), 2500), (0, 0), (.02, -20), (.05, -60)), .012, -3)]
        give(f'shot_far{v + 1}', lay(.85, *parts), m=-20.5, top=-3, i=.0005, o=.3)

def earth(n, t0, heavy=1.):   # what went up coming down: stones first and loud, then crumbs
    g = src('m:Horse Gallop on Gravel', 6); s = src('m:Ski 1', .5, 3.9); f = lambda u: t0 + (n - t0 - .3) * u ** 1.9; return lay(n, (unit(grains(g, n, int(150 * heavy), f, (.02, .08), (.5, 1.3), (500, 3600), 220)), 0, 0), (unit(grains(s, n, int(260 * heavy), lambda u: t0 + .15 + (n - t0 - .5) * u ** 1.4, (.01, .05), (.7, 1.6), (900, 5000), 450)), 0, -6), (unit(grains(src('m:Soccer Kick 1', .4), n, int(9 * heavy), lambda u: t0 + .25 + 1.1 * u, (.05, .12), (.6, .9), (500, 1400), 160)), 0, -8))
@job
def boom():
    """A shell. The air slaps first and it is sharp, not a thump: bass by the second kept the crowd marching. Then the body of it, tearing; then the ground, coming down again."""
    for v in range(6):
        begin(f'boom{v + 1}'); k = [.80, .70, .88, .66, .76, .84][v]; n = [4.6, 5.2, 4.2, 5.4, 4.8, 4.4][v]
        slap = drive(unit(lay(.5, (env(speed(hit(src('u:AssaultHeavy_Fire_LowAmmo_01')), .5), (0, 0), (.05, -5), (.2, -35)), 0, 0), (env(hp(speed(hit(src('i:Slamming Metal Lid')), .8), 500), (0, 0), (.03, -8), (.2, -45)), 0, -4), (env(hit(src(NADE[v % 3])), (0, 0), (.1, -10), (.3, -50)), .001, -4))), 3)
        body = drive(unit(env(speed(hit(src(MORTAR[v % 3])), k), (0, 0), (.25, -4), (1.1, -17), (2.4, -36), (4.2, -60))), 1.8); body = bell(hp(body, 42), 75, -4, .8); tear = env(hp(speed(hit(src(['u:Smash_CarImpactBridge', 'u:Smash_MetalTowerFall_Spark'][v % 2])), .72 * k / .8), 300), (0, -5), (.05, 0), (.5, -12), (1.3, -34), (2.2, -60))
        deep = env(lp(hp(speed(src('i:Door Vault Closing', .02, 3), .8), 32), 110), (0, 0), (.12, -5), (.6, -22), (1.5, -50)); flame = env(hp(speed(src('u:SFX_Flame_01'), .7 + .1 * (v % 3)), 120), (0, -9), (.12, 0), (.9, -14), (2, -40))
        roll = env(lp(hp(src('i:Thunder Clap', [.4, 3.6, 1.2, 5, 2.2, .8][v], [.4, 3.6, 1.2, 5, 2.2, .8][v] + n), 55), 750), (0, -30), (.5, -3), (1.2, 0), (n, -30))
        give(f'boom{v + 1}', lay(n, (slap, 0, 0), (unit(body), .003, -2.5), (unit(tear), .012, -9), (unit(deep), .002, -9), (unit(flame), .02, -13), (unit(earth(n, .45)), 0, -13.5), (unit(roll), 0, -19)), m=-15.5, top=-4.5, i=.0005, o=1.)
@job
def boom_far():
    """A shell somewhere else: no slap left, a push of air and the hills passing it on."""
    for v in range(5):
        begin(f'boom_far{v + 1}'); k = [.72, .62, .8, .68, .58][v]; n = 5.5; body = env(lp(hp(speed(hit(src(MORTAR[(v + 1) % 3])), k), 48), [900, 650, 1200, 750, 500][v]), (0, -8), (.05, 0), (.5, -7), (1.6, -22), (4, -55)); a = [3.4, .6, 7, 1.8, 5.2][v]
        give(f'boom_far{v + 1}', lay(n, (unit(body), 0, 0), (unit(env(lp(hp(src('i:Thunder Clap', a, a + n), 50), 520), (0, -30), (.4, -5), (1.1, 0), (n, -28))), 0, -7), (unit(env(lp(hp(src('i:Thunder Roll', a, a + n), 45), 380), (0, -30), (.9, -2), (n, -26))), .1, -11)), m=-21, top=-6, i=.01, o=1.5)
@job
def incoming():
    """What you hear of a shell before it is there: a train in the air, coming down. (Real aircraft, trains and rockets going by, run faster and falling.)"""
    for v in range(4):
        begin(f'incoming{v + 1}'); a = src('m:Jet Fly By', .2, 1.75); a = glide(a, [[1.5, 1.35, 1.05], [1.8, 1.5, 1.1], [1.35, 1.25, 1.0], [2., 1.7, 1.3]][v]); b = glide(src('u:Brumak_RocketInAir02', v, v + 3.2), [[2.6, 2.3, 1.7], [3, 2.6, 1.9], [2.3, 2.1, 1.6], [3.2, 2.8, 2.1]][v]); n = 1.35; a, b = a[-int(n * SR):], b[:int(n * SR)]; w = src('m:Train Pass FX 1', 4 + v, 4 + v + 2.2); w = hp(glide(w, [2., 1.8, 1.3]), 700)[:int(n * SR)]
        p0, p1 = [(1900, 950), (2400, 1250), (1500, 800), (2900, 1500)][v]; q = fall(b, p0, p1); up = lambda x: env(unit(x), (0, -44), (.4, -24), (.9, -9), (n - .06, 0), (n, -8)); give(f'incoming{v + 1}', pan(lay(n, (up(hp(a, 250)), n - sec(a), 0), (up(hp(b, 450)), 0, -5), (up(w), 0, -11), (up(q), 0, -4)), [-.3, .3, .1, -.1][v]), m=-22, top=-8, i=.05, o=.03)

def fall(x, f0, f1, q=14):   # only the part of a rush that sits at a note, and the note falls
    n, h = 2048, 512; w = np.hanning(n)[:, None]; o = np.zeros_like(x); fr = np.fft.rfftfreq(n, 1 / SR)
    for i in range(0, len(x) - n, h): c = f0 * (f1 / f0) ** ((i / len(x)) ** 1.6); m = 1 / np.sqrt(1 + (q * (fr / c - c / np.maximum(fr, 1))) ** 2) + .5 / np.sqrt(1 + (q * (fr / (2.02 * c) - 2.02 * c / np.maximum(fr, 1))) ** 2); o[i:i + n] += np.fft.irfft(np.fft.rfft(x[i:i + n] * w, axis=0) * m[:, None], n, axis=0) * w
    return o
@job
def guns():
    """The guns behind the hills, both sides, all night. 64 seconds; nothing in it comes back at a time you could tap a foot to."""
    begin('loop_guns'); n = 64.; low = bed(src('i:Thunder Roll', 1, 18), n, (5, 9), 2.5, (.72, .92)); low2 = bed(src('i:Volcano Erupting', 2, 40), n, (7, 12), 3, (.8, 1.1)); low = ring(lp, ring(hp, low, 48), 330); low2 = ring(lp, ring(hp, low2, 60), 480); slow = lambda x, d: x * db(np.interp(np.arange(len(x)) / SR, *swell(n, d)))[:, None]; parts = []
    t = 0.
    while t < n - .3:   # one gun, then three on each other's heels, then a breath
        a = R.uniform(0, 9); p = src('i:Thunder Clap' if R.random() < .6 else 'i:Thunder Roll', a, a + R.uniform(2.6, 5)) if R.random() < .55 else hit(src(MORTAR[R.integers(3)])); q = speed(p, R.uniform(.5, .95)); q = lp(hp(q, 50), R.uniform(170, 520)); q = env(unit(q), (0, -14), (R.uniform(.03, .16), 0), (R.uniform(.6, 1.2), -9), (sec(q), -45)); parts.append((pan(narrow(q, .7), R.uniform(-.95, .95)), t, R.uniform(-19, -5) + 6)); t += R.choice([R.uniform(.12, .5), R.uniform(.5, 1.6), R.uniform(1.6, 4.4)], p=[.38, .37, .25])
    crack = env(lp(hp(hit(src('u:AssaultHeavy_Fire_LowAmmo_01')), 300), 1500), (0, 0), (.05, -10), (.2, -40)); field = src(MORTAR[1], .3)
    for _ in range(9):   # a machine gun two villages away
        t, g, p, f = R.uniform(0, n), R.uniform(-31, -22), R.uniform(-1, 1), R.uniform(700, 1500); b = lay(3.4, *[(speed(crack, R.uniform(.97, 1.03)), .05 + i * .083 + R.uniform(-.004, .004), R.uniform(-3, 0)) for i in range(int(R.integers(5, 24)))]); b = lp(b, f); parts.append((pan(unit(b), p), t, g)); parts.append((pan(unit(smear(b, 1.6, 150, 900, field)), p * .4), t, g - 1))
    for _ in range(22):   # rifles
        t, g, p = R.uniform(0, n), R.uniform(-33, -24), R.uniform(-1, 1); b = lay(2.2, (unit(smear(lp(speed(crack, R.uniform(.8, 1)), R.uniform(600, 1400)), 1.8, 150, 1000, field)), 0, 0), (lp(crack, 1200), 0, -3)); parts.append((pan(unit(b), p), t, g))
    x = wrap(n, *parts); x = x / np.sqrt((x ** 2).mean()); low, low2 = [y / np.sqrt((y ** 2).mean()) for y in (low, low2)]; x = x + slow(low, 5) * db(-9) + slow(low2, 5) * db(-10); give('loop_guns', bell(np.concatenate([x[-SR:], x]), 80, -4, .7)[-len(x):], whole=-29, top=-9, loop=True)
def swell(n, d):   # a slow wandering of loudness, d dB up and down, that ends where it began
    t = np.sort(np.concatenate([[0], R.uniform(1, n - 1, int(n / 5)), [n]])); v = R.uniform(-d, d * .5, len(t)); v[-1] = v[0]; return t, v
@job
def wind():
    """Wind over an open field in the hour before light, with something loose in it now and then."""
    begin('loop_wind'); n = 46.; a = bed(src('m:Cave and Wind', 2, 29), n, (6, 10), 3, (.9, 1.12)); b = bed(src('i:Ship in Heavy Sea', 3, 60), n, (6, 11), 3, (.8, 1)); c = bed(src('i:Sail Boat', 3, 63), n, (4, 8), 2, (.85, 1)); a, b, c = [y / np.sqrt((y ** 2).mean()) for y in (ring(bell, ring(hp, a, 75), 420, -5, .8), ring(lp, ring(hp, b, 220), 3800), ring(lp, ring(hp, c, 300), 5000))]; g = lambda y, d: y * db(np.interp(np.arange(len(y)) / SR, *swell(n, d)))[:, None]; give('loop_wind', g(a, 5) + g(b, 5) * db(-7) + g(c, 6) * db(-12), whole=-29, top=-12, loop=True)

SHOUTS = ['Stranger|Mind out!', 'Bram|You’ve got something on your face!', 'Cook|Breakfast’s at six!', 'Teodor|They’re not coming. They’re going!', 'Osric|Go round me! You have it!', 'Bram|Then we’ll have theirs!', 'Milo|They’re coming at us!', 'Crowd man|Say it again, slower!', 'Crowd man|The horse was better!', 'Crowd man|Right!', 'Passenger|I’m on the roof.', 'Crowd man|Down with him!', 'Konrad|The gate opens at six.', 'Conductor|Tickets, please.', 'Stranger|Are you in there? It’s started!']
def men(n, count, at, near=(900, 2600), loop=False):
    """Men shouting a long way off: voices of ours, each run a little slower or faster, and what a field leaves of them: no words, only that they are men and that it is going on."""
    field = src(MORTAR[0], .35); parts = []; ok = [s for s in SHOUTS if kit.find('v:' + s).exists()]
    for i in range(count):
        s = ok[i % len(ok)]; y = src('v:' + s); y = speed(y, R.uniform(.80, 1.08)); w = R.uniform(.45, 1.1); a = R.uniform(0, max(.01, sec(y) - w)); y = fade(y[int(a * SR):int((a + w) * SR)], .05, .15); f = R.uniform(*near); far = 1 - (f - near[0]) / (near[1] - near[0]); y = lp(hp(y, 320), f); z = unit(smear(y, .9, 280, f, field)); y = lay(sec(y) + 1., (unit(y), 0, -10 * far), (z, .01, -5 + 4 * far)); parts.append((pan(narrow(unit(y), .5), R.uniform(-1, 1)), at(R.random()), R.uniform(-6, 0) - 9 * far))
    return (wrap if loop else lay)(n, *parts)
@job
def roar():
    """The whole line getting up and running. It begins raggedly, one end first."""
    for v in range(3):
        begin(f'roar{v + 1}'); n = [5.2, 4.8, 5.6][v]; a = speed(src('i:Booing Crowd', .1 + v * .5, 7.2), [.70, .66, .74][v]); b = speed(src('m:Crowd Boo'), [.78, .72, .82][v]); c = src('i:Arena Crowd Cheer', 1 + v * 2, 1 + v * 2 + n); m = men(n, 60, lambda u: .1 + (n - 1.6) * u ** 1.25, (1100, 3400)); e = lambda x, r, h: env(unit(x), (0, -26), (r, -3), (r + .5, 0), (h, -4), (n - .3, -26), (n, -40))
        give(f'roar{v + 1}', lay(n, (e(lp(hp(a, 160), 3600), .5, 2.6), 0, -8), (e(lp(hp(b, 140), 3000), .3, 1.8), .25, -7), (e(lp(hp(c, 260), 2200), .8, 3), 0, -16), (e(m, .35, 3), 0, 2)), m=-17, top=-4, i=.06, o=1.2)
@job
def men_loop():
    """The attack as you hear it from inside it: men, everywhere, none of them near."""
    begin('loop_men'); n = 38.; c = bed(speed(src('i:Booing Crowd', .3, 7.2), .68), n, (3, 5), 1.8, (.88, 1.1)); c = ring(lp, ring(hp, c, 220), 1700); c = c / np.sqrt((c ** 2).mean()); m = men(n, 130, lambda u: u * (n - .01), (700, 2300), True); m = m / np.sqrt((m ** 2).mean()); g = lambda y, k: y * db(np.interp(np.arange(len(y)) / SR, *swell(n, k)))[:, None]; give('loop_men', g(m, 3) + g(c, 5) * db(-13), whole=-27, top=-10, loop=True)
@job
def murmur():
    """A crowd that is only waiting: grown people talking, a hall of them, no word to be had."""
    begin('loop_murmur'); n = 44.; a = bed(speed(src('i:Lobby Conversation', 3, 60), .93), n, (6, 9), 2.5, (.92, 1)); b = bed(speed(src('i:Busy Station', 4, 60), .9), n, (6, 9), 2.5, (.9, 1)); a, b = [y / np.sqrt((y ** 2).mean()) for y in (ring(lp, ring(hp, a, 130), 5200), ring(lp, ring(hp, b, 160), 3600))]; give('loop_murmur', a + b * db(-6), whole=-28, top=-12, loop=True)

# ================================================================ close to the ear
LOCK = lambda t, n=.12: hit(src('i:Combination Lock Opening', max(0, t - .03), t + n))
def click(t, n=.10, k=1., low=250): return env(hp(speed(LOCK(t, n), k), low), (0, 0), (.018, -3), (.05, -20), (.11, -60))
def cloth(n, k=1., low=260, dense=1.):   # heavy cloth: not a hiss but a lot of small folds letting go, out of a real sail and a man handling boxes
    b = lambda u: n * .85 * (u ** 1.3); return unit(env(lay(n, (unit(grains(src('i:Sail Boat', 15, 32), n, int(34 * n / .5 * dense), b, (.02, .07), (.7 * k, 1.25 * k), (1500, 6500), low)), 0, 0), (unit(grains(src('i:Packing Boxes', 0, 2.2), n, int(20 * n / .5 * dense), b, (.02, .06), (.6 * k, 1.1 * k), (900, 4200), low)), 0, -4)), (0, -8), (n * .12, 0), (n * .45, -9), (n * .9, -34)))
@job
def bolt():
    """Up, back, forward, down: a well worn rifle, by the ear. Four small pieces of steel, with the slide between them."""
    slide = src('i:Combination Lock Opening', 2.2, 3.5)
    for v in range(5):
        begin(f'bolt{v + 1}'); k = [1, .94, 1.06, .98, 1.03][v]; j = lambda: R.uniform(-.012, .012); s = lambda n, g: env(hp(speed(slide, 1.5 * k), 1500)[int(R.uniform(0, .2) * SR):][:int(n * SR)], (0, -20), (n * .5, 0), (n, -20))
        shut = lay(.3, (env(hp(speed(hit(src('i:Camera Shutter', .09, .2)), .9 * k), 500), (0, 0), (.02, -8), (.06, -30), (.1, -60)), 0, -7), (click(5.30, .10, .92 * k, 220), .002, 0), (env(lp(hp(speed(hit(src('m:Auto Close Door 1', .1, .4)), 1.5 * k), 240), 3200), (0, 0), (.03, -8), (.1, -40)), .001, -5), (env(hp(hit(src('m:Auto Open Door 1', .08, .3)), 420), (0, 0), (.05, -14), (.15, -50)), 0, -8)); back = lay(.3, (click(5.30, .1, 1.1 * k, 300), 0, 0), (env(lp(hp(speed(hit(src('m:Auto Open Door 1', .08, .3)), 1.7 * k), 300), 3500), (0, 0), (.03, -8), (.09, -40)), .001, -5), (env(hp(speed(hit(src('m:Can Open', .36, .6)), .8 * k), 700), (0, 0), (.04, -14), (.12, -50)), 0, -8))
        give(f'bolt{v + 1}', lay(1.0, (unit(click([.51, 1.22, .02, 4.18, .51][v], .1, 1.1 * k)), 0, -9), (unit(s(.10, 0)), .035, -29), (unit(back), .135 + j(), -4), (unit(s(.13, 0)), .25, -28), (unit(shut), .385 + j(), 0), (unit(click(3.74, .12, .95 * k)), .50 + j(), -6), (cloth(.7, 1.1), .05, -32)), m=-28, top=-8, o=.1)
@job
def dry():
    """Nothing in it."""
    for v in range(3): begin(f'dry{v + 1}'); k = [1.25, 1.18, 1.32][v]; give(f'dry{v + 1}', lay(.3, (unit(click(3.74, .1, k, 500)), 0, 0), (unit(env(hp(speed(hit(src('m:Can Open', .02, .2)), k), 900), (0, 0), (.03, -16), (.08, -60))), .012, -8), (unit(click(1.22, .1, k)), .055, -14)), m=-34, top=-14, o=.05)
@job
def jam():
    """Mud in the bolt: it goes half way, twice, and grinds."""
    for v in range(3):
        begin(f'jam{v + 1}'); k = [1, .93, 1.07][v]; g = hp(speed(src('i:Combination Lock Opening', 2.4, 3.4), .8 * k), 900); grit = grains(src('m:Horse Gallop on Gravel', 8), .3, 26, lambda u: .02 + .24 * u, (.008, .025), (1.4, 2.4), (3000, 8000), 1200)
        give(f'jam{v + 1}', lay(.95, (unit(click(5.30, .1, 1.3 * k, 400)), 0, -2), (unit(grit), .05, -10), (unit(env(g[:int(.2 * SR)], (0, -8), (.1, 0), (.2, -14))), .06, -15), (unit(click(4.18, .1, k)), .27, -7), (unit(click(5.30, .1, 1.12 * k, 350)), .40, 0), (unit(grit), .43, -12), (unit(click(3.74, .12, .9 * k)), .60, -5)), m=-28, top=-9, o=.15)
@job
def zip():
    """The tent's zip, a few teeth at a time; the slider runs lighter the higher it gets."""
    w = src('i:Bicycle Coasting', .5, 13)
    for i, z in enumerate('abcd'):
        for v in range(5):
            begin(f'zip_{z}{v + 1}'); a = R.uniform(0, 11); k = [1.05, 1.15, 1.27, 1.4][i]; y = hp(speed(w[int(a * SR):int((a + .14) * SR)], k), 900); y = lp(y, [5200, 6200, 7400, 9000][i]); give(f'zip_{z}{v + 1}', env(lay(.085, (unit(y), 0, 0), (cloth(.08, 1.5, 700, 2), 0, -15)), (0, -8), (.012, 0), (.05, -4), (.085, -24)), whole=-42, top=-23, i=.004, o=.03)
@job
def flap():
    """Canvas, once."""
    for v, t in enumerate((16.0, 31.14, 46.83, 9.76, 49.88)): begin(f'flap{v + 1}'); y = hp(src('i:Sail Boat', t - .06, t + .6), 130); give(f'flap{v + 1}', env(y, (0, -14), (.05, 0), (.2, -9), (.6, -40)), m=-33, top=-14, i=.01, o=.2)
@job
def sheet():
    """A whole wall of wet canvas dragged off its poles, right over your head."""
    for v in range(3):
        begin(f'sheet{v + 1}'); n = 1.6; a = [15.6, 30.8, 46.5][v]; y = speed(src('i:Sail Boat', a, a + 2.6), [1.25, 1.15, 1.35][v]); r = speed(src('i:Packing Boxes', 3.1, 3.95), [.62, .7, .56][v]); w = src('m:Ski 1', .9, 3)
        give(f'sheet{v + 1}', lay(n, (unit(env(hp(y, 140), (0, -14), (.25, 0), (.8, -6), (n, -36))), 0, 0), (unit(env(lp(hp(r, 260), 4200), (0, -12), (.3, 0), (1.2, -30))), .08, -8), (unit(env(hp(w, 400), (0, -30), (.4, 0), (1.5, -34))), .1, -11), *[(unit(click(t, .1, 1.5, 900)), .3 + .23 * i, -17 - i * 2) for i, t in enumerate((.51, 1.22, 4.18))]), m=-22, top=-7, i=.02, o=.4)
@job
def shove():
    """A shoulder, not a drum: wet wool, webbing, a buckle, and the breath it knocks out of somebody."""
    for v in range(7):
        begin(f'shove{v + 1}'); k = R.uniform(.85, 1.15); body = env(lp(hp(speed(hit(src(['m:Soccer Kick 2', 'm:Tennis Volley 1' if 0 else 'i:Tennis Volley 01', 'i:Tennis Volley 02', 'i:Jumping in Pool'][v % 4])), .62 * k), 170), 1500), (0, -3), (.02, 0), (.12, -18), (.3, -45))
        give(f'shove{v + 1}', lay(.7, (unit(body), 0, -5), (cloth(.45, .9 * k), 0, 0), (cloth(.35, 1.2, 600), .06, -7), *[(unit(click(t, .07, R.uniform(1.6, 2.3), 1500)), R.uniform(.03, .3), R.uniform(-22, -14)) for t in R.choice([.02, .51, 1.22, 4.18], 2, False)]), m=-33, top=-13, i=.004, o=.2)
@job
def squelch():
    """Mud letting go of something. Wet, near the ground, nothing under it that beats."""
    for v in range(8):
        begin(f'squelch{v + 1}'); p = src('i:Canoe Paddle', [3.2, 10.36, 17.52, 18.8, 20.92, 14.35, 6.95, 13.3][v], [3.2, 10.36, 17.52, 18.8, 20.92, 14.35, 6.95, 13.3][v] + .5); q = src('m:Bubbles', .4 + 1.1 * v, .4 + 1.1 * v + .6); w = src('m:Bottle Pour', .55 + .3 * v, 1.2 + .3 * v)
        give(f'squelch{v + 1}', lay(.5, (unit(env(lp(hp(speed(p, .8), 260), 2200), (0, -18), (.07, -2), (.2, -14), (.45, -44))), 0, -7), (unit(env(lp(hp(speed(q, R.uniform(.45, .7)), 180), 2600), (0, -20), (.06, 0), (.22, -8), (.5, -40))), 0, 0), (unit(env(hp(speed(w, R.uniform(.5, .75)), 300), (0, -24), (.12, 0), (.4, -34))), .02, -4)), m=-41, top=-20, i=.015, o=.12)
@job
def thud():
    """Something heavy put down, or somebody. The weight is in the cloth and the floor, not in a drum."""
    T_ = [('m:Door close 2', .25, .8), ('i:Packing Boxes', 1.06, .7), ('m:Door open 1', .22, .8), ('m:Basketball Backboard', .32, .62), ('i:Packing Boxes', 4.03, .75)]
    for v, (n, t, k) in enumerate(T_): begin(f'thud{v + 1}'); y = lp(hp(speed(hit(src(n, t, t + .5)), k), 75), 1500); give(f'thud{v + 1}', lay(.8, (unit(env(y, (0, 0), (.06, -3), (.25, -20), (.6, -50))), 0, 0), (cloth(.5, .8), .01, -9), (cloth(.35, .7), .12, -14)), m=-31, top=-13, o=.3)
BEARER = 'v:Bearer|'
def breath(who, a, b, k=1., low=260): y = src('v:' + who); y = y[int(a * SR):int(b * SR)]; return unit(fade(hp(speed(y, k), low), .07, .13))
def line(who, begins): s = json.loads((kit.G / 'Tools/port/scenes.json').read_text('utf8')); return next(f'{l[0]}|{l[1]}' for v in s.values() for l in v['lines'] if l[0] == who and l[1].startswith(begins))
@job
def pant():
    """Your own breath, running: real ones, out of the recordings of a man who has been carrying another."""
    s = line('Bearer', 'Found him in the works')
    for v, (a, b) in enumerate(((1.89, 2.46), (2.45, 2.93), (2.92, 3.36), (6.33, 6.94), (6.95, 7.48), (7.46, 7.99))): begin(f'pant{v + 1}'); give(f'pant{v + 1}', lay(.62, (breath(s, a, b, R.uniform(.97, 1.03)), .01, 0)), m=-36, top=-16, i=.03, o=.12)
@job
def gasp():
    """Breath knocked in, or out."""
    for v, (w, q, a, b, k) in enumerate((('Bram', 'We made it', .02, .64, 1), ('First man', 'That’s better', .31, .92, 1.04), ('Emil', 'It’s…', .89, 1.43, .97), ('Emil', 'It’s…', 2.18, 2.71, 1.05))): begin(f'gasp{v + 1}'); give(f'gasp{v + 1}', lay(.8, (breath(line(w, q), a, b, k, 200), .005, 0)), m=-26, top=-9, i=.02, o=.12)
@job
def clang():
    """A rifle against a rifle."""
    for v in range(4):
        begin(f'clang{v + 1}'); k = [.72, .64, .8, .58][v]; a = hp(speed(hit(src('m:Clank')), k), 300); b = hp(speed(hit(src(['u:Footstep_Metal_Catwalk_Land01', 'u:Footstep_Metal_Catwalk_Land03', 'u:Footstep_Metal_Catwalk_Land05', 'u:Footstep_Metal_Catwalk_Land01'][v])), 1.3 * k + .2), 350); c = hp(speed(hit(src('i:Coin Drop on Concrete')), .33 + .05 * v), 500); w = hp(hit(src('m:Baseball Bat 1' if v % 2 else 'm:Golf Hit 3')), 250)
        give(f'clang{v + 1}', lay(1.5, (unit(a), 0, -1), (unit(b), 0, -5), (unit(env(c, (0, 0), (.3, -14), (1.2, -45))), .004, -16), (unit(w), 0, -7)), m=-21, top=-6, i=.0005, o=.5)
@job
def whoosh():
    """Something going past in the air."""
    for v in range(5):
        begin(f'whoosh{v + 1}'); y = [lambda: glide(src('m:Jet Fly By', .3, 3.6), [4.2, 3.6, 2.4]), lambda: glide(src('m:Ski 2', .3, 3.4), [2.2, 2.6, 2.]), lambda: glide(src('m:Skateboard', 1., 4.6), [3.2, 3.4, 2.5]), lambda: glide(src('m:Race Car Drive By', .1, 1.3), [1.3, 1.2, .9]), lambda: glide(src('m:Hockey Skate', 1.6, 4.4), [2.2, 2.6, 2.2])][v](); n = min(1.4, sec(y)); y = hp(y[:int(n * SR)], 160); give(f'whoosh{v + 1}', y, m=-22, top=-9, i=.12, o=min(.5, n * .45))
@job
def grab():
    """A hand closing on something and pulling."""
    for v in range(4): begin(f'grab{v + 1}'); y = env(lp(hp(speed(hit(src(['i:Tennis Volley 01', 'i:Tennis Volley 02', 'i:Basketball Net Swish', 'm:Golf Hit 1'][v])), .7), 260), 2600), (0, 0), (.05, -8), (.2, -40)); give(f'grab{v + 1}', lay(.5, (unit(y), 0, -3), (cloth(.4, 1.2), .01, -2), (unit(click(.51, .07, 1.7, 1200)), .07, -17)), m=-36, top=-15, o=.15)
@job
def flick():
    """A small lever, and the spring behind it."""
    for v in range(3): begin(f'flick{v + 1}'); k = [1.2, 1.1, 1.35][v]; give(f'flick{v + 1}', lay(.5, (unit(env(hp(speed(hit(src('m:Can Open', .36, .7)), k), 700), (0, 0), (.05, -16), (.2, -50))), 0, 0), (unit(click(.51, .1, 1.4 * k, 900)), .05, -8), (unit(env(hp(speed(hit(src('m:Can Open', .26, .35)), 1.3 * k), 1500), (0, 0), (.02, -10), (.06, -50))), .10, -12)), m=-33, top=-12, o=.15)
@job
def whistle():
    """An officer's whistle, and two more down the line. (The squeal of a barn door on its hinge, run slower, with the pea put back.)"""
    y = src('i:Barn Door Open', 1.24, 2.10); y = hp(y, 2200, 4)
    def blow(k, n, d=.3):   # the pea: 26 times a second, not quite evenly, and a little breath round the note
        z = speed(y, k); m = int(.12 * SR); o = z
        while sec(o) < n: u = np.linspace(0, np.pi / 2, m)[:, None]; o = np.concatenate([o[:-m], o[-m:] * np.cos(u) + z[m:2 * m] * np.sin(u), z[2 * m:]])
        o = o[:int(n * SR)]; t = np.arange(len(o)) / SR; w = 2 * np.pi * np.cumsum(26 + 5 * np.interp(t, np.linspace(0, n, 14), R.uniform(-1, 1, 14))) / SR; g = (1 - d * (.5 + .5 * np.sin(w)))[:, None]; p = np.clip(np.arange(len(o)) + .00006 * SR * np.sin(w), 0, len(o) - 1); o = np.stack([np.interp(p, np.arange(len(o)), (o * g)[:, c]) for c in range(2)], 1); a = np.resize(src('i:Big Waterfall', 1, 6), (len(o), 2)); o = unit(o) + unit(hp(lp(a, 11000), 1800)) * db(-18) * g; return unit(env(o, (0, -16), (.02, -2), (.06, 0), (n - .05, -1), (n, -30)))
    for v in range(3):
        begin(f'whistle{v + 1}'); src('i:Barn Door Open'); k = [.75, .71, .79][v]; field = src(MORTAR[v], .3); near = lay(2.6, (blow(k, .34), 0, -2), (blow(k, 1.25), .46, 0)); two = lp(lay(3.4, (blow(k * .94, 1.4), .75, 0)), 5000); three = lp(lay(3.4, (blow(k * 1.06, 1.1), 1.25, 0)), 3800); air = unit(smear(near, 1.2, 900, 6000, field))
        give(f'whistle{v + 1}', lay(3.6, (near, 0, 0), (pan(two, -.7), .02, -22), (pan(three, .8), 0, -26), (air, .03, -15)), m=-19, top=-7, i=.002, o=.8)

# ================================================================ rooms and engines
rms = lambda y: y / np.sqrt((y ** 2).mean())
@job
def machines():
    """The shell factory, from inside it: shafts and belts, a press that does not keep time with anything, steam."""
    begin('loop_machines'); n = 40.; a = bed(src('m:Train Pass FX 1', 3, 11), n, (3, 5), 1.5, (.8, 1)); b = bed(src('u:Tank_Loop2'), n, (1.4, 2.2), .5, (.7, .85)); c = bed(src('m:Typewriter Electric', .25, 4.9), n, (2, 3.4), .8, (.62, .85)); d = bed(src('i:Bicycle Coasting', 1, 12.5), n, (4, 7), 1.5, (.45, .6)); parts = []
    for _ in range(11): t = R.uniform(0, n); y = hp(speed(hit(src(['m:Clank', 'u:Footstep_Metal_Catwalk_Land03', 'i:Slamming Metal Lid', 'u:Smash_MetalTowerFall_Spark'][R.integers(4)])), R.uniform(.45, .8)), 220); y = lp(y, R.uniform(1400, 3600)); parts += [(pan(unit(smear(unit(y)[:int(.6 * SR)], 1.3, 200, 2600, src(MORTAR[2], .3))), R.uniform(-.9, .9)), t, R.uniform(-16, -7)), (pan(unit(y), R.uniform(-.9, .9)), t, R.uniform(-22, -12))]
    for _ in range(6): t = R.uniform(0, n); y = lp(speed(src(['u:steam_burst04', 'u:Steam_Loop02'][R.integers(2)]), R.uniform(.7, 1)), 6000); parts.append((pan(env(unit(y), (0, -25), (.15, 0), (sec(y) * .6, -5), (sec(y), -40)), R.uniform(-.8, .8)), t, R.uniform(-19, -11)))
    g = lambda y, k: y * db(np.interp(np.arange(len(y)) / SR, *swell(n, k)))[:, None]; base = g(rms(ring(lp, ring(hp, a, 95), 2600)), 2) + g(rms(ring(lp, ring(hp, b, 90), 1200)), 2) * db(-4) + rms(ring(lp, ring(hp, c, 500), 3000)) * db(-13) + g(rms(ring(lp, ring(hp, d, 500), 5000)), 3) * db(-9); give('loop_machines', base + wrap(n, *parts) * 9, whole=-28, top=-10, loop=True)
@job
def room():
    """A closed place at night, and the air outside it."""
    begin('loop_room'); n = 34.; a = bed(src('m:Cave and Wind', 2, 29), n, (7, 11), 3, (.55, .7)); b = bed(src('i:Airplane Cabin', 3, 28), n, (6, 9), 3, (.5, .6)); give('loop_room', rms(ring(lp, ring(hp, a, 60), 420)) + rms(ring(lp, ring(hp, b, 60), 260)) * db(-9), whole=-43, top=-24, loop=True)
@job
def fire(): begin('loop_fire'); n = 30.; a = bed(src('u:Fire01'), n, (2.5, 4), .9, (.88, 1.12)); c = grains(src('m:Horse Gallop on Gravel', 8), n - .2, 170, lambda u: (n - .5) * u, (.004, .02), (1.6, 3), (3000, 9000), 1200); give('loop_fire', lay(n, (rms(ring(hp, a, 60)), 0, 0), (unit(c), .05, 5)), whole=-28, top=-9, loop=True)
@job
def rain(): begin('loop_rain'); n = 36.; a = bed(src('i:Hard Rain', .6, 9.4), n, (3, 5), 1.6, (.86, 1.04)); b = bed(src('i:Rain Heavy Thunder', 12, 33), n, (6, 9), 2.5, (.95, 1.05)); give('loop_rain', rms(ring(lp, ring(hp, a, 160), 9000)) + rms(ring(hp, b, 220)) * db(-4), whole=-20, top=-6, loop=True)
@job
def sea(): begin('loop_sea'); n = 58.; a = bed(src('i:Ocean Surf', 2, 61), n, (14, 20), 4, (.92, 1)); give('loop_sea', ring(hp, a, 50), whole=-28, top=-9, loop=True)
@job
def train(): begin('loop_train'); n = 32.; a = bed(src('m:Train Pass FX 2', 3, 15), n, (5, 8), 1.2); b = bed(src('m:Train Pass FX 1', 3, 11), n, (4, 6), 1.6, (.85, .95)); give('loop_train', rms(ring(lp, ring(hp, a, 90), 4200)) + rms(ring(lp, ring(hp, b, 80), 1800)) * db(-3), whole=-29, top=-10, loop=True)
@job
def hum(): begin('loop_hum'); n = 28.; a = bed(src('m:Ship Ambience', 2, 15), n, (5, 8), 2, (.5, .5)); b = bed(src('i:Airplane Cabin', 3, 28), n, (6, 9), 3, (.8, .8)); give('loop_hum', rms(ring(lp, a, 900)) * db(-6) + rms(ring(lp, ring(hp, b, 60), 700)), whole=-38, top=-20, loop=True)

@job
def land():
    """The country from above, where nobody speaks: works a long way down, low and even, belts running, air, and once in a minute and a half a train that is going somewhere else."""
    begin('loop_land'); n = 88.; w = bed(src('m:Cave and Wind', 2, 29), n, (7, 11), 3, (.8, .95)); a = bed(src('u:Tank_Loop2'), n, (1.6, 2.4), .7, (.5, .58)); b = bed(src('m:Train Pass FX 1', 3, 11), n, (4, 6), 2, (.6, .7)); c = bed(src('i:Bicycle Coasting', 1, 12.5), n, (5, 9), 2, (.36, .42))
    t = unit(src('m:Train Pass FX 2', .5, 17.5)); t = lp(lp(speed(t, .86), 750), 1400); t = env(t, (0, -50), (4, -14), (8.5, 0), (12, -2), (16, -16), (sec(t), -50)); g = lambda y, k: y * db(np.interp(np.arange(len(y)) / SR, *swell(n, k)))[:, None]
    give('loop_land', g(rms(ring(lp, ring(hp, w, 90), 800)), 2) * db(-5) + g(rms(ring(lp, ring(hp, a, 70), 420)), 1) * db(-3) + rms(ring(lp, ring(hp, b, 80), 520)) * db(-5) + g(rms(ring(lp, ring(hp, narrow(c, .6), 450), 2600)), 2) * db(-13) + wrap(n, (pan(t / np.sqrt((t ** 2).mean()), .45), 47, -8)), whole=-28, top=-10, loop=True)
@job
def birds():
    """A wood with birds in it, by day, some way off."""
    begin('loop_birds'); n = 58.; a = bed(src('i:Forest', 1, 62), n, (9, 14), 2.5, (.92, 1.0)); give('loop_birds', rms(ring(lp, ring(hp, a, 1300), 6500)), whole=-32, top=-12, loop=True)
@job
def crickets():
    """The same fields after dark."""
    begin('loop_crickets'); n = 32.; a = bed(src('m:Crickets', .2, 9.2), n, (4, 6), 1.2, (.9, .98)); b = bed(src('i:Forest Evening', 2, 31), n, (6, 9), 2); give('loop_crickets', rms(ring(lp, ring(hp, a, 1500), 5200)) + rms(ring(lp, ring(hp, b, 1500), 4000)) * db(-9), whole=-34, top=-16, loop=True)

# ================================================================ things
@job
def snap():
    """A bullet that was for you: the crack it drags along, right at the ear, and the air closing behind it."""
    for v in range(7):
        begin(f'snap{v + 1}'); k = [1, .9, 1.12, .96, 1.05, .86, 1.18][v]; c = env(hp(speed(hit(src('u:AssaultHeavy_Fire_LowAmmo_01')), 1.7 * k), 1400), (0, 0), (.006, -3), (.022, -24), (.05, -60)); w = env(hp(speed(hit(src(['m:Golf Hit 1', 'm:Baseball Bat 2', 'i:Golf Hit', 'i:Tennis Volley 02'][v % 4])), 1.6 * k), 2000), (0, 0), (.01, -10), (.04, -50)); y = src('m:Jet Fly By', 1.1, 2.9); y = hp(glide(y, [[13, 10, 6], [11, 8, 5], [15, 12, 7]][v % 3]), 1300)
        give(f'snap{v + 1}', lay(.45, (unit(c), 0, 0), (unit(w), .0005, -5), (unit(env(y, (0, -4), (.02, 0), (.09, -12), (.2, -40))), .001, -13), (unit(smear(c, .4, 700, 3200, src(MORTAR[1], .3))), .02, -20)), m=-27, top=-6, i=.0003, o=.15)
@job
def crack():
    for v in range(4): begin(f'crack{v + 1}'); k = [.62, .55, .7, .8][v]; y = env(hp(speed(hit(src('m:Clank')), k), 260), (0, 0), (.05, -8), (.3, -34)); z = env(hp(speed(hit(src(['m:Billiards 1', 'm:Billiards 2', 'm:Baseball Bat 2', 'm:Golf Hit 2'][v])), .7), 200), (0, 0), (.04, -14), (.12, -50)); give(f'crack{v + 1}', lay(.8, (unit(z), 0, 0), (unit(y), .003, -4), (unit(grains(src('m:Clank'), .7, 9, lambda u: .05 + .5 * u * u, (.01, .04), (.7, 1.4), (2500, 7000), 700)), 0, -15)), m=-31, top=-8, i=.0005, o=.25)
@job
def glass():
    for v in range(4): begin(f'glass{v + 1}'); k = [1.25, 1.1, 1.4, .95][v]; y = hp(speed(hit(src('m:Clank')), k), 900); g = grains(src('m:Clank'), 1.6, 46, lambda u: .02 + 1.3 * u ** 2.2, (.02, .12), (1.1, 2.6), (5000, 14000), 1500); give(f'glass{v + 1}', lay(1.7, (unit(y), 0, 0), (unit(hp(speed(hit(src('m:Clank')), k * .7), 600)), .02, -7), (unit(g), 0, -5)), m=-20, top=-6, i=.0005, o=.5)
@job
def bells():
    """One stroke of a big bell a street away."""
    begin('bell'); y = speed(hit(src('m:Bell Buoy')), .46); give('bell', lay(6.5, (hp(y, 90), 0, 0), (unit(hp(speed(hit(src('m:Bell Buoy')), .69), 200)), .001, -11), (unit(smear(y, 2., 120, 2200, src(MORTAR[2], .3))), .05, -10)), m=-17, top=-7, i=.001, o=1.5)
@job
def ding():
    for v in range(2): begin(f'ding{v + 1}'); y = hp(speed(hit(src('m:Bell Buoy')), [2.45, 2.6][v]), 700); give(f'ding{v + 1}', env(y, (0, 0), (.4, -9), (1.5, -40))[:int(1.5 * SR)], m=-20, top=-8, i=.0008, o=.4)
@job
def alarm(): begin('ring'); y = src('i:Alarm Clock Bell', .3, 4); give('ring', env(hp(y[:int(2.7 * SR)], 500), (0, 0), (1.35, 0), (1.5, -14), (2.7, -44)), m=-17, top=-6, i=.01, o=.25)
@job
def phone(): begin('phone'); give('phone', hp(src('i:Old Telephone Ring', .1, 4.4), 350), m=-22, top=-9, i=.01, o=1.2)
@job
def horn(): begin('horn'); y = src('i:Ferry Fog Horn', .1, 7); y = np.concatenate([y[:int(2.6 * SR)] * 1, y[-int(1.1 * SR):]]) if 0 else speed(y, 1.55); give('horn', hp(y[:int(4.3 * SR)], 70), m=-17, top=-6, i=.06, o=.8)
def steady(x, n=.36):   # the stretch of n seconds in which the note moves least
    h = int(.02 * SR); w = 4096; f = []
    for i in range(0, len(x) - w, h): s = np.abs(np.fft.rfft(x[i:i + w].mean(1) * np.hanning(w))); f.append(np.argmax(s[20:400]) + 20)
    f = np.array(f); k = int(n / .02); v = [f[i:i + k].std() + (0 if np.abs(x[i * h:(i + k) * h]).max() > .3 else 99) for i in range(len(f) - k)]; i = int(np.argmin(v)); return x[i * h:(i + k) * h]
@job
def siren():
    """Cranked by hand: it climbs, holds and runs down."""
    begin('siren'); y = steady(src('i:European Siren', 0, 6)); m = int(.08 * SR); o = y
    while sec(o) < 7: u = np.linspace(0, np.pi / 2, m)[:, None]; o = np.concatenate([o[:-m], o[-m:] * np.cos(u) + y[m:2 * m] * np.sin(u), y[2 * m:]])
    z = glide(o, [.42, .85, 1.02, 1.05, 1.02, .8, .5]); z = z[:int(6.5 * SR)]; give('siren', lay(7.5, (env(z, (0, -14), (1.2, -2), (4, 0), (6.4, -22)), 0, 0), (unit(smear(z, 1.6, 200, 2200, src(MORTAR[0], .3))), .1, -10)), m=-18, top=-7, i=.1, o=.8)
@job
def knock(): begin('knock'); y = src('m:Door Knock', 0, .78); give('knock', hp(y, 90), m=-23, top=-7, o=.12)
@job
def ticks():
    """One tick and one tock of the same real clock."""
    x = src('m:Clock Tick'); m = np.abs(x).max(1); at = [i for i in np.where((m == maximum_filter1d(m, int(.15 * SR))) & (m > .15))[0] if SR * .03 < i < len(x) - .12 * SR]
    for v in range(4):
        for j, n in enumerate(('tick', 'tock')): begin(f'{n}{v + 1}'); src('m:Clock Tick'); i = at[(2 * v + j) % len(at)]; y = env(hp(x[i - int(.004 * SR):i + int(.11 * SR)], 300), (0, 0), (.03, -8), (.11, -44)); y = speed(y, 1. if j == 0 else .84); give(f'{n}{v + 1}', y, m=-49, top=-24, i=.001, o=.03)
@job
def key():
    T_ = [.30, .53, .67, 1.76, 2.86, 3.22, 3.43, 4.44]
    for v, t in enumerate(T_): begin(f'key{v + 1}'); y = env(hp(src('m:Typewriter Electric', t - .012, t + .13), 260), (0, 0), (.04, -5), (.14, -34)); give(f'key{v + 1}', y, m=-39, top=-14, i=.002, o=.04)
@job
def coin():
    for v, (n, a, z) in enumerate((('i:Coin Drop on Wood', 0, 1.6), ('i:Coin Drop on Concrete', .40, 1.6), ('i:Coin Drop on Wood', .78, 2.0))): begin(f'coin{v + 1}'); give(f'coin{v + 1}', hp(src(n, a, z), 300), m=-24, top=-10, i=.001, o=.4)
@job
def paper():
    for v in range(5): begin(f'paper{v + 1}'); n = [.42, .5, .36, .55, .45][v]; give(f'paper{v + 1}', unit(env(lay(n, (unit(grains(src('i:Packing Boxes', 1.0, 2.3), n, 60, lambda u: n * .85 * u, (.01, .04), (1.5, 2.8), (6000, 14000), 1100)), 0, 0), (unit(hp(speed(src('i:Packing Boxes', 1.05 + .2 * v, 2.3), 1.8), 1400))[:int(n * SR)], 0, -9)), (0, -12), (n * .2, 0), (n * .6, -8), (n, -36))), m=-34, top=-15, i=.01, o=.1)
@job
def stamp():
    for v in range(3): begin(f'stamp{v + 1}'); k = [.9, .82, 1][v]; give(f'stamp{v + 1}', lay(.6, (unit(env(lp(hp(speed(hit(src('m:Door close 2', .25)), k), 85), 3000), (0, 0), (.05, -6), (.25, -36))), 0, 0), (unit(click(.51, .08, .9, 400)), .002, -9), (unit(env(hp(speed(hit(src('i:Tennis Volley 01')), .8), 200), (0, 0), (.08, -30))), 0, -6)), m=-29, top=-10, o=.2)
@job
def saw():
    """Four pulls, none like the last."""
    for v in range(4): begin(f'saw{v + 1}'); y = src('m:Ski 2', 1.0 + .22 * v, 2.6); r = src('i:Record Player Scratching'); n = .5; give(f'saw{v + 1}', lay(n, (unit(env(hp(speed(y, 1.5), 500)[:int(n * SR)], (0, -14), (.12, 0), (.36, -4), (n, -34))), 0, 0), (unit(grains(src('i:Bicycle Coasting', 1, 9), n, 24, lambda u: .02 + .4 * u, (.006, .02), (.5, .8), (2000, 5000), 500)), 0, -5), (unit(env(hp(speed(r, .8), 300)[:int(.4 * SR)], (0, -20), (.15, 0), (.4, -30))), .02, -13)), m=-31, top=-12, i=.02, o=.12)
@job
def slosh():
    for v in range(4): begin(f'slosh{v + 1}'); a = [10.25, 13.2, 17.45, 18.7][v]; give(f'slosh{v + 1}', env(hp(src('i:Canoe Paddle', a, a + .9), 200), (0, -10), (.12, 0), (.4, -10), (.9, -36)), m=-35, top=-14, i=.03, o=.3)
@job
def wring():
    for v in range(4): begin(f'wring{v + 1}'); src('m:Bottle Pour'); n = .6; give(f'wring{v + 1}', lay(n, (cloth(.5, .75, 240), 0, 0), (unit(env(hp(src('m:Bottle Pour', .5 + .35 * v, 1.3 + .35 * v), 500), (0, -20), (.2, 0), (.6, -26))), .05, -6)), m=-36, top=-16, i=.02, o=.15)
@job
def clap(): begin('clap'); y = src('i:Recital Crowd Applause', .1, 11.8); n = 3.6; give('clap', env(hp(y[int(1.5 * SR):int((1.5 + n) * SR)], 220), (0, -18), (.5, 0), (2, -3), (n, -34)), m=-30, top=-12, i=.05, o=.8)
@job
def clod():
    for v in range(4): begin(f'clod{v + 1}'); n = .9; give(f'clod{v + 1}', lay(n, (unit(grains(src('m:Horse Gallop on Gravel', 8), n, 80, lambda u: .02 + .5 * u ** 1.7, (.02, .07), (.45, .9), (900, 4200), 170)), 0, 0), (unit(env(lp(hp(speed(hit(src('m:Clank')), .5), 400), 3500), (0, 0), (.2, -30))), 0, -15)), m=-32, top=-11, i=.004, o=.2)
@job
def shred(): begin('shred'); y = speed(src('i:Packing Boxes', 3.12, 3.95), .55); give('shred', lay(1.6, (unit(env(hp(y, 260), (0, -12), (.1, 0), (1.1, -6), (1.5, -30))), 0, 0), (unit(grains(src('i:Packing Boxes', 1, 2.4), 1.6, 70, lambda u: 1.3 * u, (.01, .05), (.8, 1.6), (3000, 9000), 500)), 0, -8)), m=-27, top=-10, o=.3)
@job
def squeak(): begin('squeak'); give('squeak', hp(src('m:Door Squeak', .2, 1.3), 250), m=-30, top=-14, i=.05, o=.3)
@job
def hiss(): begin('hiss'); give('hiss', env(lp(hp(src('u:steam_burst04'), 700), 9000), (0, 0), (.7, -6), (1.2, -30)), m=-26, top=-13, i=.02, o=.3)
@job
def wood():
    for v in range(2): begin(f'wood{v + 1}'); give(f'wood{v + 1}', lay(1.4, (hp(src('i:Barn Door Close', .43, 1.0), 85), 0, 0), (unit(grains(src('i:Barn Door Close', .4, 1.2), 1.3, 12, lambda u: .1 + .9 * u, (.03, .09), (.7, 1.2), (1500, 4000), 200)), 0, -11)), m=-23, top=-7, o=.4)
@job
def cymbal(): begin('cymbal'); y = src('i:Cartoon Cymbal Hit'); z = speed(y, .5); w = smear(hp(y, 900), 2.6, 900, 9000, src(MORTAR[0], .2)); give('cymbal', lay(3.4, (hp(y, 200), 0, 0), (unit(hp(z, 260)), .002, -4), (unit(w), .02, -9)), m=-15, top=-5, i=.0005, o=1)
@job
def clicks():
    for v in range(3): begin(f'click{v + 1}'); give(f'click{v + 1}', lay(.2, (unit(click([.51, 1.22, 3.74][v], .09, 1.35, 700)), 0, 0)), m=-38, top=-16, o=.05)
@job
def boo():
    """What the rally calls sea: the square turning against you."""
    for v in range(3): begin(f'sea{v + 1}'); n = 4.4; y = speed(src('i:Booing Crowd', .1 + .4 * v, 7.4), [.76, .72, .8][v]); z = speed(src('m:Crowd Boo'), [.7, .76, .66][v]); give(f'sea{v + 1}', lay(n, (unit(env(lp(hp(y, 150), 3000), (0, -24), (.7, 0), (2.8, -5), (n, -36))), 0, 0), (unit(env(lp(hp(z, 130), 2600), (0, -20), (.4, 0), (2.5, -8), (4, -36))), .3, -4)), m=-19, top=-7, i=.05, o=.9)
@job
def dive():
    """The ground going away."""
    begin('dive'); y = glide(src('u:Brumak_RocketInAir02'), [1.1, .7, .45, .32]); z = glide(src('i:Volcano Erupting', 5, 15), [1.8, 1.2, .8, .6]); n = 7.; j = src('m:Jet Fly By', .2, 4.6); j = glide(j, [.9, .7, .5]); e = lambda x: env(unit(x[:int(n * SR)]), (0, -16), (.5, 0), (2.5, -5), (n, -40)); give('dive', lay(n, (e(lp(hp(y, 60), 2200)), 0, 0), (e(lp(hp(z, 45), 500)), 0, -5), (e(lp(hp(j, 90), 1800)), 0, -4)), m=-18, top=-6, i=.03, o=1.5)
@job
def charge():
    """The charge's music without its drum: one deep hit every 1.07 s, three quarters of its power under 120 Hz, was somebody stamping all through the opening. Below 190 Hz nothing may stand out of what is around it; the notes stay."""
    begin('music_charge'); x, r = sf.read(kit.G / 'Art/sound-computed/music_charge.wav', always_2d=True); n = len(x); q = np.fft.rfftfreq(n, 1 / r); low = np.fft.irfft(np.fft.rfft(x, axis=0) / (1 + (q / 190) ** 8)[:, None], n, axis=0)
    from scipy.ndimage import percentile_filter, maximum_filter1d as mx, uniform_filter1d as uf; h = r // 100; k = n // h; e = np.sqrt((low[:k * h] ** 2).sum(1).reshape(k, h).mean(1)); e = mx(e, 5, mode='wrap'); g = np.minimum(1, uf(percentile_filter(e, 25, 150, mode='wrap'), 40, mode='wrap') / (e + 1e-9)); g = uf(g, 4, mode='wrap'); g = np.interp(np.arange(n), (np.arange(-1, k + 1) + .5) * h, np.concatenate([g[-1:], g, g[:1]]))
    y = x - low * (1 - g)[:, None]; sf.write(kit.OUT / 'music_charge.wav', y, r, subtype='PCM_16'); print('music_charge   low hits', round(20 * np.log10(np.abs(low).max()), 1), '->', round(20 * np.log10(np.abs(low * g[:, None]).max()), 1), 'dB')

if __name__ == '__main__':
    from concurrent.futures import ProcessPoolExecutor; want = [a for a in sys.argv[1:] if a in JOBS] or list(JOBS); F = kit.G / 'Tools/sound/made-of.json'
    def one(n): seed(n); kit.USED.clear(); begin('_'); JOBS[n](); s = kit.USED.pop('_'); return {k: {**s, **v} for k, v in kit.USED.items()}
    import multiprocessing as mp; ctx = mp.get_context('fork'); M = json.loads(F.read_text()) if F.exists() else {}
    with ctx.Pool(int(os.environ.get('CORES', 3))) as p:
        for u in p.imap_unordered(one, want): M.update({k: sorted(v) for k, v in u.items()})
    M = {k: v for k, v in M.items() if (OUT / f'{k}.wav').exists()}; F.write_text(json.dumps(dict(sorted(M.items())), indent=0, ensure_ascii=False))
