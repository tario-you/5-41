#!/bin/zsh
# ready2.sh APPNAME PLACES : waits until nobody has touched the Mac for 95 s, makes the camera copy then, from the newest program (whatever was linked with one.sh in the meantime is in it), and hands over to ready.sh, which waits out the two minutes
zmodload zsh/zselect; W=/tmp/541/541u; idle() { ioreg -c IOHIDSystem -r -d 1 | awk '/HIDIdleTime/ {print int($NF/1000000000); exit}'; }
while :; do until (( $(idle) > 95 )); do zselect -t 200; done; pgrep -f "Tools/run/one.sh" >/dev/null && { zselect -t 300; continue; }; [[ -e $W/film/$1.app.once || -e $W/film/$1.app.begun ]] && { print "$1 was started before"; exit 1; }; rm -rf $W/film/$1.app; $W/film/app.sh $1 && break; zselect -t 1000; done
exec $W/film/ready.sh $1 $2
