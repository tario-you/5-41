#!/bin/zsh
# second.sh NAME : when all my rows are through: the whole cut with sound, and one small enough to send (under 30 MiB)
S=/tmp/541/541u/film/short; M="../movie/short"
zsh $S/whole.sh $1-full; zsh $S/small.sh $1
