#!/bin/zsh
# pack7.sh NAME : the version after his, packed beside the picture checks (next4.sh); a pack that fails says so and ends with 1
N=$1; O=$(/tmp/541/s/589849505096/scratchpad/next4.sh $N 2>&1); print -r -- "$O" | cut -c1-240; print -r -- "$O" | grep -q " done$" || { print "$(date '+%-I:%M:%S %p') NOT PACKED"; exit 1; }; print "$(date '+%-I:%M:%S %p') packed"
