// The game's sound on a full Mac. The engine mixes 21 ms at a time and has two of them in hand; its thread for that is an ordinary one, and when every core was taken it came too late: 24 to 30 holes a minute, up to 0.8 s long (12-29, 10:12 PM).
// So the thread that mixes gets the class the Mac keeps for sound (what a music program's own thread has): served before anything that only reckons, for as long as it takes, a millisecond or two in twenty-one. With it go two lines in Config/DefaultEngine.ini: it mixes the voices and reads their next tenth of a second by itself, instead of handing both to the workers that draw and waiting for them
#include "CoreMinimal.h"
#include "AudioDevice.h"
#include "Engine/Engine.h"
#include "Misc/DelayedAutoRegister.h"
#if PLATFORM_MAC
#include <mach/mach.h>
#include <mach/mach_time.h>
#include <mach/thread_policy.h>
#include <pthread.h>

static FDelayedAutoRegisterHelper FFRealTime(EDelayedRegisterRunPhase::EndOfEngineInit, []
{
	FAudioDevice* D = GEngine ? GEngine->GetMainAudioDeviceRaw() : nullptr; if (!D) return;
	D->AddPreRenderDelegate(FOnAudioDevicePreRender::FDelegate::CreateLambda([Rate = double(D->GetSampleRate())](const FAudioDeviceRenderInfo& I)   // on the mixing thread itself, before every block; a new device (headphones put on) brings a new thread, which gets it as well
	{
		static thread_local bool bDone = false; if (bDone) return; bDone = true;
		mach_timebase_info_data_t B; mach_timebase_info(&B); const double K = 1e9 * B.denom / B.numer, Block = I.NumFrames / FMath::Max(Rate, 8000.); thread_time_constraint_policy_data_t P; P.period = uint32(Block * K); P.computation = uint32(.004 * K); P.constraint = uint32(.6 * Block * K); P.preemptible = 1;
		const kern_return_t R = thread_policy_set(pthread_mach_thread_np(pthread_self()), THREAD_TIME_CONSTRAINT_POLICY, reinterpret_cast<thread_policy_t>(&P), THREAD_TIME_CONSTRAINT_POLICY_COUNT);
		UE_LOG(LogTemp, Display, TEXT("541| the sound is mixed in real time, %.1f ms at a time: %s"), Block * 1e3, R == KERN_SUCCESS ? TEXT("yes") : TEXT("the Mac says no"));
	}));
});
#endif
