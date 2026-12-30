#!/bin/zsh
# app.sh NAME : a filming copy of the staged app with the newest program in it, signed whole
W=/tmp/541/541u; N=$1; rm -f $W/film/$N.app.once; B=$W/app/five-forty-one/Binaries/Mac/FiveFortyOne; rm -rf $W/film/$N.app; cp -cR $W/app/five-forty-one/Saved/StagedBuilds/Mac/FiveFortyOne.app $W/film/$N.app; cp $B $W/film/$N.app/Contents/MacOS/FiveFortyOne; codesign --force --deep -s - $W/film/$N.app >/dev/null 2>&1; codesign --verify $W/film/$N.app && print "$(date '+%-I:%M:%S %p') $N whole, program of $(stat -f %Sm -t %H:%M:%S $B)"
