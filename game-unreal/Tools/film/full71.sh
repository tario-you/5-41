#!/bin/zsh
# full72.sh NAME : everything there is in the project now into the test copy NAME, and a file NAME.ready when it stands
# The packing waits for memory and begins again when the Mac's memory guard has ended it (12-29, 3:40 PM: somebody's 39 GB language model came up in the middle of it, exit 143, and two chats waited for a copy that never came)
zmodload zsh/zselect; G="."; F=/tmp/541/541u/film; N=$1; cd "$G"; rm -f $F/$N.ready
room() { local n=0; until (( $(memory_pressure -Q | awk '/free percentage/ {print int($NF)}') >= 22 )); do (( n++ == 0 )) && print "$(date '+%-I:%M:%S %p') waiting for memory"; zselect -t 500; done; }
Tools/run/app.sh copy code || exit 1
# the voices first: 25 GB of them, and the packing beside them drives the memory over the line at which they step aside (12-29, 3:43 PM: seven times in a minute). voices-first.sh takes its flag away by itself after 40 minutes at most
[[ -e /tmp/541/541u/voices-only ]] && print "$(date '+%-I:%M:%S %p') compiled; the recording goes first"; while [[ -e /tmp/541/541u/voices-only ]]; do zselect -t 300; done
room; SEAT=0 Tools/run/app.sh cook || { room; SEAT=0 Tools/run/app.sh cook; } || exit 1
for i in 1 2 3 4; do room; Tools/run/app.sh stage; c=$?; (( c == 0 )) && break; (( c == 143 || c == 137 )) || exit 1; print "$(date '+%-I:%M:%S %p') packing was ended from outside, once more"; done; (( c )) && exit 1
$F/app.sh $N || exit 1; codesign --verify $F/$N.app && { print "$(date '+%-I:%M:%S %p') $N whole"; date > $F/$N.ready; }
