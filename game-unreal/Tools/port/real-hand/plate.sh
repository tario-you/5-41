#!/bin/zsh
# plate.sh : the river shot without the right arm, 240 pictures, in three pieces beside each other
cd /tmp/541/541u/place/match; O=/tmp/541/s/589849505096/scratchpad/hand; export NS=3 TWICE=0 REST=12
for k in 0 1 2; do ./filmg-real s08 1280 720 30 8 $((k * 80)) 80 > $O/pl$k.raw 2> $O/pl$k.txt & done; wait; cat $O/pl0.raw $O/pl1.raw $O/pl2.raw > $O/plate.part && mv $O/plate.part $O/plate.raw; rm -f $O/pl[012].raw; tail -qn1 $O/pl[012].txt | cut -c1-200; ls -l $O/plate.raw
