#!/bin/zsh
# film.sh OUT.mp4 [from] [seconds] : the robot plays it at exactly thirty frames a second, however long each one takes, and the sound is laid under it afterwards
source "${0:A:h}/run/env.sh"; O=$1; N=${${O:t}:r}; A=$W/album/film-$N; mkdir -p $A; rm -f $A/*(N); mkfifo $A/reel; X=${RX:-1280}; Y=${RY:-720}; L=$W/log/film-$N.txt; T=${3:-9999}
ffmpeg -v error -y -f rawvideo -pix_fmt bgra -s ${X}x$Y -r 30 -i $A/reel -t $T -c:v libx264 -preset veryfast -crf ${CRF:-19} -pix_fmt yuv420p $A/silent.mp4 & V=$!
"$G/Tools/run/unreal.sh" /Game/Maps/${MAP:-Set} -game -RenderOffscreen -Unattended -NoSplash -NoSound -NoLoadingScreen -ResX=$X -ResY=$Y -ForceRes -benchmark -fps=30 -FFSame -FFRobot -FFFrom=${2:-1000} -FFAlbum=$A -FFReel=$A/reel -abslog=$L ${=5} >/dev/null 2>&1; echo "game exit $?"; wait $V; D=$(ffprobe -v error -show_entries format=duration -of csv=p=0 $A/silent.mp4); uv run -q --no-project --with numpy python "$G/Tools/port/mix.py" $A $A/sound.wav $D
ffmpeg -v error -y -i $A/silent.mp4 -i $A/sound.wav -c:v copy -c:a aac -b:a 192k -shortest -movflags +faststart "$O"; ls -la "$O" | awk '{print $5/1e6 " MB"}'; echo "$D seconds"; date '+%-I:%M:%S %p filmed'
