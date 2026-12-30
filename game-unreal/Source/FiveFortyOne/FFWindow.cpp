// The full screen that never comes. When the Mac refuses a window its full screen (it does while the screen is locked), the engine waits for it without an end, before the first picture:
// FMacWindow::WaitForFullScreenTransition stood there for 40 seconds until the test was over (12-28, 6:08 AM). Whoever has waited ten seconds goes on in a window
#include "CoreMinimal.h"
#if PLATFORM_MAC
#include "Mac/CocoaWindow.h"
#include "Misc/CommandLine.h"
#include "Misc/Parse.h"
#include <dispatch/dispatch.h>

static void FFLookAtWindows()
{
	static int32 Waited = 0; bool bWaits = false; Class Ours = NSClassFromString(@"FCocoaWindow");   // (by its name: the editor does not hand the class out)
	if (Ours) for (NSWindow* W in [NSApp windows])
	{
		if (![W isKindOfClass:Ours]) continue; FCocoaWindow* F = (FCocoaWindow*)W; if ([F windowMode] == F.TargetWindowMode) continue;
		bWaits = true; if (++Waited < 10) continue;
		F.TargetWindowMode = [F windowMode]; Waited = 0; UE_LOG(LogTemp, Display, TEXT("541| the Mac gives no full screen: on in a window"));
	}
	if (!bWaits) Waited = 0;
	// -FFEnd=60: a test closes itself after so many seconds. One on the real screen was to be closed by its script, and the Mac makes our scripts stand still while a game is in front: it stayed up a minute too long (12-28, 6:55 PM)
	{ static int32 Up = 0; int32 End = 0; if (++Up > 1 && FCommandLine::IsInitialized() && FParse::Value(FCommandLine::Get(), TEXT("FFEnd="), End) && End > 0 && Up >= End) { UE_LOG(LogTemp, Display, TEXT("541| ends by itself after %d s"), Up); FPlatformMisc::RequestExit(false); return; } }
	dispatch_after(dispatch_time(DISPATCH_TIME_NOW, NSEC_PER_SEC), dispatch_get_main_queue(), ^{ FFLookAtWindows(); });
}
// before anything of the engine runs: the first window is made long before the game's own code is asked for
static struct FFFWatch { FFFWatch() { dispatch_after(dispatch_time(DISPATCH_TIME_NOW, NSEC_PER_SEC), dispatch_get_main_queue(), ^{ FFLookAtWindows(); }); } } FFWatch;
#endif
