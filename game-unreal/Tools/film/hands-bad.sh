#!/bin/zsh
# hands-ed.sh OUT MAPS... : where your two hands stand before the lens in every picture, without drawing, through Unreal itself (no window of macOS on his screen); old way (-FFOldArms) beside the new. hands.py says where both are in the picture for one or two pictures only
G="."; ORDER=${ORDER:-}; source "$G/Tools/run/env.sh"; F=$W/film; B=$W/blind/five-forty-one; D=$F/$1; shift; say() { print "$(date '+%-I:%M:%S %p') $*"; }
for f in "$G"/Source/FiveFortyOne/*; do [[ ${f:t} == FFHero.cpp || ${f:t} == FFWorker.cpp ]] && continue; cmp -s "$f" "$B/Source/FiveFortyOne/${f:t}" || { cp "$f" "$B/Source/FiveFortyOne/"; print -rn -- "${f:t} "; }; done; print "taken over"
python3 -I - "$G/Source/FiveFortyOne" "$B/Source/FiveFortyOne" /tmp/541/s/589849505096/scratchpad/jerksrc/FFHero.cpp <<'P'
import sys, os
A, B, J = sys.argv[1:4]
def put(f, s):
    p = os.path.join(B, f)
    if not os.path.exists(p) or open(p, encoding='utf8').read() != s: open(p, 'w', encoding='utf8').write(s); print('changed', f)
s = open(os.path.join(A, 'FFWorker.cpp'), encoding='utf8').read(); a = 'if (Me->Lean > .01f) {'; assert s.count(a) == 1
put('FFWorker.cpp', s.replace(a, 'if (static const bool bOld = FParse::Param(FCommandLine::Get(), TEXT("FFOldArms")); Me->Lean > .01f && !bOld) {'))
s = open(J, encoding='utf8').read(); a = '#include "Materials/MaterialInstanceDynamic.h"'; assert s.count(a) == 1
s = s.replace(a, a + '''
#include "Components/SkeletalMeshComponent.h"
#include "Misc/CoreDelegates.h"
#include "Misc/DelayedAutoRegister.h"
static TWeakObjectPtr<AFFHero> Watched; static float WatchedT = 0;
static FDelayedAutoRegisterHelper FFHandsWritten(EDelayedRegisterRunPhase::ObjectSystemReady, [] { FCoreDelegates::OnEndFrame.AddLambda([] {
	AFFHero* H = Watched.Get(); if (!H || !H->GetWorld()) return; TArray<AActor*> On; H->GetAttachedActors(On);
	// -FFBadOrder: the eye moves after the arms, as in the film of 13; undone once FFMine has asked for the other order, or both would wait for each other
	static const bool bBad = FParse::Param(FCommandLine::Get(), TEXT("FFBadOrder")); static TSet<uint32> Done;
	if (bBad) for (AActor* A : On) if (AFFFigure* F = ::Cast<AFFFigure>(A); F && F->Body) { const bool bAsked = F->PrimaryActorTick.GetPrerequisites().ContainsByPredicate([H](const FTickPrerequisite& Q) { return Q.PrerequisiteObject.Get() == H; }); const uint32 Id = F->GetUniqueID(); if (bAsked && Done.Contains(Id)) { H->RemoveTickPrerequisiteComponent(F->Body); Done.Remove(Id); UE_LOG(LogTemp, Display, TEXT("541| ORDER undone at %.3f"), WatchedT); } else if (!bAsked && !Done.Contains(Id)) { H->AddTickPrerequisiteComponent(F->Body); Done.Add(Id); UE_LOG(LogTemp, Display, TEXT("541| ORDER bad from %.3f"), WatchedT); } }
	for (AActor* A : On) if (AFFFigure* F = ::Cast<AFFFigure>(A); F && F->Body && !F->IsHidden() && F->Body->IsVisible()) { const FTransform C = H->Cam->GetComponentTransform(); const FVector L = C.InverseTransformPosition(F->Body->GetBoneLocation(F->Bone(TEXT("LHand")))), R = C.InverseTransformPosition(F->Body->GetBoneLocation(F->Bone(TEXT("RHand")))); UE_LOG(LogTemp, Display, TEXT("541| HAND %.3f fov %.1f L %.1f %.1f %.1f R %.1f %.1f %.1f reach %d lean %.2f"), WatchedT, H->Fov, L.X, L.Y, L.Z, R.X, R.Y, R.Z, int32(F->Reaching()), H->Lean); }
}); });''', 1)
a = 'void AFFHero::Sync()\n{'; assert s.count(a) == 1; put('FFHero.cpp', s.replace(a, a + '\n\tWatched = this; WatchedT = T;'))
P
export DOTNET_PROCESSOR_COUNT=2 DOTNET_TieredPGO=0 DOTNET_gcServer=0 DOTNET_gcConcurrent=0; nice -n 10 "$UE/Engine/Build/BatchFiles/Mac/Build.sh" FiveFortyOneEditor Mac Development -project="$B/FiveFortyOne.uproject" -waitmutex -NoUBA -MaxParallelActions=6 > $W/log/blind-build.txt 2>&1; C=$?; say "built: exit $C"; (( C )) && { /usr/bin/grep -m5 "error" $W/log/blind-build.txt | cut -c1-300; exit 1; }
one() { local O=$D/$1-$2; mkdir -p $O/saves; FILM=1 FIRST=1 RANK=0 CORES=2 SLOT=hands-$1-$2 APP= PROJ=$B/FiveFortyOne.uproject "$G/Tools/run/unreal.sh" /Game/Maps/$1 -game -nullrhi -RenderOffscreen -Unattended -NoSplash -NoSound -NoLoadingScreen -benchmark -fps=30 -FFSame -FFHands -FFOn -FFKeep -FFOnly=$1 -FFHush -FFFrom=1000 -FFSaves=$O/saves -FFCast=$F/cast23.json ${=3} -abslog=$O/log.txt >/dev/null 2>&1; }
for M in "$@"; do one $M old "-FFOldArms $ORDER" & one $M new "$ORDER" & wait; for k in old new; do python3 -I $F/hands.py $D/$M-$k/log.txt; done; done; say done
