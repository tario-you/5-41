#!/bin/zsh
# still.sh OUTDIR TAKE.mp4 … : takes the head's one-frame twitch (FFStage.cpp LookOver, before place-next-version-11.py) out of filmed takes, without filming and without drawing.
# The takes are only read. Mended copies go to OUTDIR/<their folder>/NN-Map.mp4, same length to the frame, with .txt and .skip beside them; a take with nothing to mend gets no copy. Needs its NN-Map.txt beside it.
H=${0:A:h}; O=${1:?where to}; shift; T=${TMPDIR_:-/tmp/541/541u/place/film/thumbs}; mkdir -p $O $T
uv run --offline python $H/thumbs.py $T $@ > /dev/null && uv run --offline --with numpy python $H/still.py $T $O $@
for f in $O/*/*.mp4(N); do s=${${(M)@:#*/${f:h:t}/${f:t}}[1]}; [[ -n $s ]] && for e in txt skip; do [[ -e ${s:r}.$e ]] && cp -p ${s:r}.$e ${f:r}.$e; done; done
