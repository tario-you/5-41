#!/bin/zsh
# when the main camera has come to the end of the story: the rows of again5.list (into DIR, from the doors of DIR2, NN-Map+NN-Map in one go), what shows most first, with the newest camera that has been started once and with say.txt's lines said again (12-29, 12:59 AM). The list is read anew after every row, so rows may be added while it runs
zmodload zsh/zselect; setopt nullglob; W=/tmp/541/541u; until [[ -e $W/film/t/over && -s $W/film/t/50-End.txt ]]; do zselect -t 1000; done
export FLAGS="-FFCast=$W/film/cast23.json -FFSay=$W/film/say.txt"; typeset -A Done_
while :; do N=''; for R in ${(f)"$(<$W/film/again5.list)"}; do [[ -n $R && -z ${Done_[$R]} ]] && { N=$R; break; }; done; [[ -z $N ]] && break; Done_[$N]=1; Q=(${=N}); O_=($W/film/film[23][0-9].app.once(n)); A=${O_[-1]%.once}; print "$(date '+%-I:%M:%S %p') $N with ${A:t}"; $W/film/again.sh $W/film/$Q[1] $A $W/film/$Q[2]/at $Q[3]; done
print "$(date '+%-I:%M:%S %p') all of them are in"
