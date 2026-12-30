#!/bin/zsh
# go34.sh NN APP : the main camera goes on in film/t from place NN with APP (go33.sh gave up at 47: the old camera took more than two seconds to go, 12-29, 4:05 AM). It waits up to a minute for the old one
zmodload zsh/zselect; setopt nullglob; W=/tmp/541/541u; F=$W/film; D=$F/t; N=$1; A=$F/$2; G="."; say() { print "$(date '+%-I:%M:%S %p') $*"; }
[[ -e $A.once && -s $D/at/$N/where.541 ]] || { say "no tested ${A:t}, or no door $N"; exit 1; }
for I in {1..60}; do pgrep -f "FFReel=$D " >/dev/null || break; zselect -t 100; done; pgrep -f "FFReel=$D " >/dev/null && { say "the old camera is still there"; exit 1; }
say "on from $N with ${A:t}"; rm -f $D/$N-*.mp4 $D/$N-*.txt $D/over; mv $D/log-all.txt $D/log-to$N.txt; rm -rf $D/saves-all; mkdir -p $D/saves-all; cp $D/at/$N/*(.) $D/saves-all/; print "$((10#$N)) 1000.0" > $D/saves-all/moment.541
$F/keep.sh $D $D/saves-all & K=$!; trap "kill $K 2>/dev/null" EXIT; "$G/Tools/run/movie.sh" $D $A "" -FFCast=$F/cast23.json -FFSay=$F/say.txt; touch $D/over
