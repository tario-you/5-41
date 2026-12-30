FILL = lambda r, cd=.045: dict(at=[r, 95, 12], cd=cd, col=[1, .62, .36], soft=30, flick=.05, rad=260, shadow=0, spec=.25)   # just enough that the shadow of a nose is a shadow and no hole
# her kitchen: not the room itself. Two takes of it had a wall and then a board before the lens; so, like his dugout, a wall and a window by night, 1.2 m behind her and out of focus
WALL = [dict(mesh='Cube', at=[-20, -124, 0], size=[700, 8, 340], col=[.13, .105, .08], rough=.95), dict(mesh='Cube', at=[-20, -118, -48], size=[700, 5, 90], col=[.045, .034, .026], rough=.8),
    dict(mesh='Cube', at=[-116, -117, 4], size=[56, 3, 74], col=[.50, .56, .62], rough=.6)] + [dict(mesh='Cube', at=[-116 + x, -112, 4 + z], size=[w, 7, h], col=[.030, .024, .020], rough=.8) for x, z, w, h in ((0, 0, 5, 74), (0, 8, 56, 5), (-29, 0, 7, 82), (29, 0, 7, 82), (0, 39, 65, 7), (0, -39, 72, 6))]
DIM = [dict(q, col=[.27, .30, .34]) if q['at'] == [-116, -117, 4] else q for q in WALL]
DIM2 = [dict(q, col=[.095, .115, .145]) if q['at'] == [-116, -117, 4] else q for q in WALL]   # where her lamp shines on the window: night all the same
NIGHT = dict(at=[-116, -66, 14], cd=.045, col=[.66, .82, 1], soft=20, flick=0, rad=92, shadow=0, spec=0)   # reaches the panes and not her
# the five faces. cam: [t, round, up, far, aim right, aim up, field (top to bottom), focus]
WOOL = [dict(mesh='Cylinder', bone='RFinger11', at=[.3 + .27 * i, 0, 0], size=[1.86 - .02 * (i % 3), 1.86, .34], rot=[90 + (7 if i % 2 else -6), 0, 9 * (i % 3 - 1)], col=[.035, .085, .30], rough=1) for i in range(6)]   # (no loose end: it hung at her fingertip like a cigarette)
# hands: from the forearm on, bent 28 degrees at most (Tools/port/wrist.py), fingers curled as they are at rest, one small movement, and still
HAND = lambda O: [reach(5, 1, [(0, 0, [-8.4, 15.6, -15.6], [.20, .36, .91], [.62, -1, .1], .40, .55), (2.15, 1.9, [-7.4, 14.6, -14.4], [.17, .34, .92], [.72, -1, .1], .50, .75)], O, .8)]
# 4: she winds the wool round her finger, by the window. The smile is held back, and gets away
shot('s04', 5, **ODILE, at=[30, 0, 30], toward=[30, 29], fstop=1.6, things=WOOL + DIM2, reach=HAND,
    cam=[[0, 38, 0, 178, -3.4, -4.0, 10.0, -1], [5, 35, 0, 170, -3.0, -3.4, 9.6, -1]],
    lights=[dict(at=[-32, 38, 4], cd=1.25, col=FIRE, soft=3, flick=.16, rad=420), FILL(60), NIGHT],   # over her hand: from under it her mouth lay in the hand's shadow
    eyes=[(0, -9, -36), (.95, -6, -36), (2.0, -25, -6)], head=[(0, -4, -17, 2), (2.08, -10, -9, 4, 1.7)],   # the finger; and then out of the window, and with that the smile gets away
    how=dict(real='f_sit_table_idle*,f_idle_look_around*', breath=[(0, .4), (1.2, .75, 1.1), (2.6, .15, 1.9)]),
    face={'Smile:.62': [(0, .03), (1.9, .06), (3.5, .62), (5, .56)], 'Cheek:.8': [(0, .03), (2.1, .05), (3.6, .46), (5, .42)], 'Squint': [(0, .04), (2.1, .05), (3.6, .32), (5, .28)], 'Shut': [(0, 0), (1.0, .05), (1.9, .45), (2.9, .06)]},
    blinks=[(1.95, .24)], seed=4)
# 6: he reads her card and laughs without a sound
shot('s06', 4, **ANSEL, at=[30, 0, 30], toward=[30, 29], fstop=1.6, things=DUG,
    cam=[[0, -40, -2, 178, 3.6, -2.6, 9.0, -1], [4, -37, -2, 172, 3.2, -2.4, 8.7, -1]],
    lights=[dict(at=[24, 42, -9], cd=1.25, col=FIRE, soft=3, flick=.18, rad=420), FILL(-60)],
    eyes=[(0, 4, -36), (.85, 7, -36), (1.62, 14, -13)], head=[(0, 5, -17, -2), (1.70, 9.5, -8.5, -5, 1.6)],   # he is still over the card; then the laugh takes him, and lifts his head, once
    how=dict(real='m_sit_table_idle*', breath=[(0, .35), (.65, .75, 1.0), (1.72, .1, 1.9)], laugh=(1.85, 3, .8)),
    face={'Smile:.8': [(0, .03), (1.15, .03), (2.3, .72), (4, .62)], 'Cheek': [(0, 0), (1.3, 0), (2.4, .56), (4, .48)], 'Squint': [(0, .08), (1.3, .08), (2.4, .42), (4, .36)], 'Jaw': [(0, .02), (1.5, .02), (2.1, .15), (3.3, .05)]},
    blinks=[(1.58, .24)], seed=6)
# 13: he understands. The eyes go from cross to cross, and stop. (No recorded person under him: seen 12-29, 9:12 PM, he swayed where he is to stop)
shot('s13', 6, **ANSEL, at=[30, 0, 30], toward=[30, 29], fstop=2.0, things=DUG,
    cam=[[0, -47, 0, 176, -2.0, -5.6, 6.8, -1], [6, -45, 0, 158, -2.1, -4.6, 6.4, -1]],
    lights=[dict(at=[31, 30, -7], cd=.95, col=FIRE, soft=2.5, flick=.10, rad=420), FILL(-60, .03)],
    eyes=[(0, 16, 6), (1.05, 23, 4), (2.15, 13, 3), (4.35, 6, -19)], head=[(0, 9, 0, 0), (4.45, 7, -6.5, -1.5, 1.7)],   # only the eyes, from cross to cross; there they stop. At the end the head sinks
    how=dict(real='m_sit_table_idle*', breath=[(0, .3), (2.05, .8, .9), (4.4, .05, 1.9)]),
    face={'Widen': [(0, .04), (2.15, .04), (2.8, .34), (4.3, .30), (5.4, .08)], 'Jaw': [(0, .03), (2.2, .03), (3.0, .08), (4.4, .07), (5.4, .02)], 'Knit': [(0, .05), (3.9, .06), (5.6, .24), (6, .24)]},
    blinks=[(4.28, .26)], seed=13)
# 19: the card, the window, the lamp; and it grows light on her. No hand (main, 12-29, 8:20 PM): the wick's key is on the side one does not see, and every hand that came to it was folded at the wrist. The lamp itself is in the picture: 80 cm high, its wheel at 38.5, its flame at 47 to 53; so low that only burner, flame and glass are seen (the bowl has roses on it, and there is to be one colour in the film: the wool)
LAMP = (-20, 24, -50.5); FL = [LAMP[0], LAMP[1], LAMP[2] + 49.7]
shot('s19', 9, **ODILE, at=[30, 0, 30], toward=[30, 29], fstop=1.4,
    things=DIM + [dict(mesh='oillamp', at=list(LAMP), rot=[0, -133, 0], shadow=0, mats={'flame': 'none', 'glass': 'none', '*': 'M_Brass'}),
        dict(mesh='Sphere', at=[FL[0], FL[1], FL[2] - 1.6], size=[1.7, 1.7, 3.6], col=[1, .54, .18], glow=7, of=0, shadow=0), dict(mesh='Cone', at=[FL[0], FL[1], FL[2] + .5], size=[1.5, 1.5, 4.4], col=[1, .54, .18], glow=7, of=0, shadow=0)],
    cam=[[0, 34, 0, 182, -9.6, -3.9, 10.6, -1], [9, 32, 0, 174, -9.2, -3.9, 10.5, -1]],
    lights=[dict(at=[-26, 40, -5], cd=.55, col=FIRE, soft=3, flick=.07, rad=420, amp=[[0, 1], [6.5, 1], [7.85, 2.7], [9, 2.7]]), FILL(60, .03), dict(NIGHT, cd=.075), dict(at=[FL[0] + 1, FL[1] - 1, FL[2]], cd=.035, col=FIRE, soft=1.5, flick=.07, rad=21, shadow=0, amp=[[0, 1], [6.5, 1], [7.85, 2.7], [9, 2.7]])],
    eyes=[(0, 3, -38), (2.3, -30, 0), (4.5, -32, -9)], head=[(0, 0, -17, 0), (2.4, -9, -6, 0, 1.7), (4.6, -15, -8, 1, 1.6)],
    how=dict(under=('ue_idle', 3.6, .6), real='f_sit_table_idle*,f_idle_look_around*', breath=[(0, .3), (1.6, .7, 1.4), (3.4, .15, 1.8), (5.4, .65, 1.3), (7.0, .1, 1.9)]),
    face={'In': [(0, .1), (2.4, .12), (3.8, .36), (4.8, .33), (6.4, .16)], 'Smile:.7': [(0, 0), (6.7, 0), (8.2, .17), (9, .17)], 'Squint': [(0, .06), (6.6, .06), (8.0, .15), (9, .13)]},
    blinks=[(2.26, .24), (4.44, .26), (7.15, .24)], seed=19)
# 23: morning. The ring of wool, and in it his cat
shot('s23', 9, **ANSEL, at=[30, 0, 30], toward=[30, 29], fstop=1.4, things=DUG,
    cam=[[0, 36, -1, 178, -3.2, -2.0, 9.2, -1], [9, 33, -1, 158, -2.4, -1.4, 8.7, -1]],
    lights=[dict(at=[-150, 120, 60], cd=9, col=[.50, .68, 1], soft=38, flick=0, rad=900)],
    eyes=[(0, -9, -33), (2.2, -8, -38), (6.35, -18, 0)], head=[(0, -5, -14, 0), (2.3, -3.5, -23, 2, 2.3), (6.45, -8, -8, 0, 2.3)],   # he sinks over it; his eyes stay shut; he looks up
    how=dict(under=('ue_idle', 6.6, .6), real='m_sit_table_idle*', breath=[(0, .45), (2.2, .1, 2.0), (4.3, .85, 1.5), (6.1, .1, 2.5)], sink=1.6),
    face={'In': [(0, .08), (2.4, .1), (4.6, .72), (6.4, .7), (9, .58)], 'Chin': [(0, 0), (3.4, 0), (4.6, .42), (5.8, .40), (7.0, .15)], 'Frown': [(0, .02), (3.2, .03), (4.8, .28), (9, .22)], 'Jaw': [(0, .03), (6.3, .03), (7.4, .11), (9, .06)]},
    blinks=[(4.25, 2.0)], seed=23)

# ---- after the solution (movie/short/story.md): the way out of the war
def sky(z, x):   # the morning of a3, which comes right after (its picture at .1 s, measured): orange where it touches the hills, mauve above, lighter towards the sun on the right
    u = min(1, max(0, (z - 20) / 300)); k = .80 + .40 * min(1, max(0, (x + 960) / 600)); return [round((a * (1 - u) + b * u) * k, 4) for a, b in zip((.176, .068, .033), (.066, .027, .021))]
HILL = lambda x, a, b, h: a + h * (np.sin(x / 71. + b) * .5 + np.sin(x / 29. + 2 * b) * .3 + np.sin(x / 13. + 3 * b) * .2)
AIR = [dict(mesh='Cube', at=[x, -1500, z], size=[91, 10, 20.6], col=sky(z, x), glow=1, shadow=0) for z in range(-60, 440, 20) for x in range(-1140, -100, 90)] + [dict(mesh='Cube', at=[x, y, round(float(HILL(x, a, b, h)), 1) - 100], size=[27, 6, 200], col=c, glow=1, shadow=0) for y, a, b, h, c in ((-1480, 34, 1.0, 9, [.056, .025, .023]), (-1460, 2, 2.3, 12, [.024, .0105, .0085])) for x in range(-1130, -120, 26)] + [dict(mesh='Cube', at=[0, -1200, -190], size=[3600, 10, 190], col=[.012, .013, .014]), dict(mesh='Cube', at=[260, -1100, -110], size=[260, 10, 90], col=[.010, .011, .012])] + [dict(mesh='Cube', at=[x, -420 - abs(x) * .5, -60], size=[7, 7, h], col=[.014, .012, .010], rot=[0, a, 0]) for x, h, a in ((-118, 170, 4), (62, 150, -7), (150, 190, 3))]
DAY = lambda cd=9: dict(at=[-150, 140, 70], cd=cd, col=[.52, .68, 1], soft=40, flick=0, rad=900)
BACK = dict(at=[95, -150, 10], cd=5, col=[1, .62, .36], soft=22, flick=0, rad=420, shadow=0)
# a2: in the open, her map in his hand. The ring on it, the river; then he hears it, and looks up
shot('a2', 5, **ANSEL, at=[30, 0, 30], toward=[30, 29], fstop=1.6, things=AIR,
    cam=[[0, 24, -5, 186, -3.6, -2.8, 9.8, -1], [3.3, 23, -5, 180, -3.4, -2.6, 9.6, -1], [5, 22, -7, 170, -3.0, -1.0, 9.3, -1]], lights=[dict(DAY(10), col=[.50, .63, 1]), dict(at=[128, -34, 16], cd=9.5, col=[1, .50, .23], soft=11, flick=0, rad=600), FILL(40, .02)],
    eyes=[(0, -7, -35), (.95, -1, -36), (2.62, -4, 20)], head=[(0, -4, -13, -1), (2.68, -3, 6.5, -3, 2.35)],   # the ring, the river; he hears it
    how=dict(under=('ue_idle', 4.2, 1.0), breath=[(0, .5), (.6, .12, 1.4), (2.55, .95, .9)]),   # a recorded person stands under it (seen beside ours, 12-29, 8:39 PM: ours held like a photograph); from 4.2 s, because there he lifts his head himself while Ansel looks up
    face={'Squint': [(0, .24), (2.55, .24), (3.0, .03), (5, .03)], 'Widen': [(0, 0), (2.6, 0), (3.1, .36), (5, .24)], 'In': [(0, .05), (3.0, .08), (4.4, .55), (5, .58)], 'Jaw': [(0, .02), (2.7, .02), (3.4, .12), (5, .09)]},
    blinks=[(2.56, .2)], seed=31)
# g3: he that pulled the lanyard. Something is wrong, he does not know what. Then the light
GUNNER = dict(body='enemy_Military_Male_13', name='ShortGunner')
shot('g3', 4, **GUNNER, at=[30, 0, 30], toward=[30, 29], fstop=1.6, things=DUG,
    cam=[[0, -30, -3, 186, 2.6, -1.0, 11.6, -1], [4, -27, -3, 172, 2.2, -.8, 11.0, -1]],
    lights=[dict(at=[70, 130, 30], cd=2.6, col=[.52, .68, 1], soft=30, flick=0, rad=600), dict(at=[-20, 170, -12], cd=.02, col=[1, .80, .58], soft=14, flick=.10, rad=900, amp=[[0, 1], [2.1, 1], [2.9, 60], [3.4, 420], [3.75, 6000], [4, 9000]])],
    eyes=[(0, 4, -9), (.75, -2, 0), (2.4, 0, 2)], head=[(0, 5, -9, -4), (.85, -2, 1, 0, 1.6)],
    how=dict(under=('ue_idle', 3.6, .8), real='m_idle_look_around*,m_idle_neutral*,m_idle_breathe*', breath=[(0, .15), (.7, .8, 1.1), (2.5, .55, 1.2)]),
    face={'Knit': [(0, .08), (.9, .1), (2.0, .52), (3.2, .2)], 'In': [(0, 0), (2.1, .05), (3.3, .66), (4, .68)], 'Widen': [(0, 0), (2.2, 0), (3.0, .38), (4, .38)], 'Jaw': [(0, .02), (1.9, .02), (2.9, .14), (4, .15)]},
    blinks=[(.70, .22)], seed=33)
# x3: he turns round on his chair. It is the same man
OFFICER = dict(body='official_Security_Male_01', name='ShortOfficer')
spin = lambda a, b, f, n=70: [[round(a + (b - a) * i / n, 3), round(float(f * (1 - mj(np.array((i / n) ** .82)))), 2)] for i in range(n + 1)]
shot('x3', 4, **OFFICER, at=[30, 0, 30], toward=[30, 29], fstop=1.8, spin=[[0, 158]] + spin(.45, 2.55, 158),
    things=[dict(mesh='Cube', at=[0, -150, 0], size=[500, 8, 400], col=[.050, .046, .040], rough=.9), dict(mesh='Cube', at=[96, -120, 10], size=[80, 20, 120], col=[.030, .020, .012], rough=.7), dict(mesh='Cube', at=[-90, -138, 40], size=[60, 3, 44], col=[.25, .03, .02])] + [dict(mesh='Sphere', at=[70 + 13 * i, -108, 30 - 15 * j], size=[3, 3, 3], col=[1, .75, .35], glow=(1.2 if (i + 2 * j) % 3 == 0 else .05), shadow=0) for i in range(5) for j in range(4)],
    cam=[[0, -16, 2, 196, 1.4, -1.4, 14.2, -1], [4, -14, 2, 180, 1.2, -1.2, 13.2, -1]],
    lights=[dict(at=[46, 62, 46], cd=1.5, col=[1, .74, .44], soft=6, flick=.02, rad=520, amp=[[0, 1], [3.36, 1], [3.38, 0]]), dict(FILL(-60, .05), amp=[[0, 1], [3.36, 1], [3.38, 0]]), dict(at=[60, -110, 20], cd=1.2, col=[1, .72, .4], soft=10, flick=0, rad=180, shadow=0, amp=[[0, 1], [3.36, 1], [3.38, 0]]), dict(at=[16, 95, -24], cd=.42, col=[1, .80, .56], soft=12, flick=0, rad=420, shadow=0, amp=[[0, 1], [3.36, 1], [3.38, 0]]), dict(at=[-6, 150, -16], cd=.001, col=[1, .86, .66], soft=3, flick=0, rad=900, amp=[[0, 0], [3.29, 0], [3.30, 60000], [3.335, 60000], [3.37, 0]])],
    eyes=[(0, 0, -16), (1.55, 0, 0)], head=[(0, 0, -10, 0), (1.6, 0, 1, -1, 1.5)],   # the chair is the movement; when he is nearly there he lifts his face
    how=dict(real='m_sit_table_idle*', breath=[(0, .3), (.5, .7, 1.2), (2.2, .4, 1.2)]),
    face={'Knit': [(0, .1), (1.9, .1), (2.5, .36), (3.1, .1)], 'In': [(0, 0), (2.5, .04), (3.1, .5), (4, .5)], 'Widen': [(0, 0), (2.6, 0), (3.1, .4), (4, .4)], 'Jaw': [(0, .02), (2.5, .02), (3.0, .13), (4, .14)]},
    blinks=[(1.48, .22)], seed=35)
# v2: everybody along the wall looks at the clock. One does not: he looks at the paper, and then at us
def guest(body, x, y, a, b, seed, z=0, turn=0, **f): return dict(body=body, at=[x, y, z], turn=turn, eyes=[(0, a, b)], head=[(0, a * .7, b * .55, 1.5 * (-1) ** seed)], face={'Knit': [(0, .15), (6, .3)], 'Shut': [(0, .2), (3, .35), (6, .2)], **f}, how=dict(real=('f' if '_Female_' in body else 'm') + '_idle_neutral*,' + ('f' if '_Female_' in body else 'm') + '_idle_breathe*,' + ('f' if '_Female_' in body else 'm') + '_idle_look_around*'), blinks=[(1.1 + .37 * (seed % 5), .24), (3.9 + .29 * (seed % 4), .24)], seed=seed)   # they stand and breathe
shot('v2', 6, body='suit_Business_Male_05', name='ShortOne', at=[30, 0, 30], toward=[30, 29], fstop=2.0,
    others=[guest('suit_Business_Male_01', -58, -6, 24, 13, 41, 1), guest('lady_Business_Female_01', -108, 4, 21, 14, 42, 0), guest('official_Pilot_Male_02', -160, -8, 18, 13, 43, 2), guest('suit_Business_Male_04', 56, -8, 30, 14, 44, 0), guest('clerk_Business_Male_03', 108, 0, 33, 13, 45, 1)],
    things=[dict(mesh='Cube', at=[0, -46, 0], size=[900, 6, 500], col=[.060, .036, .022], rough=.6)] + [dict(mesh='Cube', at=[-300 + 75 * i, -42, 0], size=[4, 3, 500], col=[.035, .020, .012], rough=.5) for i in range(9)] + [dict(mesh='Cylinder', bone='RUpperArm', at=[9.5 + .34 * i, 1.2, 1.7], size=[11.8, 13.0, .30], rot=[90, 0, 0], col=[.035, .10, .42], rough=1) for i in range(4)],
    cam=[[0, 14, 0, 330, 132, -8, 13.5, 10], [1.0, 13, 0, 326, 122, -8, 13.5, 8], [3.9, 6, 0, 262, 5, -7, 13.0, -1], [6, 5, 0, 236, 1, -6, 12.4, -1]],
    lights=[dict(at=[-120, 170, 90], cd=5.5, col=[1, .78, .52], soft=26, flick=0, rad=900), dict(at=[150, 160, 60], cd=2.2, col=[1, .74, .48], soft=30, flick=0, rad=900, shadow=0)],
    eyes=[(0, -4, -30), (1.6, -7, -30), (4.0, -4, 0)], head=[(0, -4, -14, 1), (4.1, -3, -1.5, -1, 1.7)],
    how=dict(real='m_idle_look_around*,m_idle_neutral*,m_idle_breathe*', breath=[(0, .4), (1.2, .15, 1.6), (3.6, .75, 1.3), (5.0, .4, 1.4)]),
    face={'Knit': [(0, .12), (4.2, .1), (5.6, .22), (6, .22)], 'In': [(0, .05), (4.2, .06), (5.6, .3), (6, .3)]},
    blinks=[(3.94, .24)], seed=40)
# d1: the desk, from the front. He turns up the lamp, and it is he
# (the wheel of the lamp stands 4 cm out along its own x: -54 and -126 turn it to him who sits behind it; in s19 and d1 it stands behind the lamp, seen from the lens, because no hand comes to it. With 126 it looked at the lens and his fist turned beside it)
DL = (17, 27, -52.5); DF = [DL[0], DL[1], DL[2] + 49.7]
def lamp(L, bright=7, k=0, key=None): return [dict(mesh='oillamp', at=list(L), rot=[0, key or (-54 if L[0] < 0 else -126), 0], shadow=0, mats={'flame': 'none', 'glass': 'none', '*': 'M_Brass'}), dict(mesh='Sphere', at=[L[0], L[1], L[2] + 48.1], size=[1.7, 1.7, 3.6], col=[1, .54, .18], glow=bright, of=k, shadow=0), dict(mesh='Cone', at=[L[0], L[1], L[2] + 50.2], size=[1.5, 1.5, 4.4], col=[1, .54, .18], glow=bright, of=k, shadow=0)]
HALL = [dict(mesh='Cube', at=[0, -1700, 0], size=[5000, 10, 3000], col=[.004, .004, .005])] + [dict(mesh='Sphere', at=[-520 + 104 * i + 31 * (j % 2), -520 - 210 * j, 14 + 13 * j], size=[4.5, 4.5, 6], col=[1, .56, .20], glow=3.2, shadow=0) for j in range(4) for i in range(11)]   # the others, each at his lamp, as far as one sees
E1 = [[0, .02], [2.6, .02], [4.1, 1.7], [8, 1.7]]; LF = [.549, .768, .329]
shot('d1', 8, **ANSEL, at=[30, 0, 30], toward=[30, 29], fstop=1.4, things=HALL + lamp(DL, key=-89),
    cam=[[0, 6, 1, 198, 6.2, -5.2, 12.2, -1], [8, 3, 1, 178, 4.6, -4.4, 11.6, -1]],
    lights=[dict(at=[20, 40, -6], cd=.95, col=FIRE, soft=3, flick=.08, rad=420, amp=E1), dict(FILL(-50, .012)), dict(at=[DF[0] - 1, DF[1] - 1, DF[2]], cd=.035, col=FIRE, soft=1.5, flick=.08, rad=21, shadow=0, amp=E1), dict(at=[-80, -90, 40], cd=.35, col=[1, .56, .24], soft=20, flick=0, rad=230, shadow=0)],
    eyes=[(0, 5, -6), (.72, 22, -12), (4.75, 8, -30), (6.35, 0, 0)], head=[(0, 4, -3, 0), (.8, 11, -10, 2, 1.7)],   # to the lamp, once; it grows light, and it is he. At the end only his eyes come up
    how=dict(under=('ue_idle', 6.8, .6), real='m_sit_table_idle*', breath=[(0, .3), (.6, .7, 1.2), (2.4, .2, 2.0), (4.8, .65, 1.4), (6.6, .25, 1.4)]),
    face={'In': [(0, .1), (4.8, .14), (6.6, .5), (8, .5)], 'Knit': [(0, .08), (5.4, .1), (7, .26), (8, .26)], 'Widen': [(0, 0), (6.3, 0), (7.0, .13), (8, .10)]},
    blinks=[(.66, .24), (4.68, .26), (6.28, .26)], seed=51)
# d2: his eyes go over the hall; and three of those who sit there, each with the wool of one they left
shot('d2a', 3, **ANSEL, at=[30, 0, 30], toward=[30, 29], fstop=1.5, things=HALL,
    cam=[[0, -28, 0, 178, 3.4, -3.0, 9.4, -1], [3, -26, 0, 172, 3.0, -2.8, 9.2, -1]], lights=[dict(at=[26, 42, -10], cd=1.2, col=FIRE, soft=3, flick=.10, rad=420), FILL(-60, .04), dict(at=[80, -90, 30], cd=.5, col=[1, .56, .24], soft=20, flick=0, rad=230, shadow=0)],
    eyes=[(0, 14, 1), (.78, -17, 1)], head=[(0, 7, 0, 0), (.86, -6, 0, -1, 1.4)], how=dict(under=('ue_idle', 4.0, .6), real='m_sit_table_idle*,m_idle_look_around*', breath=[(0, .45), (.6, .8, 1.2), (2.0, .4, 1.2)]),
    face={'In': [(0, .15), (.9, .2), (2.2, .5), (3, .5)], 'Widen': [(0, .05), (.8, .06), (1.6, .22), (3, .18)], 'Jaw': [(0, .03), (.9, .03), (1.8, .08), (3, .07)]}, blinks=[(.72, .22)], seed=52)
HALL2 = [HALL[0]] + [dict(mesh='Sphere', at=[-560 + 104 * i + 31 * (j % 2), -520 - 210 * j, round(13.5 - (714 + 210 * j) * float(np.tan(np.radians(5.4 - .75 * j))), 1)], size=[4.5, 4.5, 6], col=[1, .56, .20], glow=3.2, shadow=0) for j in range(4) for i in range(11)]   # seen from a little above: beside the heads, not over them
def one(n, body, wool, lampx, eyes, head, face, seed, cam, **k): shot(n, 2.4, body=body, name='Short' + n, at=[30, 0, 30], toward=[30, 29], fstop=2.4, things=HALL2 + lamp((lampx, 30, -58)) + [dict(mesh='woolball', at=[-lampx * .30, 27, -17.5], scale=4.6, col=wool)], reach=lambda O: [reach(2.4, s, [(0, 0, [g * 6.0 - lampx * .30, 24, -20], [-g * .35, .75, .45], [-g * .9, -.1, .25], .55, .5), (.5, 1.4, [g * 5.6 - lampx * .30, 23.4, -19.2], [-g * .35, .72, .5], [-g * .9, -.1, .3], .62, .6)], O, .9) for s, g in ((0, 1), (1, -1))],
    cam=cam, lights=[dict(at=[lampx * .9, 46, 6], cd=.75, col=FIRE, soft=3, flick=.10, rad=420), FILL(-lampx * 3, .05), dict(at=[-lampx * 4, -90, 30], cd=.4, col=[1, .56, .24], soft=20, flick=0, rad=230, shadow=0)], eyes=eyes, head=head, face=face, seed=seed, **k)
C2 = [[0, 12, 4, 194, 0, -9.8, 10.3, -1], [2.4, 11, 4, 188, 0, -9.5, 10.1, -1]]   # cut off at the hair: theirs does not bear a look; and from a little above, so that the lamps of the hall stand beside the head
one('d2b', 'woman_Female_Adult_09', [.34, .008, .007], 19, [(0, -4, -36)], [(0, 0, -18, 4)], {'Smile:.7': [(0, .06), (.4, .06), (1.9, .32), (2.4, .32)], 'In': [(0, .2), (2.4, .4)], 'Shut': [(0, .42), (2.4, .42)]}, 53, C2, how=dict(real='f_sit_table_idle*', breath=[(0, .3), (.4, .75, 1.3), (1.8, .4, 1.1)]), blinks=[(1.0, .26)])
one('d2c', 'clerk_Business_Male_06', [.014, .15, .022], -19, [(0, 4, -34), (.82, -3, 1)], [(0, 3, -14, -2), (.9, -1, -5, 0, 1.3)], {'In': [(0, .2), (1.0, .25), (2.0, .52), (2.4, .52)], 'Jaw': [(0, .03), (1.0, .03), (1.8, .08)], 'Chin': [(0, .06), (1.0, .08), (2.0, .25)]}, 54, C2, how=dict(real='m_sit_table_idle*', breath=[(0, .5), (.8, .85, 1.2)]), blinks=[(.76, .22)])
one('d2d', 'man_Male_Adult_05', [.40, .225, .012], 19, [(0, -2, -36)], [(0, 1, -21, -2)], {'Shut': [(0, .3), (2, .4)], 'Knit': [(0, .2), (2.4, .35)], 'Chin': [(0, .1), (1.6, .3)]}, 55, C2, how=dict(real='m_sit_table_idle*', breath=[(0, .7), (.3, .1, 2.0)]), blinks=[(.8, 1.1)])
# o1: his card. This time she does not hold it back
CARDH = lambda O: [reach(7, 1, [(0, 0, [-7.8, 15.2, -15.4], [.20, .36, .91], [.66, -1, .1], .40, .55), (2.25, 1.9, [-6.4, 13.8, -13.8], [.17, .34, .92], [.78, -1, .1], .50, .75)], O, 1.0)]
shot('o1', 7, **ODILE, at=[30, 0, 30], toward=[30, 29], fstop=1.6, things=WOOL + DIM2, reach=CARDH,
    cam=[[0, 34, 0, 184, -3.2, -3.8, 10.6, -1], [7, 30, 0, 172, -2.6, -3.0, 10.0, -1]], lights=[dict(at=[-32, 38, 4], cd=1.3, col=FIRE, soft=3, flick=.12, rad=420), FILL(60, .05), NIGHT],
    eyes=[(0, -9, -36), (1.05, -5, -36), (2.12, -18, -7), (5.0, -28, 0)], head=[(0, -5, -17, 1), (2.2, -9, -5, 5, 1.8)],   # the card; the laugh takes her and lifts her head; then the lamp, only with her eyes
    how=dict(real='f_sit_table_idle*,f_idle_look_around*', breath=[(0, .4), (1.0, .8, 1.1), (2.3, .08, 2.1), (4.8, .6, 1.5)], laugh=(2.4, 3, .9)),
    face={'Smile:.86': [(0, .03), (1.6, .04), (3.0, .88), (4.6, .74), (7, .5)], 'Cheek:.9': [(0, .02), (1.8, .03), (3.1, .7), (4.6, .55), (7, .4)], 'Squint': [(0, .05), (1.8, .06), (3.1, .5), (7, .24)], 'Jaw': [(0, .02), (2.0, .02), (2.8, .2), (4.4, .05)]},
    blinks=[(2.06, .24), (4.94, .26)], seed=61)
