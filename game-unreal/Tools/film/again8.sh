#!/bin/zsh
# again7.sh with the mouths' own file, and: again6.sh with cameras 40 and up: again5.sh, and a row may end in the number of the first camera that has its mend ("u t 31-Night 31"): such a row waits, behind all others, until that camera has been started once
zmodload zsh/zselect; setopt nullglob; W=/tmp/541/541u; until [[ -e $W/film/t/over && -s $W/film/t/50-End.txt ]]; do zselect -t 1000; done
export FLAGS="-FFCast=$W/film/cast23.json -FFSay=$W/film/say.txt -FFMouths=/tmp/541/541u/faces/mouths/new.json"; typeset -A Done_
while :; do N=''; WAIT=0; O_=($W/film/film[234][0-9].app.once(n)); A=${O_[-1]%.once}; H=${${A:t}//[^0-9]/}
for R in ${(f)"$(<$W/film/again5.list)"}; do [[ -n $R && -z ${Done_[$R]} ]] || continue; Q=(${=R}); (( ${Q[4]:-0} > H )) && { WAIT=1; continue; }; N=$R; break; done
if [[ -z $N ]]; then (( WAIT )) || break; zselect -t 1000; continue; fi; Done_[$N]=1; Q=(${=N}); print "$(date '+%-I:%M:%S %p') $N with ${A:t}"; ${TRY:+print} $W/film/again.sh $W/film/$Q[1] $A $W/film/$Q[2]/at $Q[3]; done
print "$(date '+%-I:%M:%S %p') all of them are in"
