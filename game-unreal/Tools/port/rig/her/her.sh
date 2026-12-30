#!/bin/zsh
# her.sh OUT CAM FRAMES W H SAMPLES : one run of film_her.py, only what matters printed
cd /tmp/541/541u/faces/her; zsh /tmp/541/541u/faces/capped.sh ${CAP:-3900} /opt/homebrew/bin/blender -b --factory-startup -t ${TH:-6} -P film_her.py -- "$@" 2>&1 | grep "Error\|error\|Trace\|picture\|line \|fine skin\|window in"; c=${pipestatus[1]}; [ $c = 0 ] || echo "Blender ended with $c $(date +%H:%M:%S)"; exit $c
