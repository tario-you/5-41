#pragma once
#include "FFStage.h"

// THE THREAD (movie/short/story.md): seven lives, each death wakes in the one who dealt it. A new game runs these and nothing else; the old chapters are still there for whoever asks for them (-FFBook, or a map on the command line).
//   Night -> Gun -> Exchange -> Works -> Paper -> Post -> Desk
// A life says by itself that it exists, from its own file, and nothing else has to be touched:
//   static void BuildGun(AFFStage* S) {...}   static FFBeat Gun(AFFStage* S) { co_await FFWakes(S); ...; co_await FFDies(S); }
//   static const FFLifeIs Gun_(TEXT("Gun"), TEXT("Table"), TEXT("enemy_Military_Male_02"), &BuildGun, &Gun);
// Name: one of the seven. Map: any map of ours, it only gives the empty stage. Body: whose hands these are. One that has not been written is stepped over.
// Tests: -FFPath begins with the first, -FFPath=Gun with that one; -FFRobot -FFOn goes on to the next by itself, and the scene has to do by itself what the player would (S->Me->bRobot).
struct FFOneLife { const TCHAR* Name; const TCHAR* Map; const TCHAR* Body; void (*Build)(AFFStage*); FFBeat (*Live)(AFFStage*); };
struct FFLifeIs { FFLifeIs(const TCHAR* Name, const TCHAR* Map, const TCHAR* Body, void (*Build)(AFFStage*), FFBeat (*Live)(AFFStage*)); };
constexpr int32 FFSeven = 7;
bool FFOnPath(); const FFOneLife* FFLifeAt(int32 I); /* none: not written yet */ int32 FFLifeNamed(const FString& Name); const TCHAR* FFLifeCalled(int32 I); int32 FFReached(int32 Now = -1); // the furthest there has been; with a number: this far now
bool FFPathGoes(UObject* World); // -FFPath=NAME, once, from the first map there is

// the player's own body and hands (they are laid out before Build is called, and not to be seen until they are asked for: FFMyHands(S)->Show(true), and S->OwnBody(Dt) in every frame)
AFFFigure* FFMyBody(AFFStage* S); AFFFigure* FFMyHands(AFFStage* S);

// A death: white (at once, or in so many seconds), everything stops, one breath, and the next life. It is the last thing a life does
FFBeat FFDies(AFFStage* S, float Sec = .05f);
// A life begins: out of the white of the last one, or out of the black
FFBeat FFWakes(AFFStage* S, float Sec = 1.8f);

// The two flags, one drawing in two colours: 0 the near bank (his, hers, C6), 1 the far bank (C2). For FFBook::Skin; 3 to 2
class UTextureRenderTarget2D* FFFlag(AFFStage* S, int32 Side);
