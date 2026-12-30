#!/bin/zsh
# filmgpu.sh MOVE CAM PICTURES CUT W H SAMPLES : the same pictures on the graphics chip, from the last thirty backwards, into the folder filmcpu.sh fills from the front; what is there is skipped. The Mac holds it while Tario is at the screen.
cd /tmp/541/541u/faces/her; d=film_$1_$2_$5; mkdir -p $d; export CYCLES_METAL_WORKING_SET_PERCENT=${WSP:-25} PERS=0 MOVE=$1 EXP=${EXP:-.40} ENG=cycles TH=2 BNC=3 CUT=$4
for ((s=$3-30; s>-30; s-=30)); do a=$((s<0?0:s)); n=0; for ((i=a; i<s+30; i++)); do [ -s $d/$(printf %03d $i).png ] && n=$((n+1)); done; [ $n -ge $((s+30-a)) ] || RUN=$a:$((s+29)) nice -n 10 zsh her.sh $d/ $2 0 $5 $6 $7; done; echo backwards done $(date '+%I:%M:%S %p')
