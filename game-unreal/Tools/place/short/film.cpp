// film.cpp : a whole shot drawn without Unreal, raw pictures to stdout: ./film s10|s02|s21 W H FPS SECS THREADS | ffmpeg -f rawvideo -pix_fmt rgb24 -s WxH -r FPS -i - ...
#define main night_main
#include "night.cpp"
#undef main
#include "dawn.hlsl"
#include <atomic>
#include <string>
static float N1(float x) { FNight n; return n.n1(x) * 2 - 1; }
int main(int n, char** a)
{
	const std::string Sh = a[1]; const bool day = Sh == "s10"; const int W = atoi(a[2]), H = atoi(a[3]), fps = atoi(a[4]), th = atoi(a[6]); const float secs = atof(a[5]); const int F = int(fps * secs + .5f); std::vector<float3> P(W * H), B(W * H), C(W * H); std::vector<unsigned char> o(W * H * 3);
	auto par = [&](auto fn) { std::vector<std::thread> t; std::atomic<int> at{0}; for (int k = 0; k < th; k++) t.emplace_back([&] { for (int y; (y = at++) < H;) fn(y); }); for (auto& x : t) x.join(); };
	for (int i = 0; i < F; i++)
	{
		const float s = float(i) / fps, boom = day ? s - 3.6f : Sh == "s21" ? s - 4.15f : -1, late = day ? .40f : .68f; float yaw = day ? -.02f : .025f, pit = day ? .075f : -.045f, fov = day ? 30 - .8f * s / secs : 32 - .35f * s / secs; if (boom > late && boom < late + 1.1f) { const float k = .0032f * (late + 1.1f - boom); yaw += k * N1(s * 17); pit += k * N1(s * 19 + 40); }
		const float f = std::tan(fov * .5 * M_PI / 180), lamp = (Sh == "s21" ? 2.1f : 1.05f) * (1 + .05f * N1(s * 1.7f) + .03f * N1(s * 5.3f + 9)); static const float J[3][2] = {{.17f, .30f}, {.52f, .83f}, {.84f, .48f}};
		par([&](int y) { FNight G; G.T = 40 + s; G.Lamp = lamp; G.Boom = boom < 0 ? -1 : boom; G.D = 235; G.Lx = 24; G.Ly = 5.2; G.Px = 2 * f / W; FDawn N; N.T = 1 + s; N.S = s; N.Boom = boom < 0 ? -1 : boom; N.Px = 2 * f / W; N.Mx = -9;
			for (int x = 0; x < W; x++) { float3 c; for (int q = 0; q < 3; q++) { const float u = ((x + J[q][0]) / W * 2 - 1) * f, v = (1 - (y + J[q][1]) / H * 2) * f * H / W, dy = v * std::cos(pit) + std::sin(pit), d0 = std::cos(pit) - v * std::sin(pit), dx = u * std::cos(yaw) + d0 * std::sin(yaw), dz = d0 * std::cos(yaw) - u * std::sin(yaw), l = 1 / std::sqrt(dx * dx + dy * dy + dz * dz); float3 k = day ? N.see(dx * l, dy * l, dz * l, 0) : G.see(0, 5.4, dx * l, dy * l, dz * l, x * 1.13f + y * 7.7f + q * 3.1f); c = c + float3(min(k.x, 40.f), min(k.y, 40.f), min(k.z, 40.f)) * (1.f / 3); } P[y * W + x] = c; } });
		const int R = W / 40; std::vector<float> g(2 * R + 1); for (int k = -R; k <= R; k++) g[k + R] = std::exp(-3.f * k * k / (R * R)) + .15f * std::exp(-std::abs(k) / (R * .4f)); par([&](int y) { for (int x = 0; x < W; x++) { float3 s; float w = 0; for (int k = -R; k <= R; k++) { const int q = x + k; if (q < 0 || q >= W) continue; s = s + P[y * W + q] * g[k + R]; w += g[k + R]; } B[y * W + x] = s * (1 / w); } }); par([&](int y) { for (int x = 0; x < W; x++) { float3 s; float w = 0; for (int k = -R; k <= R; k++) { const int q = y + k; if (q < 0 || q >= H) continue; s = s + B[q * W + x] * g[k + R]; w += g[k + R]; } C[y * W + x] = s * (1 / w); } });
		const float gain = day ? 1.75f : 4.2f; auto tm = [gain](float x) { x *= gain; x = (x * (2.51f * x + .03f)) / (x * (2.43f * x + .59f) + .14f); return std::pow(saturate(x), 1 / 2.2f); }; par([&](int y) { FNight G; for (int x = 0; x < W; x++) { const int j = y * W + x; const float ux = 2.f * x / W - 1, uy = 2.f * y / H - 1, vg = 1 - .20f * (ux * ux + uy * uy), gr = (G.h2(x + i * 13.1f, y + i * 7.7f) - .5f) * 3.2f; const float3 c = (P[j] * .95f + C[j] * .07f) * vg; const float v[3] = {tm(c.x), tm(c.y), tm(c.z)}; for (int k = 0; k < 3; k++) o[j * 3 + k] = (unsigned char)(std::fmin(255.f, std::fmax(0.f, v[k] * 255 + gr + .5f))); } });
		fwrite(o.data(), 1, o.size(), stdout);
	}
}
