# seat.sh (sourced, by record-all.sh and over.sh): the recorder's seat. all ARGS... : voices.py with these, in turn with those who draw, out and in again as often as it takes until it says itself that it is done. Needs env.sh, line.sh and D
his() { pgrep -f "5-41-pla[y]/FiveFortyOne.uproject.*-fullscree[n]|^/(Users|Applications)/([^ ]| [^-])*5-41[.]app/Contents/MacOS/FiveFortyOn[e]" >/dev/null }
calm() { ! his && [[ $(sysctl -n kern.memorystatus_vm_pressure_level) == 1 ]] && (( $(memory_pressure | awk '/free percentage/ {print int($NF)}') >= ${CALM:-78} )); }
pass() { rm -f $W/voices-turn; [[ -n $TF ]] && zsystem flock -u $TF; TF=""; }
# (while $W/voices-only is there the line is the voices' own: before those who stood in it already, after what he waits for)
# while somebody sits at this Mac the voices neither load nor stand in line: with 24 GB coming in, 7% of the frames on his screen were late (12-28, 12:51 PM)
# and it looks for the room before it stands in line: begun at 72% it was at 28 to 32% ten seconds later and had to go, four times on 12-28, and the seat was taken for nothing. With voices-only the room comes while it waits
here() { (( $(ioreg -c IOHIDSystem -r -d 1 | awk '/HIDIdleTime/ {print int($NF/1000000000); exit}') < 120 )); }
turn() { local K; while :; do while [[ -e $D/pause ]] || { [[ ! -e $W/voices-only ]] && { here || ! calm; }; }; do sleep 10; done; RANK=""; [[ -e $W/voices-only ]] && RANK=2; in_line TF; for K in {1..300}; do here && break; : > $W/voices-turn; [[ ! -e $D/pause ]] && calm && return 0; sleep 2; done; pass; here || sleep 60; done; }
all() { local N X B; for N in {1..99}; do turn; B=$(( $(wc -l < $D/log.txt) + 1 )); date "+%-I:%M:%S %p  the recorder has the seat"; Tools/run/voices.sh $D "$@" > $D/make.txt; X=$?; pass
  # once the Mac has made it stand still, the shell gives that for its end (19, 145) and not what it ended with: what it has said itself since it began counts (12-28, 10:35 AM; and only since then: 11:57 AM, an old done in the last three lines passed for its own)
  tail -n +$B $D/log.txt | grep -q "^done in" && break; (( X == 75 )) || tail -n +$B $D/log.txt | grep -qE "step aside|makes room" || { cat $D/make.txt; date "+%-I:%M:%S %p  the recorder failed: $X"; exit $X; }; sleep 3; done; }
