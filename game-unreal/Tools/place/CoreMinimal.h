// just enough of Unreal to run FFLand.h by itself
#pragma once
#include <cmath>
#include <vector>
#include <cstdint>
#include <functional>
#include <algorithm>
typedef uint32_t uint32; typedef int32_t int32;
#define UE_DOUBLE_PI 3.141592653589793238462643383279502884197169399
namespace FMath { inline double Sin(double a) { return std::sin(a); } inline double Floor(double a) { return std::floor(a); } inline double Sqrt(double a) { return std::sqrt(a); } inline double Abs(double a) { return std::fabs(a); } inline double Max(double a, double b) { return a > b ? a : b; } inline double Clamp(double v, double a, double b) { return v < a ? a : v > b ? b : v; } }
template <class T> struct TArray : std::vector<T> { void Add(const T& t) { this->push_back(t); } };
template <class T> using TFunctionRef = std::function<T>;
struct FQuat; struct FVector { double X, Y, Z; FVector(double a, double b, double c) : X(a), Y(b), Z(c) {} FVector operator+(const FVector& o) const { return {X + o.X, Y + o.Y, Z + o.Z}; } FVector operator-(const FVector& o) const { return {X - o.X, Y - o.Y, Z - o.Z}; } FVector GetSafeNormal() const { return *this; } static const FVector UpVector; };
struct FQuat { FVector RotateVector(FVector v) const { return v; } static FQuat FindBetweenNormals(FVector, FVector) { return {}; } FQuat operator*(const FQuat&) const { return {}; } };
struct FTransform { FTransform() {} FTransform(FQuat, FVector) {} void Blend(const FTransform&, const FTransform&, float) {} };
