#!/bin/zsh
# final.sh NAME : after cut.py: the sound to this cut and the small pictures side by side, then both together, the large one, and the shots into the game
S=/tmp/541/541u/film/short; M="../movie/short"; N=$1; T0=$SECONDS
python3 -I $S/small2.py $N 32 --dry & zsh "$M/sound/make.sh" > $S/run/sound-$N.txt 2>&1 || { tail -5 $S/run/sound-$N.txt; }; print "$(date '+%-I:%M:%S %p') sound, $((SECONDS - T0)) s"; wait; print "$(date '+%-I:%M:%S %p') pictures, $((SECONDS - T0)) s"
python3 -I $S/small2.py $N 32; print "$(date '+%-I:%M:%S %p') to send"
ffmpeg -nostdin -v error -y -i $S/run/$N-full-silent.mp4 -i "$M/sound.wav" -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k -movflags +faststart "$M/$N-full.mp4"; ffprobe -v error -show_entries stream=codec_name,duration -of compact "$M/$N-full.mp4"; zsh $S/movies.sh $N; print "$(date '+%-I:%M:%S %p') all"
