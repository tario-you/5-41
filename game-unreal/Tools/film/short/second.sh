#!/bin/zsh
# second.sh NAME : when all my rows are through: the whole cut with sound, and one small enough to send (under 30 MiB)
S=/tmp/541/541u/film/short; M="../movie/short"
zsh $S/whole.sh $1-full; L=$(ffprobe -v error -show_entries format=duration -of csv=p=0 $S/run/$1-full-silent.mp4); V=$(( 26.5 * 8000 / L - 165 )); V=${V%%.*}
ffmpeg -v error -y -i $S/run/$1-full-silent.mp4 -c:v libx264 -preset slow -tune animation -b:v ${V}k -maxrate $((V * 2))k -bufsize $((V * 3))k -pix_fmt yuv420p -an -threads 6 $S/run/$1-small.mp4
ffmpeg -v error -y -i $S/run/$1-small.mp4 -i "$M/sound.wav" -map 0:v -map 1:a -c:v copy -c:a aac -b:a 160k -movflags +faststart "$M/$1.mp4"; ls -la "$M/$1.mp4" | awk '{print $5}'; print "video ${V} kbit/s, $L s"
