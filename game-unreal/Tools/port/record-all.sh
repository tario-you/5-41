#!/bin/zsh
# record-all.sh "count table sand/quick pitch owner/..." : every line of these handfuls that is missing, recorded in one go in this order, while hear-all.sh, a run of its own started beside it, hears, casts and brings in what is done. (One after another the 24 GB stood idle through forty minutes of hearing: 12-28, 6:43 AM)
# It takes turns with those who draw exactly as Tools/run/perform.sh does, and its companion is the same: voices-both.sh aside. It only ever does what is missing
# (Two runs, because the Mac pauses whole runs when its cores are full, the ones that want many first: as one run the listener's cores made the recorder stand still from 6:51 to 6:55 AM)
source "${0:A:h:h}/run/env.sh"; cd "$G"; source Tools/run/line.sh; D=~/.local/state/541-game/v1; TF=""; FILM=$1
source Tools/port/seat.sh
Tools/port/recorder.sh || exit 1; rm -f $D/recorded; print $$ > $W/voices.pid; trap 'rm -f $W/voices-turn $W/voices.pid' EXIT
all --film "$FILM"
: > $D/recorded; date "+%-I:%M:%S %p  all recorded"
# and the weak ones among what has been heard by now, at once, while hear-all.sh is still hearing the end (over.sh does what is weak after that)
L=$(/tmp/541/fish/v/bin/python Tools/port/flat.py $D | tail -1); [[ $L == */* ]] && { date "+%-I:%M:%S %p  once more: ${#${(s:,:)L}} weak lines"; all --lines "$L" --seed 200 --gives-way; date "+%-I:%M:%S %p  the weak ones are recorded"; }; exit 0
