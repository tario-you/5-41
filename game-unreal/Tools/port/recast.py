"""recast.py TAKES WHO "what they are" "[how they speak]" [HZ] : somebody whose voice came out wrong auditions again, and the lines they have already said are recorded again in the new one.
Nothing is deleted: the old auditions and takes go to old/recast-WHO. Refuses while the recorder or the listener is in the files (they keep them in memory and would write the old ones back): hold the recorder with a file named pause in TAKES, and stop hear-all.sh first."""
import json, os, shutil, subprocess, sys
from pathlib import Path
D, who, be, how, hz = Path(sys.argv[1]).expanduser(), sys.argv[2], sys.argv[3], sys.argv[4], int(sys.argv[5]) if len(sys.argv) > 5 else None
if subprocess.run(['pgrep', '-f', r'port/(listen|cast|decode|voices|keep|feel)[.]py|voices-i[n][.]sh'], capture_output=True).stdout: sys.exit('somebody is still in the files: nothing changed')
def put(f, j): t = Path(f'{f}.new'); t.write_text(json.dumps(j, ensure_ascii=False, indent=1) + '\n', 'utf8'); os.replace(t, f)
H = Path(__file__).resolve().parent; P = json.loads((H / 'people.json').read_text('utf8')); S = json.loads((H / 'scenes.json').read_text('utf8')); P[who] |= {'is': be, 'how': how} | ({'hz': hz} if hz else {}); put(H / 'people.json', P)
said = {f'{s}_{i}' for s, x in S.items() for i, l in enumerate(x['lines']) if l[0] == who}; old = D / f'old/recast-{who}'; n = 2
while old.exists(): old = D / f'old/recast-{who}-{n}'; n += 1
stem = lambda k: k.rsplit('-', 1)[0]; mine = lambda k: stem(k) in said or stem(k) == f'audition_{who}'
for f, gone in (('cast.json', lambda k: k == who), ('auditions.json', lambda k: stem(k) == who), ('full/made.json', mine), ('heard.json', mine), ('choice.json', lambda k: k.replace('/', '_') in said)):
    j = json.loads((D / f).read_text('utf8')); k = {a: b for a, b in j.items() if not gone(a)}; put(D / f, k); print(f, len(j), '->', len(k))
n = 0
for d in ('full', 'full/codes', 'takes', 'auditions'):
    for f in (D / d).iterdir():
        if f.is_file() and not f.name.startswith('.') and (mine(f.stem) or d == 'auditions' and stem(f.stem) == who): (old / d).mkdir(parents=True, exist_ok=True); shutil.move(f, old / d / f.name); n += 1
print(n, 'files set aside in', old.name, '|', len(said), 'lines to record again')
