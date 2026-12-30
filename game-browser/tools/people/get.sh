#!/bin/zsh
# get.sh Name ... : fetch one character's model with face shapes, and its textures
B=https://raw.githubusercontent.com/microsoft/Microsoft-Rocketbox/master; cd /tmp/541/rb
for n in "$@"; do mkdir -p src/$n; python3 - "$n" <<'P' > src/$n/list
import json,sys
n=sys.argv[1]; T=json.load(open('/tmp/541/rb.json'))['tree']
for x in T:
    p=x['path']
    if x['type']=='blob' and p.startswith('Assets/Avatars/') and f'/{n}/' in p and (p.endswith('_facial.fbx') or p.endswith('.tga')): print(p)
P
while read p; do f=src/$n/$(basename $p); [ -s $f ] || curl -s --max-time 90 --retry 2 -o $f "$B/$p" & done < src/$n/list; wait; done
