#!/bin/zsh
# join3.sh NAME : the finished track (run/NAME-full-silent.mp4) and the finished sound together, a small one to send, and the shots into the game
S=/tmp/541/541u/film/short; M="../movie/short"
F=$S/run/$1-full-silent.mp4; ffmpeg -nostdin -v error -y -i $F -i "$M/sound.wav" -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k -movflags +faststart "$M/$1-full.mp4"; ffprobe -v error -show_entries stream=codec_name,duration -of compact "$M/$1-full.mp4"
zsh $S/movies.sh $1; zsh $S/small.sh $1; print "$(date '+%-I:%M:%S %p') joined"
