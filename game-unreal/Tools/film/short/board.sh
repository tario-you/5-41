#!/bin/zsh
# board.sh OUT COLS SHOTS... : for each shot four of its small stills in a row, evenly spread
setopt nullglob; O=$1; C=$2; shift 2; S=/tmp/541/541u/film/short; D=$(mktemp -d $S/run/b.XXXX); K=0; for n in "$@"; do P=($S/look/$n/*.png(on)); N=${#P}; (( N )) || { print "$n: none"; continue; }; for i in {0..$((C - 1))}; do ln -s $P[$(( i * (N - 1) / (C > 1 ? C - 1 : 1) + 1 ))] $D/$(printf %03d $K).png; K=$((K + 1)); done; print "$n: $N"; done; ffmpeg -v error -y -framerate 1 -i $D/%03d.png -vf "scale=480:-1,tile=${C}x$((K / C))" -frames:v 1 -update 1 $O; rm -rf $D
