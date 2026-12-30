#!/bin/zsh
# date63.sh : a test copy with today's source (the restaurant's bell) and 29-Date in it, when fewer than two games draw
zmodload zsh/zselect; U=/tmp/541/541u; F=$U/film; export FLAGS="-FFCast=$F/cast23.json -FFSay=$F/say.txt"
$F/app.sh film63 || exit 1; codesign --verify $F/film63.app && print "$(date '+%-I:%M:%S %p') film63 whole"; $F/first.sh $F/film63.app; [[ -e $F/film63.app.once ]] || exit 1
drawn() { /bin/ps -axo command= | /usr/bin/grep "Contents/MacOS/\(FiveFortyOne\|UnrealEditor\) " | /usr/bin/grep -v "grep\|-nullrhi\|/bin/zsh" | wc -l | tr -d ' '; }
Q=0; while (( Q < 3 )); do if (( $(drawn) < 2 )); then Q=$((Q + 1)); else Q=0; fi; zselect -t 150; done; print "$(date '+%-I:%M:%S %p') 29 begins"
$F/place.sh $F/date63 $F/film63.app "" 29-Date $F/t/at/29 2>&1 | tail -2 | cut -c1-200
