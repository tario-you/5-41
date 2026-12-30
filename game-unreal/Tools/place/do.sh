#!/bin/zsh
# do.sh NAME SCRIPT.py args : one of place/'s editor scripts in the private copy, nothing drawn (SLOT=in1). While place/hold exists it waits: somebody is copying the maps
source "${0:A:h:h}/run/env.sh"; N=$1; shift; while [[ -e $W/place/hold ]]; do sleep 2; done; export PROJ=$W/place/proj/FiveFortyOneArt.uproject SLOT=${SLOT-in1} LIGHT=${LIGHT-1}; exec "$G/Tools/ue.sh" place-$N place/$*
