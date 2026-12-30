#!/bin/zsh
# sheet.sh DIR PLACE… : when these places are filmed in DIR (NN-Map.txt is written when a film is whole), forty-two pictures of each on one sheet, DIR/NN-Map.jpg; says which
zmodload zsh/zselect; D=$1; shift; for p in $@; do until /usr/bin/grep -aqs "filmed: .*/$p," $D/log-all.txt $D/log-again.txt; do zselect -t 300; done; zselect -t 100; F=$D/$p.mp4; S=$(ffprobe -v error -show_entries format=duration -of csv=p=0 $F); nice -n 10 ffmpeg -v error -y -i $F -vf "fps=42/$S,scale=440:-1,tile=7x6" -frames:v 1 $D/$p.jpg; print "$(date '+%-I:%M:%S %p') $D/$p.jpg, $S s"; done
