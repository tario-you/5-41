#!/bin/zsh
# cut.sh : her head and glasses large, on three threads of the processor
export TH=3; cd /tmp/541/541u/faces/her
CUT=.40,.72,.50,.90 zsh cpu.sh 140 cut W 1920 1080 32; CUT=.48,.74,.48,.92 zsh cpu.sh 225 cut W 1920 1080 32
