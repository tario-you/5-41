#!/bin/zsh
# then67.sh : the test copy film67, then next11 is packed
F=/tmp/541/541u/film; $F/quick67.sh || { print "NOT BUILT"; exit 1; }; exec $F/pack7.sh next11
