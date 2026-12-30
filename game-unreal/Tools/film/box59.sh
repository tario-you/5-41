#!/bin/zsh
# box59.sh : 46-Up with film59, for the open box; begins when fewer than two games are open
zmodload zsh/zselect; U=/tmp/541/541u; F=$U/film; export FLAGS="-FFCast=$F/cast23.json -FFSay=$F/say.txt"
open_() { pgrep -f "Contents/MacOS/FiveFortyOne " | wc -l | tr -d ' '; }
Q=0; until (( Q >= 2 )); do (( $(open_) < 2 )) && (( Q++ )) || Q=0; zselect -t 150; done; print "$(date '+%-I:%M:%S %p') 46 begins"
$F/place.sh $F/box $F/film59.app "" 46-Up $F/t/at/46 2>&1 | tail -2 | cut -c1-200
