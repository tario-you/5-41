#!/bin/zsh
# engine.sh [TAPE OUT.wav FROM TO] : engine.py, with a sound device that has no speaker behind it (-DeterministicAudio). It draws nothing.
G="${0:A:h:h:h}"; L=/tmp/541/541u/log/sound-engine${5}.txt; "$G/Tools/run/unreal.sh" -nullrhi -onethread -Unattended -NoSplash -nop4 -stdout -FullStdOutLogOutput -DeterministicAudio -UseFixedTimeStep -FPS=30 -ExecutePythonScript="$G/Tools/sound/engine.py $*" > $L 2>&1; c=$?; B="$G/Saved/BouncedWavFiles"; [[ -n $2 && -f "$B/${2:t}" ]] && mv "$B/${2:t}" "$2"   # the engine writes there and nowhere else
grep -E "541\||Render Mode|NonRealtime|Deterministic|CoreAudio|Traceback|LogPython: Error" $L | cut -c1-260 | head -30; echo "exit $c"; exit $c
