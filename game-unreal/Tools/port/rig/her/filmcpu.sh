#!/bin/zsh
# filmcpu.sh MOVE CAM PICTURES FIRST NAME CUT [W H] : one of her shots on the processor, path-traced: only the part CUT (min x, max x, min y from below, max y) where she moves; the still room is rendered once (plate). FIRST: single pictures to look at before the rest (45,67) or a stretch (40:69). Then all, laid together, and the clip. Goes on where it was cut off.
cd /tmp/541/541u/faces/her; w=${7:-1280}; h=${8:-720}; d=film_$1_$2_$w; pl=look/plate_$1_$2_$w; mkdir -p $d; find $d -name '*.png' -size -60k -delete; export TEXL=1 PERS=${PERS:-0} MOVE=$1 EXP=${EXP:-.40} ENG=${ENG:-cpu} TH=${TH:-3} BNC=${BNC:-3}; sm=${SM:-10}; n() { ls $d | grep -c '^[0-9]*.png'; }
if [[ $4 == *:* ]]; then CUT=$6 RUN=$4 nice -n 10 zsh her.sh $d/ $2 0 $w $h $sm; elif [ -n "$4" ]; then CUT=$6 nice -n 10 zsh her.sh $d/ $2 $4 $w $h $sm; fi
[ -s $pl.png ] || { nice -n 10 zsh her.sh ${pl}_ $2 0 $w $h 24; mv ${pl}_000.png $pl.png; }
for k in {1..12}; do [ $(n) -ge $3 ] && break; CUT=$6 nice -n 10 zsh her.sh $d/ $2 all $w $h $sm; done
[ $(n) -ge $3 ] || { echo "only $(n) of $3"; exit 1; }
$(</tmp/541/541u/faces/film/py) plate.py $d $pl.png out_$1_$2_$w $6 $3
ffmpeg -v error -y -framerate 30 -i out_$1_$2_$w/%03d.png -c:v libx264 -crf 14 -preset slow -pix_fmt yuv420p -movflags +faststart $5.mp4 && echo clip $5 done $(date '+%I:%M:%S %p')
