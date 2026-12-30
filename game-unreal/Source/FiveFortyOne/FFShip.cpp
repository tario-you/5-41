// What a Shipping build leaves out and we still need: how it ran (our own lines, in ~/Library/Logs/FiveFortyOne/541.log, or where -abslog= says), and the few start options our test players use. Nothing here is in any other build
#include "FFShip.h"
#if UE_BUILD_SHIPPING
#include "Engine/Engine.h"
#include "HAL/FileManager.h"
#include "HAL/IConsoleManager.h"
#include "Misc/CommandLine.h"
#include "Misc/ConfigCacheIni.h"
#include "Misc/CoreDelegates.h"
#include "Misc/DelayedAutoRegister.h"
#include "Misc/Parse.h"
#include "Misc/Paths.h"
#include "UObject/UObjectGlobals.h"

static FArchive* Open()
{
	IFileManager& F = IFileManager::Get(); FString P; if (!FParse::Value(FCommandLine::Get(), TEXT("abslog="), P)) { const FString D = FString(FPlatformProcess::UserHomeDir()) / TEXT("Library/Logs/FiveFortyOne"); F.MakeDirectory(*D, true); P = D / TEXT("541.log"); if (F.FileExists(*P)) F.Move(*(D / TEXT("541-before.log")), *P, true, true); }
	return F.CreateFileWriter(*P, FILEWRITE_AllowRead);
}
void FFWrite(const FString& Line)
{
	if (!Line.StartsWith(TEXT("541|"), ESearchCase::CaseSensitive)) return; static FCriticalSection Door; FScopeLock In(&Door); static FArchive* To = Open(); static int64 Put = 0; if (!To || Put > 4 << 20) return;   // (four megabytes at most: a long evening is a few hundred thousand)
	const FDateTime N = FDateTime::UtcNow(); const FTCHARToUTF8 U(*FString::Printf(TEXT("[%s:%03d][%3d]LogTemp: Display: %s\n"), *N.ToString(TEXT("%Y.%m.%d-%H.%M.%S")), N.GetMillisecond(), int32(GFrameCounter % 1000), *Line)); To->Serialize(const_cast<ANSICHAR*>(reinterpret_cast<const ANSICHAR*>(U.Get())), U.Length()); To->Flush(); Put += U.Length();
}
// the first line, before the first picture: whoever started it sees that it begins
static FDelayedAutoRegisterHelper FFFirst(EDelayedRegisterRunPhase::FileSystemReady, [] { FFWrite(FString::Printf(TEXT("541| Shipping, his things in %s"), *FPaths::ConvertRelativePathToFull(FPaths::ProjectSavedDir()))); });
// which place is loaded, in the words of the engine's own log (Tools/run/through.sh counts them), and the last word when it breaks
static FDelayedAutoRegisterHelper FFPlaces(EDelayedRegisterRunPhase::ObjectSystemReady, []
{
	FCoreUObjectDelegates::PreLoadMap.AddLambda([](const FString& Map) { FFWrite(TEXT("541| LoadMap: ") + Map); });
	FCoreDelegates::OnHandleSystemError.AddLambda([] { FFWrite(TEXT("541| Fatal error: it broke here")); });
});
// The full screen every Mac app has, and every point of a Retina screen: ship-app.sh gives the other kind these two at the start, where Shipping reads none. From here they need no content of their own: one packing serves both kinds
static FDelayedAutoRegisterHelper FFScreen(EDelayedRegisterRunPhase::IniSystemReady, []
{
	if (IConsoleVariable* C = IConsoleManager::Get().FindConsoleVariable(TEXT("r.FullScreenMode"))) C->Set(1, ECVF_SetByConsole);
	if (GConfig) GConfig->SetBool(TEXT("/Script/Engine.UserInterfaceSettings"), TEXT("bAllowHighDPIInGameMode"), true, GEngineIni);
});
// Settings given at the start, which Shipping does not read: -ExecCmds="a 1,b 2" and -ini:Engine:[SystemSettings]:a=1,[SystemSettings]:b=2. Our test runs give both, and a run without them is another run; "quit" ends it
static void Ask(const FString& N, const FString& V)
{
	IConsoleVariable* C = IConsoleManager::Get().FindConsoleVariable(*N); if (C) C->Set(*V, ECVF_SetByConsole); FFWrite(FString::Printf(TEXT("541| asked for %s = %s: %s"), *N, *V, C ? *C->GetString() : TEXT("no such setting")));
}
static FDelayedAutoRegisterHelper FFAsked(EDelayedRegisterRunPhase::EndOfEngineInit, []
{
	const TCHAR* L = FCommandLine::Get(); FString All, N, V; TArray<FString> Each; static const FString Head = TEXT("[SystemSettings]:");
	if (FParse::Value(L, TEXT("-ini:Engine:"), All, false)) { All.ParseIntoArray(Each, TEXT(",")); for (const FString& One : Each) if (One.StartsWith(Head) && One.RightChop(Head.Len()).Split(TEXT("="), &N, &V)) Ask(N, V); }
	if (FParse::Value(L, TEXT("ExecCmds="), All, false)) { All.ParseIntoArray(Each, TEXT(",")); for (FString& One : Each) { One.TrimStartAndEndInline(); if (One == TEXT("quit")) { FPlatformMisc::RequestExit(false); return; } if (One.Split(TEXT(" "), &N, &V)) Ask(N, V.TrimStartAndEnd()); } }
});
#endif
