# /// script
# dependencies = ["numpy","scipy","pillow","embreex"]
# ///
# thrale.py OUTDIR [name ...] : what belongs to Thrale & Co. (book, ch13): the goods g_rags g_filler g_sacks g_wipes g_loaves g_crate, and the houses on the island b_t_shed b_t_loft b_t_pit b_t_rags b_t_bake b_t_fill b_t_house, and the two quays b_t_quay. Most are the town's own houses (made.py) with other words painted on; the rag room and his house are new
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); ARGV = sys.argv; sys.argv = ['x', ARGV[1], 'none']; from made import *; import goods as Gd
OUT, ONLY = ARGV[1], ARGV[2:]; SAY = {}; _words = Bag.words
def words(s, text, W, H, font, size, col, x0, y0, k=200, soft=2.0): return _words(s, SAY.get(text, text), W, H, font, size, col, x0, y0, k, soft)
Bag.words = words
def says(f, **kw): SAY.clear(); SAY.update({k.replace('__', '/').replace('_', ' '): v for k, v in kw.items()}); b = f(); SAY.clear(); return b
CLOTH = [(.27, .24, .19), (.11, .15, .24), (.30, .10, .07), (.12, .18, .12), (.36, .33, .27), (.07, .08, .11), (.32, .21, .09), (.20, .11, .16), (.15, .13, .11)]   # what has been worn by everybody
def rag_bale(b, x, y, z, w=.30, h=.36, d=.42):   # pressed flat and tied twice; no two layers are of the same coat
    R = b.R; m = 7; F = F0.at(x, y, z, R.normal() * .04)
    for i in range(m):
        c = A(*CLOTH[R.integers(len(CLOTH))]) * R.uniform(.8, 1.25); j = R.uniform(-.022, .022, 4); b.box(F, (-w + j[0], h * i / m, -d + j[1]), (w + j[2], h * (i + 1) / m + .012, d + j[3]), 'plaster', c, skip='', vary=.05)
        if R.random() < .7: s = R.choice([-1, 1]); q = R.uniform(-.7, .5) * d; b.box(F, (s * w - .03, h * i / m - .05, q), (s * w + .03, h * i / m + .05, q + .13), 'plaster', c * 1.1, skip='')   # a sleeve hangs out
    for q in (-.45, .45): b.box(F, (-w - .026, -.004, q * d * 1.1 - .016), (w + .026, h + .026, q * d * 1.1 + .016), 'plaster', (.42, .33, .19), skip='')
def rags(): b = Bag(611); rag_bale(b, 0, 0, 0); rag_bale(b, .02, .39, -.03, .25, .22, .33); return b.bake(.5)
def filler():   # sacks of chalk: white with it
    b = Bag(612); c = (.62, .61, .57); Gd.lying(b, -.178, .165, -.02, .05, col=c); Gd.lying(b, .180, .165, .02, pi - .04, col=c); Gd.lying(b, .0, .425, .0, .55, .60, .152, c); return b.bake(.5)
def flour():   # brown sacks, so that nobody takes the white ones for them
    b = Bag(616); c = (.40, .275, .145); Gd.lying(b, -.178, .165, -.02, .05, col=c); Gd.lying(b, .180, .165, .02, pi - .04, col=c); Gd.lying(b, .0, .425, .0, .55, .60, .152, c); return b.bake(.5)
def shells():   # six in a frame, a blue band round each
    b = Bag(617); b.box(F0, [(-.33, 0, -.46), (-.33, .22, -.46), (-.33, .22, .42)], [(.33, .05, .46), (.33, .27, -.42), (.33, .27, .46)], 'wood', (.24, .18, .11), skip='', vary=.1); b.box(F0, [(-.33, 0, -.46), (.29, 0, -.46), (-.33, 0, .42), (.29, 0, .42)], [(-.29, .30, -.42), (.33, .30, -.42), (-.29, .30, .46), (.33, .30, .46)], 'wood', (.22, .165, .10), skip='')
    for x in (-.17, .17):
        for z in (-.28, 0., .28): k = b.R.uniform(.9, 1.08); b.lathe(F0, x, z, [(.118, .05), (.118, .40)], 'lead', A(.47, .31, .10) * k, 14); b.lathe(F0, x, z, [(.112, .40), (.112, .47)], 'lead', (.045, .10, .24), 14); b.lathe(F0, x, z, [(.112, .47), (.100, .56), (.066, .68), (.022, .765), (0, .775)], 'lead', A(.135, .14, .125) * k, 14)
    return b.bake(.5)
def wipes():   # wiping rags: cut square, washed, a hundred to the bundle
    b = Bag(613); R = b.R
    for x, z in ((-.185, -.25), (.185, -.25), (-.185, .25), (.185, .25)):
        F = F0.at(x, 0, z, R.normal() * .06); c = A(.56, .53, .45) * R.uniform(.9, 1.1)
        for i in range(8): j = R.uniform(-.010, .010, 2); b.box(F, (-.155 + j[0], .052 * i, -.205 + j[1]), (.155 + j[0], .052 * i + .044, .205 + j[1]), 'plaster', c * R.uniform(.82, 1.10) * (A(.80, .90, 1.06) if i in (2, 5) else 1), skip='')
        b.box(F, [(-.162, -.002, -.012), (-.012, -.002, -.212)], [(.162, .43, .012), (.012, .43, .212)], 'plaster', (.36, .10, .07), skip='')
    return b.bake(.5)
def loaves():   # three out of one sack: the same tray, and what lies on it is paler
    keep = Gd.loaf; Gd.loaf = lambda b, x, y, z, turn=0., L=.31, r=.068: pale(b, x, y, z, turn, L, r); b = Gd.bread(); Gd.loaf = keep; return b
def pale(b, x, y, z, turn, L, r):
    R = b.R; t = np.linspace(-1, 1, 8); d = A(np.cos(turn), 0, -np.sin(turn)); P = A(x, y, z) + d * (t * L / 2)[:, None]; rr = r * 1.02 * np.sqrt(np.clip(1 - (np.abs(t) * .985) ** 3.4, .02, 1)); b.tube(P, rr, 'plaster', A(.44, .335, .205) * R.uniform(.9, 1.08), 9, False)
def rag_room():   # 3x2: a long room, windows on both sides, and what they cut hung out to dry
    b = Bag(614); R = b.R; ground(b, 5.42, 3.58, (.185, .165, .135), 'stone', bump=.006, amp=.2); x0, x1, z0, z1 = -5.1, 2.7, -3.2, .5; W, D = x1 - x0, z1 - z0; H = 2.5; fr = [(x + 1.7, .75, .72, 1.25) for x, *_ in row(W - 1.7, 6, 0, 0, .72)]
    hall(b, x0, x1, z0, z1, H, 1.35, 'red', (.255, .118, .078), holes=([(.35, 0., 1.05, 1.75)] + fr, row(D, 3, .75, 1.25, .66), row(W, 8, .75, 1.25, .72), row(D, 3, .75, 1.25, .66)), bars=(3, 4), roof=dict(col=SL), frame=(.40, .38, .31), paint=(b.words('THRALE & Co.  RAGS', W, .56, FONT + 'Besley-Bold.ttf', .44, (.60, .56, .45), 0, 1.99), None, None, None), cell=.09, wear=.35); F = Frame((x0, 0, z1)); doors(b, F, .35, 1.05, 1.72, (.10, .15, .17)); T.lantern(b, -1.2, H + 1.08, (z0 + z1) / 2, .55, 4.2, 'x'); stack(b, 2.035, -2.55, .5, 0, 5.6, (.24, .102, .066))
    for k, (z, y) in enumerate(((1.35, 1.25), (2.25, 1.25), (3.1, 1.2))):   # three lines of them
        b.tube([(-1.6, 0, z), (-1.6, y + .12, z)], .035, 'wood', (.20, .15, .10), 6); b.tube([(5.1, 0, z), (5.1, y + .12, z)], .035, 'wood', (.20, .15, .10), 6); b.tube([(-1.6 + 6.7 * i / 8, y + .06 - .07 * np.sin(pi * i / 8), z) for i in range(9)], .010, 'plaster', (.45, .40, .30), 4, False)
        x = -1.45
        while x < 4.75: w = R.uniform(.26, .42); cloth(b, x, y + .05 - .07 * np.sin(pi * (x + 1.6) / 6.7), z, w, R.uniform(.45, .72), A(*CLOTH[R.integers(len(CLOTH))]) * R.uniform(1.1, 1.7)); x += w + R.uniform(.03, .10)
    for i, (x, z) in enumerate(((3.45, -2.6), (4.35, -2.55), (3.5, -1.5), (4.4, -1.45), (3.95, -2.05), (-4.5, 1.6), (-3.7, 1.7), (-4.1, 2.6))): rag_bale(b, x, .03 if i != 4 else .42, z, .34, .38, .44)
    T.wagon(b, -2.7, 2.7, 1.4, (.24, .185, .12)); return b
def his_house():   # 5x2: long and low, the blinds down on the river side, and one of its rooms is only a bed
    b = Bag(615); R = b.R; ground(b, 9.12, 3.58, (.135, .150, .075), 'soil', bump=.012); x0, x1, z0, z1 = -8.2, 8.2, -2.6, 1.0; W, D = x1 - x0, z1 - z0; H = 2.5; n = 11; ws = [(x, .62, .74, 1.30) for x, *_ in row(W, n, 0, 0, .74)]; door = ws.pop(2); fr = ws + [(door[0] - .1, 0., .92, 1.95)]
    hall(b, x0, x1, z0, z1, H, 1.25, 'plaster', (.50, .46, .37), holes=(fr, row(D, 2, .62, 1.3, .74), row(W, n, .62, 1.3, .74), row(D, 2, .62, 1.3, .74)), bars=(2, 3), roof=dict(col=SL), frame=(.52, .50, .43), cell=.12, wear=.6); F = Frame((x0, 0, z1)); doors(b, F, door[0] - .1, .92, 1.92, (.10, .045, .04))
    b.box(F, [(w[0] + .03, w[1] + .16, -.052) for w in ws], [(w[0] + w[2] - .03, w[1] + w[3] - .03, -.030) for w in ws], 'plaster', (.52, .47, .33), skip='', vary=.05)   # the blinds
    b.box(F, (door[0] - .45, 0, 0), (door[0] + 1.17, .14, .55), 'stone', ST, skip=''); b.gutter((x0, H - .04, z1 + .16), (x1, H - .04, z1 + .16), (.33, .98))
    for x in (-5.6, 0., 5.6): b.chimney(F0, x, (z0 + z1) / 2, H + .7, H + 2.1, .85, .40, 3, 'red', (.23, .10, .066))
    fence(b, -8.9, 3.3, -4.9, 3.3); fence(b, -3.4, 3.3, 8.9, 3.3); [T.tree(b, x, z, h, r, c, k) for k, (x, z, h, r, c) in enumerate(((-7.6, 2.4, 1.7, .55, (.075, .10, .034)), (4.6, 2.35, 1.9, .62, (.08, .105, .036)), (7.7, 2.3, 1.5, .5, (.07, .095, .032))))]; T.wagon(b, .8, 2.3, .4, (.20, .05, .04)); return b
def quay():
    return says(harbour, IMPORTS='THRALE', EXPORTS='& Co.')
def sheds(): SAY.clear(); SAY.update({'DEPOT': 'RAGS', 'No. 541': 'RAGS'}); b = depot(); SAY.clear(); return b
def bake_house(): SAY.clear(); SAY.update({'BREAD': 'BAKERY', 'BREAD/TOMORROW': 'BREAD'}); b = bakery(); SAY.clear(); return b
MADE = dict(g_rags=rags, g_filler=filler, g_sacks=flour, g_wipes=wipes, g_crate=shells, g_loaves=loaves, b_t_shed=sheds, b_t_loft=lambda: says(mill, MARROW_MILL='FLOUR'), b_t_bake=bake_house, b_t_fill=lambda: says(arsenal, SHELL_SHOP='FILLING ROOM'), b_t_quay=quay, b_t_rags=rag_room, b_t_house=his_house)
if __name__ == '__main__':
    for n, f in MADE.items():
        if not ONLY or n in ONLY: b = f(); b = b if n.startswith('g_') else b.bake(1.0); b.save(f'{OUT}/{n}.glb')
