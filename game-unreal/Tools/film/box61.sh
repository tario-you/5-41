#!/bin/zsh
# box61.sh : 46-Up with film61, for the open box; begins when fewer than two games are open (box59.sh never began: (( Q++ )) from 0 counts as false and set Q back)
zmodload zsh/zselect; U=/tmp/541/541u; F=$U/film; export FLAGS="-FFCast=$F/cast23.json -FFSay=$F/say.txt"
until [[ -e $F/film61.app.once ]]; do zselect -t 200; done
Q=0; while (( Q < 2 )); do if (( $(pgrep -f "Contents/MacOS/FiveFortyOne " | wc -l) < 2 )); then Q=$((Q + 1)); else Q=0; fi; zselect -t 150; done; print "$(date '+%-I:%M:%S %p') 46 begins"
$F/place.sh $F/box $F/film61.app "" 46-Up $F/t/at/46 2>&1 | tail -2 | cut -c1-200
