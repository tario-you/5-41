#!/bin/zsh
# look4.sh PLACE… : once the last of these places is whole in film/j (or in a later folder), lays out 42 pictures of each and ends, which wakes me
zmodload zsh/zselect; setopt nullglob; W=/tmp/541/541u; L=${@[-1]}; until F=($W/film/[j-t]/$L.txt); (( ${#F} )); do zselect -t 500; done; for p in $@; do F=($W/film/[j-t]/$p.txt); (( ${#F} )) && nice -n 15 $W/film/sheet.sh ${F[-1]:h} $p; done
