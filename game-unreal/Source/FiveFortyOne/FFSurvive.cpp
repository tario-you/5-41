// The day you get through. It is a lovely morning, and there is nothing whatever the matter with it
#include "FFStage.h"
#include "FFCountry.h"
#include "FFHero.h"
#include "FFHud.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/Engine.h"
#include "Engine/GameViewportClient.h"
#include "FFDesk.h"

FFBeat AFFStage::Survive()
{
	FFFCountry& K = *Cn; Realm::FCountry& S = K.S; AFFHero& M = *Me; const std::shared_ptr<const Realm::FCountry> Was = S.Snap(); TSharedRef<bool> bAsked = MakeShared<bool>(false); W->Black = 1; M.Lid = M.LidWant = 1; Hush(); Music(nullptr); co_await C.Wait(.6f);
	co_await Card(FString(), TEXT("You survive"), TEXT("It turns out that was all somebody else. You’re fine. Everybody’s fine."), 4.8f); co_await C.Wait(1.1f);
	S.Hunger = S.Unrest = S.Sleepless = S.Tension = 0; S.Belief = S.Health = 100; K.Goal.Empty(); K.Wrong = 1; W->bOwn = true; K.Speed = 1; Music(TEXT("warm")); W->Black = 0; K.bOn = true; K.Slip(TEXT("It’s a lovely morning. Everyone you’ve ever been is out in it."), 0, 9); co_await Lids(0, 2);
	UStaticMeshComponent* Sea = K.Sea.Get(); const FVector Low = Sea ? Sea->GetRelativeLocation() : FVector::ZeroVector; float Tt = 0; int32 Done = 0; if (M.bRobot) After(FParse::Param(FCommandLine::Get(), TEXT("FFDrown")) ? 99 : 41, [bAsked] { *bAsked = true; });
	auto Says = [&K, this, bAsked](const TCHAR* L, float Life = 13) { K.Slip(L, 2, Life, [bAsked] { *bAsked = true; }); Call(TEXT("Clock"), L); };
	while (Tt < 54 && !*bAsked)
	{
		co_await C.Wait(0); const float Now = C.Real; Tt += Now; S.Killed = S.Starved = S.Passed = S.Unburied = 0; const float Q = FMath::Clamp((Tt - 10) / 40, 0.f, 1.f); M.Tilt = FMath::Sin(T * .7f) * .055f * Q; M.Double = .13f * Q; M.Blur = .06f * Q * (1 + FMath::Sin(T * 1.9f)); if (Sea) Sea->SetRelativeLocation(Low + FVector(0, 0, FMath::Max(0.f, Tt - 14) * 11 /* in the streets at 24 s, a metre deep when it is said */));
		auto Once = [&Done, Tt](float At_, int32 Bit) { if (Tt < At_ || (Done & Bit)) return false; Done |= Bit; return true; };
		if (Once(5, 1)) Says(TEXT("Well done. You’re the only one who ever has.")); if (Once(13, 2)) Says(TEXT("Nobody’s died all day. I’ve just been stood here.")); if (Once(21, 4)) { Music(TEXT("dread")); K.Slip(TEXT("The tower clock is running very smoothly. It’s running backwards, but smoothly."), 0, 13); } if (Once(33, 8)) K.Slip(TEXT("The sea is up to the second floor. Nobody seems to mind."), 1, 14); if (Once(36, 16)) Says(TEXT("You could always ask me."), 20);
	}
	const bool b = *bAsked; if (b) { K.Slip(TEXT("Yes."), 2, 6); Call(TEXT("Clock"), TEXT("Yes.")); Sfx(TEXT("bell")); co_await C.Wait(2.3f); W->White = 1; co_await C.Wait(.16f); } else { Sfx(TEXT("gasp")); Sfx(TEXT("slosh"), 1.2f); } K.bOn = false; co_await Lids(1, .4f); W->Black = 1; W->White = 0; M.Tilt = M.Double = M.Blur = 0; if (Sea) Sea->SetRelativeLocation(Low); K.Wrong = 0; Hush(); Music(nullptr);
	S.Thaw(*Was); if (b) S.Fx({{"lucid", 16}, {"belief", 6}}); else S.Fx({{"belief", -7}, {"sleepless", 6}}); Past().Add(TEXT("asked"), b ? TEXT("yes") : TEXT("no")); if (GEngine && GEngine->GameViewport && K.Desk) GEngine->GameViewport->RemoveViewportWidgetContent(K.Desk.ToSharedRef()); K.Desk.Reset(); UE_LOG(LogTemp, Display, TEXT("541| survived, and %s"), b ? TEXT("asked") : TEXT("drowned"));
	W->bOwn = false; co_await C.Wait(.7f); co_await Card(FString(), b ? TEXT("You asked") : TEXT("You drowned in a very nice country"), FString(b ? TEXT("Hardly anybody asks.") : TEXT("The tower clock was running backwards the whole time.")) + FString::Printf(TEXT(" You’re %d down."), Upstairs().Num()), 4.4f); co_await C.Wait(1); Leave();
}
