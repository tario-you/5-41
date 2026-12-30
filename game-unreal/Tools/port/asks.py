"""asks.py : everything the code asks for by name (things, sounds, music, looks, people, poses, tags), and whether it is there. Reads only; run it before opening the engine."""
import re, json, glob, os, sys
from pathlib import Path
G = Path(__file__).resolve().parents[2]; S = {p.stem: p.read_text('utf8') for p in (G / 'Source/FiveFortyOne').glob('*.cpp')}
stem = lambda pat: {Path(p).stem for p in glob.glob(str(G / pat), recursive=True)}
T = r'TEXT\("([^"]+)"\)'
def asked(rx):
    out = {}
    for f, s in S.items():
        for m in re.finditer(rx, s):
            for n in m.groups():
                if n: out.setdefault(n, set()).add(f)
    return out
things = stem('Content/Props/*/*.uasset') | stem('Art/things/*.glb') | {Path(p).parent.name for p in glob.glob(str(G / 'Content/Props/*/'))}; sounds = stem('Content/Sound/**/*.uasset') | stem('Art/sound/*.wav'); looks = stem('Content/Look/*.uasset')
people = {p.name for p in (G / 'Content/People').iterdir() if p.is_dir()} | stem('Art/people/*.fbx'); P = json.loads((G / 'Content/Data/poses.json').read_text('utf8')); poses = set(P['poses']) if isinstance(P['poses'], dict) else set()
stuff = (G / 'Tools/stuff.py').read_text('utf8'); m = re.search(r"if k in \(([^)]*)\)", stuff); tags = set(re.findall(r"'([^']+)'", m[1])) if m else set()
real = {'ads', 'pistol', 'run', 'charge', 'walk', 'hit', 'dead'}
def tell(what, want, have, more=lambda n: False):
    miss = {n: sorted(f) for n, f in want.items() if n not in have and not more(n)}; print(f'{what}: {len(want)} asked for, {len(miss)} missing'); [print('   ', n, 'in', ' '.join(f)) for n, f in sorted(miss.items())]
tell('things', asked(rf'(?:\bThing|\bPut)\({T}') | {}, things); tell('sounds', asked(rf'\b(?:Sfx|Sound)\({T}') | asked(rf'\b(?:Sfx|Sound)\([^"()]*\? {T} : [^"]*{T}'), sounds)
tell('loops', asked(rf'\bLoop\({T}'), sounds, lambda n: f'loop_{n}' in sounds); tell('music', asked(rf'\bMusic\({T}'), sounds, lambda n: f'music_{n}' in sounds or f'band_{n}' in sounds)
tell('looks', asked(rf'\bLook\({T}\)'), looks); tell('people', asked(rf'\bFig\({T}'), people); tell('poses', asked(rf'(?:->Set|\bSet)\({T}') , {q.rstrip('0123456789') for q in poses} | poses | real); tell('tags', asked(rf'\bTagged\({T}'), tags | {'lamp'})
