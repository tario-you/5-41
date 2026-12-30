#!/bin/zsh
# yield.sh : a run of its own beside record-all.sh. The recorder steps aside by itself when memory gets tight (Tools/run/polite.sh), but not while the Mac makes it stand still: then it lies there with its 24 GB until the memory guard ends the whole recording (12-28, 8:13 AM). This lets it go first; record-all.sh takes up at the next line
source "${0:A:h:h}/run/env.sh"; D=~/.local/state/541-game/v1
until [[ -s $W/voices.pid ]]; do sleep 2; done
while kill -0 "$(cat $W/voices.pid 2>/dev/null)" 2>/dev/null; do P=$(cat $D/pid 2>/dev/null)
  if [[ -n $P && "$(ps -o state= -p $P 2>/dev/null)" == T* ]] && (( $(sysctl -n kern.memorystatus_vm_pressure_level) >= 2 )) && ps -o command= -p $P | grep -q "port/voices[.]py"; then print "$(date '+%-I:%M:%S %p') memory is tight and it was made to stand still: the voices step aside" >> $D/log.txt; kill -9 $P; fi; sleep 2; done
