// FFFilm.cpp : the movie's shots inside the game (FFFilm.h). The Mac's own AVAssetReader takes the pictures out of the file, a second ahead, on a thread of its own, the next film while the last one still runs;
// one texture over the whole screen shows the one whose time it is. (Not the engine's media player: it opens when it pleases, which is the hole between two shots, and it would have meant building all 57 files again.)
#include "FFFilm.h"
#include "FFHero.h"
#include "Async/Async.h"
#include "Components/AudioComponent.h"
#include "Engine/Engine.h"
#include "Engine/GameViewportClient.h"
#include "Engine/Texture2D.h"
#include "GameFramework/PlayerController.h"
#include "HAL/PlatformProcess.h"
#include "Kismet/GameplayStatics.h"
#include "Misc/App.h"
#include "Misc/CommandLine.h"
#include "Misc/Paths.h"
#include "Misc/Parse.h"
#include "Misc/ScopeLock.h"
#include "RenderingThread.h"
#include "Sound/SoundWaveProcedural.h"
#include "Widgets/Images/SImage.h"
#include "Widgets/Layout/SScaleBox.h"
#if PLATFORM_MAC
THIRD_PARTY_INCLUDES_START
#define FVector FVectorOfTheMac /* an old header of the system has one as well */
#import <AVFoundation/AVFoundation.h>
#undef FVector
THIRD_PARTY_INCLUDES_END
#endif

namespace
{
struct FPic { double At = 0; TArray<uint8> Px; }; using FPicP = TSharedPtr<FPic, ESPMode::ThreadSafe>;
struct FRoll : TSharedFromThis<FRoll, ESPMode::ThreadSafe>
{
	FString Name, File, Wav; FCriticalSection Mx; TArray<FPicP> Q; TArray<uint8> Pcm; double Long = 0; int32 W = 0, H = 0; std::atomic<bool> bEnd{false}, bBad{false}, bStop{false}, bHeard{false};
	~FRoll() { bStop = true; }
	bool Ready() { FScopeLock L(&Mx); return bBad || (bHeard && (Q.Num() >= 10 || bEnd)); }
	FPicP Due(double T) { FScopeLock L(&Mx); FPicP R; while (Q.Num() && Q[0]->At <= T + .004) { R = Q[0]; Q.RemoveAt(0, 1, EAllowShrinking::No); } return R; } // the newest whose time has come; those before it are late and nobody sees them
#if PLATFORM_MAC
	static constexpr int32 Ahead = 40; // a second and a third: with twenty, on a full Mac, 18 of 240 came too late (12-29, 7:52 PM); 3.7 MB each at 1280x720
	static AVAssetTrack* Track(AVURLAsset* A, AVMediaType Kind) { PRAGMA_DISABLE_DEPRECATION_WARNINGS NSArray<AVAssetTrack*>* L = [A tracksWithMediaType:Kind]; PRAGMA_ENABLE_DEPRECATION_WARNINGS return L.count ? L[0] : nil; }
	void Listen(const FString& From)
	{
		AVURLAsset* A = [AVURLAsset URLAssetWithURL:[NSURL fileURLWithPath:From.GetNSString()] options:nil]; AVAssetTrack* T = Track(A, AVMediaTypeAudio); if (!T) return; NSError* Er = nil; AVAssetReader* R = [AVAssetReader assetReaderWithAsset:A error:&Er]; if (!R) return;
		NSDictionary* How = @{(id)AVFormatIDKey: @(kAudioFormatLinearPCM), (id)AVSampleRateKey: @48000, (id)AVNumberOfChannelsKey: @2, (id)AVLinearPCMBitDepthKey: @16, (id)AVLinearPCMIsFloatKey: @NO, (id)AVLinearPCMIsBigEndianKey: @NO, (id)AVLinearPCMIsNonInterleaved: @NO}; AVAssetReaderTrackOutput* O = [AVAssetReaderTrackOutput assetReaderTrackOutputWithTrack:T outputSettings:How]; if (![R canAddOutput:O]) return; [R addOutput:O]; if (![R startReading]) return;
		while (CMSampleBufferRef B = [O copyNextSampleBuffer]) { if (CMBlockBufferRef D = CMSampleBufferGetDataBuffer(B)) { const size_t N = CMBlockBufferGetDataLength(D); const int32 At = Pcm.AddUninitialized(int32(N)); CMBlockBufferCopyDataBytes(D, 0, N, Pcm.GetData() + At); } CFRelease(B); }
	}
	void Run()
	{
		@autoreleasepool
		{
			Listen([[NSFileManager defaultManager] fileExistsAtPath:Wav.GetNSString()] ? Wav : File); bHeard = true;
			AVURLAsset* A = [AVURLAsset URLAssetWithURL:[NSURL fileURLWithPath:File.GetNSString()] options:nil]; AVAssetTrack* T = Track(A, AVMediaTypeVideo); NSError* Er = nil; AVAssetReader* R = T ? [AVAssetReader assetReaderWithAsset:A error:&Er] : nil; if (!R) { bBad = true; bEnd = true; return; }
			AVAssetReaderTrackOutput* O = [AVAssetReaderTrackOutput assetReaderTrackOutputWithTrack:T outputSettings:@{(id)kCVPixelBufferPixelFormatTypeKey: @(kCVPixelFormatType_32BGRA)}]; O.alwaysCopiesSampleData = NO; if (![R canAddOutput:O]) { bBad = true; bEnd = true; return; } [R addOutput:O]; { FScopeLock L(&Mx); Long = CMTimeGetSeconds(T.timeRange.duration); } if (![R startReading]) { bBad = true; bEnd = true; return; }
			while (!bStop)
			{
				bool bFull; { FScopeLock L(&Mx); bFull = Q.Num() >= Ahead; } if (bFull) { FPlatformProcess::Sleep(.006f); continue; }
				@autoreleasepool
				{
					CMSampleBufferRef B = [O copyNextSampleBuffer]; if (!B) break; CVImageBufferRef I = CMSampleBufferGetImageBuffer(B); if (!I) { CFRelease(B); continue; } FPicP P = MakeShared<FPic, ESPMode::ThreadSafe>(); P->At = CMTimeGetSeconds(CMSampleBufferGetPresentationTimeStamp(B)); CVPixelBufferLockBaseAddress(I, kCVPixelBufferLock_ReadOnly);
					const int32 w = int32(CVPixelBufferGetWidth(I)), h = int32(CVPixelBufferGetHeight(I)); const size_t St = CVPixelBufferGetBytesPerRow(I); const uint8* Fr = static_cast<const uint8*>(CVPixelBufferGetBaseAddress(I)); P->Px.SetNumUninitialized(w * h * 4); for (int32 y = 0; y < h; y++) FMemory::Memcpy(P->Px.GetData() + y * w * 4, Fr + y * St, w * 4); CVPixelBufferUnlockBaseAddress(I, kCVPixelBufferLock_ReadOnly); CFRelease(B); FScopeLock L(&Mx); W = w; H = h; Q.Add(P);
				}
			}
			[R cancelReading]; bEnd = true;
		}
	}
#else
	void Run() { bHeard = true; bBad = true; bEnd = true; }
#endif
	void Opens() { AsyncThread([K = AsShared()] { K->Run(); }, 0, TPri_AboveNormal); }
};
using FRollP = TSharedPtr<FRoll, ESPMode::ThreadSafe>;
TMap<FString, FRollP> Soon; // opened ahead, not yet asked for

FRollP Rolled(const FString& N)
{
	if (FRollP* Had = Soon.Find(N)) { FRollP R = *Had; Soon.Remove(N); return R; } FRollP R = MakeShared<FRoll, ESPMode::ThreadSafe>(); R->Name = N; const FString Base = IFileManager::Get().ConvertToAbsolutePathForExternalAppForRead(*(FPaths::ProjectContentDir() / TEXT("Movies") / N)); R->File = Base + TEXT(".mp4"); R->Wav = Base + TEXT(".wav");
	if (!IFileManager::Get().FileExists(*(FPaths::ProjectContentDir() / TEXT("Movies") / N + TEXT(".mp4")))) { UE_LOG(LogTemp, Display, TEXT("541| film %s is not there (%s)"), *N, *R->File); return nullptr; } R->Opens(); return R;
}
bool Blind(const AFFStage* S) { return !FApp::CanEverRender() || !GEngine || !GEngine->GameViewport || (S->Me->bRobot && !FParse::Param(FCommandLine::Get(), TEXT("FFFilms"))); }

// what is over the screen while a film runs
struct FScreen
{
	TStrongObjectPtr<UTexture2D> Tex; FSlateBrush Br; TSharedPtr<SWidget> Own; TWeakObjectPtr<UAudioComponent> Voice; TArray<FRollP> Open; bool bUp = false; int64 Fed = 0, Base = 0; const FRoll* Laid = nullptr; // how much sound the voice was given, where in it the film on the screen begins, and whose sound lies behind that already
	void Show(const FRoll& R, const FPicP& P)
	{
		if (!P) return; const int32 W = R.W, H = R.H; if (!Tex || Tex->GetSizeX() != W || Tex->GetSizeY() != H) { UTexture2D* T = UTexture2D::CreateTransient(W, H, PF_B8G8R8A8); T->SRGB = true; T->NeverStream = true; T->Filter = TF_Bilinear; T->UpdateResource(); Tex.Reset(T); Br.SetResourceObject(T); Br.ImageSize = FVector2D(W, H); Br.DrawAs = ESlateBrushDrawType::Image; }
		FUpdateTextureRegion2D* Rg = new FUpdateTextureRegion2D(0, 0, 0, 0, W, H); FPicP* Held = new FPicP(P); Tex->UpdateTextureRegions(0, 1, Rg, W * 4, 4, P->Px.GetData(), [Held](uint8*, const FUpdateTextureRegion2D* Q) { delete Held; delete Q; });
		if (!bUp) { bUp = true; Own = SNew(SScaleBox).Stretch(EStretch::ScaleToFill).Visibility(EVisibility::HitTestInvisible) [ SNew(SImage).Image(&Br) ]; GEngine->GameViewport->AddViewportWidgetContent(Own.ToSharedRef(), 18); /* what is held up (FFTitle.cpp) lies at 20 */ }
	}
	USoundWaveProcedural* Wave() const { const UAudioComponent* V = Voice.Get(); return V ? Cast<USoundWaveProcedural>(V->Sound.Get()) : nullptr; }
	// one voice for a whole row of films. Each had its own, and between two of them lay 16 thousandths of a second of nothing, in the middle of the music (12-29, 10 PM)
	void Joins(const FRoll& R) { if (USoundWaveProcedural* Wv = Wave(); Wv && R.Pcm.Num()) { Laid = &R; Wv->QueueAudio(R.Pcm.GetData(), R.Pcm.Num()); Fed += R.Pcm.Num(); } }
	double Past() const { const USoundWaveProcedural* Wv = Wave(); return Wv ? (Fed - Base - const_cast<USoundWaveProcedural*>(Wv)->GetAvailableAudioByteCount()) / 192000. : 0; } // seconds of the sound of the film on the screen that have gone out
	void Says(AFFStage* S, const FRoll& R) { if (Laid == &R && Voice.IsValid()) { Base = Fed - R.Pcm.Num(); Laid = nullptr; return; } Quiet(); if (!R.Pcm.Num()) return; TArray<uint8> In(R.Pcm); int16* I0 = reinterpret_cast<int16*>(In.GetData()); for (int32 i = 0; i < FMath::Min(768, In.Num() / 2); i++) I0[i] = int16(I0[i] * (i / 2) / 384); Fed = In.Num(); Base = 0; USoundWaveProcedural* Wv = NewObject<USoundWaveProcedural>(S); Wv->SetSampleRate(48000); Wv->NumChannels = 2; Wv->Duration = 10000; /* as long as there is something */ Wv->SoundGroup = SOUNDGROUP_Default; Wv->QueueAudio(In.GetData(), In.Num()); Voice = UGameplayStatics::SpawnSound2D(S, Wv, 1, 1, 0, nullptr, false, true); }
	void Quiet() { if (Voice.IsValid()) Voice->FadeOut(.03f, 0); Voice.Reset(); Laid = nullptr; Fed = Base = 0; }
	static void World(bool b) { if (GEngine && GEngine->GameViewport) GEngine->GameViewport->bDisableWorldRendering = !b; }
	void Off() { Quiet(); World(true); if (bUp && GEngine && GEngine->GameViewport) GEngine->GameViewport->RemoveViewportWidgetContent(Own.ToSharedRef()); Own.Reset(); bUp = false; }
	~FScreen() { for (const FRollP& R : Open) if (R) R->bStop = true; if (bUp) Off(); } // also when he jumps away in the middle of one
};
}

void FFFilmSoon(AFFStage* S, const TCHAR* Names) { if (Blind(S)) return; TArray<FString> L; FString(Names).ParseIntoArray(L, TEXT("+")); for (auto It = Soon.CreateIterator(); It; ++It) if (!L.Contains(It.Key())) { It.Value()->bStop = true; It.RemoveCurrent(); } for (int32 i = 0; i < FMath::Min(2, L.Num()); i++) if (!Soon.Contains(L[i])) if (FRollP R = Rolled(L[i])) Soon.Add(L[i], R); }

// a piece of the movie's own sound, alone, as loud as a film has it (Content/Movies/NAME.wav): the music under a scene one plays. It ends with whoever holds it: at the cut, or when he jumps away
FFFHears::FFFHears(AFFStage* S, const FString& Name)
{
#if PLATFORM_MAC
	const FString Wav = IFileManager::Get().ConvertToAbsolutePathForExternalAppForRead(*(FPaths::ProjectContentDir() / TEXT("Movies") / Name + TEXT(".wav"))); if (!IFileManager::Get().FileExists(*Wav)) return;
	FRoll R; @autoreleasepool { R.Listen(Wav); } if (!R.Pcm.Num()) return; UE_LOG(LogTemp, Display, TEXT("541| music %s, %.2f s"), *Name, R.Pcm.Num() / 192000.);
	USoundWaveProcedural* Wv = NewObject<USoundWaveProcedural>(S); Wv->SetSampleRate(48000); Wv->NumChannels = 2; Wv->Duration = float(R.Pcm.Num() / 192000.); Wv->SoundGroup = SOUNDGROUP_Default; Wv->QueueAudio(R.Pcm.GetData(), R.Pcm.Num()); A = UGameplayStatics::SpawnSound2D(S, Wv, 1, 1, 0, nullptr, false, true);
#endif
}
FFFHears::~FFFHears() { if (A.IsValid()) A->FadeOut(.25f, 0); }

FFBeat FFFilm(AFFStage* S, const TCHAR* Names, bool bMaySkip)
{
	TArray<FString> L; FString(Names).ParseIntoArray(L, TEXT("+")); if (Blind(S)) { for (const FString& N : L) UE_LOG(LogTemp, Display, TEXT("541| film %s"), *N); co_return; }
	const TSharedRef<FScreen> Sc = MakeShared<FScreen>(); AFFHero& M = *S->Me; int32 At = 0; auto Next = [&L, &At, Sc]() -> FRollP { while (At < L.Num()) if (FRollP R = Rolled(L[At++])) { Sc->Open.Add(R); return R; } return nullptr; }; FRollP Now = Next(), Then = Next(); double Over = 0; // how far the last one ran past its end: the next begins there
	while (Now)
	{
		co_await S->C.Until([Now] { return Now->Ready(); }); if (Now->bBad || !Now->W) { UE_LOG(LogTemp, Display, TEXT("541| film %s cannot be read"), *Now->Name); Now->bStop = true; Sc->Quiet(); Now = Then; Then = Next(); continue; }
		UE_LOG(LogTemp, Display, TEXT("541| film %s, %.2f s, sound %.2f s"), *Now->Name, Now->Long, Now->Pcm.Num() / 192000.); const TSharedRef<double> T = MakeShared<double>(Over); const TSharedRef<bool> bSkip = MakeShared<bool>(false); const TSharedRef<double> Held = MakeShared<double>(0.); const TSharedRef<bool> bLaid = MakeShared<bool>(false); const TSharedRef<uint64> Fr = MakeShared<uint64>(GFrameCounter); const TSharedRef<int32> Seen = MakeShared<int32>(0), Late = MakeShared<int32>(0); const bool bLast = !Then; Over = 0; Sc->Show(*Now, Now->Due(*T)); Sc->Says(S, *Now); M.bAny = false;
		co_await S->C.Until([=, &M] { *T += FMath::Min(FApp::GetDeltaTime(), 1.); /* the wall's clock, as the sound has it; and it keeps to the sound, which falls behind on a full Mac (up to .54 s, 12-29, 9:50 PM), by a second and a half at most, should the sound have stopped */ if (const double Pa = Sc->Past(); Sc->Voice.IsValid() && FMath::Abs(*Held) < 1.5 && Pa < Now->Pcm.Num() / 192000. - .05) { const double Q = FMath::Clamp(*T - Pa + .06 /* what has gone out is heard that much later */, -1., 1.) * FMath::Min(1., 3 * FApp::GetDeltaTime()); *T -= Q; *Held += Q; } if (!*bLaid && Then && Then->bHeard && *T > Now->Long - 1) { *bLaid = true; Sc->Joins(*Then); } { const APlayerController* Pc = S->GetWorld()->GetFirstPlayerController(); if (*T < .5 || GFrameCounter > *Fr + 1 || (Pc && (Pc->IsInputKeyDown(EKeys::Escape) || Pc->IsInputKeyDown(EKeys::Tab)))) M.bAny = false; *Fr = GFrameCounter; } /* whoever holds the game up does not mean the film */ if (bMaySkip && M.bAny) { *bSkip = true; return true; } if (const FPicP P = Now->Due(*T)) { Sc->Show(*Now, P); ++*Seen; } else if (*T < Now->Long - .1) { FScopeLock Lk(&Now->Mx); *Late += !Now->Q.Num() && !Now->bEnd; } FScreen::World(bLast && *T > Now->Long - .7); /* what is behind it is drawn again in time, or its light is still finding itself when it comes back */ return *T >= Now->Long; });
		UE_LOG(LogTemp, Display, TEXT("541| film %s over: %d pictures, %d times too late, %.2f s of its sound not played%s"), *Now->Name, *Seen, *Late, Sc->Voice.IsValid() ? FMath::Max(0., Now->Pcm.Num() / 192000. - Sc->Past()) : 0., *bSkip ? TEXT(", gone past") : TEXT("")); Now->bStop = true; if (*bSkip) { M.bAny = false; Sc->Quiet(); if (bLast) { FScreen::World(true); co_await S->C.Wait(.2f); } } else Over = FMath::Clamp(*T - Now->Long, 0., .05); Now = Then; Then = Next();
	}
	Sc->Off();
}
