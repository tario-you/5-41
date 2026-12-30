#!/bin/zsh
# ship.sh MAP.umap [LAST.umap] : what the private copy holds of my things goes into the project's own Content, and into the copy he plays. Refuses if somebody else changed the map since my last hand-over (LAST)
# SKIP="--exclude /Ground/ --exclude /Things/" : leaves those at home
source "${0:A:h:h}/run/env.sh"; P=$W/place/proj/Content; M=$1; N=${M:t}
[[ -n $2 ]] && { cmp -s $2 "$G/Content/Maps/$N" || { echo "$N was changed by somebody since $2: not touched"; exit 1; }; }
pgrep -f "5-41-pla[y]/FiveFortyOne.uproject|^/(Users|Applications)/([^ ]| [^-])*5-41[.]app/Contents/MacOS/FiveFortyOn[e]" >/dev/null && { echo "the game is open: not touched"; exit 1; }
rsync -a ${=SKIP} "$P/Look/Set/" "$G/Content/Look/Set/"; for d in Works Ward; do [[ $N == $d.umap && -d $P/Look/$d/Old ]] && rsync -a "$P/Look/$d/Old/" "$G/Content/Look/$d/Old/"; done; cp "$M" "$G/Content/Maps/$N"
HOLD="People" READY=all "$G/Tools/run/hand-over.sh"; for f in Maps/$N Look/Set/M_SetCanvas.uasset; do [[ -f "$G/Content/$f" ]] && cmp "$G/Content/$f" "${G:h}/5-41-play/Content/$f" && echo "$f is in the copy he plays"; done
