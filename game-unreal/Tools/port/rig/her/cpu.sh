#!/bin/zsh
# cpu.sh FRAMES OUT CAM W H SAMPLES : stills on the processor alone, so that his screen keeps the graphics chip
cd /tmp/541/541u/faces/her; EXP=${EXP:-.40} ENG=cpu nice -n 10 zsh her.sh look/$2 $3 $1 $4 $5 $6
