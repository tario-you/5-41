#!/bin/zsh
# four.sh TAG : as soon as the build with the desk in it is in the copy the tests run in, the opening from the tent (110 s) and three other lives, one after the other, not drawn and not heard; what each sounds like before and after the desk
source "${0:A:h:h}/run/env.sh"; cd "$G"; B=$W/play/five-forty-one/Binaries/Mac/libUnrealEditor-FiveFortyOne.dylib
for i in {1..900}; do [[ -n $APP ]] && break; [[ -f $B ]] && { nm $B 2>/dev/null | grep -q FFCut; } && break; sleep 4; done; (( i == 900 )) && { echo "no build with the desk in it"; exit 1; }
[[ -n $APP ]] || rsync -a Content/Data/ $W/play/five-forty-one/Content/Data/; echo "$(date '+%-I:%M:%S %p') the build is there"
for m in ${=PLACES:-Set:110 Works:150 Ward:150 Hall:200}; do echo "== $m"; Tools/sound/run.sh $1-${m%:*} ${m%:*} ${m#*:}; done
