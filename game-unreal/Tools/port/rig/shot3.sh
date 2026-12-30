#!/bin/zsh
# shot3.sh OUT FRAMES SIZE SAMPLES : the view through her glasses, raw square pictures on the processor; round3.py makes them round
export TEXL=1 PERS=${PERS:-0}; cd /tmp/541/541u/faces/rig; export ENG=cpu EXP=${EXP:-.6}; nice -n 10 zsh /tmp/541/541u/faces/capped.sh ${CAP:-3900} /opt/homebrew/bin/blender -b --factory-startup -t ${TH:-2} -P film3.py -- $1 G $2 $3 $3 $4 2>&1 | grep --line-buffered "Error\|error\|Trace\|picture\|line \|flame\|lantern"; c=${pipestatus[1]}; [ $c = 0 ] || echo "Blender ended with $c $(date +%H:%M:%S)"; exit $c
