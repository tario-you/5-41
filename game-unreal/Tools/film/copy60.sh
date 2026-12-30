#!/bin/zsh
# copy60.sh : full build of HEAD into film60.app (the staged content of 8:14 AM), then its first unseen start while nobody is at the Mac
F=/tmp/541/541u/film; JOBS=6 $F/build3.sh film60 || exit 1
[[ -x $F/film60.app/Contents/MacOS/FiveFortyOne ]] || { print "no film60"; exit 1; }
$F/first.sh $F/film60.app; [[ -e $F/film60.app.once ]] && print "$(date '+%-I:%M:%S %p') film60 may play"
