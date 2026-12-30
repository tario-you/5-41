#!/bin/zsh
# copy56.sh : full build of HEAD into film56.app (the staged content of 8:14 AM), then its first unseen start while nobody is at the Mac
F=/tmp/541/541u/film; JOBS=6 $F/build3.sh film56 || exit 1
[[ -x $F/film56.app/Contents/MacOS/FiveFortyOne ]] || { print "no film56"; exit 1; }
$F/first.sh $F/film56.app; [[ -e $F/film56.app.once ]] && print "$(date '+%-I:%M:%S %p') film56 may play"
