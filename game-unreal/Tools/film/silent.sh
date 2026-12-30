#!/bin/zsh
zmodload zsh/parameter; setopt no_bg_nice
# silent.sh DIR [DB] : every stretch of 1.5 s or more under DB (default -60) in each finished place's sound
D=$1; N=${2:--60}; one() { ffprobe -v error -show_entries format=duration -of csv=p=0 $1 >/dev/null 2>&1 || { print "${1:t:r} BROKEN"; return; }; ffmpeg -hide_banner -nostats -i $1 -vn -af silencedetect=n=${N}dB:d=1.5 -f null - 2>&1 | /usr/bin/grep "silence_end" | sed 's/.*silence_end: //; s/| silence_duration: //' | awk -v n=${1:t:r} '{s+=$2; k++; w=w sprintf(" %.0f-%.0f", $1-$2, $1)} END {printf "%-12s %5.1f s in %2d:%s\n", n, s, k, substr(w,1,150)}'; }
for M in $D/[0-9][0-9]-*.mp4(N); do while (( ${#jobstates} > 2 )); do sleep .1; done; one $M & done; wait
