#!/bin/zsh
# jerkall.sh OUT FILM... : jerk.py over many films, five at a time, on the slow cores
O=$1; shift; : > $O; print -l -- "$@" | tr '\n' '\0' | taskpolicy -b xargs -0 -n 1 -P 5 /tmp/541/fish/v/bin/python "${0:A:h}/jerk.py" >> $O; sort -t- -k1,1n $O -o $O; print "$(date '+%-I:%M:%S %p') $(wc -l < $O | tr -d ' ') films measured, $(grep -vc ': steady' $O) with a twitch"
