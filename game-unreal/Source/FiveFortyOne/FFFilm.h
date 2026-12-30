#pragma once
#include "FFStage.h"

// The movie's shots inside the game (main, 12-29, 6:31 PM): Content/Movies/NAME.mp4 (h264 or hevc, 30 a second), its sound beside it as NAME.wav, or in the file if there is no NAME.wav.
//   co_await FFFilm(S, TEXT("s01+s02+s03"));
// The whole picture, cut on cut, no black between, and the scene is there again in the frame after the last one. Any key after half a second goes on to the next, if it may.
// The robot, and a game that draws nothing, take no time at all: "541| film NAME" in the log. A file that is missing is stepped over. To see it with the robot: -FFFilms.
// What the scene hums (S->Loop) goes on beneath: hush it before, if the film is to have the room for itself.
FFBeat FFFilm(AFFStage* S, const TCHAR* Names, bool bMaySkip = true);
// Opens them ahead, so that the first one is there in the very next frame. Not needed: without it the scene stays for the tenth of a second it takes
void FFFilmSoon(AFFStage* S, const TCHAR* Names);
// The music of the movie under a scene one plays: const FFFHears Mu(S, TEXT("s05-music")); it sounds for as long as Mu lives, and is not there if the file is not
class UAudioComponent; struct FFFHears { TWeakObjectPtr<UAudioComponent> A; FFFHears(AFFStage* S, const FString& Name); ~FFFHears(); FFFHears(const FFFHears&) = delete; FFFHears& operator=(const FFFHears&) = delete; };
