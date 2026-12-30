#!/bin/zsh
# ready6.sh APP PLACES MOUTHS NAMES… : links these source files into the film's program (one.sh), and only then makes the camera copy, starts it once and plays it blind (ready4.sh). A file that does not compile stops it here, and the camera goes on with the copy it has
W=/tmp/541/541u; cd "." || exit 1
A=$1; P=$2; M=$3; shift 3; O=$(OLDH=1 Tools/run/one.sh $@ 2>&1); R=$?; print -r -- "$O" | tail -4 | cut -c1-300; [[ $R == 0 && $O == *linked:* ]] || { print "not linked"; exit 1; }
for f in $@; do cmp -s Source/FiveFortyOne/$f.cpp $W/app/five-forty-one/Source/FiveFortyOne/$f.cpp || { print "not the same: $f"; exit 1; }; done
exec $W/film/ready4.sh $A $P $M
