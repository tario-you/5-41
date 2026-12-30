#include "FiveFortyOne.h"
#include "Modules/ModuleManager.h"
#include "Async/Fundamental/Scheduler.h"
#include "HAL/PlatformAffinity.h"
#include "Misc/CommandLine.h"
#include "Misc/Parse.h"
#if PLATFORM_MAC
#include <dispatch/dispatch.h>
#include <objc/message.h>
#include <objc/runtime.h>
#endif
// Unreal has the Mac look for wireless game controllers from the moment it starts, and never tells it to stop. His keyboard is on the same radio, and on 12-28 it went dead five times in the first five minutes he played. Nothing here needs a controller
void FFQuietRadio()
{
#if PLATFORM_MAC
	dispatch_async(dispatch_get_main_queue(), ^{ if (Class C = objc_getClass("GCController")) reinterpret_cast<void (*)(id, SEL)>(objc_msgSend)(reinterpret_cast<id>(C), sel_registerName("stopWirelessControllerDiscovery")); });
#endif
}
// After a restart macOS opens again whatever was open when it went down. A game does not come back by itself: on 12-28 at 2:26 AM it came back as an empty editor nobody had asked for, and held 5 GB of his memory
static void NotAgain()
{
#if PLATFORM_MAC
	dispatch_async(dispatch_get_main_queue(), ^{ if (Class C = objc_getClass("NSApplication")) if (id App = reinterpret_cast<id (*)(id, SEL)>(objc_msgSend)(reinterpret_cast<id>(C), sel_registerName("sharedApplication"))) reinterpret_cast<void (*)(id, SEL)>(objc_msgSend)(App, sel_registerName("disableRelaunchOnLogin")); });
#endif
}

// Unreal gives a game four helper threads on a Mac, whatever the machine (GenericPlatformMisc.cpp, MaxGameThreads), and one of them always waits for the graphics chip. The thread that makes the picture stood waiting for the other three: 32 of 61 ms in a long frame of the charge (12-28, 7:55 AM). The same work on ten, where there are cores for it. -FFHelpers=4: as it was
static void MoreHelpers()
{
	const int32 Cores = FPlatformMisc::NumberOfCores(); int32 N = Cores >= 14 ? 10 : Cores >= 10 ? 7 : 4, Rank = 2; FParse::Value(FCommandLine::Get(), TEXT("FFHelpers="), N); FParse::Value(FCommandLine::Get(), TEXT("FFRank="), Rank); if (N < 1 || !IsRunningGame()) return;
	// their rank: Unreal starts them a step below every ordinary program (30 against 31), so on a Mac that compiles something meanwhile a frame waited for the last of them for up to 395 ms while the whole of it was 45 ms of work (12-28, 8:17 AM). A game somebody is playing goes before what nobody is looking at
	static const EThreadPriority Front[] = {TPri_SlightlyBelowNormal, TPri_AboveNormal, TPri_Highest}, Back[] = {TPri_BelowNormal, TPri_Normal, TPri_AboveNormal}; Rank = FMath::Clamp(Rank, 0, 2);
	const int32 Fast = N >= 10 ? 3 : 2; LowLevelTasks::FScheduler::Get().RestartWorkers(FMath::Min(Fast, N), FMath::Max(1, N - Fast), FThread::NonForkable, Front[Rank], Back[Rank]); UE_LOG(LogTemp, Display, TEXT("541| %d helpers on %d cores, rank %d"), int32(LowLevelTasks::FScheduler::Get().GetNumWorkers()), Cores, Rank);
}

class FFiveFortyOneModule : public FDefaultGameModuleImpl { public: virtual void StartupModule() override { MoreHelpers(); FFQuietRadio(); NotAgain(); } };
IMPLEMENT_PRIMARY_GAME_MODULE(FFiveFortyOneModule, FiveFortyOne, "FiveFortyOne");

// Unreal's profiler opens a port to the whole network in every game that is not a shipping one, and the Mac's firewall then asks about each newly packed app, in the middle of whatever he is doing (12-28, 2:21 and 2:31 PM). Nothing here is for other computers: whoever wants a port gets it on this Mac alone
#if PLATFORM_MAC && IS_MONOLITHIC
#include <dlfcn.h>
#include <netinet/in.h>
#include <sys/socket.h>
extern "C" int bind(int Socket, const struct sockaddr* At, socklen_t Size)
{
	using FBind = int (*)(int, const struct sockaddr*, socklen_t); static const FBind Real = reinterpret_cast<FBind>(dlsym(RTLD_NEXT, "bind"));
	if (At && At->sa_family == AF_INET && Size >= sizeof(sockaddr_in)) { sockaddr_in Q; FMemory::Memcpy(&Q, At, sizeof(Q)); if (Q.sin_addr.s_addr == htonl(INADDR_ANY)) { Q.sin_addr.s_addr = htonl(INADDR_LOOPBACK); return Real(Socket, reinterpret_cast<const struct sockaddr*>(&Q), sizeof(Q)); } }
	return Real(Socket, At, Size);
}
#endif
