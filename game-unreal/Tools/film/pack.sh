#!/bin/zsh
# pack.sh NAME : everything new, pictures and people too, into the app the film copies are made from, and one copy of it
W=/tmp/541/541u; cd "."
for s in "copy" "code" "cook" "stage"; do T=$SECONDS; case $s in copy) Tools/run/app.sh copy;; code) FF_JOBS=3 Tools/run/app.sh code;; cook) SEAT=0 CORES=3 Tools/run/app.sh cook;; stage) PACK=3 Tools/run/app.sh stage;; esac > $W/film/pack-$s.txt 2>&1; X=$?; print "$(date '+%-I:%M:%S %p') $s: exit $X, $((SECONDS - T)) s; $(tail -1 $W/film/pack-$s.txt | cut -c1-140)"; (( X )) && exit $X; done; $W/film/app.sh $1
