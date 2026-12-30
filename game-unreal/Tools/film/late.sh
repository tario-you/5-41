#!/bin/zsh
# if Bram is not mended by the time the battle planner's table is filmed, the program is made without him, so that the lit answers and the rest still come in before the third country day; his mend then gets a program of its own
zmodload zsh/zselect; W=/tmp/541/541u; until /usr/bin/grep -aq "filmed: .*/15-Count," $W/film/j/log-all.txt; do [[ -e $W/film/bram.ready ]] && { print "Bram is in time"; exit; }; zselect -t 300; done; [[ -e $W/film/bram.ready ]] || { : > $W/film/bram.ready; : > $W/film/bram.late; print "$(date '+%-I:%M:%S %p') made without Bram"; }
