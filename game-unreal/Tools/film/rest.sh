#!/bin/zsh
# waits for the first three lives, then films all that follow, in the order of the story
while pgrep -f "FFReel=/tmp/541/541u/film/a.*log-Se[t].txt" >/dev/null || [[ ! -e /tmp/541/541u/film/a/log-Set.txt ]]; do sleep 2; done
print "$(date '+%-I:%M:%S %p') the first three are over"; command ls /tmp/541/541u/film/a | grep mp4 | tr '\n' ' '
MAP=Limbo exec "./Tools/run/movie.sh" /tmp/541/541u/film/a /tmp/541/541u/film/film.app ""
