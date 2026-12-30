#!/bin/zsh
# over.sh SEED [SCENE...] : the lines flat.py finds flat, cut, clipped, wrong or in somebody else's voice are performed again (six more takes each, the best of all of them kept), then brought into the game. Its companion that steps aside: voices-both.sh aside
# Run it with another SEED (200, 300, ...) as long as the list gets shorter. It stands in line like all who draw and waits for the memory (seat.sh); nothing else holds it back (12-28: at most two runs of Unreal at once was never the case for twelve minutes)
source "${0:A:h:h}/run/env.sh"; cd "$G"; D=~/.local/state/541-game/v1; SEED=$1; shift; PY=/tmp/541/fish/v/bin/python
Tools/port/recorder.sh || exit 1
while [[ -s $W/voices.pid ]] && kill -0 $(<$W/voices.pid) 2>/dev/null; do sleep 5; done
nice $PY Tools/port/listen.py $D 2>> $D/listen-err.txt > $D/lines.txt   # what nobody has heard yet (record-all.sh ends with weak lines of its own)
L=$($PY Tools/port/flat.py $D "$@" | tail -1); [[ $L == */* ]] || L=""
# twelve tries in the same voice with the same notes are enough: of 107 done over once 69 stayed on the list (12-28). TRIES=99 in front: all of them
L=$(python3 -c "import collections,json,sys; H=collections.Counter(k.rsplit('-',1)[0] for k in json.load(open(sys.argv[1]+'/heard.json'))); print(','.join(l for l in sys.argv[2].split(',') if l and H[l.replace('/','_')] < int(sys.argv[3])))" $D "$L" ${TRIES:-12})
# and whatever has no recording at all: somebody recast (recast.py) says everything again. AUDITION=WHO in front, and they audition first
N=$(python3 -c "import json,sys; C=json.load(open(sys.argv[1]+'/choice.json')); print(','.join(f'{s}/{i}' for s,x in json.load(open('Tools/port/scenes.json')).items() for i in range(len(x['lines'])) if f'{s}/{i}' not in C))" $D); L=$L${L:+${N:+,}}$N
[[ -n $L ]] || { print "nothing to do over"; exit 0; }
print "$(date '+%-I:%M:%S %p') to do over: ${#${(s:,:)L}} lines"
print "$(date '+%-I:%M:%S %p') begins: stands in line"; source Tools/run/line.sh; source Tools/port/seat.sh; TF=""; print $$ > $W/voices.pid; trap 'rm -f $W/voices-turn $W/voices.pid' EXIT
# whoever was recast is heard and chosen while the recorder stands in line again (it waits for them: voices.py, voice_of)
[[ -n $AUDITION ]] && { all --audition --who "$AUDITION" --gives-way; Tools/port/choose.sh "$AUDITION" & }
all --lines "$L" --seed $SEED --gives-way; wait; rm -f $W/voices.pid; nice $PY Tools/port/listen.py $D 2>> $D/listen-err.txt > $D/lines.txt
$PY Tools/port/flat.py $D "$@" | tail -4; Tools/run/voices-in.sh $D | tail -1; LIGHT=1 SLOT=in4 Tools/run/all.sh "ue voicesover$SEED stuff.py sound" | tail -3; print "$(date '+%-I:%M:%S %p') in the game"
