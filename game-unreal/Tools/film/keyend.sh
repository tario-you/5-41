#!/bin/zsh
# keyend.sh : does Space end the credits? The blind player goes through the ending alone and presses it there
F=/tmp/541/541u/film; G="."; cd "$G"
$F/app.sh filmkey || exit 1; $F/first.sh $F/filmkey.app 1200 || exit 1
MAP=End CORES=2 NEED=1 Tools/run/through.sh keyend $F/filmkey.app 40 "-FFOn -FFOnly=End -FFSkips" | tail -4 | cut -c1-300
grep -aE "541\| (the end|skip|black|LoadMap|hands at)" /tmp/541/541u/log/play-keyend.txt | cut -c1-190 | head -20
