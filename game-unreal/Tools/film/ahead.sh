#!/bin/zsh
# ahead.sh N NAME [seconds] : links what is newest into film/NAME.app and sends the player through the whole story from the door of the way down, drawing nothing
G="."; W=/tmp/541/541u; A=$W/film/ahead$1; setopt nullglob
$W/film/link.sh $2 || exit 1; mkdir -p $A/saves; cp ${DOOR:-$W/film/a/at/03}/*(.) $A/saves/; cd "$G"; ( $W/film/stuck.sh $W/log/play-ahead$1.txt & ); NEED=40 CORES=${CORES:-3} Tools/run/through.sh ahead$1 $W/film/$2.app ${3:-1200} "-FFOn -FFKeep -FFSame -FFReel=$A -FFSaves=$A/saves"; python3 $W/film/at.py $W/log/play-ahead$1.txt
