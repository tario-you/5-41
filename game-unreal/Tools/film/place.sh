#!/bin/zsh
# place.sh DIR APP PLACES NN-Map [DOOR] : films until that place is done and stops. DOOR: DIR/at/NN of an earlier film, to go on from there
W=/tmp/541/541u; G="."; zmodload zsh/zselect; D=$1; A=$2; P=$3; U=$4; N=${${P:-all}%%,*}; mkdir -p $D/saves-$N; [[ -n $5 ]] && { cp -c $5/* $D/saves-$N/; print "$((10#${5:t})) 1000.0" > $D/saves-$N/moment-book.541; } 
"$G/Tools/run/movie.sh" $D $A "$P" ${=FLAGS} > $D/run.txt 2>&1 & K=$!; L=$D/log-$N.txt; until /usr/bin/grep -aq "filmed: .*/$U," $L 2>/dev/null; do kill -0 $K 2>/dev/null || break; zselect -t 200; done; pkill -TERM -f "FFReel=$D .*log-${N}[.]txt"; wait $K; [[ -s $D/$U.txt ]] || tail -5 $D/run.txt; print "$(date '+%-I:%M:%S %p') $U: $(ffprobe -v error -show_entries format=duration -of csv=p=0 $D/$U.mp4) s"
