#!/bin/zsh
# whole.sh NAME : cut the pictures, make the sound to that cut, put both together -> movie/short/NAME.mp4
S=/tmp/541/541u/film/short; M="../movie/short"
python3 -I $S/cut.py $S/run/$1-silent.mp4 && zsh "$M/sound/make.sh" 2>&1 | tail -4 && ffmpeg -v error -y -i $S/run/$1-silent.mp4 -i "$M/sound.wav" -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k -movflags +faststart "$M/$1.mp4" && ls -la "$M/$1.mp4" | awk '{print $5}' && ffprobe -v error -show_entries stream=codec_name,duration -of compact "$M/$1.mp4"
