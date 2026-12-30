#!/bin/zsh
# rally-ed.sh : the mended rally proven through Unreal itself (macOS knows it: no "Verifying" window while he is at the Mac), without drawing. A copy of the project of its own with the lines that write down every sudden movement of the lens; the old rally (jerk69.app) beside it, both as fast as they can
G="."; source "$G/Tools/run/env.sh"; F=$W/film; B=$W/blind/five-forty-one; D=$F/jerkrun; say() { print "$(date '+%-I:%M:%S %p') $*"; }
run() { local N=$1 A=$2; mkdir -p $D/$N/saves; cp -R $F/t/at/33/. $D/$N/saves/ 2>/dev/null; FILM=1 FIRST=1 RANK=0 CORES=2 SLOT=blind-$N APP=$A PROJ=$B/FiveFortyOne.uproject "$G/Tools/run/unreal.sh" /Game/Maps/Rally -game -nullrhi -RenderOffscreen -Unattended -NoSplash -NoSound -NoLoadingScreen -benchmark -fps=30 -FFSame -FFHands -FFOn -FFKeep -FFOnly=Rally -FFHush -FFFrom=1000 -FFSaves=$D/$N/saves -FFCast=$F/cast23.json -abslog=$D/$N/log.txt >/dev/null 2>&1; say "$N ended: $?"; }
cuts() { /usr/bin/grep -ah JERK $D/$1/log.txt | sed -E 's/.*541\| JERK //; s/ \| on.*Eye/ Eye/; s/Low.*Pitch/Pitch/; s/OffP.*Fov/Fov/; s/Tilt.*//' | awk '{a=$8;if(a<0)a=-a;b=$4;if(b<0)b=-b; if(a+b>3)print}' | cut -c1-120 | head -50; }
run old33 $F/jerk69.app/Contents/MacOS/FiveFortyOne &
mkdir -p $B; for d in Config Source Content Tools; do rm -rf $B/$d; cp -cR "$G/$d" $B/$d; done; cp "$G/FiveFortyOne.uproject" $B/; [[ -d "$G/Plugins" ]] && cp -cR "$G/Plugins" $B/
cp /tmp/541/s/589849505096/scratchpad/jerksrc/FFHero.cpp $B/Source/FiveFortyOne/; say "copy made"
export DOTNET_PROCESSOR_COUNT=2 DOTNET_TieredPGO=0 DOTNET_gcServer=0 DOTNET_gcConcurrent=0; nice -n 10 "$UE/Engine/Build/BatchFiles/Mac/Build.sh" FiveFortyOneEditor Mac Development -project="$B/FiveFortyOne.uproject" -waitmutex -NoUBA -MaxParallelActions=6 > $W/log/blind-build.txt 2>&1; C=$?; say "built: exit $C"; (( C )) && { /usr/bin/grep -m5 "error" $W/log/blind-build.txt | cut -c1-300; wait; exit 1; }
run new33 ""; wait; for n in old33 new33; do print "== $n"; cuts $n; done; say done
