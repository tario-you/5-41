// dawn.hlsl : the near bank before sunrise: a windmill on its rise, birds round it. One shell. It is not there any more. Works like night.hlsl (metres; x right, y up from the eye's ground, z away; no swizzles)
struct FDawn {
	float T, S, Boom, Px; // the air's time; seconds of the shot; seconds since the shell (below nought: none yet); a dot's width in radians
	float Mx;             // how far right the mill stands, 135 m away
	float h1(float p) { return frac(sin(p * 127.1) * 43758.5453); }
	float h2(float a, float b) { return frac(sin(a * 127.1 + b * 311.7) * 43758.5453); }
	float n1(float x) { float i = floor(x), f = x - i; f = f * f * (3 - 2 * f); return lerp(h1(i), h1(i + 1), f); }
	float n2(float x, float y) { float i = floor(x), j = floor(y), f = x - i, g = y - j; f = f * f * (3 - 2 * f); g = g * g * (3 - 2 * g); return lerp(lerp(h2(i, j), h2(i + 1, j), f), lerp(h2(i, j + 1), h2(i + 1, j + 1), f), g); }
	float fbm(float x, float y) { float a = .5, s = 0; for (int k = 0; k < 5; k++) { s += a * n2(x, y); float t = x * 1.62 - y * 1.17; y = x * 1.17 + y * 1.62 + 7.3; x = t + 3.1; a *= .5; } return s; }
	float st(float a, float b, float x) { float t = saturate((x - a) / (b - a)); return t * t * (3 - 2 * t); }
	float box(float x, float y, float w, float h, float e) { return (1 - st(w - e, w + e, abs(x))) * (1 - st(h - e, h + e, abs(y))); }
	float3 sky(float ax, float ay)
	{
		float u = saturate(ay * 3.1); float sx = ax - .30; float near_ = exp(-sx * sx * 5.5); // the sun is still under the edge, to the right of it
		float3 lo = lerp(float3(.050, .043, .054), float3(.47, .185, .070), near_), hi = lerp(float3(.0075, .0125, .0265), float3(.014, .019, .034), near_); float3 c = lerp(lo, hi, sqrt(u));
		float a = fbm(ax * 2.2 + T * .002 + 3, ay * 15 + 2), b = fbm(ax * 5.5 + T * .003, ay * 38 + 9), k = st(.46, .70, a * .7 + b * .3) * st(.01, .10, ay);
		float3 cl = lerp(float3(.014, .017, .029), float3(.50, .150, .070), near_ * exp(-ay * 6.5)); return lerp(c, cl, k * .72);
	}
	float tree(float x, float y, float h, float w, float sd) // bare: a stem and lace
	{
		x = x + .4 * sin(y * .7 + sd); float v = y / h; if (v < 0 || v > 1.15 || abs(x) > w * 1.4) return 0; float q = (v - .62) / .46, r = sqrt(x * x / (w * w) + q * q), l = fbm(x * 1.05 + sd, y * .62), f = n2(x * 4.3 + sd, y * 3.1); return max(st(.26 * (1.25 - v), .16 * (1.25 - v), abs(x)) * st(.78, .62, v), st(.50, .62, (1.02 - r) * .62 + l * .60 + f * .20 - .20) * .85);
	}
	float rise(float X) { float u = (X - Mx) / 34; return .2 + 3.3 * exp(-u * u) + .25 * n1(X * .35) + .16 * n1(X * 1.9); }
	float mill(float x, float y, float e) // from the middle of its foot
	{
		if (y < -1 || y > 26 || abs(x) > 15) return 0; float w = lerp(3.5, 2.15, saturate(y / 11)), k = (1 - st(w - e, w + e, abs(x))) * (1 - st(11 - e, 11 + e, y)); float cy = (y - 11) / 2.5; if (cy > 0 && cy < 1.2) { float cw = 2.55 * sqrt(max(0.0, 1 - cy * cy)); k = max(k, 1 - st(cw - e, cw + e, abs(x + .15))); }
		k = max(k, box(x, y - 4.1, 4.7, .13, e)); if (y > 4.1 && y < 5.3) { k = max(k, box(x, y - 5.15, 4.7, .05, e)); float g = abs(frac(x * .85 + .5) - .5) / .85; k = max(k, (1 - st(.045, .045 + e, g)) * (abs(x) < 4.7 ? 1.0 : 0.0)); } if (y > 1.2 && y < 4.1) { float s = abs(abs(x) - lerp(3.1, 4.5, (y - 1.2) / 2.9)); k = max(k, 1 - st(.08, .08 + e, s)); }
		float hx = x, hy = y - 11.9, a = .30 + T * .27; for (int i = 0; i < 4; i++)
		{
			float c = cos(a + i * 1.5708), s = sin(a + i * 1.5708), u = hx * c + hy * s, v = hy * c - hx * s; if (u < -.4 || u > 11 || v < -.7 || v > 2.3) continue; k = max(k, box(u - 5.4, v, 5.5, lerp(.17, .09, saturate(u / 11)), e));
			if (u > 1.7 && u < 10.8) { float p = abs(frac(u * 1.35) - .5) / 1.35, q = min(abs(v - 1.85), min(abs(v - 1.22), min(abs(v - .62), abs(v + .5)))); float g = max(1 - st(.03, .03 + e, .5 / 1.35 - p), 1 - st(.035, .035 + e, q)); if (v < 1.88 && v > -.53) k = max(k, g * .95); if ((i == 1 || i == 2) && v > 0 && v < 1.86 && u < (i == 1 ? 8.2 : 6.0)) k = max(k, .96); }
		}
		return max(k, 1 - st(.42 - e, .42 + e, sqrt(hx * hx + hy * hy)));
	}
	float bird(float x, float y, float s, float f, float e) { x /= s; y /= s; float a = abs(x); if (a > 1.05 || abs(y) > 1.1) return 0; float h = f * (a * 1.25 - a * a * .55), w = .13 * (1 - a) + .035, k = e / s; return (1 - st(w - k, w + k, abs(y - h))) * (1 - st(1 - k, 1 + k, a)); }
	float birds(float X, float Y, float e)
	{
		float k = 0; for (int i = 0; i < 17; i++)
		{
			float a = h1(i + 1.0), b = h1(i + 31.0), c = h1(i + 63.0), w = T * (.34 + .10 * a) + a * 1.6 + i * .13, R = 9 + 9 * b; float x = Mx + 2 + cos(w) * R * 1.5, y = 21.5 + sin(w) * R * .42 + 4.5 * (c - .4); float B = Boom - .10 - .22 * c, beat = 8 + 3 * a;
			if (B > 0) { float g = B * (1 + 1.1 * B); x += (a - .46) * 15 * g + (x > Mx ? 3.5 : -3.5) * g; y += (3.0 + 4.5 * b) * B; beat = 15; } float f = .75 * sin(T * beat + i * 2.4) + .15; k = max(k, bird(X - x, Y - y, .62 + .22 * c, f, e));
		}
		if (Boom > 2.6) for (int j = 0; j < 5; j++) { float a = h1(j + 5.0), t = Boom - 2.6; float x = Mx + 30 - t * (6.8 + .7 * a) - j * 3.1 + 2 * a, y = 20.5 + 3.2 * a + 1.1 * sin(t * .9 + j) + j * .5; k = max(k, bird(X - x, Y - y, .74, .75 * sin(T * 8.2 + j * 1.9) + .15, e)); } // some come back
		return k;
	}
	float pieces(float x, float y, float e) // boards, a sail with its lattice, going up and over
	{
		float k = 0; if (Boom < 0 || Boom > 4.2) return 0; float t = Boom; for (int i = 0; i < 24; i++)
		{
			float a = h1(i + 2.0), b = h1(i + 52.0), c = h1(i + 92.0), vx = (a - .5) * 25, vy = 11 + 15 * b, L = i == 0 ? 4.6 : .35 + 1.9 * c * c, W = i == 0 ? .95 : .09 + .13 * b, y0 = 4 + 9 * c; if (i == 0) { vx = -6.2; vy = 15.5; y0 = 12; } float px = (a - .5) * 4 + vx * t, py = y0 + vy * t - 4.9 * t * t; if (py < -2) continue;
			float r = a * 6 + (b - .5) * (i == 0 ? 3.2 : 13) * t, cs = cos(r), sn = sin(r), u = (x - px) * cs + (y - py) * sn, v = (y - py) * cs - (x - px) * sn; if (abs(u) > L + .2 || abs(v) > W + .2) continue; float g = box(u, v, L, W, e); if (i == 0) { float p = abs(frac(u * 1.35) - .5) / 1.35; g *= max(max(1 - st(.03, .03 + e, .5 / 1.35 - p), 1 - st(.10, .10 + e, abs(v + .55))), u > .8 ? .9 : 0.0); } k = max(k, g);
		}
		return k;
	}
	float3 see(float dx, float dy, float dz, float seed)
	{
		if (dz < .05) return sky(dx * 8, abs(dy) * 8); float ax = dx / dz, ay = dy / dz, E = 1.7; float3 c = sky(ax, max(ay, 0.0)), haze = sky(ax, .012); float X, Y, e, k;
		X = ax * 1100; Y = E + ay * 1100; e = 1100 * Px; k = 1 - st(-e, e, Y - (16 + 17 * n1(X * .006 + 4) + 3 * n1(X * .05) + 1.6 * n1(X * .3))); c = lerp(c, lerp(haze, float3(.030, .034, .050), .55), k);
		X = ax * 420; Y = E + ay * 420; e = 420 * Px; k = 1 - st(-e, e, Y - (3.5 + 3 * n1(X * .03) + 4.5 * n1(X * .22) * n1(X * .05 + 7) + 1.2 * n1(X * 1.7))); c = lerp(c, lerp(haze, float3(.013, .015, .022), .74), k);
		float mist = exp(-max(0.0, Y - 1.5) / 4.5) * (.35 + .8 * fbm(X * .012 + T * .010, Y * .10)); c = lerp(c, haze * .72, saturate(mist * .8)); // it lies in the low ground behind
		// ---- the rise and what stands on it
		X = ax * 135; Y = E + ay * 135; e = 135 * Px * .8; float g = rise(X), x = X - Mx, y = Y - 3.4; float3 dark = float3(.0016, .0018, .0028);
		float B = Boom, cut = B < 0 ? 0.0 : st(.03, .10, B); k = birds(X, Y, e); c = lerp(c, float3(.010, .010, .014), k * .92);
		float trees = max(tree(X - Mx + 25, Y - rise(Mx - 25), 9.5, 3.4, 5), max(tree(X - Mx + 31, Y - rise(Mx - 31), 7.2, 2.7, 9), tree(X - Mx - 27, Y - rise(Mx + 27), 8.4, 3.1, 14))); c = lerp(c, dark, trees);
		float hut = 0; { float hu = abs(x - 15.5); if (hu < 3.2) hut = 1 - st(-e, e, y - (.95 + 1.55 * saturate((3.05 - hu) / 2.4) + .10 * n1(x * 3))); hut = max(hut, box(x - 17.0, y - 2.3, .22, .65, e)); float fp = abs(frac(x * .42) - .5) / .42; if (x > -26 && x < -7) hut = max(hut, max(1 - st(.05, .05 + e, 1.19 - fp), 1 - st(.03, .03 + e, abs(y - .75 - .1 * n1(x)))) * (y < 1.15 + .2 * h1(floor(x * .42)) ? 1.0 : 0.0)); } c = lerp(c, dark, hut);
		if (cut < 1) c = lerp(c, dark, mill(x, y, e) * (1 - cut)); else { float lo = .5 + 1.7 * n1(x * 1.3 + 2) * st(4.6, 1.0, abs(x)) + 1.4 * n1(x * 5.1) * st(3.4, 1.0, abs(x)); k = abs(x) < 5.4 ? 1 - st(-e, e, y - lo * st(5.5, 3.5, abs(x))) : 0.0; k = max(k, box(x + 1.5 - y * .22, y - 1.6, .13, 1.7, e)); k = max(k, box(x - 1.9 + y * .5, y - 1.1, .10, 1.2, e)); c = lerp(c, dark, k); } // what is left: a heap, two beams
		if (B >= 0)
		{
			float bl = saturate(B * 40) * exp(-B * 7.5); float r = sqrt(x * x + (y - 2) * (y - 2)); c = lerp(c, dark, pieces(x, y, e));
			// earth thrown up in spikes; then smoke, that the wind takes to the left and thins
			float H = max(0.0, 25 * B - 4.9 * B * B) * .92 + 5 * saturate(B * 14), s = x / (y + 5), sp = H * (.42 + .85 * n1(s * 8 + 3) * n1(s * 21 + 1) + .25 * n1(s * 47)) * exp(-s * s * 1.9) * st(1.0, .55, abs(x) / (7 + 6 * B)); float n = fbm(x * .22 + 5, y * .20 - B * 1.3), m = fbm(x * .75 - 2, y * .75 - B * 2.2); float spike = st(1.5, .5, abs(x) / (7 + 6 * B)) * st(3.0, -1.5, y - sp + (n - .5) * 9 + (m - .5) * 4) * saturate(1.5 - B * .52) * (B > 3 ? 0.0 : 1.0);
			float drift = -3.6 * max(0.0, B - .3), R = 4 + 12.5 * (1 - exp(-B * 2.4)) + 1.5 * B, cy = 2.5 + 9.5 * (1 - exp(-B * 1.3)), ux = x - drift * .8, uy = y - cy, d = sqrt(ux * ux + uy * uy * .72) / R + (n - .5) * 1.25 + (m - .5) * .5; float low = st(1.0, .25, abs(x - drift * .5) / (9 + 5 * B)) * exp(-max(0.0, y) / (3.2 + 1.2 * B)) * (.55 + .8 * m); float smoke = max((1 - st(.50, .98, d)), low * .85) * saturate(1.75 - B * .37) * saturate(B * 9);
			float side = saturate(.5 + (fbm((x + 1.1) * .22 + 5, (y - .5) * .20 - B * 1.3) - n) * 4.2); float3 sm = lerp(float3(.016, .015, .018), float3(.175, .098, .070), side * saturate(.35 + ux / (R * 2.2))) + float3(1.5, .52, .13) * (bl * 5 * exp(-r / 6)); c = lerp(c, sm, saturate(smoke) * .97); c = lerp(c, float3(.0105, .0092, .0100) + float3(1.6, .50, .12) * (bl * 6 * exp(-r / 5)), saturate(spike) * .96);
			float hot = saturate(1 - B * 3.2); c = c + lerp(float3(1.0, .17, .030), float3(1.0, .55, .22), hot) * (bl * 34 * st(1.15, .35, r / (5.0 + 10 * B) + (m - .5) * 1.7 + (n - .5) * 1.1 + B * 1.1)) + float3(1.0, .45, .16) * (bl * .30 * exp(-r / 13));
		}
		// ---- the field up to it: wet furrows, water standing in them, mist
		k = 1 - st(-e, e, Y - g); if (k > 0)
		{
			float3 f = float3(.0022, .0024, .0036); if (ay < -E / 118) { float z = -E / ay, fx = ax * z, foot = z * Px * max(1.0, -.2 / ay); float w = st(.4, .12, foot / 1.0); float row = sin(fx * 5.2 + 1.8 * n2(fx * .3, z * .12)), l = fbm(fx * 1.1, z * .55), q = fbm(fx * .16 + 3, z * .055 + 1); f = f * (.55 + .9 * l + .45 * row * w * l);
				float wet = st(.565, .625, q * .62 + l * .26 + .10 * (1 - row * w) - .02); float3 up = sky(ax + (l - .5) * .02, abs(ay) + .015 + .02 * l); if (Boom >= 0) up = up * (1 - .35 * st(.3, 0.0, abs(ax - Mx / 135)) * saturate(2.6 - Boom * .5) * saturate(Boom * 4)); f = lerp(f, up * .62, wet * .85); f = f + haze * (.028 * st(.55, .9, l)); f = lerp(f, haze * .30, st(20, 110, z) * (.15 + .55 * fbm(fx * .05 + T * .02, z * .03))); }
			else { f = lerp(f, haze * .30, (.15 + .55 * fbm(ax * 5.9 + T * .02, 3.54)) * st(.004, -.0144, ay)); f = f * (1 + .8 * n2(X * 2, Y * 9)); } c = lerp(c, f, k);
		}
		return c;
	}
};
