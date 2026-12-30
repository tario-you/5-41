// shim.h : just enough of Unreal's own kinds of number and list for its full-body solver (Plugins/Experimental/FullBodyIK, untouched) to be a small program of its own
#pragma once
#include <vector>
#include <memory>
#include <cmath>
#include <algorithm>
#include <cstdint>
#include <cassert>
using int32 = int32_t; using uint8 = uint8_t; using uint32 = uint32_t;
#define UENUM(...)
#define USTRUCT(...)
#define UPROPERTY(...)
#define GENERATED_BODY(...)
#define PBIK_API
#define UE_API
#define TEXT(x) x
#define DECLARE_CYCLE_STAT(...)
#define SCOPE_CYCLE_COUNTER(...)
#define LLM_SCOPE_BYNAME(...)
#define UE_LOGF(...)
#define check(x) assert(x)
#define ensureMsgf(x, ...) (x)
#define UE_INLINE_GENERATED_CPP_BY_NAME(x) "empty.inl"
#define SMALL_NUMBER (1.e-8f)
#define KINDA_SMALL_NUMBER (1.e-4f)
constexpr int32 INDEX_NONE = -1; constexpr int NAME_None = -1; using FName = int;
struct FVector { double X, Y, Z; FVector() : X(0), Y(0), Z(0) {} FVector(double x, double y, double z) : X(x), Y(y), Z(z) {} static const FVector ZeroVector; double& operator[](int i) { return (&X)[i]; } double operator[](int i) const { return (&X)[i]; }
 FVector operator+(const FVector& o) const { return {X+o.X, Y+o.Y, Z+o.Z}; } FVector operator-(const FVector& o) const { return {X-o.X, Y-o.Y, Z-o.Z}; } FVector operator-() const { return {-X, -Y, -Z}; } FVector operator*(double s) const { return {X*s, Y*s, Z*s}; } FVector operator*(const FVector& o) const { return {X*o.X, Y*o.Y, Z*o.Z}; }
 FVector& operator+=(const FVector& o) { return *this = *this+o; } FVector& operator-=(const FVector& o) { return *this = *this-o; } FVector& operator*=(double s) { return *this = *this*s; } FVector& operator*=(const FVector& o) { return *this = *this*o; }
 double Size() const { return std::sqrt(X*X+Y*Y+Z*Z); } double SizeSquared() const { return X*X+Y*Y+Z*Z; } double Dot(const FVector& o) const { return X*o.X+Y*o.Y+Z*o.Z; } FVector Cross(const FVector& o) const { return {Y*o.Z-Z*o.Y, Z*o.X-X*o.Z, X*o.Y-Y*o.X}; } static double DotProduct(const FVector& a, const FVector& b) { return a.Dot(b); } static FVector CrossProduct(const FVector& a, const FVector& b) { return a.Cross(b); }
 FVector GetSafeNormal() const { double s = SizeSquared(); if (s < 1.e-8) return FVector(); return *this*(1/std::sqrt(s)); } void ToDirectionAndLength(FVector& d, float& l) const { double s = Size(); l = float(s); d = s > 1.e-8 ? *this*(1/s) : FVector(); }
 static FVector VectorPlaneProject(const FVector& v, const FVector& n) { return v - n*v.Dot(n); } FVector GetClampedToMaxSize(double m) const { if (m < 1.e-4) return FVector(); double s = SizeSquared(); return s > m*m ? *this*(m/std::sqrt(s)) : *this; } };
inline const FVector FVector::ZeroVector{}; inline FVector operator*(double s, const FVector& v) { return v*s; }
struct FQuat;
struct FRotator { double Pitch = 0, Yaw = 0, Roll = 0; FRotator() {} FRotator(double p, double y, double r) : Pitch(p), Yaw(y), Roll(r) {} static const FRotator ZeroRotator; FRotator operator*(double s) const { return {Pitch*s, Yaw*s, Roll*s}; } FQuat Quaternion() const; static double Norm(double a) { a = std::fmod(a, 360.); if (a < 0) a += 360; return a > 180 ? a-360 : a; } };
inline const FRotator FRotator::ZeroRotator{};
struct FMath { static float Max(float a, float b) { return a > b ? a : b; } static float Min(float a, float b) { return a < b ? a : b; } static double Pow(double a, double b) { return std::pow(a, b); } static double Sqrt(double a) { return std::sqrt(a); } static double Abs(double a) { return std::fabs(a); } static double Acos(double a) { return std::acos(std::clamp(a, -1., 1.)); } static bool IsNearlyZero(double a) { return std::fabs(a) <= 1.e-8; } static bool IsNearlyEqual(double a, double b) { return std::fabs(a-b) <= 1.e-8; } template<class T> static T Clamp(T v, T a, T b) { return v < a ? a : v < b ? v : b; } static FVector Lerp(const FVector& a, const FVector& b, double t) { return a + (b-a)*t; } static double DegreesToRadians(double d) { return d*M_PI/180; } static double RadiansToDegrees(double r) { return r*180/M_PI; } };
struct FQuat { double X = 0, Y = 0, Z = 0, W = 1; FQuat() {} FQuat(double x, double y, double z, double w) : X(x), Y(y), Z(z), W(w) {} FQuat(const FVector& ax, double a) { double s = std::sin(a/2); X = ax.X*s; Y = ax.Y*s; Z = ax.Z*s; W = std::cos(a/2); } static const FQuat Identity;
 FQuat operator*(const FQuat& q) const { return {W*q.X+X*q.W+Y*q.Z-Z*q.Y, W*q.Y-X*q.Z+Y*q.W+Z*q.X, W*q.Z+X*q.Y-Y*q.X+Z*q.W, W*q.W-X*q.X-Y*q.Y-Z*q.Z}; } FVector RotateVector(const FVector& v) const { FVector q(X, Y, Z), t = q.Cross(v)*2; return v + t*W + q.Cross(t); } FVector operator*(const FVector& v) const { return RotateVector(v); }
 FQuat operator*(double s) const { return {X*s, Y*s, Z*s, W*s}; } FQuat& operator*=(double s) { return *this = *this*s; } FQuat operator+(const FQuat& q) const { return {X+q.X, Y+q.Y, Z+q.Z, W+q.W}; } FQuat& operator+=(const FQuat& q) { return *this = *this+q; } double Size() const { return std::sqrt(X*X+Y*Y+Z*Z+W*W); } void Normalize() { double s = Size(); if (s*s >= 1.e-8) *this = *this*(1/s); else *this = FQuat(); } FQuat GetNormalized() const { FQuat q = *this; q.Normalize(); return q; } FQuat Inverse() const { return {-X, -Y, -Z, W}; }
 FRotator Rotator() const { double t = Z*X-W*Y, yy = 2*(W*Z+X*Y), yx = 1-2*(Y*Y+Z*Z), D = 180/M_PI; FRotator r; r.Yaw = std::atan2(yy, yx)*D; if (t < -.4999995) { r.Pitch = -90; r.Roll = FRotator::Norm(-r.Yaw-2*std::atan2(X, W)*D); } else if (t > .4999995) { r.Pitch = 90; r.Roll = FRotator::Norm(r.Yaw-2*std::atan2(X, W)*D); } else { r.Pitch = std::asin(2*t)*D; r.Roll = std::atan2(-2*(W*X+Y*Z), 1-2*(X*X+Y*Y))*D; } return r; } FVector Euler() const { FRotator r = Rotator(); return {r.Roll, r.Pitch, r.Yaw}; } static FQuat MakeFromEuler(const FVector& e) { return FRotator(e.Y, e.Z, e.X).Quaternion(); }
 static FQuat Between(const FVector& a, const FVector& b, double n) { double w = n + a.Dot(b); FQuat q; if (w >= 1.e-6*n) { FVector c = a.Cross(b); q = FQuat(c.X, c.Y, c.Z, w); } else { q = std::fabs(a.X) > std::fabs(a.Y) ? FQuat(-a.Z, 0, a.X, 0) : FQuat(0, -a.Z, a.Y, 0); } q.Normalize(); return q; } static FQuat FindBetweenNormals(const FVector& a, const FVector& b) { return Between(a, b, 1); } static FQuat FindBetweenVectors(const FVector& a, const FVector& b) { return Between(a, b, std::sqrt(a.SizeSquared()*b.SizeSquared())); }
 static double D4(const FQuat& a, const FQuat& b) { return a.X*b.X+a.Y*b.Y+a.Z*b.Z+a.W*b.W; } static FQuat FastLerp(const FQuat& a, const FQuat& b, double t) { double s = D4(a, b) >= 0 ? 1 : -1; return b*t + a*(s*(1-t)); } static FQuat Slerp(const FQuat& a, const FQuat& b, double t) { double c0 = D4(a, b), c = std::fabs(c0), u, v; if (c < .9999) { double o = std::acos(c), i = 1/std::sin(o); u = std::sin((1-t)*o)*i; v = std::sin(t*o)*i; } else { u = 1-t; v = t; } return (a*u + b*(c0 >= 0 ? v : -v)).GetNormalized(); } };
inline const FQuat FQuat::Identity{}; inline FQuat FRotator::Quaternion() const { double D = M_PI/360, sp = std::sin(Pitch*D), cp = std::cos(Pitch*D), sy = std::sin(Yaw*D), cy = std::cos(Yaw*D), sr = std::sin(Roll*D), cr = std::cos(Roll*D); return {cr*sp*sy-sr*cp*cy, -cr*sp*cy-sr*cp*sy, cr*cp*sy-sr*sp*cy, cr*cp*cy+sr*sp*sy}; }
struct FMatrix { double M[4][4]; }; struct FRotationMatrix { static FMatrix Make(const FQuat& q) { FMatrix m{}; FVector a[3] = {q*FVector(1, 0, 0), q*FVector(0, 1, 0), q*FVector(0, 0, 1)}; for (int i = 0; i < 3; i++) for (int j = 0; j < 3; j++) m.M[i][j] = a[i][j]; return m; } };
struct FTransform { FVector T, S{1, 1, 1}; FQuat R; FVector GetLocation() const { return T; } FQuat GetRotation() const { return R; } FVector GetScale3D() const { return S; } void SetLocation(const FVector& v) { T = v; } void SetRotation(const FQuat& q) { R = q; } void SetScale3D(const FVector& v) { S = v; } };
template<int N> struct TInlineAllocator {};
template<class T, class A = void> struct TArray : std::vector<T> { using V = std::vector<T>; int32 Num() const { return int32(V::size()); } int32 Add(const T& v) { V::push_back(v); return Num()-1; } template<class... X> int32 Emplace(X&&... x) { V::emplace_back(std::forward<X>(x)...); return Num()-1; } void Reset() { V::clear(); } void Empty() { V::clear(); } bool IsEmpty() const { return V::empty(); } void Reserve(int n) { V::reserve(n); } void Sort() { std::stable_sort(V::begin(), V::end()); } bool IsValidIndex(int i) const { return i >= 0 && i < Num(); } template<class F> int32 IndexOfByPredicate(F f) const { for (int i = 0; i < Num(); i++) if (f((*this)[i])) return i; return -1; } };
template<class T> struct TArrayView { T* D; int N; template<class A> TArrayView(TArray<T, A>& a) : D(a.data()), N(a.Num()) {} template<class A> TArrayView(const TArray<T, A>& a) : D(const_cast<T*>(a.data())), N(a.Num()) {} int Num() const { return N; } T& operator[](int i) const { return D[i]; } };
template<class T> struct TSharedPtr : std::shared_ptr<T> { using std::shared_ptr<T>::shared_ptr; TSharedPtr() {} template<class U> TSharedPtr(const TSharedPtr<U>& o) : std::shared_ptr<T>(o) {} T* Get() const { return std::shared_ptr<T>::get(); } };
template<class T, class... X> TSharedPtr<T> MakeShared(X&&... x) { TSharedPtr<T> p; p.reset(new T(std::forward<X>(x)...)); return p; }
namespace Algo { template<class C> void Reverse(C& c) { std::reverse(c.begin(), c.end()); } }
