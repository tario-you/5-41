#!/bin/zsh
# when the main camera has come to the end of the story: everything whose newest take is older than its last mend once more, into film/o, what shows most first (12-28, 11:26 PM)
zmodload zsh/zselect; setopt nullglob; W=/tmp/541/541u; E=0; until (( E )); do for d in t s; do [[ -e $W/film/$d/over && -s $W/film/$d/50-End.txt ]] && E=1; done; zselect -t 1000; done; O_=($W/film/film2[0-9].app.once(n)); A=${O_[-1]%.once}; print "with ${A:t}"; export FLAGS="-FFCast=$W/film/cast23.json"; 
$W/film/again.sh $W/film/o $A $W/film/h/at 11-Land+12-Night
$W/film/again.sh $W/film/o $A $W/film/l/at 18-Land+19-Night 24-Statue 21-Mine 27-Pitch
$W/film/again.sh $W/film/o $A $W/film/j/at 15-Count+16-Table
$W/film/again.sh $W/film/o $A $W/film/a/at 00-Set
$W/film/again.sh $W/film/o $A $W/film/j/at 13-Hall+14-Road
$W/film/again.sh $W/film/o $A $W/film/h/at 07-News+08-Room+09-Kitchen
print "$(date '+%-I:%M:%S %p') all of them are in"
