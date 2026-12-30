# /// script
# dependencies = ["numpy","scipy","pillow","embreex"]
# ///
# goods.py OUTDIR [name ...] : what rides on the belts, of the town's own surfaces (kit.py), in the room the old shapes took (land.json, g_*: 0.74 wide, 1.0 along the belt, its foot at nought): g_bread a tray of loaves, g_flour tied sacks, g_grain sheaves. Before, a white egg and a yellow lemon as big as a cart (12-28, the film of 9:10 PM)
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from kit import *
OUT = sys.argv[1]; ONLY = sys.argv[2:]; os.makedirs(OUT, exist_ok=True); F0 = Frame((0, 0, 0)); WOOD = (.26, .19, .115)
def loaf(b, x, y, z, turn=0., L=.31, r=.068):
    R = b.R; t = np.linspace(-1, 1, 10); d = A(np.cos(turn), 0, -np.sin(turn)); P = A(x, y, z) + d * (t * L / 2)[:, None] + UP * (.010 * (1 - t ** 2))[:, None]; rr = r * np.sqrt(np.clip(1 - (np.abs(t) * .985) ** 2.6, .02, 1)); k = R.uniform(.82, 1.18); crust = A(.215, .088, .030) * k; cut = A(.40, .235, .105) * k
    b.tube(P, rr, 'plaster', np.array([cut if i in (3, 5, 7) else crust for i in range(10)]), 9, False)
def bread():
    b = Bag(601); R = b.R; x, z, h = .365, .50, .20
    b.box(F0, [(-x + .001, .035, -z + 2 * z * i / 6 + .004) for i in range(6)], [(x - .001, .06, -z + 2 * z * (i + 1) / 6 - .004) for i in range(6)], 'wood', WOOD, skip='', vary=.18)
    for y in (.0, .115): b.box(F0, [(-x, y + .03, -z), (-x, y + .03, z - .025), (-x, y + .03, -z), (x - .025, y + .03, -z)], [(x, y + .12, -z + .025), (x, y + .12, z), (-x + .025, y + .12, z), (x, y + .12, z)], 'wood', WOOD, skip='', vary=.16)
    b.box(F0, [(-x + .01, 0, -z + .03), (x - .06, 0, -z + .03)], [(-x + .06, .035, z - .03), (x - .01, .035, z - .03)], 'wood', A(WOOD) * .7, skip='')
    for i in range(6):
        for s in (-1, 1): loaf(b, s * .165, .135, -.395 + i * .158 + R.normal() * .006, R.normal() * .07)
    for i in range(5):
        for s in (-1, 1): loaf(b, s * .160 + R.normal() * .012, .245, -.316 + i * .158 + R.normal() * .008, R.normal() * .11)
    for i in range(3): loaf(b, R.normal() * .03, .350, -.17 + i * .17, R.normal() * .18, .33, .072)
    return b.bake(.5)
def lying(b, x, y, z, turn, L=.62, r=.158, col=(.47, .405, .295)):   # a full sack on its side, its neck tied
    t = np.array([-1.005, -1., -.97, -.86, -.62, -.25, .15, .5, .74, .86, .92, 1.02, 1.10, 1.08]); q = np.array([.02, .30, .62, .86, 1., 1.03, 1.02, .95, .72, .34, .24, .40, .46, .02]); d = A(np.sin(turn), 0, np.cos(turn)); sag = -.020 * np.cos(t * 1.4)
    n = 14; P = A(x, y, z) + d * (t * L / 2)[:, None] + UP * sag[:, None]; c = np.array([np.asarray(col) * (.62 if .88 < v < .95 else 1.) * b.R.uniform(.94, 1.05) for v in t]); b.tube(P, q * r, 'plaster', c, n, False)
def flour():
    b = Bag(602); lying(b, -.178, .165, -.02, .05); lying(b, .180, .165, .02, pi - .04); lying(b, .0, .425, .0, .55, .60, .152); return b.bake(.5)
def sheaf(b, x, z, lean=(0., 0.), H=.78, n=84):
    R = b.R; a = R.uniform(0, 2 * pi, n); q = np.sqrt(R.uniform(0, 1, n)); u, v = np.cos(a) * q, np.sin(a) * q; c = A(.60, .405, .130) * np.exp(.22 * R.normal(size=(n, 1))); hh = H * R.uniform(.88, 1.05, n)
    for y0, y1, r0, r1, w, k in ((0., .40, .150, .078, .011, .80), (.40, .74, .078, .150, .011, 1.), (.70, 1., .143, .205, .021, 1.25)):   # the stalks spread at the foot, are tied, and spread again; the ears are thicker
        for t in (0., pi / 2):
            dx, dz = np.cos(a + t) * w, np.sin(a + t) * w; p = lambda s, y, r: np.stack([x + u * r + lean[0] * y + s * dx, y * hh, z + v * r + lean[1] * y + s * dz], -1); b.add('plaster', np.stack([p(-1, y0, r0), p(1, y0, r0), p(1, y1, r1), p(-1, y1, r1)], 1), 0, c * k, np.repeat((lambda m: m / np.linalg.norm(m, axis=1, keepdims=True))(np.stack([u, u * 0 + .75, v], -1))[:, None], 4, 1))   # lit as the sheaf is, not each straw by itself
    y = .40 * H; b.lathe(F0, x + lean[0] * .40, z + lean[1] * .40, [(.086, y - .035), (.098, y), (.086, y + .035)], 'plaster', (.36, .235, .085), 10); b.lathe(F0, x, z, [(.128, 0.), (.072, y), (.120, H * .78), (.02, H * .84)], 'plaster', (.42, .285, .095), 9)   # its heart, or one sees through it
def grain():
    b = Bag(603); [sheaf(b, *p) for p in ((-.155, -.29, (.05, .10)), (.165, -.26, (-.05, .09)), (-.165, .27, (.05, -.09)), (.150, .29, (-.05, -.10)), (.0, .0, (.02, .0)))]; return b.bake(.5)
if __name__ == '__main__':
    for n in ('bread', 'flour', 'grain'):
        if not ONLY or 'g_' + n in ONLY: globals()[n]().save(f'{OUT}/g_{n}.glb')
