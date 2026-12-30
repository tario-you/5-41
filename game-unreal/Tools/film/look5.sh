#!/bin/zsh
# look4.sh PLACE… : once the last of these places is whole in film/j or a later folder, lays out 24 pictures of each and ends, which wakes me
zmodload zsh/zselect; setopt nullglob; W=/tmp/541/541u; L=${@[-1]}; while :; do F=($W/film/[j-t]/$L.txt); (( ${#F} )) && break; zselect -t 500; done; zselect -t 200
for p in $@; do F=($W/film/[j-t]/$p.txt); (( ${#F} )) || { print "$p not there"; continue; }; M=${F[-1]:r}.mp4; S=$(ffprobe -v error -show_entries format=duration -of csv=p=0 $M); ffmpeg -nostdin -v error -y -i $M -vf "fps=24/$S,scale=640:-1,tile=6x4" -frames:v 1 -q:v 3 ${F[-1]:r}.jpg; print "$(date '+%-I:%M:%S %p') ${F[-1]:r}.jpg, $S s"; done
