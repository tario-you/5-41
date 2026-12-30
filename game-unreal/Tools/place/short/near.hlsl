// near.hlsl : what is close to the eye in the night shots: the trench's edge, his back, his hand with a match. All dark shapes, a little out of focus. ax, ay: the direction as slopes, so 1 is as far aside as away
struct FNear {
	float T, S, Px, Blaze, Man, Match, Hx, Hy, Flick; // the air's time; the shot's; a dot's width; the shell's light; is he there (0..1); how high the match burns; where its head is; its flicker
	float h1(float p) { return frac(sin(p * 127.1) * 43758.5453); }
	float n1(float x) { float i = floor(x), f = x - i; f = f * f * (3 - 2 * f); return lerp(h1(i), h1(i + 1), f); }
	float h2(float a, float b) { return frac(sin(a * 127.1 + b * 311.7) * 43758.5453); }
	float n2(float x, float y) { float i = floor(x), j = floor(y), f = x - i, g = y - j; f = f * f * (3 - 2 * f); g = g * g * (3 - 2 * g); return lerp(lerp(h2(i, j), h2(i + 1, j), f), lerp(h2(i, j + 1), h2(i + 1, j + 1), f), g); }
	float st(float a, float b, float x) { float t = saturate((x - a) / (b - a)); return t * t * (3 - 2 * t); }
	float smin(float a, float b, float k) { float h = saturate(.5 + .5 * (b - a) / k); return lerp(b, a, h) - k * h * (1 - h); }
	float ell(float x, float y, float a, float b) { float k = sqrt(x * x / (a * a) + y * y / (b * b)); return (k - 1) * min(a, b); }
	float cap(float x, float y, float x0, float y0, float x1, float y1, float r0, float r1) { float ux = x1 - x0, uy = y1 - y0, h = saturate(((x - x0) * ux + (y - y0) * uy) / (ux * ux + uy * uy)); float px = x - x0 - ux * h, py = y - y0 - uy * h; return sqrt(px * px + py * py) - lerp(r0, r1, h); }
	float bags(float x, float y) // how far outside them; two rows
	{
		float d = 1; for (int r = 0; r < 2; r++) for (int i = -1; i < 2; i++) { float w = .118, q = floor(x / w + r * .5) + i, j = h1(q * 3.1 + r * 17), cx = (q + .5 - r * .5) * w + .012 * (j - .5), cy = -.2010 + (1 - r) * .0300 + .006 * (h1(q * 5.7 + r * 9) - .5); if (r == 0 && (h1(q * 2.3 + 4) > .80)) continue; float a = .10 * (j - .5), u = (x - cx) * cos(a) + (y - cy) * sin(a), v = (y - cy) * cos(a) - (x - cx) * sin(a); u = abs(u) / .0610; v = abs(v) / (.0205 * (1 - .22 * u * u * u)); float k = pow(pow(u, 3.4) + pow(v, 2.3), 1 / 2.8); d = min(d, (k - 1) * .0205); }
		return d + .0012 * (n1(x * 160) - .5);
	}
	float wire(float x, float y)
	{
		float d = 1; for (int s = 0; s < 2; s++) { float x0 = s ? -.088 : -.372, x1 = s ? .402 : -.088, y0 = s ? -.078 : -.066, y1 = s ? -.070 : -.078; float t = (x - x0) / (x1 - x0); if (t < 0 || t > 1) continue; for (int w = 0; w < 2; w++) { float yy = lerp(y0, y1, t) - w * .040 - (w ? .013 : .021) * 4 * t * (1 - t) * (1 + .1 * s); d = min(d, abs(y - yy) - .00036); float c = (floor(x / .0235) + .5) * .0235 + .006 * (h1(floor(x / .0235) + s * 7 + w * 3) - .5), px = x - c, py = y - yy; if (abs(px) < .006 && abs(py) < .006) { float a = h1(floor(x / .0235) * 3 + w) * 3.1, cs = cos(a), sn = sin(a); d = min(d, max(abs(px * cs + py * sn) - .00030, abs(py * cs - px * sn) - .0046)); d = min(d, max(abs(px * sn - py * cs) - .00030, abs(py * sn + px * cs) - .0040)); } } }
		d = min(d, cap(x, y, -.378, -.24, -.3705, -.060, .0043, .0036)); d = min(d, cap(x, y, -.083, -.24, -.0885, -.071, .0040, .0034)); return min(d, cap(x, y, .394, -.24, .4035, -.063, .0042, .0035));
	}
	float man(float x, float y) // from behind, on the left, looking over there: a soft cap, an ear, a collar turned up
	{
		x = x + .172 - .0016 * sin(S * .55); y = y + .098 - .0016 * sin(S * 1.5 + .4); float d = ell(x, y - .034, .0375, .0465); d = smin(d, cap(x, y, .000, .010, .000, -.045, .026, .030), .010); d = smin(d, ell(x - .0372, y - .020, .0050, .0110), .003); d = smin(d, ell(x + .0372, y - .020, .0048, .0105), .003); // head, neck, ears
		d = smin(d, ell(x + .001, y - .058, .0430, .0250), .008); d = smin(d, cap(x, y, -.0375, .0440, .0375, .0455, .0046, .0046), .004); // a knitted cap, its edge turned up
		float c = min(cap(x, y, -.020, -.030, .022, -.030, .023, .022), cap(x, y, -.030, -.044, .032, -.044, .022, .021)); d = smin(d, c, .006); float sh = min(cap(x, y, -.026, -.060, -.105, -.104, .026, .030), cap(x, y, .026, -.060, .100, -.102, .026, .030)); d = smin(d, sh, .020); d = min(d, max(max(y + .052 + .55 * max(0.0, abs(x) - .030), -.4), abs(x + .003) - .140)); return d + .0008 * (n2(x * 420, y * 420) - .5);
	}
	// his right hand from behind, the match between first finger and thumb; (Hx, Hy) is the match's head. Each finger on its own, so that dark lies between them. sh: how much of a round thing this spot is (0 at an edge)
	float hand(float x, float y)
	{
		float d = cap(x, y, .0165, -.098, .0160, -.074, .0145, .0175); d = smin(d, cap(x, y, .0060, -.066, .0290, -.070, .0110, .0105), .008); return d; // wrist and back
	}
	float finger(int i, float x, float y)
	{
		if (i == 0) return smin(cap(x, y, .0020, -.0580, .0072, -.0380, .0066, .0054), cap(x, y, .0072, -.0380, .0008, -.0262, .0052, .0038), .003); // first
		if (i == 1) return smin(cap(x, y, .0130, -.0560, .0195, -.0370, .0066, .0056), cap(x, y, .0195, -.0370, .0135, -.0275, .0054, .0042), .003);
		if (i == 2) return smin(cap(x, y, .0230, -.0590, .0310, -.0420, .0062, .0053), cap(x, y, .0310, -.0420, .0265, -.0335, .0051, .0040), .003);
		if (i == 3) return smin(cap(x, y, .0310, -.0660, .0405, -.0520, .0056, .0046), cap(x, y, .0405, -.0520, .0375, -.0445, .0045, .0036), .003);
		return smin(cap(x, y, .0020, -.0790, -.0105, -.0560, .0082, .0062), cap(x, y, -.0105, -.0560, -.0022, -.0290, .0060, .0040), .004); // thumb
	}
	float skin(float x, float y, out_float r) { float d = hand(x, y); r = .0145; for (int i = 0; i < 5; i++) { float f = finger(i, x, y); if (f < d) { d = f; r = .0055; } } return d; }
	float sleeve(float x, float y) { float ex = -.030 - Hx, ey = -.330 - Hy; float d = cap(x, y, .0145, -.118, ex, ey, .0265, .046); return min(d, cap(x, y, -.0085, -.1030, .0385, -.1060, .0058, .0058)); } // the elbow stays by his side
	// puts it all over the far picture c
	float3 over(float x, float y, float3 c)
	{
		float e = Px * .8, k, d; float3 warm = float3(1, .44, .13); float mx = x - Hx, my = y - Hy - .006, md = sqrt(mx * mx + my * my), lit = Match * Flick;
		d = wire(x, y); k = 1 - st(-e, e, d); c = lerp(c, float3(.00022, .00026, .00036) + warm * (Blaze * .010 + lit * .0016 * exp(-md * 9)), k * .96);
		d = bags(x, y); e = max(Px, .0011); k = 1 - st(-e, e, d); if (k > 0) { float up = st(-.0085, -.0005, d) * st(-.215, -.165, y), w = .6 + .8 * n2(x * 900, y * 900) * n2(x * 90, y * 160); c = lerp(c, float3(.00010, .00013, .00020) + float3(.0011, .0016, .0026) * (up * w) + warm * (Blaze * .030 * up * up * w + lit * .034 * exp(-md * 13) * w * (.12 + up * up)), k); }
		if (Man > 0) { e = .0021; d = man(x, y); k = (1 - st(-e, e, d)) * Man; if (k > 0) { float g0 = man(x + .0012, y) - man(x - .0012, y), g1 = man(x, y + .0012) - man(x, y - .0012), gl = 1 / (sqrt(g0 * g0 + g1 * g1) + .00001); g0 *= gl; g1 *= gl; float rim = st(-.0052, .0004, d), w = .55 + .9 * n2(x * 420, y * 600); float to = saturate((g0 * mx + g1 * my) / (md + .001) * -1.15 + .10), fr = saturate(g0 * .82 + g1 * .42 - .12); rim *= rim; c = lerp(c, float3(.00008, .00010, .00015) + float3(.0010, .0015, .0024) * (rim * st(-.12, .0, y) * .8) + warm * (Blaze * .11 * rim * fr * w + lit * w * (rim * .125 * to + .0014) * exp(-md * 10)), k); } }
		if (Match >= 0 && Man > 0 && Hy > -.30)
		{
			float hx = x - Hx, hy = y - Hy; e = max(Px, .0009); d = cap(x, y, Hx, Hy, Hx + .0012, Hy - .031, .00062, .00066); k = 1 - st(-e * .6, e * .6, d); c = lerp(c, warm * (lit * .30 * st(-.034, .0, hy)) + float3(.0004, .0004, .0005), k); // the stick
			float r, r_; d = sleeve(hx, hy); k = 1 - st(-e, e, d); float lx = -(hx - .0), ly = .014 - hy, ll = 1 / (sqrt(lx * lx + ly * ly) + .001), fall = exp(-md * 19); lx *= ll; ly *= ll;
			d = skin(hx, hy, r); k = 1 - st(-e, e, d); if (k > 0)
			{
				float g0 = skin(hx + .0006, hy, r_) - skin(hx - .0006, hy, r_), g1 = skin(hx, hy + .0006, r_) - skin(hx, hy - .0006, r_), gl = 1 / (sqrt(g0 * g0 + g1 * g1) + .00001); float rim = st(-r, .0, d), on = saturate((g0 * lx + g1 * ly) * gl * .85 + .15), tex = .85 + .3 * n2(x * 800, y * 800);
				c = lerp(c, float3(.0001, .0001, .00014) + float3(1, .37, .135) * (lit * fall * tex * (.010 + .62 * rim * on * on)) + float3(1, .16, .035) * (lit * fall * .20 * st(-.0022, .0, d) * (.3 + on)), k); // lit where it is turned to the flame; and the blood in it, at the edges
			}
			d = sleeve(hx, hy); k = 1 - st(-e, e, d);
			if (k > 0) { float g0 = sleeve(hx + .001, hy) - sleeve(hx - .001, hy), g1 = sleeve(hx, hy + .001) - sleeve(hx, hy - .001), gl = 1 / (sqrt(g0 * g0 + g1 * g1) + .00001), rim = st(-.0085, .0, d); c = lerp(c, float3(.0001, .00012, .00018) + warm * (lit * fall * (.55 + .9 * n2(x * 420, y * 600)) * (.006 + .26 * rim * rim * saturate((g0 * lx + g1 * ly) * gl + .1))), k); }
			if (lit > 0) // the flame: a drop, blue at its foot
			{
				float H = .0235 * lerp(.80, 1.18, saturate(Flick * .5)) * saturate(Match * 1.5), v = (hy + .0035) / H, sway = .0022 * (n1(T * 2.3) - .5) * v * v * 2 + .0012 * sin(T * 9 + v * 3) * v * v, u = hx - sway; if (v > -.05 && v < 1.15) { float W = .0043 * sqrt(max(0.0, sin(3.14159 * pow(saturate(v), .62)))) * (1 - .30 * v) + .0001; float o = 1 - st(W * .55, W * 1.12, abs(u)), in_ = 1 - st(W * .1, W * .72, abs(u)); float body = st(.04, .30, v) * st(1.05, .72, v); c = c * (1 - .85 * o * body) + float3(1, .50, .13) * (o * body * 1.25) + float3(1, .80, .42) * (in_ * body * 3.4 * st(.10, .42, v)) + float3(.05, .14, .55) * (o * .22 * st(.26, .02, v)); }
				c = c + warm * (lit * (.060 * exp(-md / .0085) + .0105 * exp(-md / .040) + .0016 * exp(-md / .17)));
			}
		}
		return c;
	}
};
