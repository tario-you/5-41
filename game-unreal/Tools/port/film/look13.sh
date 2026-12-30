#!/bin/zsh
# look13.sh N LIFE : the right films into film/pathN.app, signed, then the played scenes from LIFE to the end with picture, gently (960x540, 12 a second: at 1280x720 and 30 his screen was 6% late and the guard held it for ten minutes, 12-29, 9:35 PM), the films gone past
G="."; W=/tmp/541/541u; S=$W/film/short; N=$1; L=$2; A=$W/film/path$N.app
if ! diff -rq "$G/Content/Movies" $A/Contents/UE/FiveFortyOne/Content/Movies >/dev/null; then rsync -a --delete "$G/Content/Movies/" $A/Contents/UE/FiveFortyOne/Content/Movies/; codesign --force --sign - $A 2>&1 | tail -1; fi; codesign --verify $A && print "$(date '+%-I:%M:%S %p') films in, signed"
D=$S/play/look$N/$L; rm -rf $D; mkdir -p $D/saves; ln -sfn $A $W/app/look-$N.app; T0=$SECONDS
SLOT=look-$N-$L FIRST=1 RANK=0 CORES=2 APP=$W/app/look-$N.app/Contents/MacOS/FiveFortyOne timeout ${LIMIT:-2400} "$G/Tools/run/unreal.sh" /Game/Maps/Set -RenderOffscreen -Unattended -NoSplash -NoSound -NoLoadingScreen -ResX=960 -ResY=540 -ForceRes "-ExecCmds=t.MaxFPS 12,r.ScreenPercentage 70" -FFPath=$L -FFRobot -FFOn -FFHush -FFAlbum=$D -FFEvery=2.5 -FFSaves=$D/saves -abslog=$D/log.txt >/dev/null 2>&1; print "$(date '+%-I:%M:%S %p') ended with $?, $((SECONDS - T0)) s, $(ls $D/*.png | wc -l) pictures"
/usr/bin/grep -aE "541\| (the thread|5:42|HELD|no control)|Fatal|Assertion" $D/log.txt | sed 's/.*541| //' | cut -c1-140
