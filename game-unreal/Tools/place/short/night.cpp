// night.cpp : draws night.hlsl without Unreal. clang++ -O3 night.cpp -o night; ./night OUT.ppm W H T LAMP BOOM YAW PITCH FOV
#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <vector>
#include <thread>
struct float3 { float x, y, z; float3() : x(0), y(0), z(0) {} float3(float a, float b, float c) : x(a), y(b), z(c) {} }; typedef float& out_float;
inline float3 operator+(float3 a, float3 b) { return {a.x + b.x, a.y + b.y, a.z + b.z}; } inline float3 operator*(float3 a, float k) { return {a.x * k, a.y * k, a.z * k}; }
inline float frac(float x) { return x - std::floor(x); } inline float saturate(float x) { return x < 0 ? 0 : x > 1 ? 1 : x; } inline float lerp(float a, float b, float t) { return a + (b - a) * t; } inline float3 lerp(float3 a, float3 b, float t) { return a + (b + a * -1.f) * t; } inline float smoothstep(float a, float b, float x) { float t = saturate((x - a) / (b - a)); return t * t * (3 - 2 * t); }
using std::sin; using std::cos; using std::exp; using std::sqrt; using std::floor; using std::abs; using std::log; using std::pow; inline float max(float a, float b) { return a > b ? a : b; } inline float max(double a, float b) { return a > b ? a : b; } inline float max(float a, double b) { return a > b ? a : b; } inline float max(double a, double b) { return a > b ? a : b; } inline float min(float a, float b) { return a < b ? a : b; }
#include "night.hlsl"
int main(int n, char** a)
{
	int W = atoi(a[2]), H = atoi(a[3]); float T = atof(a[4]), Lamp = atof(a[5]), Boom = atof(a[6]), yaw = atof(a[7]), pit = atof(a[8]), fov = atof(a[9]), f = std::tan(fov * .5 * M_PI / 180); std::vector<unsigned char> o(W * H * 3); std::vector<std::thread> th; const int SS = 3;
	std::vector<float3> P(W * H); for (int k = 0; k < 4; k++) th.emplace_back([&, k] { FNight N; N.T = T; N.Lamp = Lamp; N.Boom = Boom; N.D = 235; N.Lx = 24; N.Ly = 5.2; N.Px = 2 * f / W; for (int y = k; y < H; y += 4) for (int x = 0; x < W; x++) { float3 c; for (int s = 0; s < SS * SS; s++) { float u = ((x + (s % SS + .5) / SS) / W * 2 - 1) * f, v = (1 - (y + (s / SS + .5) / SS) / H * 2) * f * H / W; float dy = v * std::cos(pit) + std::sin(pit), dz0 = std::cos(pit) - v * std::sin(pit), dx = u * std::cos(yaw) + dz0 * std::sin(yaw), dz = dz0 * std::cos(yaw) - u * std::sin(yaw), l = 1 / std::sqrt(dx * dx + dy * dy + dz * dz); c = c + N.see(0, 5.4, dx * l, dy * l, dz * l, x * 1.13 + y * 7.7 + s * 3.1) * (1.f / (SS * SS)); } P[y * W + x] = c; } }); for (auto& t : th) t.join();
	// a little bloom and a film's shoulder, near enough to Unreal's
	std::vector<float3> B(W * H), C(W * H); int R = W / 40; for (int y = 0; y < H; y++) for (int x = 0; x < W; x++) { float3 s; float w = 0; for (int i = -R; i <= R; i++) { int q = x + i; if (q < 0 || q >= W) continue; float g = std::exp(-3.f * i * i / (R * R)) + .15f * std::exp(-std::abs(i) / (R * .4f)); s = s + P[y * W + q] * g; w += g; } B[y * W + x] = s * (1 / w); } for (int y = 0; y < H; y++) for (int x = 0; x < W; x++) { float3 s; float w = 0; for (int i = -R; i <= R; i++) { int q = y + i; if (q < 0 || q >= H) continue; float g = std::exp(-3.f * i * i / (R * R)) + .15f * std::exp(-std::abs(i) / (R * .4f)); s = s + B[q * W + x] * g; w += g; } C[y * W + x] = s * (1 / w); }
	auto tm = [](float x) { x *= 4.2f; x = (x * (2.51f * x + .03f)) / (x * (2.43f * x + .59f) + .14f); return std::pow(saturate(x), 1 / 2.2f); }; for (int i = 0; i < W * H; i++) { float3 c = P[i] * .93f + C[i] * .10f; o[i * 3] = tm(c.x) * 255; o[i * 3 + 1] = tm(c.y) * 255; o[i * 3 + 2] = tm(c.z) * 255; }
	FILE* F = fopen(a[1], "wb"); fprintf(F, "P6\n%d %d\n255\n", W, H); fwrite(o.data(), 1, o.size(), F); fclose(F);
}
