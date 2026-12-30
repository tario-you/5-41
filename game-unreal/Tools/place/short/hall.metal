// hall.metal : shot 25. A desk from behind, a bent head black against its lamp; the eye goes back and up: the same desk again and again to the horizon, and far off a clock at 5:41. A real space (metres; x right, y up, z away), one desk repeated for ever
struct FHall {
	float T, S, Px; // the air's time, the shot's, a dot's width
	static float sat(float x) { return saturate(x); }
	static float h1(float p) { return fract(sin(p * 127.1f) * 43758.5453f); }
	static float h2(float2 p) { return fract(sin(dot(p, float2(127.1f, 311.7f))) * 43758.5453f); }
	static float n2(float2 p) { float2 i = floor(p), f = fract(p); f = f * f * (3 - 2 * f); return mix(mix(h2(i), h2(i + float2(1, 0)), f.x), mix(h2(i + float2(0, 1)), h2(i + 1), f.x), f.y); }
	static float ez(float a, float b, float x) { float t = saturate((x - a) / (b - a)); return t * t * t * (t * (t * 6 - 15) + 10); }
	static float smin(float a, float b, float k) { float h = saturate(.5f + .5f * (b - a) / k); return mix(b, a, h) - k * h * (1 - h); }
	static float box(float3 p, float3 b, float r) { float3 q = abs(p) - b + r; return length(max(q, 0.f)) + min(max(q.x, max(q.y, q.z)), 0.f) - r; }
	static float cap(float3 p, float3 a, float3 b, float r0, float r1) { float3 u = b - a, v = p - a; float h = saturate(dot(v, u) / dot(u, u)); return length(v - u * h) - mix(r0, r1, h); }
	static float ell(float3 p, float3 r) { float k = length(p / r); return (k - 1) * min(r.x, min(r.y, r.z)); }
	constant static constexpr float SX = 2.7f, SZ = 3.1f;
	float3 lampAt() { return float3(.46f, 1.075f, .20f); }
	float man(float3 p) // seated, bent over the board, his right hand at a piece
	{
		float b = length(p - float3(0, .95f, -.52f)) - .66f; if (b > .25f) return b; float nod = .012f * sin(S * 1.35f), mv = ez(1.0f, 1.7f, S) - ez(2.3f, 3.0f, S);
		float d = cap(p, float3(0, .52f, -.66f), float3(0, 1.00f, -.56f), .175f, .165f); d = max(d, abs(p.x) * .3f - 1); d = smin(d, cap(p, float3(-.175f, 1.065f, -.535f), float3(.175f, 1.065f, -.535f), .088f, .088f), .07f);
		d = smin(d, cap(p, float3(0, 1.10f, -.53f), float3(0, 1.20f, -.43f), .066f, .058f), .040f); d = smin(d, cap(p, float3(-.055f, 1.125f, -.525f), float3(.055f, 1.125f, -.525f), .052f, .052f), .012f); float3 h = p - float3(0, 1.262f - nod, -.355f + nod * .5f); float ca = .74f, sa = .67f; h = float3(h.x, h.y * ca + h.z * sa, h.z * ca - h.y * sa); d = smin(d, ell(h, float3(.078f, .104f, .097f)), .020f); d = min(d, ell(float3(abs(h.x) - .078f, h.y + .012f, h.z + .004f), float3(.012f, .030f, .018f)));
		float3 el = float3(-.300f, .80f, -.33f), hl = float3(-.150f, .795f, -.12f); d = smin(d, cap(p, float3(-.225f, 1.05f, -.53f), el, .066f, .050f), .03f); d = smin(d, cap(p, el, hl, .048f, .030f), .02f); d = smin(d, ell(p - hl - float3(.03f, -.005f, .04f), float3(.035f, .020f, .055f)), .015f);
		float3 er = mix(float3(.300f, .80f, -.33f), float3(.290f, .84f, -.25f), mv), hr = mix(float3(.185f, .795f, -.13f), float3(.070f, .845f, .045f), mv); d = smin(d, cap(p, float3(.225f, 1.05f, -.53f), er, .066f, .050f), .03f); d = smin(d, cap(p, er, hr, .048f, .030f), .02f); return smin(d, ell(p - hr - float3(-.02f, -.008f, .04f), float3(.032f, .022f, .052f)), .015f);
	}
	float chair(float3 p) { float b = box(p - float3(0, .50f, -.78f), float3(.26f, .52f, .26f), 0); if (b > .2f) return b + .02f; float3 q = float3(abs(p.x), p.y, p.z); float d = cap(q, float3(.215f, .02f, -.90f), float3(.200f, .93f, -.96f), .019f, .016f); d = min(d, cap(q, float3(.21f, .02f, -.52f), float3(.21f, .44f, -.52f), .018f, .018f)); d = min(d, box(p - float3(0, .455f, -.71f), float3(.235f, .022f, .215f), .01f)); d = min(d, box(p - float3(0, .885f, -.955f), float3(.215f, .040f, .012f), .008f)); return min(d, box(p - float3(0, .70f, -.935f), float3(.205f, .018f, .010f), .006f)); }
	float desk(float3 p) { float d = box(p - float3(0, .742f, .06f), float3(.80f, .020f, .40f), .008f); float3 q = float3(abs(p.x) - .575f, p.y - .37f, p.z - .06f); d = min(d, box(q, float3(.195f, .355f, .36f), .008f)); return min(d, box(p - float3(0, .52f, .38f), float3(.60f, .20f, .012f), .004f)); }
	float lamp(float3 p) { float3 L = lampAt(); float d = box(p - float3(L.x, .775f, L.z + .06f), float3(.075f, .012f, .055f), .010f); d = min(d, cap(p, float3(L.x, .78f, L.z + .085f), float3(L.x, 1.10f, L.z + .085f), .0085f, .0075f)); return min(d, cap(p, float3(L.x, 1.135f, L.z + .085f), float3(L.x, 1.135f, L.z), .007f, .007f)); }
	float shade(float3 p) { float3 L = lampAt(), q = p - float3(L.x, L.y - .010f, L.z); float o = ell(q, float3(.140f, .088f, .105f)); return max(max(o, -(o + .007f)), -q.y); }
	float phone(float3 p) { float3 q = p - float3(-.52f, .762f, .14f); float b = length(q - float3(0, .07f, 0)) - .17f; if (b > .15f) return b; float d = box(q - float3(0, .036f, 0), float3(.075f, .036f, .070f), .020f); d = smin(d, box(q - float3(0, .085f, 0), float3(.040f, .025f, .034f), .010f), .02f); d = min(d, cap(q, float3(-.085f, .122f, 0), float3(.085f, .122f, 0), .012f, .012f)); return min(d, min(ell(q - float3(-.092f, .108f, 0), float3(.026f, .022f, .026f)), ell(q - float3(.092f, .108f, 0), float3(.026f, .022f, .026f)))); }
	float wool(float3 p) { return length(p - float3(-.30f, .762f + .048f, .27f)) - .048f - .0014f * sin(p.x * 210 + p.y * 160) * sin(p.z * 190 - p.y * 90); }
	float men(float3 p, thread float& dark) // the pieces: 38 mm squares round (0, .765, .10)
	{
		float3 q = p - float3(0, .772f, .10f); float b = box(q - float3(0, .035f, 0), float3(.155f, .045f, .155f), 0); dark = 0; if (b > .06f) return b; const float w = .038f; float2 c = clamp(floor(q.xz / w), -4.f, 3.f), o = q.xz - (c + .5f) * w; int f = int(c.x) + 4, r = int(c.y) + 4; bool has = (r == 0 || r == 7) || (r == 1 && f != 4) || (r == 6 && f != 2) || (r == 3 && f == 4) || (r == 4 && f == 2); float far_ = w * .5f - max(abs(o.x), abs(o.y)) + .012f; bool in_ = max(abs(o.x), abs(o.y)) < w * .5f + .0005f; if (!in_) far_ = 1; if (!has) return in_ ? max(far_, .004f) : max(b, .004f) + .006f; dark = r > 3 ? 1 : 0;
		float tall = (r == 1 || r == 6 || r == 3 || r == 4) ? .028f : .036f + .020f * (1 - abs(f - 3.5f) / 3.5f); float3 u = float3(o.x, q.y, o.y); float d = cap(u, float3(0, .004f, 0), float3(0, tall, 0), .0125f, .0055f); d = min(d, length(u - float3(0, tall + .004f, 0)) - .0082f); return min(d * .8f, far_);
	}
	// the nearest thing in this desk's own piece of floor; m: what it is
	float map(float3 p, thread int& m)
	{
		float d = desk(p), k, e; m = 0; k = man(p); if (k < d) { d = k; m = 1; } k = chair(p); if (k < d) { d = k; m = 2; } k = shade(p); if (k < d) { d = k; m = 3; } k = lamp(p); if (k < d) { d = k; m = 4; } k = phone(p); if (k < d) { d = k; m = 5; } k = wool(p); if (k < d) { d = k; m = 6; } k = men(p, e); if (k < d) { d = k; m = e > .5f ? 8 : 7; } return d;
	}
	float3 cell(float3 p) { return float3(p.x - SX * round(p.x / SX), p.y, p.z - SZ * round((p.z + .20f) / SZ)); }
	// what a lamp at L (seen from p, whose face looks along n) gives; the shade lets a third through upwards
	float lit(float3 p, float3 n, float3 L) { float3 l = L - float3(0, .012f, 0) - p; float q = dot(l, l), r = sqrt(q); l /= r; float down = smoothstep(-.16f, .10f, l.y); return max(dot(n, l), 0.f) / (q + .012f) * mix(.17f, 1.f, down); }
	float free_(float3 p, float3 L) // is there anything between p and its lamp: his body, the desk
	{
		float3 v = L - float3(0, .02f, 0) - p; float t = .02f, r = length(v), k = 1; v /= r; int m; for (int i = 0; i < 14; i++) { float3 q = p + v * t; float d = min(min(man(q), desk(q)), chair(q)); k = min(k, 9 * d / t); t += clamp(d, .02f, .25f); if (t > r - .10f || k < .01f) break; } return saturate(k); (void)m;
	}
	float3 clock(float2 p) // round (0, 0), radius 1: five forty-one
	{
		float r = length(p); if (r > 1.12f) return 0; float e = .012f; float3 c = float3(.0025f, .0018f, .0012f) * (1 - smoothstep(1.08f, 1.10f, r)); float f = 1 - smoothstep(.985f, 1.0f, r); float3 fc = float3(1, .74f, .44f) * (.52f - .16f * r * r); float a = atan2(p.x, p.y) / 6.28318f; float h = abs(fract(a * 12 + .5f) - .5f) / 12 * 6.28318f * r, mi = abs(fract(a * 60 + .5f) - .5f) / 60 * 6.28318f * r; float ink = 0; if (r > .74f && r < .92f) ink = max(ink, 1 - smoothstep(.026f, .026f + e, h)); if (r > .86f && r < .92f) ink = max(ink, .7f * (1 - smoothstep(.008f, .008f + e, mi)));
		float ha = (5 + 41 / 60.f) / 12 * 6.28318f, ma = 41 / 60.f * 6.28318f; float2 hd = float2(sin(ha), cos(ha)), md = float2(sin(ma), cos(ma)); float u = dot(p, hd), v = abs(p.x * hd.y - p.y * hd.x); if (u > -.12f && u < .52f) ink = max(ink, 1 - smoothstep(.036f - .02f * u, .036f - .02f * u + e, v)); u = dot(p, md); v = abs(p.x * md.y - p.y * md.x); if (u > -.16f && u < .80f) ink = max(ink, 1 - smoothstep(.026f - .014f * u, .026f - .014f * u + e, v)); ink = max(ink, 1 - smoothstep(.05f, .05f + e, r)); return mix(c, mix(fc, float3(.006f, .004f, .003f), ink), f);
	}
	float3 see(float ax, float ay) // -1..1 across, the same measure up
	{
		// the eye: close behind his left shoulder; then back and up, slowly at first
		float e = ez(2.6f, 11.6f, S), z1 = pow(e, 1.55f), y1 = pow(e, 1.18f); float3 o = float3(-1.05f * (1 - ez(2.4f, 8.8f, S)), 1.60f + 9.5f * y1, -1.25f - .05f * S / 3 - 17.4f * z1); float g = ez(2.4f, 9.2f, S), yaw = .635f * (1 - g), pit = mix(-.335f, -.128f, ez(5.0f, 11.4f, S)) - .10f * sin(3.14159f * ez(2.6f, 9.8f, S)), fog = exp(mix(log(1.6f), log(.0045f), smoothstep(2.9f, 7.0f, S))), f = tan(mix(38.f, 44.f, e) * .0174533f * .5f);
		float3 d = normalize(float3(ax * f, ay * f, 1)); d = float3(d.x, d.y * cos(pit) + d.z * sin(pit), d.z * cos(pit) - d.y * sin(pit)); d = float3(d.x * cos(yaw) + d.z * sin(yaw), d.y, d.z * cos(yaw) - d.x * sin(yaw)); const float px = 2 * f / 1280, END = 262; float3 L = lampAt(), warm = float3(1, .55f, .22f); float fl = 1 + .03f * (n2(float2(T * 2.1f, 3)) - .5f);
		float t = 0, hit = -1; int m = 0; if (o.y > 1.45f) t = d.y < 0 ? (1.45f - o.y) / d.y : 1e6f; float zend = d.z > 0 ? (END - 14 - o.z) / d.z : 1e6f; if (t < zend) for (int i = 0; i < 300; i++) { float3 p = o + d * t; if (t > zend || (p.y > 1.46f && d.y >= 0)) break; float3 q = cell(p); int k; float s = map(q, k), fy = p.y; if (fy < s) { s = fy; k = 9; } if (s < .0006f + px * t * .35f) { hit = t; m = k; break; } float wall = min(SX * .5f - abs(q.x) + .52f, min(q.z + SZ * .5f + .20f + .50f, SZ * .5f - .20f - q.z + .42f)); t += min(s * .94f, max(wall, .03f)); }
		float3 c = 0; if (hit > 0)
		{
			float3 p = o + d * hit, q = cell(p), n; int k; const float h = .0008f + px * hit * .4f; if (m == 9) n = float3(0, 1, 0); else n = normalize(float3(map(q + float3(h, 0, 0), k) - map(q - float3(h, 0, 0), k), map(q + float3(0, h, 0), k) - map(q - float3(0, h, 0), k), map(q + float3(0, 0, h), k) - map(q - float3(0, 0, h), k))); if (dot(n, d) > 0) n = normalize(n - 1.02f * d * dot(n, d));
			float3 al = float3(.105f, .052f, .026f); if (m == 1) al = q.y > 1.155f ? (n.y > -.1f && q.z < -.35f ? float3(.045f, .034f, .026f) : float3(.30f, .17f, .11f)) : (q.y < .87f && q.z > -.17f ? float3(.42f, .24f, .15f) : float3(.040f, .040f, .046f)); if (m == 2) al = float3(.055f, .030f, .016f); if (m == 4) al = float3(.10f, .075f, .035f); if (m == 5) al = float3(.020f); if (m == 6) al = float3(.030f, .115f, .46f) * (.75f + .5f * sin(q.x * 210 + q.y * 160)); if (m == 7) al = float3(.55f, .40f, .24f); if (m == 8) al = float3(.040f, .022f, .014f);
			if (m == 0) { al *= .75f + .5f * n2(float2(q.x * 6, q.z * 70)); if (n.y > .7f && q.y > .75f) { float2 b = (q.xz - float2(0, .10f)); if (max(abs(b.x), abs(b.y)) < .165f) { float2 w = floor(b / .038f); al = max(abs(b.x), abs(b.y)) > .152f ? float3(.050f, .022f, .010f) : fmod(abs(w.x + w.y), 2.f) < .5f ? float3(.075f, .036f, .018f) : float3(.52f, .37f, .21f); } float2 r = q.xz - float2(.50f, -.16f); r = float2(r.x * .97f + r.y * .24f, r.y * .97f - r.x * .24f); if (abs(r.x) < .10f && abs(r.y) < .072f) al = float3(.66f, .54f, .36f) * (1 - .35f * step(.6f, fract(r.y * 90)) * step(abs(r.x), .08f)); } }
			if (m == 9) { float2 w = p.xz / float2(.60f, .60f); float2 fr = abs(fract(w) - .5f); al = float3(.060f, .045f, .034f) * (.7f + .6f * h2(floor(w))) * (max(fr.x, fr.y) > .488f ? .4f : 1.f); }
			float E = lit(q, n, L) * (m == 4 || m == 3 || hit > 60 && m != 9 ? 1.f : free_(q + n * .006f, L)); if (m == 9) { E *= .9f; for (int i = -1; i < 2; i++) for (int j = -1; j < 2; j++) if (i || j) E += lit(q, n, L + float3(i * SX, 0, j * SZ)) * .22f; } else if (m == 1 || m == 2 || m == 0) E += .10f * lit(q, n, L + float3(0, 0, -SZ)) * ez(3.5f, 6.5f, S); // the desk behind lights his back a little, once it is there
			c = al * warm * (E * fl * .34f); if (m == 5 || m == 4 || m == 8) { float3 l = normalize(L - q), hv = normalize(l - d); c += warm * (pow(max(dot(n, hv), 0.f), 60.f) * .10f * fl / (dot(L - q, L - q) + .1f)); } if (m == 3) { float in_ = dot(n, q - float3(L.x, L.y - .01f, L.z)) < 0 ? 1.f : 0.f; c = in_ > .5f ? float3(1, .74f, .42f) * 2.4f * fl : float3(1, .46f, .13f) * (fl * (.30f + .42f * sat(1 - (q.y - L.y) / .075f))); }
			c = mix(c, float3(.0060f, .0040f, .0026f) * smoothstep(3.5f, 8.f, S), 1 - exp(-max(hit - 2.7f, 0.f) * fog));
		}
		else { c = float3(.0006f, .0005f, .0006f); float u = (END - o.z) / d.z; if (d.z > 0) { float2 p = (o + d * u).xy; float2 k = (p - float2(0, 21.0f)) / 8.6f; float3 q = clock(k); if (length(k) < 1.12f) c = q * 1.05f; c += float3(1, .62f, .30f) * (.026f * exp(-max(length(k) - 1, 0.f) * 1.5f)); float hz = (p.y - 1) / 60; c += float3(.0105f, .0060f, .0030f) * exp(-max(hz, 0.f) * 5); } c *= smoothstep(5.f, 9.f, S); } // the clock at the end of the hall; the light of so many lamps under the dark
		// every lamp's own shine in the air, desk by desk
		{ int j0 = int(ceil((o.z + .3f - L.z) / SZ)); for (int j = j0; j < j0 + 84; j++) { float zz = j * SZ + L.z, u = (zz - o.z) / max(d.z, .001f); if (u > (hit > 0 ? hit + .15f : 1e6f) || zz > END - 14) break; float3 p = o + d * u; float x = p.x - L.x; x -= SX * round(x / SX); float y = p.y - L.y + .01f, r = sqrt(x * x + y * y), w = .10f + px * u * 1.1f; float a = exp(-max(u - 2.7f, 0.f) * fog); c += warm * fl * a * (.050f * exp(-r / (w * .85f)) * (.10f / w) + .0075f * exp(-r / .50f)); } }
		return c * (1 - ez(11.55f, 12.0f, S) * 0);
	}
};
