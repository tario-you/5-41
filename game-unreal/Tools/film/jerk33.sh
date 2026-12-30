#!/bin/zsh
# jerk33.sh : the rally with the logging copy of 1:48 PM (rally as in his version), without drawing: where the lens looks in the first and the second picture after each cut
F=/tmp/541/541u/film; export FLAGS="-FFCast=$F/cast23.json -FFSay=$F/say.txt -FFMouths=/tmp/541/541u/faces/mouths/new.json -nullrhi"
$F/place.sh $F/jerkrun/33 $F/jerk69.app "" 33-Rally $F/t/at/33 2>&1 | tail -1 | cut -c1-160
/usr/bin/grep -ah JERK $F/jerkrun/33/log-*.txt | sed -E 's/.*541\| JERK //; s/ \| on.*Eye/ Eye/; s/Low.*Pitch/Pitch/; s/OffP.*Fov/Fov/; s/Tilt.*//' | awk '{a=$8;if(a<0)a=-a;b=$4;if(b<0)b=-b;c=$6;if(c<0)c=-c; if(a+b>3||c>20)print}' | head -60
print "$(date '+%-I:%M:%S %p') done"
