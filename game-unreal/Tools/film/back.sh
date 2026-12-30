#!/bin/zsh
# back.sh DIR NN-Map : puts the take before the newest one back into the film (DIR is o or u); the newest goes to DIR/worse, nothing is deleted but what still-all.sh and skips-all.sh made of it, and they make it anew
F=/tmp/541/541u/film; S=/tmp/541/541u/place/film/still/$1; D=$F/$1; B=$2; [[ -s $D/before/$B.mp4 && -s $D/before/$B.txt && -s $D/$B.mp4 ]] || { print "no take before $1/$B"; exit 1; }
mkdir -p $D/worse; for E in mp4 txt skip; do [[ -e $D/$B.$E ]] && mv -f $D/$B.$E $D/worse/; done; rm -f $S/$B.mp4 $S/$B.txt $S/$B.skip $S/$B.seen $S/$B.seen.log $F/skips/$1-$B.done; for E in txt mp4; do cp $D/before/$B.$E $D/$B.$E; done; : > $F/cut.want; print "back: $1/$B, $(ffprobe -v error -show_entries format=duration -of csv=p=0 $D/$B.mp4) s"
