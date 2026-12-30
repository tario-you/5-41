#!/bin/zsh
# the opening and the medic again, beside the main camera: only the battle's file is built anew (two others are being worked on)
G="."; W=/tmp/541/541u; cd "$G"; Tools/run/one.sh FFFight 2>&1 | tail -3 || exit 1; $W/film/app.sh film15 2>&1 | tail -2; $W/film/again.sh $W/film/i $W/film/film15.app $W/film/a/at 00-Set 02-Ward; print "$(date '+%-I:%M:%S %p') opening and medic are in"
