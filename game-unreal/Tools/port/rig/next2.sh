#!/bin/zsh
# the new sleeves on her (two pictures); his next two moves (small pictures); then her shawl for her two moves
cd /tmp/541/541u/faces/her; MAN=man_new.npz MOVE=look ENG=cpu EXP=.40 BNC=3 TH=3 CUT=.235,.87,.03,.90 nice -n 10 zsh her.sh look/s W 45,145 960 540 12; echo sleeve stills done $(date '+%I:%M:%S %p')
cd ../rig; MOVE=lay ENG=cpu EXP=.25 BNC=3 TH=3 nice -n 10 zsh shot.sh look/l L 0,34,56,88,112,124,136,170 640 360 10; echo lay stills done $(date '+%I:%M:%S %p')
MOVE=queen ENG=cpu EXP=.25 BNC=3 TH=3 nice -n 10 zsh shot.sh look/q L 0,50,70,90,150 640 360 10; echo queen stills done $(date '+%I:%M:%S %p')
cd ../her; MAN=man_new.npz MOVE=turns nice -n 10 zsh shawl.sh cut; echo turns shawl done $(date '+%I:%M:%S %p')
