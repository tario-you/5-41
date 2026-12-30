# say_check.py : every line the game can say out loud that nobody has been given to say, and every line somebody has that the game never says
import re, json, pathlib
H = pathlib.Path(__file__).parent; S = json.load(open(H / 'scenes.json', encoding='utf8')); src = ''.join(f.read_text('utf8') for f in pathlib.Path('/tmp/541/541u/side/FiveFortyOne').glob('*.cpp'))
have = {l[1] for v in S.values() for l in v['lines']}; every = set(re.findall(r'TEXT\("((?:[^"\\]|\\.)*)"\)', src))
said = set(m.group(1) for m in re.finditer(r'(?:Say|Call|Tock)\((?:TEXT\("[^"]*"\)|[A-Z][A-Za-z]*), TEXT\("((?:[^"\\]|\\.)+)"\)', src)) | set(m.group(1) for m in re.finditer(r'Tock\(TEXT\("((?:[^"\\]|\\.)+)"\)', src))
a = sorted(t for t in said if t not in have and not t.startswith('(')); b = sorted(t for t in have if t not in every)
print(len(a), 'said by somebody, recorded by nobody'); [print('  ', t[:150]) for t in a[:60]]; print(len(b), 'recorded, said by nobody'); [print('  ', t[:150]) for t in b[:40]]
