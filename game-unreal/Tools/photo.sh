#!/bin/zsh
# photo.sh MAP OUT.png [cameras] [frames] : what the running game shows, with no window and no sound
source "${0:A:h}/run/env.sh"; M=$1; O=$2; N=${(C)M}; mkdir -p ${O:h}; L=$W/log/photo-$M.txt
"$G/Tools/run/unreal.sh" /Game/Maps/$N -game -ExecCmds="t.MaxFPS 30" -RenderOffscreen -Unattended -NoSplash -NoSound -NoLoadingScreen -ResX=1512 -ResY=860 -ForceRes -FFStill -FFShot=$O -FFAfter=${4:-240} ${3:+-FFCams=$3} -abslog=$L ${=5} >/dev/null 2>&1; echo "exit $?"
grep -E '541\||Fatal|Assertion|LogOutputDevice: Error|Ensure condition' $L | cut -c1-260 | head -30; ls -la $O 2>/dev/null | awk '{print $5, $9}'; date '+%-I:%M:%S %p photo'
