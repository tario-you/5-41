# /// script
# dependencies = ["numpy","scipy","pillow","embreex"]
# ///
# town.py OUTDIR [name ...] : the town: twelve houses (h_0 ... h_11), the same twelve after the bomb (r_0 ... r_11), what lies behind them (y_0 ... y_3) and the ministry (b_ministry). A tile is 3.7 metres, a house fills one from side to side and looks along +z on to its street. Ours, all of it
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from kit import *
OUT = sys.argv[1]; ONLY = sys.argv[2:]; os.makedirs(OUT, exist_ok=True); FONT = os.path.dirname(os.path.abspath(__file__)) + '/../../Content/Fonts/'; F0 = Frame((0, 0, 0)); want = lambda n: not ONLY or n in ONLY
CL = {'red': (.26, .105, .07), 'plum': (.17, .075, .06), 'yellow': (.40, .29, .17), 'brown': (.23, .125, .08), 'cream': (.50, .43, .31), 'grey': (.36, .35, .32), 'ochre': (.46, .32, .16), 'rose': (.44, .27, .21), 'green': (.27, .31, .25), 'white': (.58, .55, .48), 'stone': (.42, .385, .32)}; TILE = {'clay': (.33, .125, .062), 'old': (.215, .10, .062), 'slate': (.105, .115, .130), 'blue': (.080, .095, .118), 'moss': (.17, .105, .07)}
Z1, Z0, X = 1.70, -.95, 1.85     # the front, the back, half a tile
def bays(w, n, ww, m=.0): p = (w - 2 * m) / n; return [m + p * (i + .5) - ww / 2 for i in range(n)]
def face(b, F, w, st, n, S, door=None, shop=False, wins=True, side=False, top=None, cut=None, lo=0.):   # one front, storey over storey
    y = 0; H = sum(st); holes = []; kinds = []; ww = S.get('ww', .40)
    for k, h in enumerate(st):
        wh = h * (.60 if k else .56) * (1 if k < len(st) - 1 or len(st) < 3 else .84); y0 = y + h * (.25 if k else .28)
        for i, x in enumerate(bays(w, n, ww, S.get('edge', .10))):
            if k == 0 and door is not None and i == door: holes.append((x - .01, .06, ww + .02, h * .74)); kinds.append('door')
            elif k == 0 and shop: continue
            elif wins and not (side and (i * 7 + k * 3 + b.seed) % 5 < 2): holes.append((x, y0, ww, wh)); kinds.append('win')
        y += h
    if shop: sw = w * .34; d0 = (holes[0][0] if kinds and kinds[0] == 'door' else -9); left = [(a, .20, sw, st[0] * .60) for a in (w * .06, w * .60) if abs(a + sw / 2 - d0 - ww / 2) > sw / 2 + ww / 2]; holes += left; kinds += ['shop'] * len(left)
    b.wall(F, w, 0, H, holes, S['wall'], S['col'], top=top, cut=cut, peel=S.get('peel', 0) if S['wall'] == 'plaster' else 0, cell=S.get('cell', .115), paint=S.get('paint') if side else None)
    if cut is not None: return holes, kinds
    for h, k in zip(holes, kinds):
        if k == 'win': b.window(F, h, frame=S.get('frame', (.50, .47, .40)), sill=S.get('trim', CL['stone']), head=S.get('head'), bars=S.get('bars', (2, 3)), shut=S.get('shut'), dead=S.get('dead', .03))
        elif k == 'shop':
            x, y, w_, t = h; fr = np.asarray(S.get('paintc', (.07, .13, .10))); b.window(F, h, frame=fr * 1.2, sill=fr, bars=(3, 2), deep=.05)
        else:
            x, y, w_, t = h; c = np.asarray(S.get('doorc', S_DOOR[(b.seed * 3 + 1) % 4])); b.box(F, (x, y, -.07), (x + w_, y + t, -.045), 'plaster', c); b.box(F, [(x + w_ * (.12 + .42 * i), y + t * a, -.045) for i in (0, 1) for a in (.08, .45)], [(x + w_ * (.46 + .42 * i), y + t * e, -.032) for i in (0, 1) for e in (.40, .72)], 'plaster', c * 1.25); b.add('pane', F(np.array([[(x + .03, y + t * .80, -.04), (x + w_ - .03, y + t * .80, -.04), (x + w_ - .03, y + t - .03, -.04), (x + .03, y + t - .03, -.04)]])), [[(0, 0), (1, 0), (1, 1), (0, 1)]], b.R.random(3) ** 2)
            b.box(F, [(x - .06, 0, -.05), (x - .03, 0, 0)], [(x + w_ + .06, .035, .20), (x + w_ + .03, .065, .11)], 'stone', (.33, .30, .25)); tr = np.asarray(S.get('trim', CL['stone'])); b.box(F, [(x - .075, 0, 0), (x + w_, 0, 0), (x - .10, y + t, 0)], [(x, y + t, .022), (x + w_ + .075, y + t, .022), (x + w_ + .10, y + t + .085, .06)], 'stone', tr)
    y = 0; tr = np.asarray(S.get('trim', CL['stone']))
    for k, h in enumerate(st[:-1]):
        y += h
        if S.get('band', True): b.box(F, (-.005, y - .045, 0), (w + .005, y + .01, .030), 'stone', tr * .9)
    if S.get('quoins'):
        ys = np.arange(.04, H - .1, .155); wq = np.where(np.arange(len(ys)) % 2, .17, .10); b.box(F, np.r_[np.c_[ys * 0 - .012, ys, ys * 0 - .02], np.c_[w - wq, ys, ys * 0 - .02]], np.r_[np.c_[wq, ys + .14, ys * 0 + .020], np.c_[ys * 0 + w + .012, ys + .14, ys * 0 + .020]], 'stone', tr, vary=.10)
    if shop:
        c = np.asarray(S.get('paintc', (.07, .13, .10))); y = st[0]; b.box(F, [(.0, y - .34, 0), (-.0, y - .09, 0)], [(w, y - .06, .055), (w, y - .03, .13)], 'plaster', c); G = F.at(.02, y - .325, .058); b.wall(G, w - .04, 0, .235, [], 'plaster', c * 1.1, cell=.022, eave=False, foot=False, grime=.2, wear=.35, paint=b.words(S['sign'], w - .04, .235, FONT + 'Besley-Bold.ttf', .19, (.52, .40, .17), 0, 0))
        if S.get('awn') is not None: n = 14; xs = np.linspace(.08, w - .08, n + 1); q = np.array([[(p, y - .37, .06), (r, y - .37, .06), (r, y - .62, .62), (p, y - .62, .62)] for p, r in zip(xs[:-1], xs[1:])])[:, ::-1]; cc = np.where((np.arange(n) % 2)[:, None], S['awn'], (.50, .47, .39)); b.add('plaster', F(q), q[..., :2] / 2, cc); b.add('plaster', F(q[:, ::-1] - [0, .006, 0]), q[..., :2] / 2, cc * .5); q2 = np.array([[(p, y - .69, .62), (r, y - .69, .62), (r, y - .62, .62), (p, y - .62, .62)] for p, r in zip(xs[:-1], xs[1:])]); b.add('plaster', F(q2), q2[..., :2] / 2, cc * .9)
    return holes, kinds
def cornice(b, F, w, y, S, big=1., ends=.03):
    tr = np.asarray(S.get('trim', CL['stone'])); kind = S.get('cornice', 'plain')
    if kind == 'brick': n = int(w / .085); q = np.linspace(0, w, n + 1); c = np.asarray(S['col']); b.box(F, [(-ends, y - .05, 0), (-ends, y - .20, 0)], [(w + ends, y, .10), (w + ends, y - .16, .03)], 'plaster', c * .8); b.box(F, np.c_[q[:-1], q[:-1] * 0 + y - .16, q[:-1] * 0], np.c_[q[:-1] + .045, q[:-1] * 0 + y - .05, q[:-1] * 0 + .065], 'plaster', c, vary=.12)
    else:
        b.box(F, [(-ends, y - .26, 0), (-ends, y - .10, 0), (-ends, y - .045, 0)], [(w + ends, y - .22, .03), (w + ends, y - .045, .10 * big), (w + ends, y, .145 * big)], 'stone', tr, vary=.03)
        if kind == 'teeth': n = int(w / .13); q = np.linspace(.02, w, n + 1)[:-1]; b.box(F, np.c_[q, q * 0 + y - .165, q * 0], np.c_[q + .06, q * 0 + y - .10, q * 0 + .075], 'stone', tr, vary=.05)
def dormer(b, F, x, y, z, S, w=.46, h=.50, back=.75, kind='gable', tc=TILE['clay'], tk='tile'):   # a window that looks out of the roof. z: where its front stands
    G = F.at(x - w / 2, y, z); hl = (w * .17, .07, w * .66, h - .12); b.wall(G, w, 0, h, [hl], 'plaster', S.get('dorm', (.42, .39, .32)), cell=.12, eave=False, foot=False); b.window(G, hl, bars=(2, 2), sills=False, frame=S.get('frame', (.50, .47, .40)), deep=.05); q = np.array([[(0, 0, -back), (0, 0, 0), (0, h, 0), (0, h, -back)], [(w, 0, 0), (w, 0, -back), (w, h, -back), (w, h, 0)]], float); b.add('lead', G(q), q[..., [2, 1]], (.10, .105, .115))
    if kind == 'gable':
        r = w * .42; t = np.array([[(0, h, 0), (w, h, 0), (w / 2, h + r, 0), (w / 2, h + r, 0)]]); b.add('plaster', G(t), t[..., :2] / 2, S.get('dorm', (.42, .39, .32))); L = np.hypot(w / 2 + .05, r + .04)
        for sd in (0, 1): e = G(A(-.05, h - .045, -back) if sd == 0 else A(w + .05, h - .045, .07)); u = G.n if sd == 0 else -G.n; v = (G.u * (1 if sd == 0 else -1) * (w / 2 + .05) + UP * (r + .045)) / np.hypot(w / 2 + .05, r + .045); b.slope(e, u, v, back + .07, L, tk, tc, bed=False)
        b.ridge(G(A(w / 2, h + r + .02, .07)), G(A(w / 2, h + r + .02, -back)), np.asarray(tc) * .8, .035)
    else: b.add('lead', G(np.array([[(-.05, h + .0, .07), (w + .05, h + .0, .07), (w + .05, h + .13, -back), (-.05, h + .13, -back)]])), np.zeros((1, 4, 2)), (.13, .135, .14)); b.box(G, (-.05, h - .03, .03), (w + .05, h + .002, .075), 'lead', (.13, .135, .14))
def yard(b, S, zb, seed=0):   # behind the house: walls, a shed, a privy, what people keep
    R = b.R; c = np.asarray(CL[('red', 'brown', 'plum')[seed % 3]]) * .8
    for x0, L, ux in ((-X, abs(-X - zb), (0, 0, -1)), (X, abs(-X - zb), (0, 0, 1))): pass
    for sd in (-1, 1): z = np.linspace(-X, zb, 9); hh = .55 + .05 * np.cumsum(R.normal(size=8)) * .4; b.box(F0, np.c_[z[:-1] * 0 + sd * (X - .05) - .05, z[:-1] * 0, z[:-1]], np.c_[z[:-1] * 0 + sd * (X - .05) + .05, hh, z[1:]], 'red', c, skip='', vary=.05); b.box(F0, np.c_[z[:-1] * 0 + sd * (X - .05) - .07, hh, z[:-1]], np.c_[z[:-1] * 0 + sd * (X - .05) + .07, hh + .03, z[1:]], 'stone', (.27, .25, .21), skip='', vary=.05)
    k = seed % 4; q = np.array([[(-X, .008, zb), (X, .008, zb), (X, .008, -X), (-X, .008, -X)]]); b.add('soil', q, q[..., [0, 2]] / PATCH['soil'], (.105, .085, .064))
    if k in (0, 2): sx = -1 if k == 0 else 1; shed(b, sx * 1.22, -1.50, .95, .56, .78, ('wood', 'tin'), seed)
    if k in (1, 3): shed(b, -.9, -1.52, .62, .52, .92, ('red', 'slate'), seed); shed(b, .75, -1.48, 1.35, .60, .70, ('wood', 'tin'), seed + 1)
    for i in range(3): x, z = R.uniform(-1.4, 1.4), R.uniform(-1.6, zb - .25); r = R.uniform(.07, .11); b.lathe(F0, x, z, [(r * .85, 0), (r, .10), (r, .16), (r * .85, .26), (r * .8, .26), (r * .75, .20)], 'wood', (.14, .095, .06), 10)
    a, e = A(-1.3, 1.05, zb - .02), A(1.35 if k else 1.0, 1.0, -X + .1); P = np.linspace(a, e, 14); P[:, 1] -= .10 * np.sin(np.linspace(0, pi, 14)); b.tube(P, .004, 'plaster', (.3, .28, .22), 4, False); d = (e - a) / np.linalg.norm(e - a); G = Frame(a, A(d[0], 0, d[2]))
    for i in range(1, 12, 1):
        if R.random() < .35: continue
        L, w, h = np.linalg.norm((e - a)[[0, 2]]), R.uniform(.12, .22), R.uniform(.16, .34); x = L * i / 12.5; t = np.linspace(0, 1, 4); xx, yy = np.meshgrid(t, np.linspace(0, 1, 5)); y0 = np.interp(x, np.linspace(0, L, 14), P[:, 1] - a[1]); p = np.stack([x + xx * w, y0 - yy * h, .03 * np.sin(xx * 5 + i) * yy + .02 * yy], -1); g = np.stack([p[1:, :-1], p[1:, 1:], p[:-1, 1:], p[:-1, :-1]], 2); cc = [(.60, .58, .52), (.55, .53, .48), (.32, .38, .45), (.42, .20, .16), (.24, .24, .22)][R.integers(5)]; b.add('plaster', G(g), np.zeros(g.shape[:-1] + (2,)), cc); b.add('plaster', G(g[..., ::-1, :] - [0, 0, .004]), np.zeros(g.shape[:-1] + (2,)), np.asarray(cc) * .8)
def shed(b, x, z, w, d, h, of, seed, turn=0.):   # lean-to: wall and roof
    m, r = of; c = {'wood': (.17, .125, .085), 'red': (.20, .095, .065)}[m]; G = F0.at(x, 0, z, turn)
    for F, L, t in ((G.at(-w / 2, 0, d / 2), w, (h, h)), (G.at(w / 2, 0, d / 2, pi / 2), d, (h, h * 1.22)), (G.at(w / 2, 0, -d / 2, pi), w, (h * 1.22, h * 1.22)), (G.at(-w / 2, 0, -d / 2, -pi / 2), d, (h * 1.22, h))): b.wall(F, L, 0, h, [(L * .3, 0.0, .26, h * .80)] if L == w and t[0] == h else [], m, c, top=lambda X_, L=L, t=t: t[0] + (t[1] - t[0]) * X_ / L, cell=.16)
    b.box(G, (-w / 2 + w * .3, 0, d / 2 - .05), (-w / 2 + w * .3 + .26, h * .80, d / 2 - .03), 'wood', np.asarray(S_DOOR[seed % 4])); k = np.hypot(d + .10, h * .22); q = np.array([[(-w / 2 - .05, h + .0, d / 2 + .06), (w / 2 + .05, h, d / 2 + .06), (w / 2 + .05, h * 1.24 + .02, -d / 2 - .04), (-w / 2 - .05, h * 1.24 + .02, -d / 2 - .04)]])
    if r == 'tin': b.add('tin', G(q), q[..., [0, 2]] / PATCH['tin'], np.asarray([(.20, .19, .175), (.23, .13, .08), (.15, .155, .16)][seed % 3])); b.add('tin', G(q[:, ::-1] - [0, .015, 0]), q[..., [0, 2]], (.05, .045, .04)); b.box(G, (-w / 2 - .05, h - .015, d / 2 + .045), (w / 2 + .05, h + .002, d / 2 + .065), 'tin', (.14, .10, .08))
    else: b.slope(G(q[0, 0]), G.u, (G(q[0, 3]) - G(q[0, 0])) / np.linalg.norm(q[0, 3] - q[0, 0]), w + .1, np.linalg.norm(q[0, 3] - q[0, 0]), 'slate', TILE['slate'])
S_DOOR = [(.10, .15, .12), (.17, .07, .05), (.12, .13, .16), (.16, .12, .08)]
def sides(b, S, st, Hs, top, x=X, z0=Z0, z1=Z1, right=True, left=True):   # the walls that stand against the neighbours, or against nothing at all
    d = z1 - z0; c = dict(S); c['wall'] = S.get('gwall', 'red' if S['wall'] == 'plaster' else S['wall']); c['col'] = np.asarray(S.get('gcol', (.21, .10, .068) if S['wall'] == 'plaster' else S['col']))
    for sd in ((1,) if right else ()) + ((-1,) if left else ()):
        F = Frame((x, 0, z1), (0, 0, -1)) if sd > 0 else Frame((-x, 0, z0), (0, 0, 1)); t = (lambda q, sd=sd: top(z1 - q if sd > 0 else z0 + q)); ho = [(d * .30, 1.55 + .2 * sd, .26, .38)] if S.get('sidewin') else []
        b.wall(F, d, 0, Hs, ho, c['wall'], c['col'], top=t, cell=.10 if S.get('ad') else .13, eave=False, paint=b.words(S['ad'], d * .92, 1.25, FONT + 'Besley-Bold.ttf', .52, S.get('adc', (.52, .49, .40)), d * .04, Hs - 1.45) if S.get('ad') else None, peel=0); [b.window(F, q, bars=(2, 2), sill=(.3, .28, .23)) for q in ho]
def gable_roof(b, S, H, rh, tc, tk, ov=.10, z0=Z0, z1=Z1, x=X, wall=True, dorm=0, chim=(), down=(.03,)):   # its ridge along the street
    zm = (z0 + z1) / 2; d = (z1 - z0) / 2; s = np.hypot(d, rh); v = A(0, rh, -d) / s; L = 2 * x; F = F0; e = ov
    b.slope(A(-x, H, z1) - v * e, (1, 0, 0), v, L, s + e, tk, tc, soot=S.get('rsoot', .25), moss=S.get('moss', .3), patch=S.get('patch', .4)); v2 = A(0, rh, d) / s; b.slope(A(x, H, z0) - v2 * e, (-1, 0, 0), v2, L, s + e, tk, tc, soot=S.get('rsoot', .25), moss=S.get('moss', .5), patch=S.get('patch', .4)); b.ridge((-x, H + rh + .02, zm), (x, H + rh + .02, zm), np.asarray(tc) * .75)
    b.gutter(A(-x, H - .035, z1 + e * .82 + .03), A(x, H - .035, z1 + e * .82 + .03), down); b.gutter(A(x, H - .035, z0 - e * .8 - .03), A(-x, H - .035, z0 - e * .8 - .03), (.1,))
    if wall:   # the fire wall between two roofs, capped
        for sd in (-1, 1): q = np.linspace(0, 1, 9); [b.box(F0, (sd * x - (.10 if sd > 0 else 0), 0, 0), (0, 0, 0), 'stone', (0, 0, 0)) for _ in ()]; pz = np.r_[z1 + .05, zm, z0 - .05]; py = np.r_[H, H + rh, H]; xo = sd * (x - .055); [b.tube([(xo, py[i] + .085, pz[i]), (xo, py[i + 1] + .085, pz[i + 1])], .062, 'stone', (.26, .24, .20), 4) for i in (0, 1)]
    for i in range(dorm): px = -x + L * (i + .5) / dorm; t = .28; dormer(b, F0, px, H + rh * t + .02, z1 - d * t, S, tc=tc, tk=tk, kind=S.get('dkind', 'gable'), back=d * .62)
    for cx, cz, w, n in chim: hz = H + rh * (1 - abs(cz - zm) / d); b.chimney(F0, cx, cz, hz - .30, H + rh + .42 + .1 * b.R.random(), w, .30, n, mat=S.get('cmat', 'red'), col=S.get('ccol', (.22, .105, .07)))
def wing(b, S, h=1.55, w=1.5, side=-1, zb=-1.62):   # the scullery, behind
    x0, x1 = (-X + .02, -X + w) if side < 0 else (X - w, X - .02); c = np.asarray(S.get('gcol', S['col'])) if S['wall'] != 'plaster' else A(.21, .10, .068); m = 'red' if S['wall'] == 'plaster' else S['wall']; F = Frame((x1, 0, zb), (-1, 0, 0)); ho = [(.25, .5, .30, .42)]; b.wall(F, x1 - x0, 0, h, ho, m, c); [b.window(F, q, bars=(2, 2)) for q in ho]
    G = Frame((x1, 0, Z0), (0, 0, -1)) if side < 0 else Frame((x0, 0, zb), (0, 0, 1)); d = Z0 - zb; b.wall(G, d, 0, h, [], m, c, top=lambda q: h + .28 * (1 - q / d if side < 0 else q / d)); s = np.hypot(d, .28); v = A(0, .28, d) / s; b.slope(A(x1 + .04, h, zb) - v * .06, (-1, 0, 0), v, x1 - x0 + .06, s + .05, 'slate', TILE['slate'])
def body(b, S, n, door, st, front=True, back=True, shop=False):
    H = sum(st); f = Frame((-X, 0, Z1)); face(b, f, 2 * X, st, n, S, door=door, shop=shop); S2 = dict(S, head=None, quoins=False, band=False, shut=None, wall='red' if S['wall'] == 'plaster' else S['wall'], col=(.23, .11, .072) if S['wall'] == 'plaster' else S['col'], trim=(.33, .30, .25), frame=(.40, .37, .31)); face(b, Frame((X, 0, Z0), (-1, 0, 0)), 2 * X, st, max(2, n - 1), S2); return H
# ---- twelve that are not alike
HOUSES = [
    dict(st=[1.20, 1.02], n=4, door=0, wall='red', col=CL['red'], head=(.36, .20, .12), roof='gable', rh=.98, tc='slate', tk='slate', chim=[(-X + .33, .40, .60, 4), (X - .33, .40, .60, 3)], cornice='brick', wing=(1.35, 1.5, -1), door2=3, trim=CL['stone'], ad='BREAD/IS RISEN'),
    dict(st=[1.28, 1.14, 1.06], n=3, door=1, wall='brick', col=CL['brown'], head='stone', roof='gable', rh=1.12, tc='old', tk='tile', dorm=2, chim=[(X - .32, .55, .62, 4)], cornice='teeth', wing=(1.7, 1.6, 1), sidewin=True),
    dict(st=[1.22, 1.12, .92], n=3, door=0, wall='plaster', col=CL['cream'], peel=.55, shut=(.13, .19, .16), roof='gable', rh=1.05, tc='clay', tk='tile', chim=[(-X + .34, .10, .55, 3), (X - .32, .62, .40, 2)], cornice='plain', wing=(1.45, 1.7, -1), dorm=1, dkind='shed'),
    dict(st=[1.36, 1.16, 1.06], n=4, door=1, shop=True, sign='HALLORAN  ·  COAL & COKE', awn=(.36, .07, .05), paintc=(.06, .11, .09), wall='plaster', col=CL['ochre'], peel=.25, quoins=True, head='hood', roof='gable', rh=1.0, tc='moss', tk='tile', chim=[(0, .375, .8, 5)], cornice='teeth', wing=(1.6, 1.5, 1)),
    dict(st=[1.34, 1.24, 1.16, 1.0], n=3, door=2, wall='brick', col=CL['yellow'], head='stone', quoins=True, roof='mansard', rh=1.1, tc='blue', tk='slate', dorm=3, chim=[(-X + .30, .375, .42, 3), (X - .30, .375, .42, 4)], cornice='teeth', wing=(2.2, 1.3, -1), trim=(.47, .43, .35)),
    dict(st=[1.40, 1.20, .95], n=3, door=None, wall='red', col=CL['plum'], head=(.30, .17, .11), roof='front', rh=1.25, tc='old', tk='tile', chim=[(-1.1, -.55, .42, 2)], cornice='brick', gate=True, bars=(4, 4), ww=.52, ad='SOAP'),
    dict(st=[1.14, 1.00], n=3, door=2, wall='plaster', col=CL['white'], peel=.8, roof='gable', rh=1.35, tc='moss', tk='tile', dorm=3, dkind='shed', chim=[(X - .5, .38, .7, 3)], cornice='plain', wing=(1.2, 1.9, 1), shut=(.19, .13, .10), dead=.1),
    dict(st=[1.30, 1.18, 1.06], n=4, door=0, wall='red', col=CL['red'], head='stone', roof='step', rh=1.5, tc='clay', tk='tile', chim=[(1.05, -.2, .5, 3)], cornice='none', trim=(.50, .46, .37), ww=.36, wing=(1.5, 1.5, -1)),
    dict(st=[1.22, 1.10, 1.02, .90], n=4, door=3, wall='plaster', col=CL['grey'], peel=.7, dead=.22, roof='gable', rh=.72, tc='slate', tk='slate', chim=[(-X + .3, .7, .46, 3), (.5, .1, .5, 2)], cornice='plain', prop=True, ww=.34, wing=(1.9, 1.4, 1)),
    dict(st=[1.36, 1.18, 1.08], n=4, corner=True, door=1, shop=True, sign='THE LAST WORD', wall='plaster', col=CL['green'], peel=.2, paintc=(.20, .055, .04), quoins=True, head='hood', roof='corner', rh=1.10, tc='slate', tk='slate', chim=[(-1.2, .375, .6, 4), (.375, -1.2, .6, 3)], cornice='teeth'),
    dict(st=[1.36, 1.24, 1.12, 1.0], n=4, corner=True, door=2, wall='brick', col=CL['brown'], head='stone', roof='corner', rh=1.0, tc='clay', tk='tile', chim=[(.1, .375, .7, 5), (.375, -1.0, .5, 3)], cornice='teeth', turret=True, trim=(.46, .42, .34)),
    dict(st=[1.18, 1.04], n=4, corner=True, door=0, wall='red', col=CL['plum'], head=(.36, .21, .13), roof='corner', rh=1.22, tc='old', tk='tile', chim=[(-.7, .375, .62, 4), (.375, -1.3, .42, 2)], cornice='brick')]
def mansard(b, S, H, tc, tk):
    h, ins = .98, .26; s = np.hypot(h, ins); f = Frame((0, 0, 0)); v = A(0, h, -ins) / s; b.slope(A(-X, H + .02, Z1 - .02), (1, 0, 0), v, 2 * X, s, tk, tc, moss=.1, soot=.2); v2 = A(0, h, ins) / s; b.slope(A(X, H + .02, Z0 + .02), (-1, 0, 0), v2, 2 * X, s, tk, tc, moss=.1, soot=.2); zf, zb = Z1 - ins - .02, Z0 + ins + .02; zm = (zf + zb) / 2; y = H + h + .02; r = .20; d = zf - zm; s2 = np.hypot(d, r); b.seams(A(-X, y, zf + .03), (1, 0, 0), A(0, r, -d) / s2, 2 * X, s2 + .03, (.155, .165, .172)); b.seams(A(X, y, zb - .03), (-1, 0, 0), A(0, r, d) / s2, 2 * X, s2 + .03, (.155, .165, .172)); b.ridge((-X, y + r + .01, zm), (X, y + r + .01, zm), (.17, .18, .185), .03, 'lead'); b.box(f, (-X, y - .05, zf), (X, y + .02, zf + .06), 'lead', (.14, .15, .155))
    b.gutter(A(-X, H - .0, Z1 + .15), A(X, H - .0, Z1 + .15), (.985,)); b.gutter(A(X, H - .02, Z0 - .05), A(-X, H - .02, Z0 - .05), (.05,))
    for i in range(S['dorm']): dormer(b, F0, -X + 2 * X * (i + .5) / S['dorm'], H + .16, Z1 - .10, S, w=.52, h=.68, back=.45, tc=tc, tk=tk, kind='shed' if i % 2 else 'gable')
    prof = lambda z: H + np.where(np.asarray(z) > zm, np.where(z > zf, (Z1 - z) / ins * h, h + (zf - z) / d * r), np.where(z < zb, (z - Z0) / ins * h, h + (z - zb) / d * r)) + .05
    return prof
def house(i, S):
    b = Bag(100 + i); S = dict(S); st = S['st']; H = sum(st); tc, tk = TILE[S['tc']], S['tk']; n = S['n']; zm = (Z0 + Z1) / 2; d = (Z1 - Z0) / 2; rh = S['rh']; S['dkind'] = S.get('dkind', 'gable'); tent = lambda z: H + rh * (1 - np.abs(np.asarray(z) - zm) / d)
    if S.get('corner'):   # two streets, two fronts, and one roof that goes round
        face(b, Frame((-X, 0, Z1)), X + Z1, st, n, S, door=S['door'], shop=S.get('shop', False)); face(b, Frame((Z1, 0, Z1), (0, 0, -1)), X + Z1, st, n, S, door=n - 1 if not S.get('shop') else None, shop=S.get('shop', False)); cornice(b, Frame((-X, 0, Z1)), X + Z1, H, S); cornice(b, Frame((Z1, 0, Z1), (0, 0, -1)), X + Z1, H, S); c = (.21, .10, .068); S2 = dict(S, wall='red', col=c, head=None, quoins=False, band=False, frame=(.4, .37, .31))
        face(b, Frame((Z0, 0, Z0), (-1, 0, 0)), X + Z0, st, 2, dict(S2, ww=.26)); face(b, Frame((Z0, 0, -X), (0, 0, 1)), X + Z0, st, 2, dict(S2, ww=.26)); wl = Z1 - Z0; b.wall(Frame((-X, 0, Z0), (0, 0, 1)), wl, 0, H, [], 'red', c, top=lambda q: tent(Z0 + q)); b.wall(Frame((Z1, 0, -X), (-1, 0, 0)), wl, 0, H, [], 'red', c, top=lambda q: tent(Z1 - q)); s = np.hypot(d, rh); e = .10; L = X + Z1; k = d / s
        f1 = lambda a, q: (lambda x, t: (t <= Z1 - x + 1e-6) & (t <= d + .02))(-X + a, (q - e) * k); b.slope(A(-X, H, Z1) - A(0, rh, -d) / s * e, (1, 0, 0), A(0, rh, -d) / s, L + .08, s + e, tk, tc, keep=f1, moss=S.get('moss', .2)); f2 = lambda a, q: (lambda z, t: (t <= Z1 - z + 1e-6) & (t <= d + .02))(Z1 + .08 - a, (q - e) * k); b.slope(A(Z1, H, Z1 + .08) - A(-d, rh, 0) / s * e, (0, 0, -1), A(-d, rh, 0) / s, L + .08, s + e, tk, tc, keep=f2, moss=.2)
        f3 = lambda a, q: (lambda x, t: (t >= x - Z0) & (t <= d + .02))(zm - a, (q - e) * k); b.slope(A(zm, H, Z0) - A(0, rh, d) / s * e, (-1, 0, 0), A(0, rh, d) / s, zm + X, s + e, tk, tc, keep=f3); f4 = lambda a, q: (lambda z, t: (t >= z - Z0) & (t <= d + .02))(-X + a, (q - e) * k); b.slope(A(Z0, H, -X) - A(d, rh, 0) / s * e, (0, 0, 1), A(d, rh, 0) / s, zm + X, s + e, tk, tc, keep=f4)
        t = np.asarray(tc) * .75; y = H + rh + .02; b.ridge((-X, y, zm), (zm, y, zm), t); b.ridge((zm, y, zm), (zm, y, -X), t); b.ridge((zm, y, zm), (Z1 + .06, H - .02, Z1 + .06), t); b.gutter((-X, H - .035, Z1 + .12), (Z1 + .12, H - .035, Z1 + .12), (.02,)); b.gutter((Z1 + .12, H - .035, Z1 + .12), (Z1 + .12, H - .035, -X), (.98,))
        for sd, fr in ((0, Frame((-X, 0, Z1))), (1, Frame((Z1, 0, Z1), (0, 0, -1)))):
            for q in (.34, .66): t_ = .28; dormer(b, fr, (X + Z1) * (q if sd == 0 else 1 - q), H + rh * t_, -d * t_, S, tc=tc, tk=tk, back=d * .6)
        for cx, cz, w, m in S['chim']: b.chimney(Frame((0, 0, 0)) if cz > 0 else Frame((0, 0, 0)), cx, cz, H + rh - .35, H + rh + .48, w if cz > 0 else .32, .32 if cz > 0 else w, m if cz > 0 else 1, 'red', (.22, .105, .07))
        if S.get('turret'):
            F = F0; r = .52; cx = cz = Z1 - .28; yy = [st[0] + .05] + [H + .75]; b.lathe(F, cx, cz, [(.10, st[0] - .42), (.30, st[0] - .20), (r, st[0] + .02), (r + .03, st[0] + .05)], 'stone', S['trim'], 12, pi / 12); k = 10; an = np.linspace(-pi * .62, pi * .12, k // 2 + 1) - 0
            for a0, a1 in zip(np.linspace(-pi, pi, 13)[:-1], np.linspace(-pi, pi, 13)[1:]):
                p0, p1 = A(cx + r * np.cos(a0), 0, cz - r * np.sin(a0)), A(cx + r * np.cos(a1), 0, cz - r * np.sin(a1)); G = Frame(p0, p1 - p0); G.n = np.cross(G.u, UP); wd = np.linalg.norm(p1 - p0); mid = (a0 + a1) / 2; out = -pi * .8 < mid < pi * .3; ho = [(wd * .16, st[0] + sum(st[1:j]) + .30, wd * .68, st[j] * .62) for j in range(1, len(st))] + [(wd * .2, H + .16, wd * .6, .42)] if out else []; b.wall(G, wd, st[0] + .05, H + .75, ho, 'plaster', S['trim'], cell=.14, foot=False); [b.window(G, h, bars=(2, 2), deep=.05, sills=False) for h in ho]
            b.lathe(F, cx, cz, [(r + .02, H + .70), (r + .10, H + .75), (r + .10, H + .79), (r * .97, H + .83), (r * .72, H + 1.22), (r * .38, H + 1.75), (.05, H + 2.35), (.02, H + 2.42)], 'lead', (.15, .235, .20), 16); b.tube([(cx, H + 2.38, cz), (cx, H + 2.85, cz)], .012, 'lead', (.05, .05, .05), 6); b.lathe(F, cx, cz, [(.0, H + 2.42), (.05, H + 2.47), (.0, H + 2.52)], 'lead', (.36, .25, .09), 8)
        yardc(b, i); return b
    body(b, S, n, S['door'], st, shop=S.get('shop', False)); f = Frame((-X, 0, Z1))
    if S['roof'] in ('gable', 'mansard'): cornice(b, f, 2 * X, H, S)
    if S['roof'] == 'gable': gable_roof(b, S, H, rh, tc, tk, dorm=S.get('dorm', 0), chim=S['chim']); sides(b, S, st, H, lambda z: tent(z) + .06)
    if S['roof'] == 'mansard':
        p = mansard(b, S, H, tc, tk); sides(b, S, st, H, p); [b.chimney(F0, cx, cz, H + .8, H + 1.85, w, .9, m, 'brick', S['col']) for cx, cz, w, m in S['chim']]
    if S['roof'] in ('front', 'step'):   # its gable to the street
        top = (lambda x: H + rh * (1 - np.abs(np.asarray(x) - X) / X)); s = np.hypot(X, rh); L = Z1 - Z0; hw = (X - .17, H + .28, .34, .50); inn = .06 if S['roof'] == 'step' else -.10
        for F in (f, Frame((X, 0, Z0), (-1, 0, 0))): b.wall(F, 2 * X, H, H + rh, [], S['wall'], S['col'], top=top, cell=.10, eave=S['roof'] == 'front', foot=False)
        b.wall(f.at(X - .30, H + .12, .004), .60, 0, .74, [(.12, .10, .36, .52)], S['wall'], np.asarray(S['col']), cell=.1, eave=False, foot=False); b.window(f.at(X - .30, H + .12, .004), (.12, .10, .36, .52), bars=(2, 3), head=S.get('head') if S.get('head') != 'stone' else None, sill=S.get('trim', CL['stone']))
        v = A(X, rh, 0) / s; b.slope(A(-X, H, Z0 - .08) - v * .04, (0, 0, 1), v, L + .08 - inn, s + .04, tk, tc, moss=.35); v2 = A(-X, rh, 0) / s; b.slope(A(X, H, Z1 - inn) - v2 * .04, (0, 0, -1), v2, L + .08 - inn, s + .04, tk, tc, moss=.35); b.ridge((0, H + rh + .02, Z0 - .08), (0, H + rh + .02, Z1 - inn), np.asarray(tc) * .75)
        for sd in (1, -1): F = Frame((X, 0, Z1), (0, 0, -1)) if sd > 0 else Frame((-X, 0, Z0), (0, 0, 1)); b.wall(F, L, 0, H, [], S['wall'], S['col'], cell=.10, paint=b.words(S['ad'], L * .9, .9, FONT + 'Besley-Bold.ttf', .80, (.55, .52, .43), L * .05, H - 1.35) if S.get('ad') else None)
        if S['roof'] == 'step':
            m = 5; c = np.asarray(S['col']); tr = np.asarray(S['trim'])
            for j in range(m): w = X * (1 - j / m) ; y0, y1 = H + rh * j / m * 1.0, H + rh * (j + 1) / m + .13; b.box(f, (X - w, y0 - .05, -.14), (X + w, y1, .012), 'red', c, skip='u'); [b.box(f, (X + a - .035, y1, -.17), (X + e + .035, y1 + .045, .045), 'stone', tr, skip='') for a, e in ((-w, -w + X / m), (w - X / m, w))]
            b.box(f, (X - .20, H + rh + .13, -.16), (X + .20, H + rh + .36, .03), 'stone', tr, skip=''); b.box(f, [(0, H - .06, 0), (0, H + rh * .5, 0)], [(2 * X, H, .05), (0, 0, 0)][:1] + [(2 * X, H, .05)], 'stone', tr) if 0 else b.box(f, (0, H - .06, 0), (2 * X, H, .05), 'stone', tr)
        else:
            for sd in (-1, 1): a = A(sd * (X + .10), H - .08, Z1 + .10); e = A(0, H + rh + .02, Z1 + .10); b.tube([a, e], .045, 'wood', (.15, .11, .08), 4)
            b.box(f, (X - .06, H + rh * .72, 0), (X + .06, H + rh * .80, .72), 'wood', (.12, .085, .06), skip=''); b.tube([f(A(X, H + rh * .72, .66)), f(A(X, 1.9, .66))], .010, 'plaster', (.2, .17, .12), 5); b.box(f, [(X - .26, 1.42, -.03), (X - .24, H - .92, -.0)], [(X + .26, 1.48, .30), (X + .24, H - .10, .012)], 'wood', [(.13, .095, .065), (.085, .12, .10)], skip='')
        for cx, cz, w, m in S['chim']: b.chimney(F0, cx, cz, H + rh * (1 - abs(cx) / X) - .3, H + rh + .30, w, .32, m, 'red', S['col'])
        b.gutter(A(-X - .02, H - .03, Z0), A(-X - .02, H - .03, Z1), (.97,)); b.gutter(A(X + .02, H - .03, Z1), A(X + .02, H - .03, Z0), (.03,))
    if S.get('gate'): c = A(.085, .12, .10); b.box(f, (.40, .0, .0), (1.60, 1.16, .02), 'wood', c, vary=0); b.box(f, [(.40 + .1 * j, .02, .02) for j in range(12)], [(.49 + .1 * j, 1.14, .032) for j in range(12)], 'wood', c, vary=.18); b.box(f, [(.38, .25, .03), (.38, .85, .03), (.30, 1.16, 0)], [(1.62, .32, .045), (1.62, .92, .045), (1.70, 1.30, .05)], 'plaster', [c * .8, c * .8, A(.4, .36, .3)]); hl = (2.55, .06, .42, 1.0); b.box(f, (2.55, .04, 0), (2.97, 1.0, .02), 'plaster', S_DOOR[1])
    if S.get('door2') is not None: x = bays(2 * X, n, .40, .10)[S['door2']]; c = A(.17, .06, .045); b.box(f, (x - .06, 0, 0), (x + .46, .96, .015), 'stone', S['trim']); b.box(f, (x, .05, .01), (x + .40, .90, .024), 'plaster', c); b.box(f, (x - .04, 0, 0), (x + .44, .05, .18), 'stone', (.33, .30, .25))
    if S.get('prop'):
        for x in (.5, 2.0, 3.2): b.tube([f(A(x, .02, .50)), f(A(x, 1.9, .02))], .045, 'wood', (.20, .145, .095), 4); b.box(f, (x - .16, 1.80, 0), (x + .16, 2.0, .04), 'wood', (.18, .13, .09))
    if S.get('wing'): h, w, sd = S['wing']; wing(b, S, h, w, sd)
    yard(b, S, Z0, i); return b
def yardc(b, i): q = np.array([[(-X, .008, Z0), (Z0, .008, Z0), (Z0, .008, -X), (-X, .008, -X)]]); b.add('soil', q, q[..., [0, 2]] / PATCH['soil'], (.105, .085, .064)); shed(b, -1.42, -1.42, .62, .55, .85, ('red', 'slate'), i)
# ---- the same house, the day after
def heap(b, hgt, spread, col, n=420, seed=0, reach=2.0, beams=9, middle=(0., 0.)):
    R = b.R; m = 46; g = np.linspace(-reach, reach, m); X_, Z_ = np.meshgrid(g, g); f = lambda x, z: np.maximum(0, hgt * np.exp(-((np.hypot(x - middle[0], z - middle[1]) / spread) ** 3)) * (1 + .45 * noise(np.stack([x, x * 0 + seed, z], -1), .8, 3, 1)) + .05 * noise(np.stack([x, x * 0 + seed, z], -1), .25, 3, 2) - .02) + .012; Y_ = f(X_, Z_); P = np.stack([X_, Y_, Z_], -1); q = np.stack([P[1:, :-1], P[1:, 1:], P[:-1, 1:], P[:-1, :-1]], 2); n1, n2 = noise(q, .7, 3, 5 + seed), noise(q, .16, 3, 6 + seed); c = A(.20, .175, .145) * np.exp(.25 * n1)[..., None]; c = c + (np.asarray(col) - c) * np.clip(.45 + .5 * n2, 0, 1)[..., None]; c = c * np.where(n1 > .6, .35, 1.)[..., None]; k = (q[..., 1].max(-1) > .03); b.add('soil', q[k], q[k][..., [0, 2]] / PATCH['soil'], c[k])
    x, z = (R.normal(size=(2, n)) * spread * .72 + np.array(middle)[:, None]).clip(-reach * 1.06, reach * 1.06); s = R.uniform(.6, 1.6, (n, 1)); b.bits(np.stack([x, f(x, z) + .015, z], -1), A(.125, .042, .06) * s * R.uniform(.7, 1.2, (n, 3)), 'plaster', np.where(R.random((n, 1)) < .72, np.asarray(col), A(.34, .31, .26)), 1.0, .3)
    k = n // 9; x, z = R.normal(size=(2, k)) * spread * .6; b.bits(np.stack([x, f(x, z) + .04, z], -1), R.uniform(.12, .34, (k, 3)) * [1.2, .45, 1], 'plaster', np.asarray(col) * .9, 1.2, .3)
    for i in range(beams): a = R.uniform(0, 2 * pi); r0 = R.uniform(0, .8); p = A(r0 * np.cos(a), f(A(r0 * np.cos(a)), A(r0 * np.sin(a)))[0] + .05, r0 * np.sin(a)); d = A(np.cos(a + R.uniform(-1, 1)), R.uniform(-.05, .75), np.sin(a + R.uniform(-1, 1))); b.tube([p, p + d / np.linalg.norm(d) * R.uniform(.7, 1.7)], R.uniform(.03, .05), 'wood', A(.035, .028, .024) * R.uniform(.6, 2.2), 4)
    return f
def ruin(i, S):
    b = Bag(300 + i); S = dict(S); st = S['st']; H = sum(st); R = b.R; n = S['n']; brick = np.asarray(S['col'] if S['wall'] != 'plaster' else (.23, .11, .072)); tall = R.uniform(.45, .8)
    def cutter(w, a, e):   # how high each piece still stands: a at its left end, e at its right
        ph = R.uniform(0, 50); low = R.uniform(.10, .30); xx = np.linspace(-1, w + 1, 60); v = np.maximum(a * np.exp(-np.maximum(xx, 0) / (w * .22)), e * np.exp(-np.maximum(w - xx, 0) / (w * .22))) + low; v = v + .13 * noise(np.stack([xx, xx * 0 + ph, xx * 0], -1), .8, 3, 1); st_ = np.round(v * 9) / 9 * .5 + v * .5; return lambda X, Y: np.asarray(Y) < np.maximum(np.interp(X, xx, st_), .07) * H * 1.0
    q = [R.uniform(.25, 1.) * tall for _ in range(4)]; q[R.integers(4)] = R.uniform(.75, .98); corner = S.get('corner'); x1 = Z1 if corner else X; th = .15; kw = dict(cell=.095, thick=th, eave=False); D = Z1 - (-X if corner else Z0); zb = -X if corner else Z0
    def w4(F, w, a, e, wins, door=None):
        ho = []; y = 0; ww = S.get('ww', .40)
        for k, h in enumerate(st):
            for j, x in enumerate(bays(w, wins, ww, .1)): ho.append((x, .04, ww, h * .75) if k == 0 and j == door else (x, y + h * .26, ww, h * .58))
            y += h
        b.wall(F, w, 0, H, ho, S['wall'], S['col'], cut=cutter(w, a, e), peel=(S.get('peel', 0) + .5) if S['wall'] == 'plaster' else 0, **kw); f = F
    door = S['door'] if S['door'] is not None else 0; w4(Frame((-X, 0, Z1)), X + x1, q[0], q[1], n, door); w4(Frame((x1, 0, zb), (-1, 0, 0)), X + x1, q[2], q[3], max(2, n - 1)); c = dict(wall='red', col=(.21, .10, .068)) if S['wall'] == 'plaster' else S
    if corner: w4(Frame((x1, 0, Z1), (0, 0, -1)), D, q[1], q[2], n)
    else: b.wall(Frame((x1, 0, Z1), (0, 0, -1)), D, 0, H, [], c['wall'], c['col'], cut=cutter(D, q[1], q[2]), **kw)
    b.wall(Frame((-X, 0, zb), (0, 0, 1)), D, 0, H, [], c['wall'], c['col'], cut=cutter(D, q[3], q[0]), **kw); f = heap(b, .62, 1.55, brick, seed=i)
    cx, cz, w, m = S['chim'][0]; b.chimney(F0, np.clip(cx, -1.4, 1.4), np.clip(cz, -.6, 1.2), 0, H * R.uniform(.55, 1.0), w, .32, int(R.integers(0, 2)), 'red', brick)   # chimneys stay up: they were built by people who had seen a fire
    t = TILE[S['tc']]; k = 260; x, z = R.uniform(-1.9, 1.9, k), R.uniform(-1.9, 2.0, k); b.bits(np.stack([x, f(x, z) + .02, z], -1), A(.13, .016, .15), 'plaster', t, .7, .3)
    for j in range(5): y = st[0] * .96; x = R.uniform(-1.5, 1.5); b.tube([(x, y, Z1 - .12), (x + R.normal() * .05, y - R.uniform(0, .18), Z1 - R.uniform(.35, 1.1))], .035, 'wood', (.05, .038, .03), 4)
    return b
# ---- what lies inside the blocks and where a house is missing
def tree(b, x, z, h, r, col=(.085, .105, .035), seed=0):
    R = b.R; b.tube([(x, 0, z), (x + .02, h * .25, z), (x, h * .5, z + .02)], [.075, .055, .045], 'wood', (.075, .062, .050), 7, False); at = []; sz = []
    for i in range(9): a = i * 2.4 + seed; e = R.uniform(.25, .75) * r; p = A(x + e * np.cos(a), h * R.uniform(.55, .92), z + e * np.sin(a)); b.tube([(x, h * R.uniform(.3, .5), z), (A(x, h * .5, z) + p) / 2 + A(0, .06, 0), p], [.030, .020, .008], 'wood', (.075, .062, .050), 5, False); at.append(p); sz.append(r * R.uniform(.36, .58))
    b.leaves(np.array(at), sz, col, int(5200 * r * r / .8), .044, .8, seed)
def court(k):
    b = Bag(700 + k); R = b.R; g = np.linspace(-X, X, 30); xx, zz = np.meshgrid(g, g); P = np.stack([xx, .010 + .008 * noise(np.stack([xx, xx * 0, zz], -1), .7, 3, k), zz], -1); q = np.stack([P[1:, :-1], P[1:, 1:], P[:-1, 1:], P[:-1, :-1]], 2); n1 = noise(q, .8, 3, 3 + k); b.add('soil', q, q[..., [0, 2]] / PATCH['soil'], A(.125, .100, .074) * np.exp(.30 * n1)[..., None])
    def fence(x0, z0, x1, z1, h=.55): L = np.hypot(x1 - x0, z1 - z0); F = Frame((x0, 0, z0), (x1 - x0, 0, z1 - z0)); m = int(L / .085); v = np.arange(m) * L / m; hh = h * (1 + .05 * R.normal(size=m)); ok = R.random(m) > .05; b.box(F, np.c_[v, v * 0, v * 0][ok], np.c_[v + .074, hh, v * 0 + .012][ok], 'wood', (.17, .135, .10), skip='', vary=.25); b.box(F, [(0, h * .25, -.02), (0, h * .75, -.02)], [(L, h * .32, 0), (L, h * .82, 0)], 'wood', (.13, .10, .075), skip='')
    if k == 0: shed(b, -.7, -1.0, 1.7, .95, .85, ('red', 'slate'), 0); b.chimney(F0, -1.3, -1.0, .8, 1.75, .26, .26, 1, 'red', (.2, .095, .065)); shed(b, 1.25, -1.35, .8, .6, .72, ('wood', 'tin'), 1); tree(b, .95, .75, 1.9, .85, seed=1); [b.lathe(F0, -.3 + .42 * i, .35, [(.15, 0), (.19, .16), (.18, .16), (.14, .05)], 'lead', (.2, .2, .19), 10) for i in range(2)]
    if k == 1:   # an allotment
        for j in range(8):
            z = -1.5 + j * .36; m = 80; x = np.linspace(-1.55, 1.1, m); kind = j % 4; b.bits(np.stack([x, x * 0 + .03, x * 0 + z], -1), (.06, .05, .13), 'soil', (.075, .055, .038), .3)
            if kind != 3: at = np.stack([np.linspace(-1.5, 1.05, 13 if kind else 22), np.full(13 if kind else 22, .075), np.full(13 if kind else 22, z)], -1); b.leaves(at, np.full(len(at), .085 if kind else .055), ((.10, .15, .055), (.12, .17, .10), (.16, .15, .045))[kind], 700, .035, .7, j)
            else: [b.tube([(v, 0, z), (v + .02, .75, z + .02)], .007, 'wood', (.22, .17, .11), 4, False) for v in np.linspace(-1.5, 1.0, 11)]; b.leaves(np.stack([np.linspace(-1.5, 1.0, 11), np.full(11, .38), np.full(11, z)], -1), np.full(11, .13), (.09, .14, .05), 900, .035, 2.2, j)
        shed(b, 1.45, -1.35, .62, .62, .80, ('wood', 'tin'), 2); fence(-X + .04, X - .05, X - .04, X - .05); fence(X - .05, X - .05, X - .05, -X + .05); b.lathe(F0, 1.4, .3, [(.13, 0), (.14, .34), (.12, .34), (.12, .28)], 'wood', (.12, .085, .055), 12); b.disc(A(1.4, .29, .3), UP, .12, 'lead', (.02, .03, .03))
    if k == 2:   # a coal merchant's
        for x0, z0, r, c in ((-.9, -.9, .85, (.020, .020, .022)), (.9, -1.15, .62, (.028, .026, .026)), (-1.1, .9, .5, (.17, .14, .10))): xx, zz = np.meshgrid(np.linspace(-r, r, 18), np.linspace(-r, r, 18)); d = np.hypot(xx, zz) / r; yy = np.maximum(0, (1 - d) * r * .62 + .03 * noise(np.stack([xx, zz, zz * 0 + k], -1), .15, 3, 1)) + .008; P = np.stack([xx + x0, yy, zz + z0], -1); q = np.stack([P[1:, :-1], P[1:, 1:], P[:-1, 1:], P[:-1, :-1]], 2); ok = d[1:, 1:] < 1.0; b.add('soil', q[ok], q[ok][..., [0, 2]], c); m = 220; a = R.uniform(0, 2 * pi, m); e = r * np.sqrt(R.random(m)) * 1.1; b.bits(np.stack([x0 + e * np.cos(a), np.maximum(0, (1 - e / r) * r * .62) + .02, z0 + e * np.sin(a)], -1), R.uniform(.03, .09, (m, 3)), 'plaster', c, 1.5, .35)
        shed(b, 1.0, .85, 1.5, .9, .95, ('wood', 'tin'), 1); fence(-X + .05, -X + .06, X - .05, -X + .06, .7); fence(-X + .05, X - .05, -.4, X - .05, .7); wagon(b, .05, .75, .4)
    if k == 3:   # a pump, a tree, and whoever sits there
        g = np.linspace(-1.2, 1.2, 13); gx, gz = [v.ravel() for v in np.meshgrid(g[:-1], g[:-1])]; ok = np.hypot(gx + .1, gz + .1) < 1.15; b.box(F0, np.stack([gx, gx * 0, gz], -1)[ok], np.stack([gx + .19, gx * 0 + .025, gz + .19], -1)[ok], 'stone', (.21, .19, .16), skip='u', vary=.15); tree(b, 0, 0, 2.7, 1.25, (.075, .10, .035), 3); b.lathe(F0, 1.05, .8, [(.10, 0), (.10, .45), (.13, .47), (.09, .55), (.0, .62)], 'lead', (.05, .07, .06), 10); b.box(F0, (.92, 0, .92), (1.18, .16, 1.25), 'stone', (.25, .23, .19), skip='u'); [b.box(F0, [(x - .35, .17, z), (x - .30, 0, z + .02), (x + .25, 0, z + .02)], [(x + .35, .20, z + .15), (x - .26, .17, z + .13), (x + .29, .17, z + .13)], 'wood', (.16, .12, .085), skip='') for x, z in ((-.9, 1.1), (.2, 1.3), (-1.2, -.9))]
    return b
def wheel(b, F, x, y, z, r, c=(.14, .10, .07), k=20):   # it stands across the way it rolls
    a = np.linspace(0, 2 * pi, k + 1); b.tube(F(np.stack([x + r * np.cos(a), y + r * np.sin(a), a * 0 + z], -1)), .016, 'wood', c, 5, False); [b.tube([F(A(x, y, z)), F(A(x + r * np.cos(q), y + r * np.sin(q), z))], .010, 'wood', c, 4, False) for q in np.linspace(0, 2 * pi, 9)[:-1]]; b.tube([F(A(x, y, z - .035)), F(A(x, y, z + .035))], .032, 'wood', c, 8)
def wagon(b, x, z, turn=0., load=(.16, .13, .09)):   # two wheels and two shafts
    F = F0.at(x, 0, z, turn); c = A(.15, .11, .075); [wheel(b, F, 0, .25, sd * .27, .25) for sd in (-1, 1)]; b.tube([F(A(0, .25, -.3)), F(A(0, .25, .3))], .016, 'lead', (.05, .05, .05), 6); b.box(F, (-.48, .30, -.22), (.42, .335, .22), 'wood', c, skip=''); b.box(F, [(-.48, .335, .205), (-.48, .335, -.22), (-.48, .335, -.22)], [(.42, .50, .22), (.42, .50, -.205), (-.465, .50, .22)], 'wood', c, skip='', vary=.1); [b.tube([F(A(.40, .32, sd * .16)), F(A(1.05, .30, sd * .14))], .014, 'wood', c, 5) for sd in (-1, 1)]; return F
# ---- the ministry: four tiles by four, two courts in it, a tower in the middle. The clock's four faces hang on the tower at 14.615, 1.5466 from its middle
def balusters(b, F, w, y, c, step=.15, ht=.42):   # a parapet you can see through
    m = max(2, int(round(w / 1.5))); q = np.linspace(0, w, m + 1); b.box(F, (0, y, -.10), (w, y + .08, .02), 'stone', c, skip='u'); b.box(F, (0, y + ht, -.11), (w, y + ht + .075, .03), 'stone', c * 1.02, skip=''); b.box(F, [(np.clip(v - .11, 0, w - .22), y + .08, -.10) for v in q], [(np.clip(v - .11, 0, w - .22) + .22, y + ht, .02) for v in q], 'stone', c, skip='', vary=.05)
    for v0, v1 in zip(q[:-1], q[1:]):
        n = max(2, int((v1 - v0 - .3) / step)); 
        for x in np.linspace(v0 + .20, v1 - .20, n): b.lathe(F, x, -.04, [(.030, y + .08), (.045, y + .16), (.022, y + .29), (.034, y + ht)], 'stone', c * .92, 6)
def urn(b, x, y, z, c, k=1.): b.box(F0, (x - .15 * k, y, z - .15 * k), (x + .15 * k, y + .14 * k, z + .15 * k), 'stone', c, skip='u'); b.lathe(F0, x, z, [(r * k, y + h * k) for r, h in ((.09, .14), (.06, .20), (.15, .34), (.17, .46), (.13, .52), (.15, .55), (.06, .64), (.0, .72))], 'stone', c, 12)
def mface(b, F, w, n, ys, c, tr, skip=(), rich=True, ww=.50, pil=True):   # one side of it, three storeys
    y0, y1, y2, y3 = ys; p = w / n; xs = [p * (i + .5) for i in range(n) if i not in skip]; g = [(x - ww / 2, y0 + .62, ww, y1 - y0 - 1.0) for x in xs]; m = [(x - ww / 2, y1 + .50, ww, (y2 - y1) * .60) for x in xs]; t = [(x - ww / 2, y2 + .30, ww, (y3 - y2) * .55) for x in xs]
    if rich: b.box(F, (0, 0, 0), (w, .42, .10), 'stone', tr * .75); b.box(F, (0, .42, 0), (w, .47, .07), 'stone', tr * .8)
    b.ashlar(F, w, .42 if rich else 0, y1, g, c * .93, h=.24, L=.72, out=.045 if rich else .010, gap=.034 if rich else .010); b.ashlar(F, w, y1, y3, m + t, c, h=.23, L=.55)
    if rich: b.box(F, [(0, y1 - .10, 0), (0, y1 - .03, 0)], [(w, y1 - .03, .07), (w, y1 + .04, .11)], 'stone', tr); b.box(F, (0, y2 - .03, 0), (w, y2 + .05, .05), 'stone', tr * .95)
    for i, h in enumerate(g): b.window(F, h, bars=(2, 4), deep=.11, head='stone' if rich else None, sill=tr, frame=(.42, .40, .34))
    for i, h in enumerate(m):
        b.window(F, h, bars=(2, 4), deep=.11, head=(('ped', 'arc')[i % 2] if rich else None), sill=tr, frame=(.42, .40, .34))
        if rich: b.box(F, (h[0] - .10, y1 + .06, 0), (h[0] + h[2] + .10, y1 + .44, .035), 'stone', tr * .92)
    for h in t: b.window(F, h, bars=(2, 3), deep=.11, sill=tr, head='stone' if rich else None, frame=(.42, .40, .34))
    if rich and pil:
        for x in [.13] + [p * i for i in range(1, n) if i not in skip and i - 1 not in skip and (i in (1, n - 1))] + [w - .13]: b.box(F, [(x - .12, y1 + .04, 0), (x - .15, y1 + .04, 0), (x - .15, y3 - .16, 0), (x - .17, y3 - .07, 0)], [(x + .12, y3 - .16, .060), (x + .15, y1 + .22, .085), (x + .15, y3 - .07, .08), (x + .17, y3, .10)], 'stone', tr * .97)
def lantern(b, x, y, z, w, L, along='x', h=.30):   # a glass roof on the roof
    F = Frame((x, y, z), (1, 0, 0) if along == 'x' else (0, 0, -1)); b.box(F, (-L / 2, -.25, -w / 2), (L / 2, .10, w / 2), 'lead', (.13, .14, .145), skip='u'); n = int(L / .17); q = np.linspace(-L / 2, L / 2, n + 1)
    for sd in (1, -1):
        f = np.array([[(a, .10, sd * w / 2), (e, .10, sd * w / 2), (e, .10 + h, 0), (a, .10 + h, 0)] for a, e in zip(q[:-1], q[1:])]); f = f if sd > 0 else f[:, [1, 0, 3, 2]]; b.add('pane', F(f), np.tile([[(0, 0), (1, 0), (1, .3), (0, .3)]], (n, 1, 1)), np.repeat(b.R.random((n, 1, 3)) ** 2 * [1, .5, 1], 4, 1)); [b.tube([F(A(v, .105, sd * w / 2)), F(A(v, .105 + h, 0))], .011, 'lead', (.36, .37, .35), 4, False) for v in q]
    for v in (-L / 2, L / 2): s = 1 if v > 0 else -1; b.add('lead', F(np.array([[(v, .10, s * w / 2), (v, .10, -s * w / 2), (v, .10 + h, 0), (v, .10 + h, 0)]])), np.zeros((1, 4, 2)), (.22, .23, .23))
    b.tube([F(A(-L / 2 - .03, .11 + h, 0)), F(A(L / 2 + .03, .11 + h, 0))], .026, 'lead', (.20, .21, .21), 6)
def leads(b, outer, courts, y, slope, col, w=.42):   # a lead roof over any plan of right angles: it rises from every edge as steeply, and turns its hips and valleys by itself
    x0, x1, z0, z1 = outer
    def D(x, z): d = np.minimum(np.minimum(x - x0, x1 - x), np.minimum(z - z0, z1 - z)); [d := np.minimum(d, np.maximum(np.maximum(a - x, x - e), np.maximum(f - z, z - g))) for a, e, f, g in courts]; return d
    E = [((x0, z1), (1, 0), (0, -1), x1 - x0), ((x1, z0), (-1, 0), (0, 1), x1 - x0), ((x1, z1), (0, -1), (-1, 0), z1 - z0), ((x0, z0), (0, 1), (1, 0), z1 - z0)] + [q for a, e, f, g in courts for q in (((e, g), (-1, 0), (0, 1), e - a), ((a, f), (1, 0), (0, -1), e - a), ((e, f), (0, 1), (1, 0), g - f), ((a, g), (0, -1), (-1, 0), g - f))]; cs = 1 / np.hypot(1, slope)
    for i, (o, u, v, L) in enumerate(E):
        ext = 0 if i < 4 else 2.0; o = np.array(o, float) - np.array(u, float) * ext
        def keep(p, q, o=o, u=u, v=v, ext=ext, L=L): t = q * cs; x, z = o[0] + p * u[0] + t * v[0], o[1] + p * u[1] + t * v[1]; bey = np.maximum(np.maximum(ext - p, p - ext - L), 0); return (np.abs(D(x, z) - t) < .012) & (bey <= t + .02) & (x > x0) & (x < x1) & (z > z0) & (z < z1)
        b.seams(A(o[0], y, o[1]), A(u[0], 0, u[1]), A(v[0] * cs, slope * cs, v[1] * cs), L + 2 * ext, 2.15 / cs, col, keep=keep, w=w)
def ministry():
    b = Bag(541); b.dim = .86; c, tr = A(.40, .36, .285), A(.46, .42, .34); LEAD = (.135, .15, .155); X_, ZB, ZF = 6.45, -6.45, 4.70; ys = (0, 2.25, 4.75, 6.55); H = 6.55; q0 = Frame((-X_, 0, ZF)); W = 2 * X_; D = ZF - ZB
    R = b.R; g = np.linspace(-7.22, 7.22, 27); gx, gz = np.meshgrid(g[:-1], g[:-1]); s = g[1] - g[0]; gx, gz = gx.ravel(), gz.ravel(); k = ~((np.abs(gx + s / 2) < 5.9) & (gz + s / 2 > -5.9) & (gz + s / 2 < 4.2)); gx, gz = gx[k], gz[k]; b.box(F0, np.stack([gx + .007, gx * 0, gz + .007], -1), np.stack([gx + s - .007, gx * 0 + .05 + R.normal(size=len(gx)) * .003, gz + s - .007], -1), 'stone', A(.23, .21, .175), skip='u', vary=.13); b.box(F0, (-7.22, 0, -7.22), (7.22, .035, 7.22), 'stone', (.05, .045, .04), skip='u')
    mface(b, q0, W, 13, ys, c, tr, skip=(4, 5, 6, 7, 8)); mface(b, Frame((X_, 0, ZF), (0, 0, -1)), D, 11, ys, c, tr); mface(b, Frame((X_, 0, ZB), (-1, 0, 0)), W, 13, ys, c, tr); mface(b, Frame((-X_, 0, ZB), (0, 0, 1)), D, 11, ys, c, tr)
    CT = [(-4.25, -1.95, -4.25, 2.20), (1.95, 4.25, -4.25, 2.20)]; cc = A(.42, .40, .34) * .8
    for x0, x1, z0, z1 in CT:   # the courts: white brick once, for the light
        for F, w in ((Frame((x1, 0, z1), (-1, 0, 0)), x1 - x0), (Frame((x0, 0, z0)), x1 - x0), (Frame((x0, 0, z1), (0, 0, -1)), z1 - z0), (Frame((x1, 0, z0), (0, 0, 1)), z1 - z0)): mface(b, F, w, max(3, int(w / .78)), ys, cc, tr * .8, rich=False, ww=.42); b.box(F, (0, H - .02, 0), (w, H + .47, .05), 'stone', tr * .8, skip='')
        b.add('stone', np.array([[(x0, .02, z1), (x1, .02, z1), (x1, .02, z0), (x0, .02, z0)]]), np.zeros((1, 4, 2)), (.10, .09, .08)); lantern(b, (x0 + x1) / 2, 2.2, (z0 + z1) / 2 - .3, 1.7, 4.2, 'z', .55); [b.tube([(x0 + .06, H, z), (x0 + .06, .1, z)], .035, 'lead', (.05, .055, .055), 6, False) for z in (-2.5, .6)]
    S = dict(trim=tr, cornice='teeth')
    for F, w in ((q0, W), (Frame((X_, 0, ZF), (0, 0, -1)), D), (Frame((X_, 0, ZB), (-1, 0, 0)), W), (Frame((-X_, 0, ZB), (0, 0, 1)), D)): b.box(F, (-.05, H, 0), (w + .05, H + .30, .06), 'stone', tr * .95); cornice(b, F, w, H + .62, S, 1.9, .27); balusters(b, F, w, H + .62, tr * .95)
    leads(b, (-X_ + .10, X_ - .10, ZB + .10, ZF - .10), CT, H + .42, .52, LEAD)
    for x, z in ((-X_, ZF), (X_, ZF), (X_, ZB), (-X_, ZB)): urn(b, x - np.sign(x) * .06, H + 1.10, z - np.sign(z) * .06, tr, 1.15)
    for x in (-5.35, 5.35): lantern(b, x, H + .98, -1.0, .62, 2.6, 'z'); lantern(b, x, H + .98, 2.0, .62, 1.6, 'z')
    for x in (-3.1, 3.1): lantern(b, x, H + .98, -5.35, .62, 1.9, 'x'); lantern(b, x, H + 1.0, 3.42, .70, 1.7, 'x')
    for x, z, w in [(-5.35, .55, .9), (5.35, .55, .9), (-5.35, -3.3, 1.1), (5.35, -3.3, 1.1), (-1.0, -5.35, 1.1), (1.0, -5.35, 1.1), (-4.9, 3.42, .8), (4.9, 3.42, .8)]: b.chimney(F0, x, z, H + .55, H + 2.05 + .15 * R.random(), w, .36, 5 if w > 1 else 4, 'stone', c * .62)
    for x, z in ((-5.9, -5.0), (5.8, -4.6), (-2.2, 3.9), (4.0, -5.9), (-6.0, 1.6)): b.lathe(F0, x, z, [(.05, H + .55), (.05, H + 1.05), (.10, H + 1.07), (.10, H + 1.10), (.0, H + 1.20)], 'lead', (.17, .18, .18), 8)
    # the front: steps, six columns, a gable with something carved in it
    PX, PZ, YF = 3.35, 6.25, .98; n = 7; [b.box(F0, (-PX - .25 - .02 * j, 0, ZF - .05), (PX + .25 + .02 * j, YF - YF * j / n, PZ + .12 + (7.16 - PZ - .12) * j / n), 'stone', tr * (.86 - .02 * (j % 2)), skip='ub') for j in range(n)]; [b.box(F0, (sd * (PX + .52) - .27, 0, ZF - .05), (sd * (PX + .52) + .27, YF + .10, 7.05), 'stone', tr * .9, skip='ub') for sd in (-1, 1)]; [urn(b, sd * (PX + .52), YF + .10, 6.75, tr, 1.1) for sd in (-1, 1)]
    P = q0.at(X_ - PX, 0, 0); dr = [(x - .42, YF, .84, 2.1) for x in (PX - 2.25, PX, PX + 2.25)]; up = [(x - .28, 4.0, .56, 1.45) for x in (PX - 2.25, PX, PX + 2.25)]; b.ashlar(P, 2 * PX, YF, H, dr + up, c * .95, h=.23, L=.55)
    for x, y, w, h in dr: b.box(P, (x, y, -.11), (x + w, y + h, -.08), 'plaster', (.07, .095, .075)); b.box(P, [(x + w * (.06 + .47 * i), y + h * (.04 + .32 * j), -.08) for i in (0, 1) for j in range(3)], [(x + w * (.47 + .47 * i), y + h * (.32 + .32 * j), -.055) for i in (0, 1) for j in range(3)], 'plaster', (.10, .13, .10)); b.box(P, [(x - .10, y, 0), (x + w, y, 0), (x - .14, y + h, 0), (x - .20, y + h + .14, 0)], [(x, y + h, .05), (x + w + .10, y + h, .05), (x + w + .14, y + h + .14, .06), (x + w + .20, y + h + .20, .16)], 'stone', tr)
    [b.window(P, h, bars=(2, 3), deep=.11, head='stone', sill=tr) for h in up]
    for i in range(6): x = -PX + .28 + (2 * PX - .56) * i / 5; r = .215; y0, y1 = YF, 5.72; z = PZ - .22; b.box(F0, (x - .29, y0, z - .29), (x + .29, y0 + .11, z + .29), 'stone', tr, skip='u'); pr = [(r * 1.28, y0 + .11), (r * 1.30, y0 + .17), (r * 1.10, y0 + .22), (r, y0 + .27)] + [(r * (1 - .16 * t ** 1.7), y0 + .27 + (y1 - y0 - .55) * t) for t in np.linspace(0, 1, 14)[1:]] + [(r * .95, y1 - .24), (r * 1.12, y1 - .13), (r * 1.2, y1 - .10)]; b.lathe(F0, x, z, pr, 'stone', tr * R.uniform(.92, 1.04), 20); b.box(F0, (x - .30, y1 - .10, z - .27), (x + .30, y1, z + .27), 'stone', tr, skip='')
    f = Frame((-PX, 0, PZ + .05)); b.box(F0, [(-PX, 5.72, ZF), (-PX - .02, 6.02, ZF)], [(PX, 6.02, PZ + .02), (PX + .02, 6.42, PZ + .05)], 'stone', tr * .97, skip=''); b.wall(f.at(0, 6.03, .004), 2 * PX, 0, .38, [], 'stone', tr * .97, cell=.030, eave=False, foot=False, grime=.5, wear=.3, paint=b.words('MINISTRY  OF  EVERYTHING', 2 * PX, .38, FONT + 'Besley-Bold.ttf', .27, (.045, .040, .035), 0, 0)); cornice(b, f, 2 * PX, 6.70, S, 1.4, .10)
    for sd in (0, 1): F = Frame((PX, 0, PZ + .05), (0, 0, -1)) if sd else Frame((-PX, 0, ZF), (0, 0, 1)); cornice(b, F, PZ + .05 - ZF, 6.70, S, 1.4, .0)
    hp = 1.30; e = PX + .15; m = 24; q = np.linspace(-PX, PX, m + 1); yt = lambda v: 6.70 + hp * (1 - np.abs(v) / PX); w3 = np.array([[(a, 6.70, 0), (d, 6.70, 0), (d, yt(d), 0), (a, yt(a), 0)] for a, d in zip(q[:-1], q[1:])]); b.add('stone', Frame((0, 0, PZ - .08))(w3), w3[..., :2] / 2, tr * .62)
    for t in range(17): x = (t - 8) * .30; h = (yt(x) - 6.70) * .78; b.lathe(Frame((0, 0, PZ - .06)), x, 0, [(.10, 6.72), (.11, 6.72 + h * .45), (.05, 6.72 + h * .66), (.075, 6.72 + h * .80), (.0, 6.72 + h)], 'stone', tr * .85, 8)   # everybody who was ever minister
    for sd in (-1, 1):
        a, d = A(sd * (PX + .28), 6.66, 0), A(0, 6.70 + hp + .10, 0); L = np.linalg.norm(d - a); u = (d - a) / L * (1 if sd < 0 else -1); o = a if sd < 0 else d; nn = np.cross(u, A(0, 0, -1)) * -1
        for r0, r1, z1 in ((-.02, .10, PZ + .12), (.10, .20, PZ + .26)): p = lambda s_, r_, z_: o + u * s_ + np.cross(A(0, 0, 1), u) * r_ + A(0, 0, z_); fs = [[p(0, r0, z1), p(L, r0, z1), p(L, r1, z1), p(0, r1, z1)], [p(0, r0, PZ - .1), p(L, r0, PZ - .1), p(L, r0, z1), p(0, r0, z1)]]; b.add('stone', np.array(fs), np.zeros((2, 4, 2)), [tr, tr * .7])
        v = (d - a) / L; k = A(0, 0, -1) if sd > 0 else A(0, 0, 1); b.seams((A(a[0], a[1] + .20, PZ + .25) if sd > 0 else A(a[0], a[1] + .20, ZF - .6)), k, v, PZ + .25 - ZF + .6, L, LEAD, w=.36)
    b.tube([(0, 7.9, PZ - .3), (0, 11.4, PZ - .3)], .026, 'plaster', (.5, .47, .4), 6); fx, fy = np.meshgrid(np.linspace(0, 1, 13), np.linspace(0, 1, 6)); fl = np.stack([.03 + fx * 1.35, 11.3 - fy * .78 - .12 * fx ** 1.5, PZ - .3 + .11 * np.sin(fx * 7.5 + fy) * fx], -1); G4 = np.stack([fl[1:, :-1], fl[1:, 1:], fl[:-1, 1:], fl[:-1, :-1]], 2); rc = np.where((np.abs(fy[:-1, :-1] - .4) < .15)[..., None, None], A(.52, .48, .38), A(.27, .035, .028)) * np.ones((1, 1, 4, 1)); b.add('plaster', G4, np.zeros(G4.shape[:-1] + (2,)), rc); b.add('plaster', G4[..., ::-1, :] - [0, 0, .004], np.zeros(G4.shape[:-1] + (2,)), rc * .8)
    for x in (-2.23, 2.23): yy, xx = np.meshgrid(np.linspace(0, 1, 14), np.linspace(0, 1, 6), indexing='ij'); p = np.stack([x + (xx - .5) * .62, 5.60 - yy * 3.1, PZ - .10 + .05 * np.sin(yy * 6 + x) * yy + .03 * np.sin(xx * 8)], -1); g4 = np.stack([p[1:, :-1], p[1:, 1:], p[:-1, 1:], p[:-1, :-1]], 2); b.add('plaster', g4, np.zeros(g4.shape[:-1] + (2,)), (.25, .032, .026))
    # the attic it stands on, and the tower
    TZ = -1.11; a0 = 1.95; za, zb = 1.25, -3.47
    for F, w in ((Frame((-a0, 0, za)), 2 * a0), (Frame((a0, 0, za), (0, 0, -1)), za - zb), (Frame((a0, 0, zb), (-1, 0, 0)), 2 * a0), (Frame((-a0, 0, zb), (0, 0, 1)), za - zb)): ho = [(w * (i + .5) / 4 - .20, H + 1.05, .40, .62) for i in range(4)]; b.ashlar(F, w, H + .3, H + 2.0, ho, c, h=.24, L=.5); [b.window(F, h, bars=(2, 2), deep=.11, sill=tr) for h in ho]; cornice(b, F, w, H + 2.28, S, 1.2, .14)
    leads(b, (-a0 - .1, a0 + .1, zb - .1, za + .1), [], H + 2.26, .30, LEAD); tw = 1.50; y0, yc, yb, yt_ = H + 2.2, 12.95, 16.35, 18.55
    for k, (o, u) in enumerate((((-tw, TZ + tw), (1, 0, 0)), ((tw, TZ + tw), (0, 0, -1)), ((tw, TZ - tw), (-1, 0, 0)), ((-tw, TZ - tw), (0, 0, 1)))):
        F = Frame((o[0], 0, o[1]), u); w = 2 * tw; ho = [(w / 2 - .19 + d, y0 + 1.0, .38, 1.5) for d in (-.62, 0, .62)]; b.ashlar(F, w, y0, yc, ho, c, h=.25, L=.6); [b.window(F, h, bars=(1, 5), deep=.11, sill=tr) for h in ho]; b.box(F, [(-.05, y0, 0), (w - .30, y0, 0)], [(.30, yc, .055), (w + .05, yc, .055)], 'stone', tr * .97); cornice(b, F, w, yc + .28, S, 1.0, .10); b.ashlar(F, w, yc + .28, yb, [], c, h=.25, L=.6, out=.030); b.box(F, [(-.05, yc + .28, 0), (w - .22, yc + .28, 0)], [(.22, yb, .060), (w + .05, yb, .060)], 'stone', tr)
        an = np.linspace(0, 2 * pi, 49); b.tube(F(np.stack([w / 2 + 1.27 * np.cos(an), 14.615 + 1.27 * np.sin(an), an * 0 + .045], -1)), .055, 'stone', tr * 1.03, 8, False); cornice(b, F, w, yb + .34, S, 1.7, .24)
        bw = 2.5; G = F.at((w - bw) / 2, 0, -(w - bw) / 2); ho = [(bw * (i + .5) / 3 - .27, yb + .75, .54, 1.25) for i in range(3)]; b.ashlar(G, bw, yb + .34, yt_, ho, tr * .95, h=.22, L=.4); [b.box(G, [(h[0], h[1] + j * .125, -.12) for j in range(10)], [(h[0] + h[2], h[1] + j * .125 + .05, -.02) for j in range(10)], 'wood', (.10, .085, .07), skip='') for h in ho]; cornice(b, G, bw, yt_ + .22, S, 1.1, .16); urn(b, *F(A(.10, yb + .34, -.10))[[0]], yb + .34, F(A(.10, 0, -.10))[2], tr, .85)
    b.box(F0, (-tw, yb + .2, TZ - tw), (tw, yb + .36, TZ + tw), 'lead', LEAD, skip='u'); cop = A(.155, .245, .205); pr = [(1.42, yt_ + .22), (1.36, yt_ + .34), (1.10, yt_ + .62), (.92, yt_ + 1.0), (.62, yt_ + 1.62), (.34, yt_ + 2.35), (.12, yt_ + 3.0), (.04, yt_ + 3.18)]; k = 8; P = np.array(pr); yy = np.linspace(P[0, 1], P[-1, 1], 26); rr = np.interp(yy, P[:, 1], P[:, 0]); an = np.linspace(0, 2 * pi, k + 1) + pi / 8; rg = np.stack([rr[:, None] * np.cos(an), np.broadcast_to(yy[:, None], (26, k + 1)), TZ - rr[:, None] * np.sin(an)], -1); g4 = np.stack([rg[:-1, :-1], rg[:-1, 1:], rg[1:, 1:], rg[1:, :-1]], 2); cv = cop * np.exp(.22 * noise(g4 * [2, .4, 2], .5, 3, 4))[..., None]; b.add('lead', g4, np.zeros(g4.shape[:-1] + (2,)), cv); [b.tube(rg[:, j], .030, 'lead', cop * .8, 6) for j in range(k)]
    b.lathe(F0, 0, TZ, [(.0, 21.68), (.10, 21.76), (.0, 21.86)], 'lead', (.42, .29, .09), 10); b.tube([(0, 21.8, TZ), (0, 22.0, TZ)], .014, 'lead', (.42, .29, .09), 5)
    # what keeps people off the pavement
    for F, w, gap in ((Frame((-7.16, 0, 7.10)), 14.32, (3.1, 11.2)), (Frame((7.16, 0, 7.10), (0, 0, -1)), 14.2, (0, 0)), (Frame((7.16, 0, -7.10), (-1, 0, 0)), 14.32, (6.6, 7.7)), (Frame((-7.16, 0, -7.10), (0, 0, 1)), 14.2, (0, 0))):
        x = np.arange(0, w, .105); x = x[~((x > gap[0]) & (x < gap[1]))]; b.box(F, np.c_[x, x * 0 + .05, x * 0 - .008], np.c_[x + .014, x * 0 + .60, x * 0 + .006], 'lead', (.018, .022, .020), skip='u')
        for a, d in ([(0, w)] if gap[1] == 0 else [(0, gap[0]), (gap[1], w)]): b.box(F, [(a, .14, -.012), (a, .50, -.012)], [(d, .165, .010), (d, .525, .010)], 'lead', (.018, .022, .020), skip=''); m = max(2, int((d - a) / 2.2) + 1); [b.box(F, [(v - .09, 0, -.09), (v - .12, .72, -.12)], [(v + .09, .72, .09), (v + .12, .78, .12)], 'stone', tr * .85, skip='u') for v in np.linspace(a + .1, d - .1, m)]
    return b
def more():
    for i, S in enumerate(HOUSES):
        if want(f'r_{i}'): ruin(i, S).bake().save(f'{OUT}/r_{i}.glb')
    for k in range(4):
        if want(f'y_{k}'): court(k).bake().save(f'{OUT}/y_{k}.glb')
if want('b_ministry') and __name__ == '__main__': ministry().bake(1.6).save(f'{OUT}/b_ministry.glb')
if __name__ == '__main__':
    import time
    for i, S in enumerate(HOUSES):
        if want(f'h_{i}'): t = time.time(); b = house(i, S).bake(); b.save(f'{OUT}/h_{i}.glb'); print(f'   {time.time() - t:.0f} s', flush=True)
    more()
