#!/bin/zsh
# ends with six pictures of the first twelve seconds of a place that is being filmed: first10.sh DIR PLACE
zmodload zsh/zselect; F=$1/$2.mp4; for i in {1..900}; do D=$(ffprobe -v error -show_entries format=duration -of csv=p=0 $F 2>/dev/null); (( ${${D:-0}%%.*} >= 13 )) && break; zselect -t 400; done
nice -n 10 ffmpeg -v error -y -ss 2 -i $F -vf "fps=1/2,scale=960:-1,tile=3x2" -frames:v 1 -q:v 3 $1/$2-first.jpg; print "$(date '+%-I:%M:%S %p') $1/$2-first.jpg"
