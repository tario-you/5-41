// night.hlsl : a river at night, the far bank black, one lit window and its light on the water. One surface all round the eye works it all out from the direction one looks in. Metres; x right, y up from the water, z over the river
// The same text runs in Unreal (a Custom node, night_in.py) and in a small program that draws it in a second (night.cpp). Therefore: no swizzles
struct FNight {
	float T, Lamp, Boom, Px; // seconds; how bright the lamp is; seconds since the shell (below nought: none); the width of a dot, in radians
	float D, Lx, Ly;         // how far the other bank is; where the lamp stands on it
	float h1(float p) { return frac(sin(p * 127.1) * 43758.5453); }
	float h2(float a, float b) { return frac(sin(a * 127.1 + b * 311.7) * 43758.5453); }
	float n1(float x) { float i = floor(x), f = x - i; f = f * f * (3 - 2 * f); return lerp(h1(i), h1(i + 1), f); }
	float n2(float x, float y) { float i = floor(x), j = floor(y), f = x - i, g = y - j; f = f * f * (3 - 2 * f); g = g * g * (3 - 2 * g); return lerp(lerp(h2(i, j), h2(i + 1, j), f), lerp(h2(i, j + 1), h2(i + 1, j + 1), f), g); }
	float fbm(float x, float y) { float a = .5, s = 0; for (int k = 0; k < 5; k++) { s += a * n2(x, y); float t = x * 1.62 - y * 1.17; y = x * 1.17 + y * 1.62 + 7.3; x = t + 3.1; a *= .5; } return s; }
	float st(float a, float b, float x) { float t = saturate((x - a) / (b - a)); return t * t * (3 - 2 * t); }
	float length2(float a, float b) { return sqrt(a * a + b * b); }
	float gone() { return Boom < 0 ? 0.0 : saturate(Boom * 6); }
	// how high the black stands over the water at X. A house seen from its long side: w half its length, h the eaves, r the roof above them, g how far the roof draws in on each side
	float house(float X, float x0, float w, float h, float r, float g) { float u = abs(X - x0); return u > w + .35 ? 0.0 : u > w ? h : h + r * saturate((w - u) / g); }
	float block(float X, float x0, float w, float h) { return abs(X - x0) < w ? h : 0.0; }
	float shore(float X)
	{
		float y = 1.9 + 1.7 * n1(X * .017 + 3) + .7 * n1(X * .09) + .5 * n1(X * .7) + .5 * st(.62, .95, n1(X * 2.9)) * n1(X * 11); float b = st(.4, .6, gone());
		float own = max(house(X, Lx + 1.6, 5.0, 7.4, 3.5, 2.6), block(X, Lx - 1.7, .38, 12.3)), left = max(1.8 + 3.4 * n1(X * .9) * n1(X * 2.7 + 4), block(X, Lx + 5.9, .30, 6.8)); own = X > Lx - 3.8 && X < Lx + 7 ? lerp(own, left, b) : 0.0; y = max(y, own); // hers; and what is left of it
		y = max(y, house(X, Lx + 11.2, 2.5, 4.4, 1.4, 5.0)); // a shed beside it
		y = max(y, max(house(X, Lx + 36, 8.5, 5.2, 3.4, 1.2), block(X, Lx + 32, .45, 10.4))); y = max(y, max(house(X, Lx + 52, 6.0, 6.6, 4.6, 6.0), block(X, Lx + 53.5, .4, 12.6))); y = max(y, house(X, Lx + 71, 10, 4.8, 3.0, 1.0));
		y = max(y, max(house(X, Lx - 47, 9.5, 5.0, 3.8, 1.5), block(X, Lx - 43, .42, 10.6))); y = max(y, max(house(X, Lx - 63, 5.0, 6.2, 4.4, 5.0), block(X, Lx - 60, .4, 12))); y = max(y, max(house(X, Lx - 80, 7.0, 4.6, 3.6, 1.4), block(X, Lx - 85, .5, 9.8)));
		y = max(y, max(house(X, Lx - 103, 10, 9.0, 5.6, 1.6), house(X, Lx - 116, 2.4, 16.5, 17.0, 2.4))); y = max(y, house(X, Lx - 132, 8, 5.2, 3.4, 1.4)); // a church, its spire
		return y;
	}
	// bare trees, end of winter: a stem and lace
	float tree(float X, float Y, float x0, float h, float w, float sd)
	{
		float x = X - x0 + .5 * sin(Y * .7 + sd), y = (Y - 1.5) / h; if (y < 0 || y > 1.15 || abs(x) > w * 1.4) return 0; float r = length2(x / w, (y - .62) / .46), l = fbm(X * 1.05 + sd, Y * .62), f = n2(X * 4.3 + sd, Y * 3.1); return max(st(.26 * (1.25 - y), .16 * (1.25 - y), abs(x)) * st(.78, .62, y), st(.50, .62, (1.02 - r) * .62 + l * .52 + f * .14 - .10) * .92);
	}
	float trees(float X, float Y) { float k = 0; k = max(k, tree(X, Y, Lx - 9.5, 12.5, 3.9, 1)); k = max(k, tree(X, Y, Lx + 21, 10, 3.2, 5)); k = max(k, tree(X, Y, Lx + 26, 13.5, 4.4, 9)); k = max(k, tree(X, Y, Lx - 25, 9.0, 3.6, 13)); k = max(k, tree(X, Y, Lx - 31, 12, 3.8, 17)); k = max(k, tree(X, Y, Lx - 93, 13, 4.5, 21)); k = max(k, tree(X, Y, Lx - 72, 11, 3.5, 25)); k = max(k, tree(X, Y, Lx + 62, 14, 4.6, 29)); return max(k, tree(X, Y, Lx + 88, 12, 5, 33)); }
	float hills(float X) { return 22 + 24 * n1(X * .0032 + 8.2) + 7 * n1(X * .013 + 2) + 1.6 * n1(X * .09) + 1.2 * n1(X * .5); }
	float3 sky(float ax, float ay) // the direction, as slopes
	{
		float up = saturate(ay * 2.1); float3 c = lerp(float3(.0050, .0076, .0128), float3(.0009, .0014, .0030), sqrt(up)); 
		float cl = fbm(ax * 3.1 + T * .0016 + 5, ay * 9.5 + 1.7), cl2 = fbm(ax * 7.3 + T * .0024, ay * 21 + 4); float k = st(.43, .72, cl * .72 + cl2 * .28);
		float mx = ax + .30, my = ay - .255, m = exp(-(mx * mx * 5 + my * my * 16)); // a moon behind it, high on the left, not to be seen itself
		c = c * (1 - .55 * k) + float3(.0105, .0138, .0190) * m * (.22 + 1.5 * k * (1 - k) * 2);
		float a = floor(ax * 260), b = floor(ay * 260), r = h2(a, b); if (r > .9915) { float fx = ax * 260 - a - .5, fy = ay * 260 - b - .5; float s = exp(-(fx * fx + fy * fy) * 26) * (r - .9915) / .0085; c = c + float3(.75, .85, 1) * (s * .11 * (1 - k) * st(.05, .16, ay) * (.8 + .2 * sin(T * 3 + r * 900))); }
		return c;
	}
	// ---- the shell: a ball of fire that turns to smoke. I: how bright it all is by now
	float blaze() { return Boom < 0 ? 0.0 : saturate(Boom * 30) * (exp(-Boom * 2.6) + .075 * exp(-Boom * .95)); }
	float3 fire(float X, float Y, float3 c)
	{
		if (Boom < 0) return c; float t = Boom, R = 3 + 17 * (1 - exp(-t * 4.2)) + 1.3 * t, cy = 5 + 15 * (1 - exp(-t * 1.5)) + 1.5 * t, x = X - Lx - .5 * t, y = Y - cy; float q = sqrt(x * x + y * y * .8) / R;
		float n = fbm(X * .16 + 23.4, Y * .16 - t * 1.4), m = fbm(X * .42 + 11, Y * .42 - t * 2.2); float d = q + (n - .5) * 1.15 + (m - .5) * .45; float body = 1 - st(.62, .98, d); // smoke
		float stem = (1 - st(.5, 1.0, abs(x) / (3.5 + 2.2 * t + 4 * n))) * (1 - st(cy - 2, cy + 4, Y)); body = max(body, stem * .9);
		float hot = saturate(1.25 - d * 1.35 - t * .85 + (m - .5) * .8); float3 f = lerp(float3(1.0, .20, .035), float3(1.0, .72, .36), hot * hot) * (hot * hot * 26 * exp(-t * .8));
		float under = exp(-max(0.0, Y - 4) / (7 + 6 * t)); float3 s = float3(.0040, .0048, .0066) + float3(.55, .20, .055) * (blaze() * under * (.35 + 1.1 * m)); c = lerp(c, s, body * saturate(1.15 - t * .06) * .96); return c + f * saturate(body * 2);
	}
	float3 sparks(float X, float Y) { float3 c = float3(0, 0, 0); if (Boom < 0 || Boom > 5) return c; for (int i = 0; i < 26; i++) { float a = h1(i + 1.0), b = h1(i + 41.0), v = 9 + 21 * h1(i + 77.0), an = 3.14159 * (.12 + .76 * a), t = Boom; float px = Lx + cos(an) * v * t * .9, py = 6 + sin(an) * v * t - 4.9 * t * t; if (py < 1.5) continue; float dx = X - px, dy = Y - py, w = .13 + .10 * b; c = c + float3(1, .42, .11) * (exp(-(dx * dx + dy * dy) / (w * w)) * 7 * exp(-t * (1.0 + b))); } return c; }
	float3 pane(float X, float Y) // the window itself: a cross, a bit of curtain, the lamp standing low behind it
	{
		float x = X - Lx, y = Y - Ly, e = max(.02, Px * D * .7); float in_ = (1 - st(.52 - e, .52 + e, abs(x))) * (1 - st(.70 - e, .70 + e, abs(y))); if (in_ <= 0) return float3(0, 0, 0);
		float bar = st(.045 - e * .5, .045 + e * .8, abs(x)) * st(.040 - e * .5, .040 + e * .8, abs(y - .16)); float cur = 1 - .55 * st(.20, .52, abs(x)) * (.7 + .3 * sin(x * 60)); float g = exp(-(x * x * 2.2 + (y + .28) * (y + .28) * 1.5)); 
		return lerp(float3(1.0, .40, .085), float3(1.0, .70, .34), g) * (in_ * lerp(.25, 1.0, bar) * cur * (.35 + 1.15 * g));
	}
	// everything over there, seen from (ox, oy, oz) along (dx, dy, dz)
	float3 over(float ox, float oy, float oz, float dx, float dy, float dz, bool bSharp)
	{
		if (dz < .02) return sky(dx * 8, abs(dy) * 8); float3 c = sky(dx / dz, dy / dz); float t = (900 - oz) / dz, X = ox + dx * t, Y = oy + dy * t; float e = 900 * Px * 1.2, bl = blaze();
		c = c + float3(1, .40, .12) * (bl * .055 * exp(-((X * D / 900 - Lx) * (X * D / 900 - Lx) + (Y * D / 900) * (Y * D / 900)) / 2600)); // the clouds have it too
		float k = 1 - st(hills(X) - e, hills(X) + e, Y); c = lerp(c, float3(.0020, .0030, .0050) * (1 + .8 * saturate(1 - Y / 30)) , k * .93);
		t = (D - oz) / dz; X = ox + dx * t; Y = oy + dy * t; e = D * Px; if (bSharp) c = fire(X, Y, c);
		float s = shore(X); k = 1 - st(s - e, s + e, Y); if (Y > 1.5 && Y < 18) k = max(k, trees(X, Y)); float3 bk = float3(.00016, .00022, .00036) + float3(1, .36, .10) * (bl * .11 * exp(-abs(X - Lx) / 24) * (.2 + 1.1 * fbm(X * .6, Y * .9)) * st(-1.0, 7.0, Y));
		c = lerp(c, bk, k); float on = Lamp * (1 - st(.0, .05, gone())); float lx = X - Lx, ly = Y - Ly;
		c = c + float3(1, .42, .12) * (on * k * .012 * exp(-(lx * lx + (ly + 2.4) * (ly + 2.4) * .6) / 5.5) * .6); // what it throws on the wall and the grass before it
		if (bSharp) { c = c + pane(X, Y) * (on * 9) + sparks(X, Y); float r = sqrt(lx * lx + ly * ly); c = c + float3(1, .40, .115) * (on * (.018 * exp(-r / 1.5) + .0032 * exp(-r / 7.5))); }
		float mist = exp(-max(0.0, Y) / 2.6) * (.45 + .9 * fbm(X * .035 + T * .012, Y * .22 + 2)) * .5; c = lerp(c, float3(.0024, .0036, .0060) + float3(1, .42, .13) * (on * .0035 * exp(-abs(lx) / 13) + bl * .10 * exp(-abs(lx) / 45)), saturate(mist)); return c;
	}
	// how the water leans at (x, z): ripples of nine lengths; those too fine to be seen one by one from here (foot: a dot's length on the water) go into sg as roughness
	void lean(float x, float z, float foot, out_float sx, out_float sz, out_float sg)
	{
		sx = 0; sz = 0; sg = .00006; float L = 7.5, a = 0; for (int k = 0; k < 9; k++)
		{
			float an = 1.15 + 2.1 * h1(k + 3.0), kx = cos(an) * .55, kz = sin(an), q = 6.2832 / L; float warp = 2.2 * n2(x * .5 / L + k * 3.7, z * .5 / L + T * .05) ; float ph = (x * kx + z * kz) * q + T * sqrt(9.81 * q) * .62 + warp * 2.6 + k * 1.9; float gust = .35 + 1.3 * n2(x * .035 + k, z * .02 - T * .03);
			a = .026 * gust * pow(L / 7.5, -.10); float w = st(.9, 3.2, L / max(foot, .0001)); float s = cos(ph) * a * w; sx += s * kx; sz += s * kz; sg += a * a * .5 * (1 - w * w); L *= .62;
		}
	}
	float3 water(float ox, float oy, float dx, float dy, float dz, float seed)
	{
		float t = -oy / dy, x = ox + dx * t, z = dz * t, foot = t * Px * max(1.0, .55 / -dy); float sx, sz, sg; lean(x, z, foot, sx, sz, sg); float dist = t; float3 c = float3(0, 0, 0); float sd = sqrt(sg);
		for (int i = 0; i < 6; i++) { float u = h2(seed + i * 1.7, T * 13 + i), v = h2(seed * 1.3 + 5 + i, T * 7 + i * 2.1); float r = sd * sqrt(-2 * log(max(u, .0005))), nx = -(sx + r * cos(v * 6.2832)), nz = -(sz + r * sin(v * 6.2832)), il = 1 / sqrt(1 + nx * nx + nz * nz); nx *= il; nz *= il; float dn = dx * nx + dy * il + dz * nz; float rx = dx - 2 * dn * nx, ry = abs(dy - 2 * dn * il), rz = dz - 2 * dn * nz; float F = .02 + .98 * pow(saturate(1 + dn), 5.0); c = c + over(x, 0, z, rx, ry, rz, false) * (F / 6); }
		// the lamp, and the fire: what part of the water leans just so that it throws them to the eye
		float on = Lamp * (1 - st(.0, .05, gone())), bl = blaze(); for (int j = 0; j < 2; j++)
		{
			float ty = j ? 11.0 + 9.0 * saturate(Boom * .6) : Ly, tx = Lx - x, tz = D - z, l = 1 / sqrt(tx * tx + ty * ty + tz * tz), ax = tx * l - dx, ay = ty * l - dy, az = tz * l - dz; float wx = -ax / ay - sx, wz = -az / ay - sz; float vr = sg + (j ? .0009 : .000010), F = .02 + .98 * pow(saturate(1 + (dx * ax + dy * ay + dz * az) / sqrt(ax * ax + ay * ay + az * az)), 5.0);
			float p = exp(-(wx * wx + wz * wz) / (2 * vr)) / vr; if (j) c = c + float3(1, .42, .11) * (bl * p * F * .0052); else c = c + float3(1.0, .47, .14) * (on * p * F * .00042);
		}
		float near_ = exp(-dist / 60); c = c * (1 - .25 * near_) + float3(.00016, .00026, .0004); float mist = saturate((z - 120) / 170) * (.30 + .5 * fbm(x * .03 + T * .012, z * .02)); return lerp(c, float3(.0020, .0030, .0050), mist * .6);
	}
	float3 see(float ox, float oy, float dx, float dy, float dz, float seed)
	{
		if (dy < -.0005 && dz > 0) { float z = -oy / dy * dz; if (z < D - 1.5) return water(ox, oy, dx, dy, dz, seed); } if (dz <= 0) return sky(dx * 8, abs(dy) * 8); return over(ox, oy, 0, dx, dy, dz, true);
	}
};
