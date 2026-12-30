#!/bin/zsh
# filmher.sh CAM : all 240 pictures of her shot, then the clip; a run that was cut off goes on where it stood
cd /tmp/541/541u/faces/her; c=${1:-W}; mkdir -p out$c; find out$c -name '*.png' -size -200k -delete
for k in 1 2 3; do [ $(ls out$c | grep -c png) -ge 240 ] && break; EXP=${EXP:-.40} ENG=eevee zsh her.sh out$c/ $c all 1280 720 40; done
ffmpeg -v error -y -framerate 30 -i out$c/%03d.png -c:v libx264 -crf 14 -preset slow -pix_fmt yuv420p -movflags +faststart her-$c.mp4 && echo clip $c done $(date '+%I:%M:%S %p')
