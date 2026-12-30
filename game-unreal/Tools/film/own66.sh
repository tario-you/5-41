#!/bin/zsh
# own66.sh : with film66 the three crowd places, the ruins before the cleaner's window and the opening, one after another, each when fewer than two games draw
zmodload zsh/zselect; U=/tmp/541/541u; F=$U/film; until [[ -e $F/film66.app.once ]]; do zselect -t 100; done
export FLAGS="-FFCast=$F/cast23.json -FFSay=$F/say.txt -FFMouths=$U/faces/mouths/new.json"
drawn() { /bin/ps -axo command= | /usr/bin/grep "Contents/MacOS/\(FiveFortyOne\|UnrealEditor\) " | /usr/bin/grep -v "grep\|-nullrhi\|/bin/zsh" | wc -l | tr -d ' '; }
for x in 34-Note:t 32-Senate:t 40-Top:t 33-Rally:t 00-Set:; do B=${x%%:*}; N=${B%%-*}; R=${x##*:}; Q=0; while (( Q < 3 )); do if (( $(drawn) < 2 )); then Q=$((Q + 1)); else Q=0; fi; zselect -t 120; done; print "$(date '+%-I:%M:%S %p') $B begins"; $F/place.sh $F/own66/$N $F/film66.app "" $B ${R:+$F/$R/at/$N} 2>&1 | tail -2 | cut -c1-200; done; print "$(date '+%-I:%M:%S %p') all five"
