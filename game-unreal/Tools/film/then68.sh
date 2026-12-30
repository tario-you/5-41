#!/bin/zsh
# then68.sh : the test copy film68, then next12 is packed
F=/tmp/541/541u/film; $F/quick68.sh || { print "NOT BUILT"; exit 1; }; exec $F/pack7.sh next12
