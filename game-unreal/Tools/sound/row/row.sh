#!/bin/zsh
# row.sh [FILM+FILM...] : does one film's sound run into the next one's as in the movie, does the picture keep to it, on a full Mac, after a key, with the sound dead. The very lines of FFFilm.cpp, a make-believe sound engine, the movie's own sound; ten seconds, no Unreal, nothing heard
D=${0:A:h}; G=${D:h:h:h}; T=/tmp/541/541u/sound/game/row; mkdir -p $T; F=${1:-e1+e2}; P=(env PYTHONPATH=/tmp/541/541u/short/lib/p312 PYTHONDONTWRITEBYTECODE=1 /opt/homebrew/bin/python3.12)
$P $D/make.py "${G:h}" $T $F && clang++ -std=c++20 -O2 -w -I$T -o $T/row $D/row.cpp || exit 1
for m in "calm 60" "calm 24" "full 60" "skip 60" "dead 60"; do echo "== $m"; a=(${=m}); $T/row $T $a ${(s:+:)F}; [[ $a[1] == dead ]] || $P $D/same.py $T $a[1] ${(s:+:)F}; done
