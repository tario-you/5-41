#pragma once
#include "CoreMinimal.h"
#include "Fonts/SlateFontInfo.h"
#include "Widgets/SCompoundWidget.h"

FSlateFontInfo FFFace(const TCHAR* File, float Size); // our own type

// What is written on the picture. Everything fades, nothing has a box round it
struct FFFWords
{
	FString SkipKey = TEXT("Space to skip"); FString Who, Line, Hint, Goal, Sub, Prompt, Kicker, Title; TArray<FString> Lines, Roll; float LineT = 0, HintT = 0, GoalA = 0, CardT = 0, CardHold = 0; bool bGoal = false, bAim = false; float White = 0, Black = 0, BigA = 0; FString Big; bool bPaper = false; FString Tally, Under; float TallyA = 0; float Beat = -1; bool bOwn = false; float SkipA = 0, Cut = 0, Shut = 0; // written in ink, when the world is paper; a number somebody is keeping; how far through the beat, nought to one; less than nought when there is nothing to keep time to; and somebody else is writing down what is said
};

class SFFHud : public SCompoundWidget
{
public:
	SLATE_BEGIN_ARGS(SFFHud) {} SLATE_ARGUMENT(TSharedPtr<FFFWords>, Words) SLATE_END_ARGS()
	void Construct(const FArguments& A);
private:
	TSharedPtr<FFFWords> W;
};
