// pair.hlsl : shot 17. One lamp, a line down the middle; left his side, right hers. Two officers, black against the light, do the same thing, the right one mirrored and half a second later. x -1..1, y -.5625...5625
struct FPair {
	float T, S, Px; // the air's time, the shot's, a dot's width
	float h1(float p) { return frac(sin(p * 127.1) * 43758.5453); }
	float h2(float a, float b) { return frac(sin(a * 127.1 + b * 311.7) * 43758.5453); }
	float n1(float x) { float i = floor(x), f = x - i; f = f * f * (3 - 2 * f); return lerp(h1(i), h1(i + 1), f); }
	float n2(float x, float y) { float i = floor(x), j = floor(y), f = x - i, g = y - j; f = f * f * (3 - 2 * f); g = g * g * (3 - 2 * g); return lerp(lerp(h2(i, j), h2(i + 1, j), f), lerp(h2(i, j + 1), h2(i + 1, j + 1), f), g); }
	float fbm(float x, float y) { float a = .5, s = 0; for (int k = 0; k < 4; k++) { s += a * n2(x, y); float t = x * 1.62 - y * 1.17; y = x * 1.17 + y * 1.62 + 7.3; x = t + 3.1; a *= .5; } return s; }
	float st(float a, float b, float x) { float t = saturate((x - a) / (b - a)); return t * t * (3 - 2 * t); }
	float smin(float a, float b, float k) { float h = saturate(.5 + .5 * (b - a) / k); return lerp(b, a, h) - k * h * (1 - h); }
	float ell(float x, float y, float a, float b) { float k = sqrt(x * x / (a * a) + y * y / (b * b)); return (k - 1) * min(a, b); }
	float bx(float x, float y, float w, float h, float r) { float u = abs(x) - w + r, v = abs(y) - h + r; float p = max(u, 0.0), q = max(v, 0.0); return sqrt(p * p + q * q) + min(max(u, v), 0.0) - r; }
	float cap(float x, float y, float x0, float y0, float x1, float y1, float r0, float r1) { float ux = x1 - x0, uy = y1 - y0, h = saturate(((x - x0) * ux + (y - y0) * uy) / (ux * ux + uy * uy + .000001)); float px = x - x0 - ux * h, py = y - y0 - uy * h; return sqrt(px * px + py * py) - lerp(r0, r1, h); }
	// where the hands are at t: near one (crank, then the map), far one (the receiver)
	void hands(float t, out_float ax, out_float ay, out_float bx_, out_float by, out_float turn, out_float bow, out_float cr)
	{
		cr = 6.2832 * 3.0 * st(.55, 2.05, t); float up = st(2.15, 2.85, t), dn = st(4.35, 5.15, t);
		float cx = -.392 + .026 * cos(cr), cy = -.165 + .030 * sin(cr); float mx = -.355 + .055 * st(5.5, 6.2, t), my = -.300; float re = st(.05, .5, t); cx = lerp(-.45, cx, re); cy = lerp(-.235, cy, re);
		ax = lerp(cx, mx, dn); ay = lerp(cy, my, dn) + .055 * sin(3.14159 * dn); bx_ = lerp(-.300, -.545, up); by = lerp(-.092, .100, up) + .03 * sin(3.14159 * up);
		bow = .16 * (1 - st(2.2, 3.0, t)) + .07 * st(3.6, 3.75, t) * (1 - st(3.95, 4.15, t)) + .20 * dn * (1 - st(6.25, 6.7, t)); turn = st(6.45, 7.25, t);
	}
	float arm(float x, float y, float sx, float sy, float hx, float hy, float l, float r0, float r1) // shoulder, elbow, wrist
	{
		float dx = hx - sx, dy = hy - sy, d = min(sqrt(dx * dx + dy * dy), 1.98 * l), q = sqrt(max(0.0, l * l - d * d * .25)), ex = (sx + hx) * .5 + dy / d * q, ey = (sy + hy) * .5 - dx / d * q; return smin(cap(x, y, sx, sy, ex, ey, r0, (r0 + r1) * .52), cap(x, y, ex, ey, hx, hy, (r0 + r1) * .50, r1), .010);
	}
	float man(float x, float y, float t, float side)
	{
		float ax, ay, bx_, by, turn, bow, cr; hands(t, ax, ay, bx_, by, turn, bow, cr); float br = .0025 * sin(T * 1.7 + side * 2);
		// the head: bows, and turns: what stands out before the face goes to the other side
		float px = -.612, py = .035 + br, rx = x - px, ry = y - py, cs = cos(bow), sn = sin(bow), u = rx * cs - ry * sn, v = ry * cs + rx * sn; float c = cos(3.14159 * turn), w = u * (c < 0 ? -1.0 : 1.0), k = max(abs(c), .10);
		float d = ell(u + .006 * c, v - .115, .070 + .008 * abs(c), .086); d = smin(d, cap(w, v, .010 * k, .075, .038 * k, .050, .040, .024), .022); // skull, jaw
		d = smin(d, cap(w, v, .040 * k, .130, .043 * k, .062, .030, .025), .010); d = smin(d, cap(w, v, .052 * k, .118, .080 * k, .094, .0150, .0100), .016); d = smin(d, cap(w, v, .066 * k, .070, .064 * k, .061, .0090, .0085), .008); d = smin(d, ell(w - .054 * k, v - .036, .020, .016), .012); // nose, mouth, chin
		if (side < .5) { d = min(d, smin(cap(w, v, -.066, .168, .064, .172, .020, .020), ell(w - .002, v - .200, .098, .030), .012)); d = smin(d, cap(w, v, .040 * k, .160, .110 * k, .143, .0130, .0040), .006); } // his: a wide field cap with its peak
		else { d = min(d, smin(cap(w, v, -.062, .166, .062, .170, .022, .021), bx(w + .004, v - .200, .064, .032, .012), .010)); d = smin(d, cap(w, v, .040 * k, .160, .100 * k, .147, .0125, .0040), .006); } // hers: a tall stiff one
		// neck, collar, tunic, epaulette
		d = smin(d, cap(x, y, -.626, .075, -.640, -.010, .036, .046), .012); d = smin(d, cap(x, y, -.600, .012 + br, -.672, .018 + br, .024, .028), .008); float b = smin(cap(x, y, -.648, -.075 + br, -.690, -.36, .098, .128), cap(x, y, -.600, -.100 + br, -.610, -.36, .080, .100), .03); d = smin(d, b, .020); d = min(d, cap(x, y, -.690, -.004 + br, -.612, -.012 + br, .012, .010));
		// far arm with the receiver
		d = smin(d, arm(x, y, -.600, -.070 + br, bx_, by, .150, .044, .024), .010); d = min(d, ell(x - bx_ - .004, y - by - .004, .025, .021)); float up = st(2.15, 2.85, t), ra = lerp(0.0, 2.48, up), ca = cos(ra), sa = sin(ra), hx = x - bx_, hy = y - by, p = hx * ca + hy * sa, q = hy * ca - hx * sa; float rc = cap(p, q, -.078, .0, .078, .0, .0080, .0080); rc = min(rc, bx(p + .078, q - .010, .017, .015, .006)); rc = min(rc, bx(p - .078, q - .010, .017, .015, .006)); d = min(d, rc);
		// near arm: hand, and one finger out once it is over the map
		d = smin(d, arm(x, y, -.662, -.070 + br, ax - .030, ay + .022, .172, .052, .027), .008); d = smin(d, cap(x, y, ax - .030, ay + .022, ax - .012, ay + .014, .022, .017), .006); float dn = st(4.6, 5.1, t); d = smin(d, cap(x, y, ax - .010, ay + .010, ax + .020 * dn, ay - .004 * dn, .009, .0052), .004); return d;
	}
	float phone(float x, float y, float t) { float ax, ay, bx_, by, turn, bow, cr; hands(t, ax, ay, bx_, by, turn, bow, cr); float d = bx(x + .300, y + .180, .068, .070, .008); d = min(d, cap(x, y, -.345, -.106, -.345, -.096, .005, .007)); d = min(d, cap(x, y, -.255, -.106, -.255, -.096, .005, .007)); d = min(d, cap(x, y, -.368, -.165, -.392, -.165, .005, .005)); float kx = -.392 + .026 * cos(cr), ky = -.165 + .030 * sin(cr); d = min(d, cap(x, y, -.392, -.165, kx, ky, .0045, .0045)); d = min(d, cap(x, y, kx - .010, ky, kx + .004, ky, .0075, .0075)); // the cord to the receiver
		float ex = bx_ + .034, ey = by - .040, h = saturate((x + .245) / (ex + .245 + .0001)); return d; }
	float cord(float x, float y, float t) { float ax, ay, bx_, by, turn, bow, cr; hands(t, ax, ay, bx_, by, turn, bow, cr); float up_ = st(2.15, 2.85, t); float d = 1, x0 = -.262, y0 = -.112, x1 = bx_ - .082 * cos(2.48 * up_), y1 = by - .082 * sin(2.48 * up_), lx = x0, ly = y0; for (int i = 1; i <= 9; i++) { float h = i / 9.0, qx = lerp(x0, x1, h), qy = lerp(y0, y1, h) - .085 * 4 * h * (1 - h) * st(2.0, 2.9, t); d = min(d, cap(x, y, lx, ly, qx, qy, .0022, .0022)); lx = qx; ly = qy; } return d; }
	float3 wall(float x, float y, float side)
	{
		float w; if (side < .5) { float b = y * 7.5 + .3; w = .70 + .5 * fbm(x * 2.2 + floor(b) * 5.1, y * 38); w *= .35 + .65 * st(.0, .05, frac(b)) * st(1.0, .95, frac(b)); w *= 1 - .75 * (1 - st(.030, .036, abs(x + .885))); } // a dugout: boards, a post
		else { w = .85 + .25 * fbm(x * 5, y * 5); float s = abs(frac(x * 9.0) - .5); w *= .90 + .10 * st(.10, .16, s); w *= 1 - .35 * (1 - st(.0, .006, abs(y + .06))); float f = bx(x + .30, y - .27, .090, .110, .004); w = f < 0 ? (f > -.014 ? .16 : .34 + .3 * fbm(x * 14, y * 14)) : w; } // a room: papered, a picture on it
		return float3(1, .50, .19) * w;
	}
	float3 see(float x0, float y0)
	{
		float z = 1 - .035 * S / 8, x = x0 * z, y = (y0 + .02) * z - .02, side = x > 0 ? 1.0 : 0.0, t = S - .5 * side, X = -abs(x); float fl = 1 + .05 * (n1(T * 2.1) - .5) + .03 * (n1(T * 7.3) - .5); float ly = -.045, r = sqrt(X * X + (y - ly) * (y - ly)); float lit = fl * (.030 / (r * r + .055) * exp(-r * 1.05)); float e = Px * .9, d, k;
		float3 c = wall(X, y, side) * (lit * .62); c = c * (1 - .55 * st(-.62, -1.0, X)); { float sm = fbm(X * 3 + T * .05 * (side - .5), y * 3 - T * .06); c = c * (.80 + .4 * sm); }
		// his shadow, large and soft, on the wall behind him
		{ float sx = X * .80 + .02, sy = (y - ly) * .80 + ly - .004; d = man(sx, sy, t, side); c = c * lerp(.42, 1.0, st(-.012, .050, d)); }
		// the table, the map on it
		if (y < -.250) { float f = st(-.250, -.375, y); float3 top = float3(1, .42, .15) * (lit * .16 * (.6 + .6 * fbm(X * 3, y * 60))); float sk = X + (y + .25) * .55, mu = (sk + .52) / .36, mv = (y + .262) / -.092; if (mu > 0 && mu < 1 && mv > 0 && mv < 1)
			{ float g = max(1 - st(.0, .035, abs(frac(mu * 8 + .5) - .5)), 1 - st(.0, .06, abs(frac(mv * 8 + .5) - .5))); float rv = 1 - st(.030, .055, abs(mv - .5 - .10 * sin(mu * 7 + 1) - .04 * sin(mu * 17))); top = float3(1, .66, .36) * (lit * .92 * (.90 + .15 * fbm(mu * 9, mv * 5)) * (1 - .40 * g) * (1 - .72 * rv)); }
			d = man(X - .012, y + .030, t, side); top = top * lerp(.18, 1.0, st(-.004, .022, d)); c = lerp(top, float3(.0006, .0005, .0005) + float3(1, .42, .15) * (lit * .018), st(-.372, -.376, y)); }
		// the telephone, the cord, the man: black, with the lamp on the side that is turned to it
		float qx = -X, qy = ly - y, ql = 1 / (r + .001); qx *= ql; qy *= ql; float3 rimc = float3(1, .44, .15);
		d = phone(X, y, t); k = 1 - st(-e, e, d); if (k > 0) { float g0 = phone(X + .001, y, t) - phone(X - .001, y, t), g1 = phone(X, y + .001, t) - phone(X, y - .001, t), gl = 1 / (sqrt(g0 * g0 + g1 * g1) + .00001), rim = st(-.012, .0, d); c = lerp(c, float3(.0008, .0006, .0006) + rimc * (lit * .75 * rim * rim * saturate((g0 * qx + g1 * qy) * gl)), k); }
		d = cord(X, y, t); c = lerp(c, float3(.0012, .0009, .0008), 1 - st(-e, e, d));
		d = man(X, y, t, side); k = 1 - st(-e * 1.3, e * 1.3, d); if (k > 0) { float g0 = man(X + .0015, y, t, side) - man(X - .0015, y, t, side), g1 = man(X, y + .0015, t, side) - man(X, y - .0015, t, side), gl = 1 / (sqrt(g0 * g0 + g1 * g1) + .00001), rim = st(-.015, .0, d), wv = .75 + .5 * n2(X * 420, y * 420); c = lerp(c, float3(.0007, .0006, .0007) + rimc * (lit * wv * (.90 * rim * rim * saturate((g0 * qx + g1 * qy) * gl) + .006)), k); }
		// the line between the two, and before it the one lamp
		k = 1 - st(.0030, .0030 + Px, abs(x)); c = lerp(c, float3(0, 0, 0), k); float lx = abs(x), fy = y + .055;
		d = min(bx(lx, y + .222, .070, .020, .010), min(cap(lx, y, 0, -.205, 0, -.150, .030, .020), min(ell(lx, y + .150, .050, .030), bx(lx, y + .117, .024, .008, .003)))); k = 1 - st(-e, e, d); { float hi = exp(-(lx - .022) * (lx - .022) * 5000) * st(-.012, -.002, d); c = lerp(c, float3(.0030, .0018, .0010) + float3(1, .55, .20) * (.060 * fl * hi + .05 * st(-.140, -.108, y)), k); } // foot, bowl, collar
		float gw = .030 + .012 * exp(-(y + .065) * (y + .065) * 900) - .006 * st(-.02, .06, y); if (y > -.110 && y < .105) { float in_ = 1 - st(gw - e, gw + e, lx); c = c + float3(1, .52, .20) * (fl * in_ * (.05 + .20 * st(gw * .80, gw, lx))); } // the glass
		float fh = .062 * fl, fv = (y + .104) / fh; if (fv > 0 && fv < 1) { float W = .0165 * sqrt(max(0.0, sin(3.14159 * pow(fv, .60)))) * (1 - .35 * fv); float o = 1 - st(W * .55, W * 1.1 + .0008, lx + .0012 * sin(T * 8 + fv * 4)); c = c + (float3(1, .56, .18) * 1.1 + float3(1, .82, .46) * (2.6 * (1 - st(W * .1, W * .75, lx)))) * o; }
		float gd = sqrt(x * x + (y + .070) * (y + .070)); return c + float3(1, .46, .15) * (fl * (.085 * exp(-gd / .045) + .020 * exp(-gd / .16)));
	}
};
