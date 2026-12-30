#!/bin/zsh
# ask.sh NAME [seconds] < code : lays it into the box and prints the answer
B=/tmp/541/541u/faces/rig; N=$1; rm -f $B/$N.out $B/$N.done.py; cat > $B/.$N.in; mv $B/.$N.in $B/$N.run.py; for ((i = 0; i < ${2:-90} * 4; i++)); do [[ -e $B/$N.out ]] && { cat $B/$N.out; exit; }; sleep .25; done; print "no answer yet"
