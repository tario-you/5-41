#!/bin/zsh
# see.sh N LIFE EVERY : the packed game with picture, as fast as it runs, the robot playing from LIFE on, the films shown; a picture every EVERY seconds -> play/seeN/LIFE/*.jpg|png, log beside it
G="."; W=/tmp/541/541u; S=$W/film/short; N=$1; L=$2; D=$S/play/see$N/$L; rm -rf $D; mkdir -p $D/saves; ln -sfn $W/film/path$N.app $W/app/see-$N.app; T0=$SECONDS
SLOT=see-$N-$L FIRST=1 RANK=0 CORES=3 APP=$W/app/see-$N.app/Contents/MacOS/FiveFortyOne timeout ${LIMIT:-1500} "$G/Tools/run/unreal.sh" /Game/Maps/Set -RenderOffscreen -Unattended -NoSplash -NoSound -NoLoadingScreen -ResX=1280 -ResY=720 -ForceRes "-ExecCmds=t.MaxFPS 30" -FFPath=$L -FFRobot -FFFilms -FFOn -FFHush -FFAlbum=$D -FFEvery=$3 -FFSaves=$D/saves -abslog=$D/log.txt >/dev/null 2>&1; print "ended with $?, $((SECONDS - T0)) s, $(ls $D | wc -l) files"
/usr/bin/grep -aE "541\| (film|scene|the thread|5:42|HELD|no control)|Fatal|Assertion" $D/log.txt | sed 's/.*541| //' | cut -c1-140
