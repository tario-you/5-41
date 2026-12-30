#!/bin/zsh
# shot.sh OUT CAM FRAMES W H SAMPLES SUB : one run of film.py, only what matters printed
export TEXL=1 PERS=${PERS:-0}; cd /tmp/541/541u/faces/rig; zsh /tmp/541/541u/faces/capped.sh ${CAP:-3900} /opt/homebrew/bin/blender -b --factory-startup -t ${TH:-6} -P film.py -- "$@" 2>&1 | grep "Error\|error\|Trace\|picture\|line \|flame\|fine skin"
