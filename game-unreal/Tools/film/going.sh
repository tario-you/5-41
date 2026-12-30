#!/bin/zsh
# ends when the main camera has changed over and films the third country day, or when it has stood still for five minutes on end
zmodload zsh/zselect; W=/tmp/541/541u; S=$SECONDS; while :; do [[ -s $W/film/l/18-Land.mp4 ]] && { print "$(date '+%-I:%M:%S %p') the third country day is being filmed"; exit; }; P=$(pgrep -f "film20.app/Contents/MacO[S]" | head -1); [[ -n $P && $(ps -o state= -p $P) != T* ]] && S=$SECONDS; (( SECONDS - S > 300 )) && { print "$(date '+%-I:%M:%S %p') it has stood still for five minutes"; exit 1; }; zselect -t 500; done
