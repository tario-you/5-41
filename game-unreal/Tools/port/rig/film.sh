#!/bin/zsh
# both angles, one after the other, then the two clips
cd /tmp/541/541u/faces/rig; mkdir -p outA outB; export ENG=eevee
for c e in A .35 B .15; do EXP=$e zsh shot.sh out$c/ $c all 1280 720 32; ffmpeg -v error -y -framerate 30 -i out$c/%03d.png -c:v libx264 -crf 14 -preset slow -pix_fmt yuv420p -movflags +faststart chess-$c.mp4 && echo "clip $c done $(date '+%I:%M:%S %p')"; done
