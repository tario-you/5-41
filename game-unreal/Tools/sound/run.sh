#!/bin/zsh
# run.sh NAME MAP SECONDS [more flags] : the robot plays SECONDS of a place, nothing is drawn and nothing is heard, and mix.py says what it would have sounded like, before the desk and after it. The tape is album/NAME/sound.txt
source "${0:A:h:h}/run/env.sh"; N=$1; M=$2; S=${3:-110}; A=$W/album/$N; L=$W/log/play-$N.txt; mkdir -p $A; rm -f $L $A/sound.txt; [[ -n $APP ]] || export PROJ=$W/play/five-forty-one/FiveFortyOne.uproject   # (APP=…/Contents/MacOS/FiveFortyOne: in a packed one)
"$G/Tools/run/unreal.sh" /Game/Maps/$M -game -nullrhi -UseFixedTimeStep -FPS=30 -ExecCmds="t.MaxFPS 90" -Unattended -NoSplash -NoSound -NoLoadingScreen -FFRobot -FFFrom=${FROM:-1000} -FFAlbum=$A -FFEvery=9999 -abslog=$L ${=4} >/dev/null 2>&1 & K=$!
( while kill -0 $K 2>/dev/null; do T=$(grep -aoE '541\| [0-9]+ s, z' $L 2>/dev/null | tail -1 | grep -oE '[0-9]+' | sed -n 2p); (( ${T:-0} >= S )) && { kill $K; break; }; sleep 1; done ) & wait $K; while kill -0 $K 2>/dev/null; do sleep 1; wait $K; done
date '+%-I:%M:%S %p played'; grep -aE '541\| (the desk|[0-9]+ lines are not|no mix|no sound)|Fatal|Assertion|Unhandled' $L | sed 's/.*541| /541| /' | sort | uniq -c | head -12; [[ -s $A/sound.txt ]] || { echo "no tape"; exit 1; }
nice /tmp/541/fish/v/bin/python "$G/Tools/sound/mix.py" $A/sound.txt --to $S --rows
