#!/bin/zsh
# packnext.sh : after the running build: the two materials baked, everything cooked and staged (next4.sh next5), then a camera copy film55 of it, started once unseen
zmodload zsh/zselect; W=/tmp/541/541u; G="."; cd "$G"; say() { print "$(date '+%-I:%M:%S %p') $*" }
say "baking"; T0=$(date +%s); O=$(FIRST=1 SLOT=in4 Tools/run/all.sh "ue bake8 stuff.py dive still" 2>&1); print -r -- "$O" | tail -8 | cut -c1-200
for m in Content/Look/M_Dive.uasset Content/Look/M_Still.uasset Content/Night/M_Still.uasset; do print "$(stat -f '%Sm' -t %H:%M:%S $m) $m"; done
(( $(stat -f %m Content/Look/M_Dive.uasset) >= T0 && ( $(stat -f %m Content/Look/M_Still.uasset) >= T0 || $(stat -f %m Content/Night/M_Still.uasset) >= T0 ) )) || { say "the materials were not baked"; exit 1; }
/tmp/541/s/589849505096/scratchpad/next4.sh next5 FFSenate FFWorker FFTop FFUp FFDate 2>&1 | cut -c1-240; say "packed"
$W/film/app.sh film55 && $W/film/first.sh $W/film/film55.app; say "film55 may play"
