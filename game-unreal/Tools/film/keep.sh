#!/bin/zsh
# keep.sh DIR SAVES : what was written down at the door of every place (where.541 and the sights), so that any place can be filmed again from there: DIR/at/NN
zmodload zsh/zselect; D=$1; S=$2; mkdir -p $D/at; O=0
while :; do T=$(stat -f %m $S/where.541 2>/dev/null || print 0); if [[ $T != 0 && $T != $O ]]; then zselect -t 60; N=$(python3 -c "import struct,sys; b=open(sys.argv[1],'rb').read(12); print('%02d'%struct.unpack('<iii',b)[2])" $S/where.541 2>/dev/null) && [[ $N == [0-9][0-9] ]] && { rm -rf $D/at/$N; mkdir -p $D/at/$N; cp -c $S/*(N.) $D/at/$N/; print "$(date '+%-I:%M:%S %p') kept the door of $N"; O=$T; }; fi; zselect -t 200; [[ -e $D/over ]] && exit; done
