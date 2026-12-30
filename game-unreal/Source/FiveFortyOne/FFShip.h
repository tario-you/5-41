// Put before every file of ours when the app is built for Shipping (FiveFortyOne.Build.cs). The engine writes no log there; the lines of ours, "541| ...", go to a small file of our own instead (FFShip.cpp)
#pragma once
#include "CoreMinimal.h"
#if UE_BUILD_SHIPPING
void FFWrite(const FString& Line);
#undef UE_LOG
#define UE_LOG(CategoryName, Verbosity, Format, ...) do { FFWrite(FString::Printf(Format, ##__VA_ARGS__)); } while (0)
#endif
