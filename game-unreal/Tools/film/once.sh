#!/bin/zsh
# once.sh DIR COPY DOORS PLACE : one place filmed once more after the retakes have ended, then the film joined and checked anew (final.sh now)
W=/tmp/541/541u; F=$W/film; export FLAGS="-FFCast=$F/cast23.json -FFSay=$F/say.txt -FFMouths=$W/faces/mouths/new.json"
$F/again.sh $F/$1 $F/$2.app $F/$3/at $4; rm -f $F/cut.want; $F/cut.sh 2>&1 | tail -3; $F/final.sh now
