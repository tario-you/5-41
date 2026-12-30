// dawn.cpp : draws dawn.hlsl without Unreal: ./dawn OUT.ppm W H T BOOM YAW PITCH FOV
#define main night_main
#include "night.cpp"
#undef main
#include "dawn.hlsl"
int main(int n, char** a)
{
	int W = atoi(a[2]), H = atoi(a[3]); float T = atof(a[4]), Boom = atof(a[5]), yaw = atof(a[6]), pit = atof(a[7]), f = std::tan(atof(a[8]) * .5 * M_PI / 180); std::vector<unsigned char> o(W * H * 3); std::vector<std::thread> th; const int SS = 2; std::vector<float3> P(W * H);
	for (int k = 0; k < 4; k++) th.emplace_back([&, k] { FDawn N; N.T = T; N.S = T; N.Boom = Boom; N.Px = 2 * f / W; N.Mx = -9; for (int y = k; y < H; y += 4) for (int x = 0; x < W; x++) { float3 c; for (int s = 0; s < SS * SS; s++) { float u = ((x + (s % SS + .5) / SS) / W * 2 - 1) * f, v = (1 - (y + (s / SS + .5) / SS) / H * 2) * f * H / W; float dy = v * std::cos(pit) + std::sin(pit), dz0 = std::cos(pit) - v * std::sin(pit), dx = u * std::cos(yaw) + dz0 * std::sin(yaw), dz = dz0 * std::cos(yaw) - u * std::sin(yaw), l = 1 / std::sqrt(dx * dx + dy * dy + dz * dz); c = c + N.see(dx * l, dy * l, dz * l, 0) * (1.f / (SS * SS)); } P[y * W + x] = c; } }); for (auto& t : th) t.join();
	auto tm = [](float x) { x *= 1.9f; x = (x * (2.51f * x + .03f)) / (x * (2.43f * x + .59f) + .14f); return std::pow(saturate(x), 1 / 2.2f); }; for (int i = 0; i < W * H; i++) { float3 c = P[i]; o[i * 3] = tm(c.x) * 255; o[i * 3 + 1] = tm(c.y) * 255; o[i * 3 + 2] = tm(c.z) * 255; } FILE* F = fopen(a[1], "wb"); fprintf(F, "P6\n%d %d\n255\n", W, H); fwrite(o.data(), 1, o.size(), F); fclose(F);
}
