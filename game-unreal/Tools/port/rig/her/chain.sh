#!/bin/zsh
# chain.sh : her film, then the view, then the shawl and two stills of her two moves, strictly one after the other
cd /tmp/541/541u/faces/her
zsh filmcpu.sh look W 240 40:69 her-W .235,.87,.03,.90
SM=10 BNC=3 TH=3 zsh ../rig/film3.sh
MOVE=turns nice -n 5 zsh shawl.sh cut
TH=3 MOVE=turns zsh cpu.sh 54,128 t2 T 1280 720 16; echo chain done $(date '+%I:%M:%S %p')
