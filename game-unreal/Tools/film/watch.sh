#!/bin/zsh
# as each place is finished: its sound is laid under it, a sheet of pictures is drawn, and the film so far is put in his folder. Ends with the film, or says what stands still
zmodload zsh/zselect; D=/tmp/541/541u/film/a; N=0; UNTIL=${1:-1}; T0=$SECONDS
while :; do F=(${(f)"$(/usr/bin/grep -aoE 'filmed: .*' $D/log-all.txt 2>/dev/null | sed -E 's#.*/([0-9]+-[A-Za-z]+),.*#\1#')"}); F=(${F:#}); (( ${#F} >= UNTIL )) && break; pgrep -f "FFReel=$D .*log-al[l].txt" >/dev/null || { print "the game is gone after ${#F} places"; break; }; zselect -t 300; done
print "$(date '+%-I:%M:%S %p') ${#F} places: $F"; "./Tools/run/movie-join.sh" $D "../movie/5-41 movie so far.mp4" 2>&1 | tail -4
for B in $F; do [[ -s $D/$B.jpg && $D/$B.jpg -nt $D/$B.mp4 ]] && continue; S=$(ffprobe -v error -show_entries format=duration -of csv=p=0 $D/$B.mp4); nice -n 10 ffmpeg -v error -y -i $D/$B.mp4 -vf "fps=35/$S,scale=640:-1,tile=6x6" -frames:v 1 $D/$B.jpg; print "$B $S s"; done
