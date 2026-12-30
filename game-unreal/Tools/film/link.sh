#!/bin/zsh
# link.sh NAME : every source file that differs from the ones the app was built from is compiled and linked, then a filming copy film/NAME.app
G="."; W=/tmp/541/541u; A=$W/app/five-forty-one/Source/FiveFortyOne; cd "$G"; F=(); I=0
for f in Source/FiveFortyOne/*.h; do cmp -s "$f" "$A/${f:t}" || { print "a header differs: ${f:t}, building all"; $W/film/build3.sh $1; exit $?; }; done
for f in Source/FiveFortyOne/*.inl; do cmp -s "$f" "$A/${f:t}" || { cp "$f" "$A/${f:t}"; for c in $(/usr/bin/grep -l "${f:t}" Source/FiveFortyOne/*.cpp); do F+=(${c:t:r}); done; }; done
for f in Source/FiveFortyOne/*.cpp; do cmp -s "$f" "$A/${f:t}" || F+=(${f:t:r}); done; F=(${(u)F}); print "$(date '+%-I:%M:%S %p') compiling: $F"
(( $#F )) && { Tools/run/one.sh $F || exit 1; }; $W/film/app.sh $1
