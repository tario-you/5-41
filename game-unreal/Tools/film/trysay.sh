#!/bin/zsh
# film30 without drawing through three lives with lines said again; says which of say.txt's were really said
W=/tmp/541/541u; G="."; NEED=1 CORES=2 MAP=Silo "$G/Tools/run/through.sh" say30 $W/film/film30.app 240 "-FFOn -FFOnly=Silo,Rally,Reel -FFCast=$W/film/cast23.json -FFSay=$W/film/say.txt"
L=$W/log/play-say30.txt; /usr/bin/grep -a "said again" $L | sed 's/.*541| //'; while IFS= read -r l; do [[ -n $l ]] && /usr/bin/grep -aF "$l" $L | /usr/bin/grep -a "says " | head -1 | sed 's/.*541| //' | cut -c1-120; done < $W/film/say.txt
