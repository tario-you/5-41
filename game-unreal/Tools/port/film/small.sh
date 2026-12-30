#!/bin/zsh
# small.sh NAME : one small enough to send (under 30 MiB) out of run/NAME-full-silent.mp4 and the sound; on two cores, or the Mac makes it stand still
S=/tmp/541/541u/film/short; M="../movie/short"; F=$S/run/$1-full-silent.mp4; L=$(ffprobe -v error -show_entries format=duration -of csv=p=0 $F); V=$(( 28.0 * 8000 / L - 104 )); V=${V%%.*}
ffmpeg -v error -nostdin -y -threads 1 -i $F -i "$M/sound.wav" -map 0:v -map 1:a -c:v libx264 -preset faster -b:v ${V}k -maxrate $((V * 4))k -bufsize $((V * 6))k -pix_fmt yuv420p -threads 2 -c:a aac -b:a 96k -movflags +faststart "$M/$1.new.mp4" && mv -f "$M/$1.new.mp4" "$M/$1.mp4"; ls -la "$M/$1.mp4" | awk '{print $5}'; print "$(date '+%-I:%M:%S %p') video ${V} kbit/s, $L s"
