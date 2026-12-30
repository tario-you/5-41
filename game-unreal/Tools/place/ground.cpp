// ground.cpp : the ground he walks on, out of FFLand.h itself, for whoever shapes the mud. In: nx, nz, then the xs and the zs (metres, doubles); out: Field, Camp and the holes' water line
#include "../../Source/FiveFortyOne/FFLand.h"
#include <cstdio>
int main(int, char** v) { FILE* f = fopen(v[1], "rb"); int32 n[2]; fread(n, 4, 2, f); std::vector<double> x(n[0]), z(n[1]); fread(x.data(), 8, n[0], f); fread(z.data(), 8, n[1], f); fclose(f); f = fopen(v[2], "wb"); std::vector<float> r(size_t(n[0]) * 2);
	for (int32 j = 0; j < n[1]; j++) { for (int32 i = 0; i < n[0]; i++) { r[i] = float(FFLand::Field(x[i], z[j])); r[n[0] + i] = float(FFLand::Camp(x[i], z[j])); } fwrite(r.data(), 4, r.size(), f); } fclose(f); if (v[3]) { f = fopen(v[3], "w"); for (auto& h : FFLand::Holes()) fprintf(f, "%f %f %f %f\n", h.X, h.Z, h.R, h.D); fclose(f); } return 0; }
