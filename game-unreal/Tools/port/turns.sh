#!/bin/zsh
# While $W/voices-only is there (Tools/run/line.sh) only he, and what he waits for, send the voices out, not the ten minutes, and not that the Mac makes them stand still (nobody else would get in; yield.sh looks after the memory).
# turns.sh DIR [PID] (until 12-28, 8:43 AM: Tools/run/aside.sh; that name is now for those who only stand still while the game is open) : beside the recording (PID, voices-all.sh or perform.sh), as a run of its own, for as long as that lives. It looks at one pid file, nothing that costs a core (12-28: three pgreps a second did).
# The voice model is 24 GB. It holds the lock of those who draw, and is let go: after its ten minutes, if anybody waits to draw; at once when he opens the game; and when the Mac has made it stand still for forty seconds
# (24 GB standing still is squeezed into everybody's memory: 12-27, 7:11 PM; not ten: the screen's lock takes eleven to find out that it was somebody else). perform.sh queues again and takes up at the next line
source "${0:A:h:h}/run/env.sh"; D=$1; until [[ -n $2 ]]; do P=$(cat $W/voices.pid 2>/dev/null); [[ -n $P ]] && kill -0 $P 2>/dev/null && set -- $D $P || sleep 3; done; K=0; T0=0; WAS=""; TURN=${TURN:-600}; zmodload zsh/datetime
ours() { ps -o command= -p $1 | grep -q "port/voices[.]py"; }; his() { pgrep -f "5-41-pla[y]/FiveFortyOne.uproject.*-fullscree[n]|^/(Users|Applications)/([^ ]| [^-])*5-41[.]app/Contents/MacOS/FiveFortyOn[e]" >/dev/null }
waits() { [[ -n $(head_of_line) ]]; }; source "${0:A:h:h}/run/line.sh"
go() { ours $1 && { date "+%-I:%M:%S %p $2: the voices step aside" >> "$D/log.txt"; kill -9 $1; }; K=0; }
while kill -0 $2 2>/dev/null; do
  P=""; [[ -f $D/pid ]] && P=$(<$D/pid); [[ -n $P ]] && kill -0 $P 2>/dev/null || { K=0; WAS=""; sleep 3; continue; }
  [[ $P != $WAS ]] && { WAS=$P; T0=$EPOCHSECONDS; }; : > $W/voices-turn
  if his; then go $P "he is playing"
  elif (( EPOCHSECONDS - T0 > 240 )) && [[ $(head_of_line) == 1.* ]]; then go $P "what he waits for has to draw"   # (rank 1: the app being played through or measured)
  elif (( EPOCHSECONDS - T0 > TURN )) && [[ ! -e $W/voices-only ]] && waits; then go $P "ten minutes are over and somebody has to draw"
  elif [[ "$(ps -o state= -p $P)" == T* ]]; then K=$((K + 1)); (( K >= 10 )) && [[ ! -e $W/voices-only ]] && go $P "the Mac made it stand still"
  else K=0; fi; sleep 4
done
