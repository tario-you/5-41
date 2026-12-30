#!/bin/zsh
# town64.sh : the test copy film64 with the town's fixes, then 07 (the noose after the cut) and 43 (the trees, the two buttons), each when fewer than two games draw
zmodload zsh/zselect; U=/tmp/541/541u; F=$U/film; $F/quick64.sh || exit 1; [[ -e $F/film64.app.once ]] || exit 1
export FLAGS="-FFCast=$F/cast23.json -FFSay=$F/say.txt -FFMouths=$U/faces/mouths/new.json"
drawn() { /bin/ps -axo command= | /usr/bin/grep "Contents/MacOS/\(FiveFortyOne\|UnrealEditor\) " | /usr/bin/grep -v "grep\|-nullrhi\|/bin/zsh" | wc -l | tr -d ' '; }
for x in 07-News:d 43-Land:t; do B=${x%%:*}; N=${B%%-*}; Q=0; while (( Q < 3 )); do if (( $(drawn) < 2 )); then Q=$((Q + 1)); else Q=0; fi; zselect -t 150; done; print "$(date '+%-I:%M:%S %p') $B begins"; $F/place.sh $F/town64/$N $F/film64.app "" $B $F/${x##*:}/at/$N 2>&1 | tail -2 | cut -c1-200; done; print "$(date '+%-I:%M:%S %p') both"
