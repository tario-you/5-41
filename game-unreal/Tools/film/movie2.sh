#!/bin/zsh
# movie2.sh APP : the whole story filmed again, in ten pieces, three at a time, each from a place an earlier film left behind. What is whole already is left alone, so it can be started again. Never touches the movie he has
zmodload zsh/zselect; F=/tmp/541/541u/film; U=${F:h}; A=${1:?the camera copy}; D=$F/m2; mkdir -p $D
export FLAGS="-FFCast=$F/cast23.json -FFSay=$F/say.txt -FFMouths=$U/faces/mouths/new.json"
drawn() { /bin/ps -axo command= | /usr/bin/grep "Contents/MacOS/\(FiveFortyOne\|UnrealEditor\) " | /usr/bin/grep -v "grep\|-nullrhi\|/bin/zsh" | wc -l | tr -d ' '; }
one() { local N=$1 L=$2 R=$3; [[ -s $D/$N/$L.txt && -s $D/$N/$L.mp4 ]] && return; print "$(date '+%-I:%M:%S %p') piece $N to $L begins"; $F/place.sh $D/$N $A "" $L ${R:+$F/$R} 2>&1 | tail -1 | cut -c1-160; }
P=(); left() { local p; Q=(); for p in $P; do kill -0 $p 2>/dev/null && Q+=($p); done; P=($Q); }
for x in 00:05-Night: 06:09-Kitchen:d/at/06 10:14-Road:h/at/10 15:17-Limbo:j/at/15 18:26-Queue:l/at/18 27:29-Date:l/at/27 30:34-Note:t/at/30 35:40-Top:t/at/35 41:44-Night:t/at/41 45:50-End:t/at/45; do
	left; while (( $#P >= 3 || $(drawn) >= 4 )); do zselect -t 300; left; done; y=(${(s.:.)x}); one $y[1] $y[2] $y[3] & P+=($!); zselect -t 1500; done; wait; print "$(date '+%-I:%M:%S %p') all pieces done: $(ls $D/*/*.mp4 | wc -l | tr -d ' ') films"
