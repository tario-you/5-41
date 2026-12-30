#!/bin/zsh
# each.sh DIR N : as often as N more places are filmed in DIR the film is cut anew into his folder, until DIR/over
zmodload zsh/zselect; W=/tmp/541/541u; H=0; while :; do C=$(cat $1/log-*.txt 2>/dev/null | /usr/bin/grep -ac "filmed: "); O=0; [[ -e $1/over ]] && O=1; (( ${C:-0} - H >= $2 || O )) && { zselect -t 300; $W/film/cut.sh 2>&1 | tail -2; H=$C; }; (( O )) && exit; zselect -t 1000; done
