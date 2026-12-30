#!/bin/zsh
# before the second night the camera changes over; the program is built as late as can be (when the second day begins to be filmed), and if a file is half written just then, film19 does it
zmodload zsh/zselect; W=/tmp/541/541u; until /usr/bin/grep -aq "filmed: .*/10-Limbo," $W/film/h/log-all.txt; do zselect -t 200; done; A=film20; $W/film/link.sh $A || A=film19; print "with $A"; exec $W/film/on.sh $W/film/h movie-16 11-Land 12 $W/film/j $W/film/$A.app
