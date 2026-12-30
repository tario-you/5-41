#pragma once
#include "CoreMinimal.h"
#include <coroutine>

// A scene is written down the way it happens: co_await Sleep(1.2f); co_await Until([&]{ return bUp; }); co_await Tween(.4f, [&](float K){ ... });
struct FFBeat
{
	struct promise_type
	{
		std::coroutine_handle<> Parent;
		FFBeat get_return_object() { return FFBeat(std::coroutine_handle<promise_type>::from_promise(*this)); }
		std::suspend_always initial_suspend() noexcept { return {}; }
		struct FLast { bool await_ready() noexcept { return false; } void await_resume() noexcept {} std::coroutine_handle<> await_suspend(std::coroutine_handle<promise_type> Mine) noexcept { return Mine.promise().Parent ? Mine.promise().Parent : std::noop_coroutine(); } };
		FLast final_suspend() noexcept { return {}; }
		void return_void() {}
		void unhandled_exception() {}
	};
	std::coroutine_handle<promise_type> H;
	FFBeat() {}
	explicit FFBeat(std::coroutine_handle<promise_type> In) : H(In) {}
	FFBeat(FFBeat&& O) noexcept : H(O.H) { O.H = {}; }
	FFBeat& operator=(FFBeat&& O) noexcept { if (H) H.destroy(); H = O.H; O.H = {}; return *this; }
	FFBeat(const FFBeat&) = delete; FFBeat& operator=(const FFBeat&) = delete;
	~FFBeat() { if (H) H.destroy(); }
	bool Done() const { return !H || H.done(); }
	// awaiting another beat runs it now and carries on when it ends
	bool await_ready() const { return Done(); }
	std::coroutine_handle<> await_suspend(std::coroutine_handle<> Who) { H.promise().Parent = Who; return H; }
	void await_resume() {}
};

// Everything that is waiting for something
class FFClock
{
public:
	struct FWait { TFunction<bool(float)> Ready; std::coroutine_handle<> Who; };
	struct FHold { FFClock& C; TFunction<bool(float)> Ready; bool await_ready() { return false; } void await_suspend(std::coroutine_handle<> W) { C.New.Add({MoveTemp(Ready), W}); } void await_resume() {} };
	float Real = 0; // this frame, on the clock on the wall
	FHold Wait(float S) { return {*this, [this, S](float) mutable { return (S -= Real) <= 0; }}; }
	FHold WaitOr(TFunction<bool()> F, float S) { return {*this, [this, F = MoveTemp(F), S](float) mutable { return (S -= Real) <= 0 || F(); }}; }
	FHold Until(TFunction<bool()> F) { return {*this, [F = MoveTemp(F)](float) { return F(); }}; }
	FHold Sleep(float S) { return {*this, [S](float Dt) mutable { return (S -= Dt) <= 0; }}; }
	FHold Tween(float S, TFunction<void(float)> F, bool bSmooth = true) { return {*this, [S, F = MoveTemp(F), T = 0.f, bSmooth](float Dt) mutable { T = S > 0 ? FMath::Min(1.f, T + Dt / S) : 1; F(bSmooth ? T * T * (3 - 2 * T) : T); return T >= 1; }}; }
	// first of several: Until with a time limit
	FHold UntilOr(TFunction<bool()> F, float S) { return {*this, [F = MoveTemp(F), S](float Dt) mutable { return (S -= Dt) <= 0 || F(); }}; }
	void Run(FFBeat B) { if (B.Done()) return; auto H = B.H; Live.Add(MakeUnique<FFBeat>(MoveTemp(B))); H.resume(); }
	void Tick(float Dt)
	{
		On.Append(MoveTemp(New)); New.Reset();
		TArray<FWait> Now = MoveTemp(On); On.Reset(); TArray<std::coroutine_handle<>> Go;
		for (FWait& W : Now) { if (W.Ready(Dt)) Go.Add(W.Who); else On.Add(MoveTemp(W)); }
		for (auto& H : Go) H.resume();
		Live.RemoveAll([](const TUniquePtr<FFBeat>& B) { return B->Done(); });
	}
	void Stop() { New.Reset(); On.Reset(); Live.Reset(); }
private:
	TArray<FWait> On, New; TArray<TUniquePtr<FFBeat>> Live;
};
