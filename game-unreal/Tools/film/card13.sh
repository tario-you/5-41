#!/bin/zsh
# card13.sh : as soon as the film of 13 is past the card (98.27 s in film66): every picture round it, and flash.py over all of it so far
zmodload zsh/zselect; V=/tmp/541/541u/good/yes68/13/13-Hall.mp4; T=/tmp/541/s/589849505096/scratchpad; F=/tmp/541/541u/film
until (( $(ffprobe -v error -show_entries format=duration -of csv=p=0 $V) > 101.5 )); do zselect -t 150; done
/tmp/541/fish/v/bin/python $F/flash.py $V | cut -c1-900; ffmpeg -v error -y -ss 97.2 -i $V -vf "scale=400:-1,tile=8x8" -frames:v 1 -q:v 4 $T/card13.jpg; print "$(date '+%-I:%M:%S %p') card13.jpg"
