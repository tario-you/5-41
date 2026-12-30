#!/bin/zsh
# jerkrun.sh : a copy that writes down every sudden movement of the lens (jerk69), and the scenes that have them run once without drawing
G="."; F=/tmp/541/541u/film; cd "$G"
SRC=/tmp/541/s/589849505096/scratchpad/jerksrc OLDH=1 Tools/run/one.sh FFHero || exit 1; $F/app.sh jerk69 || exit 1; $F/first.sh $F/jerk69.app
export FLAGS="-FFCast=$F/cast23.json -FFSay=$F/say.txt -FFMouths=/tmp/541/541u/faces/mouths/new.json -nullrhi"
for x in 01-Works:Works 06-Bakery:Bakery 25-Gallows:Gallows 26-Queue:Queue; do B=${x%%:*}; $F/place.sh $F/jerkrun/${B%%-*} $F/jerk69.app ${x##*:} $B > $F/jerkrun-${B%%-*}.txt 2>&1 & done; wait; print "$(date '+%-I:%M:%S %p') $(/usr/bin/grep -ac JERK $F/jerkrun/*/log-*.txt | tr '\n' ' ')"
