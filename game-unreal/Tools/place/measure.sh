#!/bin/zsh
# measure.sh NAME FROM AT SECONDS ["set|set"] : what a frame costs in the private copy at one place, on the same footing as the frame-rate chat's cost.sh and sets.sh (1280x720, 30 a second, one at a time through the usual door)
source "${0:A:h:h}/run/env.sh"; mkdir -p $W/cost; L=$W/cost/place-$1.txt; rm -f $L; export PROJ=${IN:-$W/place/proj}/FiveFortyOne.uproject; X=(-FFCost=$3); [[ -n $5 ]] && X=(-FFTune -FFPace=${PACE:-5} "-FFSets=$5")
"$G/Tools/run/unreal.sh" /Game/Maps/Set -game -ExecCmds="t.MaxFPS 30,r.Streaming.PoolSize 1200" -RenderOffscreen -Unattended -NoSplash -NoSound -NoLoadingScreen -ResX=1280 -ResY=720 -ForceRes -FFRobot -FFSame -FFFrom=$2 $X -abslog=$L >/dev/null 2>&1 & K=$!
( until grep -q "the stage is up" $L 2>/dev/null; do kill -0 $K 2>/dev/null || exit; sleep 1; done; for ((t = 0; t < 600; t += 2)); do (( $(grep -acE "541. [0-9]+ s, z" $L) >= $4 / 3 )) && break; sleep 2; kill -0 $K 2>/dev/null || exit; done;   # ends by readings taken, not by the clock: a run made to stand still takes none
 kill $K 2>/dev/null ) & wait $K; while kill -0 $K 2>/dev/null; do sleep 1; done
grep -aoE '541\| (set|[0-9]+ s, z).*' $L | cut -c1-150 | tail -30; [[ -z $5 ]] && python3 "$G/Tools/place/cost.py" $L .5 6; grep -aE "Fatal|Assertion" $L | head -3 | cut -c1-200; date '+%-I:%M:%S %p measured'
