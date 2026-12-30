#!/bin/zsh
# click.sh NAME APP MAP SECONDS : the test player with a keyboard and a mouse plays one place, drawn, and clicks the answers by the road a real click takes; says how many clicks went into an answer
G="."; cd "$G"; W=/tmp/541/541u; ln -sfn $2 $W/app/look-$1.app
APP=$W/app/look-$1.app/Contents/MacOS/FiveFortyOne FIRST=1 RANK=0 RX=1280 RY=720 FPS=20 MAP=$3 WHO=FFHands LN=0 CORES=2 Tools/play.sh $1 1000 5 $4 "-FFOn -FFOnly=$3 $5" 2>&1 | tail -1 | cut -c1-160
rm -f $W/app/look-$1.app; grep -aE "541\| (clicks answer|HELD|presses [0-9]|after the key|says [0-9])" $W/log/play-$1.txt | cut -c33-220 | head -20
