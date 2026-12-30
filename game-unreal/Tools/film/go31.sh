#!/bin/zsh
# the main camera from the office (28) with film29 (his body hangs under his eye), into film/t. Without waiting for the run without drawing: it stood still for eleven minutes behind other chats' runs (12:05 AM), and the one line had been played through that way already
zmodload zsh/zselect; W=/tmp/541/541u; G="."; D=$W/film/t; A=$W/film/film29.app; [[ -e $A.once ]] || exit 1
rm -rf $D/saves-all; mkdir -p $D/saves-all; cp $W/film/m/at/28/*(.) $D/saves-all/; print "28 1000.0" > $D/saves-all/moment.541; touch $D/00-Set.bad; $W/film/keep.sh $D $D/saves-all & K=$!; trap "kill $K 2>/dev/null" EXIT; print "$(date '+%-I:%M:%S %p') goes on from 28 with film29"; "$G/Tools/run/movie.sh" $D $A "" -FFCast=$W/film/cast23.json; touch $D/over
