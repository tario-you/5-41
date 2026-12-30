#!/bin/zsh
# ready.sh APPNAME PLACES : the first start, then blind through PLACES with say.txt's lines; only when it came through does APP.once stand there, which is what go32.sh and again6.sh choose by
setopt nullglob; W=/tmp/541/541u; G="."; A=$W/film/$1.app; P=$2; $W/film/first.sh $A 28000 || exit 1; mv -f $A.once $A.begun
N=${#${(s:,:)P}}; MAP=${P%%,*} NEED=$N CORES=2 "$G/Tools/run/through.sh" ready-$1 $A 1800 "-FFOn -FFOnly=$P -FFCast=$W/film/cast23.json -FFSay=$W/film/say.txt" || { print "$1 did not come through $P"; exit 1; }
L=$W/log/play-ready-$1.txt; /usr/bin/grep -ao "silo: [0-9]* pieces of the second clock.*" $L; while IFS= read -r l; do [[ -n $l ]] || continue; /usr/bin/grep -aF "$l" $L | /usr/bin/grep -aq "541| says " && print "heard: ${l:0:60}" || print "not heard: ${l:0:60}"; done < $W/film/say.txt; /usr/bin/grep -a "not said, somebody" $L | sed 's/.*541| //' | cut -c1-140; : > $A.once; print "$(date '+%-I:%M:%S %p') $1 may film"
