// FFLives.cpp : the thread that joins the seven lives (FFLives.h; movie/short/story.md)
#include "FFLives.h"
#include "FFFigure.h"
#include "FFHero.h"
#include "FFBook.h"
#include "Engine/Canvas.h"
#include "Engine/TextureRenderTarget2D.h"
#include "Kismet/GameplayStatics.h"
#include "Misc/CommandLine.h"
#include "Misc/Parse.h"

static const TCHAR* const Seven[FFSeven] = {TEXT("Night"), TEXT("Gun"), TEXT("Exchange"), TEXT("Works"), TEXT("Paper"), TEXT("Post"), TEXT("Desk")};
static const TCHAR* const Called[FFSeven] = {TEXT("The dugout"), TEXT("The gun"), TEXT("The exchange"), TEXT("The works"), TEXT("The paper"), TEXT("The post"), TEXT("The desk")};
static FFOneLife* Written() { static FFOneLife L[FFSeven] = {{Seven[0], TEXT("Night"), nullptr, nullptr, nullptr}}; return L; } // the dugout is what the map Night has anyway, until somebody writes another
FFLifeIs::FFLifeIs(const TCHAR* Name, const TCHAR* Map, const TCHAR* Body, void (*Build)(AFFStage*), FFBeat (*Live)(AFFStage*)) { for (int32 I = 0; I < FFSeven; I++) if (!FCString::Strcmp(Seven[I], Name)) Written()[I] = {Seven[I], Map, Body, Build, Live}; }
const FFOneLife* FFLifeAt(int32 I) { return I >= 0 && I < FFSeven && Written()[I].Map ? &Written()[I] : nullptr; }
int32 FFLifeNamed(const FString& Name) { for (int32 I = 0; I < FFSeven; I++) if (Name == Seven[I]) return I; return -1; }
const TCHAR* FFLifeCalled(int32 I) { return Called[FMath::Clamp(I, 0, FFSeven - 1)]; }

// whoever just opens the game is on it. Every script of ours that names a place, a shot or a chapter means the old order
bool FFOnPath()
{
	static const bool b = [] { const TCHAR* L = FCommandLine::Get(); if (FParse::Param(L, TEXT("FFBook"))) return false; if (FCString::Stristr(L, TEXT("-FFPath"))) return true; for (const TCHAR* Q : {TEXT("/Game/Maps/"), TEXT("-FFOnly="), TEXT("-FFShort="), TEXT("-FFPick="), TEXT("-FFFrom="), TEXT("-FFTour="), TEXT("-FFTry="), TEXT("-FFStand"), TEXT("-FFStill")}) if (FCString::Stristr(L, Q)) return false; return true; }(); return b;
}
void FFFallTo(int32 I); // FFStage.cpp
bool FFPathGoes(UObject* World)
{
	static bool bOnce = false; if (bOnce) return false; bOnce = true; if (!FFOnPath()) return false; const TCHAR* L = FCommandLine::Get(); FString N; if (!FParse::Value(L, TEXT("-FFPath="), N)) { if (!FParse::Param(L, TEXT("FFPath"))) return false; N = Seven[0]; }
	int32 I = FFLifeNamed(N); if (I < 0) { UE_LOG(LogTemp, Display, TEXT("541| the thread: there is no life called %s"), *N); I = 0; } while (I < FFSeven - 1 && !FFLifeAt(I)) I++; if (!FFLifeAt(I)) I = 0; FFFallTo(I); UE_LOG(LogTemp, Display, TEXT("541| the thread begins with %s"), Seven[I]); if (UGameplayStatics::GetCurrentLevelName(World) == FFLifeAt(I)->Map) return false; UGameplayStatics::OpenLevel(World, *(FString(TEXT("/Game/Maps/")) + FFLifeAt(I)->Map)); return true;
}
AFFFigure* FFMyBody(AFFStage* S) { return S->Cast.Num() ? S->Cast[0].Get() : nullptr; }
AFFFigure* FFMyHands(AFFStage* S) { return S->Cast.Num() > 1 ? S->Cast[1].Get() : nullptr; }

static bool bWhite = false; bool FFFromWhite() { return bWhite; } // whether the last one ended in it
FFBeat FFDies(AFFStage* S, float Sec)
{
	AFFHero& M = *S->Me; M.bOn = false; const float W0 = S->W->White; if (Sec > .08f) co_await S->C.Tween(Sec, [S, W0](float Q) { S->W->White = FMath::Lerp(W0, 1.f, Q * Q); }); S->W->White = 1; S->W->Black = 0; S->Hush(); S->Music(nullptr); UE_LOG(LogTemp, Display, TEXT("541| the thread: %s is over"), *S->Doing(0x7fff)); co_await S->C.Sleep(1.1f); S->Sfx(TEXT("gasp"), .10f, 0, 0, .8f); co_await S->C.Sleep(.7f); bWhite = true; S->Leave();
}
FFBeat FFWakes(AFFStage* S, float Sec)
{
	const bool b = bWhite; bWhite = false; S->W->White = b ? 1 : 0; S->W->Black = b ? 0 : 1; co_await S->C.Wait(.5f); S->Go(Sec, [S, b](float Q) { const float E = 1 - Q * Q * (3 - 2 * Q); if (b) S->W->White = E; else S->W->Black = E; });
}

UTextureRenderTarget2D* FFFlag(AFFStage* S, int32 Side)
{
	UTextureRenderTarget2D* T = FFBook::Blank(S, 900, 600); FFBook::Draw(S, T, [Side](UCanvas* V, FVector2D Z) { const FLinearColor Field = Side ? FLinearColor(.014f, .042f, .150f) : FLinearColor(.200f, .016f, .011f), White(.50f, .47f, .40f); FFBook::Fill(V, 0, 0, Z.X, Z.Y, Field); FFBook::Fill(V, 0, 0, Z.X * .16, Z.Y, White); for (int32 i = 0; i < 90; i++) { const double A = i * 2 * PI / 90; FFBook::Dot(V, Z.X * .58 + FMath::Cos(A) * 150, Z.Y * .5 + FMath::Sin(A) * 150, 24, White); } for (int32 i = 0; i < 9; i++) FFBook::Fill(V, 0, i * 71, Z.X, 20, FLinearColor(0, 0, 0, .07f)); }); return T; // a ring, open to nothing
}
