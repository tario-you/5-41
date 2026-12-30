#!/bin/zsh
# convert everybody named, six at a time
cd "${0:A:h}"; N=("$@"); n=${JOBS_N:-4}; for i in {1..$n}; do L=(); for j in {1..${#N}}; do (( (j-1) % n == i-1 )) && L+=(${N[$j]}); done; (( ${#L} )) && (blender -b --factory-startup -P ppl.py -- $L 2>&1 | grep -E "^(DONE|FAIL|Traceback|  File|[A-Za-z]*Error)" | cut -c1-260) & done; wait
