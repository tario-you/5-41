#!/bin/zsh
# stuck.sh LOG : ends a run without pictures as soon as one place takes more than 900 s of its own time
zmodload zsh/zselect; L=$1; N=${${L:t:r}#play-}; zselect -t 1500; while pgrep -f "through-$N.app" >/dev/null; do T=$(python3 /tmp/541/541u/film/at.py $L | sed -E 's/ \|.*//' | awk '{print $NF}'); (( ${T:-0} > 900 )) && { print "stuck, $T s in one place"; pkill -TERM -f "through-$N.app/Contents"; exit; }; zselect -t 300; done
