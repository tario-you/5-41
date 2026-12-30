#!/bin/zsh
# see.sh NAME [cameras] [flags] : four stills of the place as it stands in the private copy ($W/place/proj), one run, 1280x720. No cameras: the four he will judge
source "${0:A:h:h}/run/env.sh"; N=$1; D=$W/place; O=$D/see/$N; mkdir -p ${O:h}; export PROJ=${OF:-$D/proj}/FiveFortyOne.uproject;   # OF=$W/play/five-forty-one : the place as everybody else has it
 L=$W/log/see-$N.txt
C=${2:-.62/1.55/65.0/.35/-.22,0/1.85/61.4/0/-.06,-.4/1.75/-46/.05/-.14,.6/1.9/-90/-.05/-.10}
[[ -z $OF ]] && rsync -a --delete $W/play/five-forty-one/Binaries/ $D/proj/Binaries/; "$G/Tools/run/unreal.sh" /Game/Maps/${MAP:-Set} -game -UseFixedTimeStep -FPS=20 -ExecCmds="t.MaxFPS ${FPS:-10}" -RenderOffscreen -Unattended -NoSplash -NoSound -NoLoadingScreen -ResX=1280 -ResY=720 -ForceRes -FFStill -FFShot=$O.png -FFAfter=${AFTER:-90} "-FFCams=$C" -abslog=$L ${=3} >/dev/null 2>&1; c=$?
grep -E '541\||Fatal|Assertion|LogOutputDevice: Error|Ensure condition|Failed to compile|rror.*Material' $L | sed 's/.*541| /541| /' | cut -c1-240 | sort -u | head -20; [[ -f $O-03.png ]] && magick \( $O-00.png $O-01.png +append \) \( $O-02.png $O-03.png +append \) -append -resize 1920x -quality 88 $O.jpg; ls $O*; date "+%-I:%M:%S %p seen, exit $c"
