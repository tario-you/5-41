#!/bin/zsh
# hear-all.sh "count table sand/..." : beside record-all.sh. Chooses a voice for whoever has auditioned, hears the lines a dozen at a time, and brings a handful into the game when all of it has been heard (then the recorder makes room for half a minute). Ends when everything is recorded, heard and in. A second word, a number: so many handfuls are in the game already. A file named bring in the takes' folder: what has been heard so far goes in now
source "${0:A:h:h}/run/env.sh"; cd "$G"; D=~/.local/state/541-game/v1; PY=/tmp/541/fish/v/bin/python; FILM=$1; IN=${2:-0}; MINE=0; let_go() { (( MINE )) && rm -f $D/pause; MINE=0; }; trap let_go EXIT   # a pause somebody else has asked for stays
look() { python3 - "$D" "$FILM" $IN <<'P'
import json, sys, time
D, FILM, IN = sys.argv[1], [g.split() for g in sys.argv[2].split('/')], int(sys.argv[3]); J = lambda f: json.load(open(f'{D}/{f}', encoding='utf8')); S, M, H, C, K = json.load(open('Tools/port/scenes.json', encoding='utf8')), J('full/made.json'), J('heard.json'), J('choice.json'), J('cast.json')
new = [w for w in dict.fromkeys(l[0] for g in FILM for s in g for l in S[s]['lines']) if w not in K and all(f'audition_{w}-{k}' in M for k in range(6))]
lines = [f'{s}_{i}' for g in FILM for s in g for i in range(len(S[s]['lines']))]; wait = [t for t in lines if any(M.get(f'{t}-{k}') is not None and f'{t}-{k}' not in H for k in range(6))]
done = [all(f'{s}/{i}' in C for s in g for i in range(len(S[s]['lines']))) for g in FILM]; made = [all(f'{s}_{i}-0' in M or f'{s}_{i}-5' in M for s in g for i in range(len(S[s]['lines']))) for g in FILM]
n = next((k for k, d in enumerate(done) if not d), len(done)); print(','.join(new), len(wait), n, int(n < len(FILM) and made[n] and bool(wait)), sum(len(x['lines']) for x in S.values()) - sum(f"{s}/{i}" in C for s, x in S.items() for i in range(len(x['lines']))), sep='|')
P
}
while :; do
  END=0; [[ -e $D/recorded ]] && END=1; OUT=1; { [[ -e $W/voices-turn ]] || pgrep -f "voices[.]py .*--model mlx-community/fish-audio-drama" >/dev/null; } && OUT=0; R=("${(@s:|:)$(look)}"); (( ${#R} == 5 )) || { sleep 3; continue; }   # (caught a file halfway: look again)
  if [[ -n $R[1] ]]; then nice $PY Tools/port/listen.py $D --audition 2>> $D/listen-err.txt | tail -1; nice uv run --quiet --script Tools/port/cast.py $D --new $R[1] 2>/dev/null > $D/cast.txt; date "+%-I:%M:%S %p  cast: $R[1]"
  elif (( R[2] >= 90 || (R[2] >= 6 && OUT) || (R[2] && (R[4] || END)) )); then   # (mostly while the recorder is out: beside it the memory ran short four times between 7:31 and 8:13 AM)
    nice $PY Tools/port/listen.py $D 2>> $D/listen-err.txt > $D/lines.txt || { tail -3 $D/listen-err.txt; exit 1; }
  elif (( R[3] > IN )) || [[ -e $D/bring ]]; then rm -f $D/bring; [[ -e $D/pause ]] || { : > $D/pause; MINE=1; }; for K in {1..90}; do pgrep -f "voices[.]py .*--model mlx-community/fish-audio-drama" >/dev/null || break; sleep 1; done
    Tools/run/voices-in.sh $D | tail -1; LIGHT=1 SLOT=in4 Tools/run/all.sh "ue voicesfilm$R[3] stuff.py sound" | tail -2; let_go; IN=$R[3]; date "+%-I:%M:%S %p  in the game: ${${(s:/:)FILM}[$IN]:-what was heard so far}; $R[5] lines without a voice"
  elif (( END )); then (( R[2] == 0 )) && break
  else kill -0 "$(cat $W/voices.pid 2>/dev/null)" 2>/dev/null || [[ -e $D/recorded ]] || { (( ++GONE > 60 )) && { echo 'the recorder has gone'; exit 9; }; }; sleep 8; fi
done
$PY Tools/port/flat.py $D | tail -4
