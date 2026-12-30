#!/bin/zsh
# after.sh DIR NN-Map … : waits until these are filmed, then cuts
zmodload zsh/zselect; D=$1; shift; for B in $@; do until /usr/bin/grep -haq "filmed: .*/$B," $D/log-*.txt 2>/dev/null; do pgrep -f "(FFReel=|movie.sh )$D " >/dev/null || { print "gone before $B"; break 2; }; zselect -t 300; done; print "$(date '+%-I:%M:%S %p') $B is filmed"; done; /tmp/541/541u/film/cut.sh 2>&1 | tail -5
