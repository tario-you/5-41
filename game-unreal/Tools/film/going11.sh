#!/bin/zsh
# ends when the last picture (50) is filmed, when no camera has run for four minutes, or when it has stood still for ten minutes on end
zmodload zsh/zselect; setopt nullglob; W=/tmp/541/541u; Q=~/.local/state/waiters; S=$SECONDS; V=$SECONDS
while :; do for d in t s; do [[ -s $W/film/$d/50-End.txt ]] && { print "$(date '+%-I:%M:%S %p') the story is filmed to its end, in $d"; exit; }; done
P=$(pgrep -f "/film[23][0-9].app/Contents/MacO[S].*FFReel=$W/film/[st] " | head -1); [[ -n $P ]] && V=$SECONDS; (( SECONDS - V > 240 )) && { print "$(date '+%-I:%M:%S %p') no camera"; tail -4 $Q/movie-41/out.log; exit 1; }
[[ -n $P && $(ps -o state= -p $P) != T* ]] && S=$SECONDS; (( SECONDS - S > 600 )) && { print "$(date '+%-I:%M:%S %p') it has stood still for ten minutes"; exit 1; }; zselect -t 500; done
