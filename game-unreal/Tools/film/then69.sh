#!/bin/zsh
# then69.sh : the test copy film69, then the rally and the founder's death are filmed with it, when fewer than three games draw
zmodload zsh/zselect; U=/tmp/541/541u; F=$U/film; $F/quick69.sh || { print "NOT BUILT"; exit 1; }
export FLAGS="-FFCast=$F/cast23.json -FFSay=$F/say.txt -FFMouths=$U/faces/mouths/new.json"
drawn() { /bin/ps -axo command= | /usr/bin/grep "Contents/MacOS/\(FiveFortyOne\|UnrealEditor\) " | /usr/bin/grep -v "grep\|-nullrhi\|/bin/zsh" | wc -l | tr -d ' '; }
one() { B=$1; N=${B%%-*}; print "$(date '+%-I:%M:%S %p') $B begins"; $F/place.sh $F/own69/$N $F/film69.app "" $B $F/$2/at/$N 2>&1 | tail -2 | cut -c1-200; /tmp/541/fish/v/bin/python $F/flash.py $F/own69/$N/$B.mp4 | cut -c1-900; }
free() { Q=0; while (( Q < 3 )); do if (( $(drawn) < 3 )); then Q=$((Q + 1)); else Q=0; fi; zselect -t 120; done; }
free; one 33-Rally t & zselect -t 1500; free; one 27-Pitch l & wait; print "$(date '+%-I:%M:%S %p') done"
