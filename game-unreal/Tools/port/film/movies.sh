#!/bin/zsh
# movies.sh NAME : out of the last cut, every shot as the game plays it (FFFilm): Content/Movies/SHOT.mp4 (h264, 1280x720, 30), taken over as it is (every shot begins with a whole picture), and SHOT.wav, its own piece of the film's sound. All 55 in half a minute (12-29)
zmodload zsh/mathfunc
S=/tmp/541/541u/film/short; R=".."; M=$R/movie/short; O=${OUT:-$R/five-forty-one/Content/Movies}; mkdir -p $O; BAD=0
python3 -I - "$M/cut.json" <<'P' > $S/run/movies.list
import json,sys
L={}
for q in json.load(open(sys.argv[1]))['shots']:
    if q['secs']>2: L[q['shot']]=q   # the flashes of a second are not a shot of their own
for q in L.values(): print(q['shot'],q['at'],q['secs'],sep='\t')
P
while IFS=$'\t' read -r n at secs; do
  at6=$(printf %.6f $(( rint(at * 30) / 30.0 )))   # to the picture: three decimals lay just before it, so the copy began at the key picture before that, and 29 films ended up to two seconds early, sound and all (12-29, 9:44 PM)
  ffmpeg -nostdin -v error -y -ss $at6 -i $S/run/$1-full-silent.mp4 -frames:v $(( int(rint(secs * 30)) )) -an -c:v copy -movflags +faststart "$O/$n.new.mp4" && mv "$O/$n.new.mp4" "$O/$n.mp4" || BAD=1
  ffmpeg -nostdin -v error -y -ss $at -t $secs -i "$M/sound.wav" -ar 48000 -ac 2 -c:a pcm_s16le "$O/$n.new.wav" && mv "$O/$n.new.wav" "$O/$n.wav" || BAD=1
  F=$(ffprobe -v error -count_frames -select_streams v -show_entries stream=nb_read_frames -of csv=p=0 "$O/$n.mp4"); (( F == int(rint(secs * 30)) )) || print "$n: $F pictures instead of $(( int(rint(secs * 30)) ))"
done < $S/run/movies.list
ls "$O" | wc -l; du -sh "$O" | cut -f1; exit $BAD
