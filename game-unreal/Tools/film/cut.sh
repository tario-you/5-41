#!/bin/zsh
# cut.sh : the film out of the best take of every place. film/cut holds links: a place filmed again (b, c, …) goes before the first take (a). Joins what is finished and puts it in his folder
W=/tmp/541/541u; G="."; C=$W/film/cut; mkdir -p $C; exec {LK}>$W/film/cut.lock; zmodload zsh/system; zsystem flock $W/film/cut.lock
for D in a b c d e f g h i j k l m n o p q s t u; do L=($W/film/$D/log-*.txt(N)); (( ${#L} )) || continue; for B in ${(f)"$(/usr/bin/grep -haoE 'filmed: .*' $L | sed -E 's#.*/([0-9]+-[A-Za-z]+),.*#\1#' | sort -u)"}; do [[ -s $W/film/$D/$B.txt && -s $W/film/$D/$B.mp4 && ! -e $W/film/$D/$B.bad ]] || continue; ln -sfn $W/film/$D/$B.mp4 $C/$B.mp4; ln -sfn $W/film/$D/$B.txt $C/$B.txt; done; done
for X in $C/*.mp4(N); do T=$(readlink $X); [[ -e ${T:r}.bad ]] && rm -f $X ${X:r}.txt; done
# the copy without the one-frame flick goes before the take it was made from; the .txt stays the take's own (the sound chat works in it)
$W/film/still-all.sh; $W/film/skips-all.sh; for X in $C/*.mp4(N); do T=$(readlink $X); P=$W/place/film/still/${T:h:t}/${T:t}; [[ -s $P && $P -nt $T ]] || continue; ln -sfn $P $X; [[ $C/joined/${T:t} -nt $P ]] || rm -f $C/joined/${T:t}; done
# a joined scene is good only while it was made from the take that is linked now: a take that came in during a join was older than the join of the one before it, and stayed out (12-29, 7:28 AM)
for X in $C/*.mp4(N); do J=$C/joined/${X:t:r}; T="$(readlink $X) $(stat -L -f '%z %m' $X)"; [[ -e $J.from && "$(<$J.from)" == "$T" ]] || { rm -f $J.mp4; print -r -- "$T" > $J.from; }; done
"$G/Tools/run/movie-join.sh" $C "${G:h}/movie/.new.mp4" && mv "${G:h}/movie/.new.mp4" "${G:h}/movie/5-41-movie.mp4"; date '+%-I:%M:%S %p in the folder'
