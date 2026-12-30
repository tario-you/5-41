#!/bin/zsh
# choose.sh WHO : hears all six auditions of WHO (listen.py leaves off whenever the game opens: again, until none is missing), then chooses their voice beside everybody else's (cast.py)
source "${0:A:h:h}/run/env.sh"; cd "$G"; D=~/.local/state/541-game/v1; PY=/tmp/541/fish/v/bin/python
while pgrep -f "port/(listen|cast)[.]py" >/dev/null; do sleep 2; done
for K in {1..60}; do python3 -c "import json,sys; D,w=sys.argv[1:]; A=json.load(open(D+'/auditions.json')); sys.exit(any(f'{w}-{k}' not in A for k in range(6)))" $D "$1" && break; nice $PY Tools/port/listen.py $D --audition 2>> $D/listen-err.txt | grep "^$1"; sleep 2; done
nice uv run --quiet --script Tools/port/cast.py $D --new "$1" 2>/dev/null > $D/cast.txt; grep "^$1 " $D/cast.txt | cut -c1-110
