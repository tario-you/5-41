#!/bin/zsh
# sound13.sh : the 13 new recordings into the engine, then the plain old sounds aside
G="."; cd "$G"
LIGHT=1 SLOT=in4 Tools/run/all.sh "ue voices13 stuff.py sound" | tail -4 | cut -c1-300; python3 Tools/sound/in.py aside 2>&1 | tail -3 | cut -c1-300; print "$(find Content/Sound/Voice -name 'V_*.uasset' | wc -l | tr -d ' ') voices in Content, $(find Content/Sound/Voice -name 'V_*.uasset' -newer Content/Data/faces.json | wc -l | tr -d ' ') of them new"
