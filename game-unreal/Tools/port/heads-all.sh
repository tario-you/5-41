#!/bin/zsh
# heads-all.sh OUT : every soldier of heads.txt, mesh and pictures
cd "${0:A:h:h:h}"; O=$1; L=(${(f)"$(grep -v '^#' Tools/port/heads.txt)"}); mkdir -p $O; S=(); for l in $L; do S+=("$l"); done
nice -n 5 blender -b --factory-startup --python-exit-code 1 --python Tools/port/heads.py -- $O $L 2>&1 | grep "MADE\|Error\|Traceback\|File \""; nice -n 5 uv run --quiet Tools/port/headpics.py $O $S; date '+%-I:%M:%S %p'
