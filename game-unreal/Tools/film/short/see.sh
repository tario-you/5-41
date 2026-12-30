#!/bin/zsh
# see.sh OUT.png FILE... : six pictures of each film in a row, one film under the other
O=$1; shift; S=/tmp/541/541u/film/short; T=$(mktemp -d $S/run/v.XXXX); K=0; A=(); for f in "$@"; do [[ -s $f ]] || { print "none: $f"; continue; }; D=$(ffprobe -v error -show_entries format=duration -of csv=p=0 $f); print "${f:t} $D s"; ffmpeg -v error -y -i $f -vf "fps=6/$D,scale=400:225,tile=6x1" -frames:v 1 -update 1 $T/$K.png && A+=(-i $T/$K.png) && K=$((K + 1)); done; (( K > 1 )) && ffmpeg -v error -y $A -filter_complex vstack=$K -frames:v 1 -update 1 $O || cp $T/0.png $O; rm -rf $T
