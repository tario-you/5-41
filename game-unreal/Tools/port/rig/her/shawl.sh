#!/bin/zsh
# shawl.sh : cut, let fall, smooth
cd /tmp/541/541u/faces/her; PY=$(</tmp/541/541u/faces/film/py); [ "$1" = cut ] && nice -n 5 $PY shawl_cut.py 2>&1 | grep -v Warn
nice -n 5 zsh /tmp/541/541u/faces/capped.sh ${CAP:-3900} /opt/homebrew/bin/blender -b --factory-startup -t 6 -P shawl_sim.py 2>&1 | grep "shawl\|Error\|line "; nice -n 5 $PY shawlsmooth.py; nice -n 5 $PY shawlcheck.py; echo shawl ready
