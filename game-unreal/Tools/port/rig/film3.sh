#!/bin/zsh
# film3.sh [quick] : all 160 pictures of the view through her glasses on the processor, made round, then the clip; goes on where it was cut off. quick: 960x540, else 1280x720
cd /tmp/541/541u/faces/rig; P=$(</tmp/541/541u/faces/film/py); if [ "$1" = quick ]; then r=560; w=960; h=540; n=view-quick; else r=720; w=1280; h=720; n=view; fi; raw=raw3_$w; out=out3_$w; mkdir -p $raw $out; find $raw -name '*.png' -size -30k -delete
for k in {1..12}; do [ $(ls $raw | grep -c png) -ge 160 ] && break; TH=${TH:-2} zsh shot3.sh $raw/ all $r ${SM:-12}; done
[ $(ls $raw | grep -c png) -ge 160 ] || exit 1
$P -c "
import sys; sys.path.insert(0,'/tmp/541/541u/faces/rig'); from round3 import make
for k in range(160): make(f'$raw/{k:03d}.png', k, $w, $h).save(f'$out/{k:03d}.png')"
ffmpeg -v error -y -framerate 30 -i $out/%03d.png -c:v libx264 -crf 14 -preset slow -pix_fmt yuv420p -movflags +faststart $n.mp4 && echo clip $n done $(date '+%I:%M:%S %p')
