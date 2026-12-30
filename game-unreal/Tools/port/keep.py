"""keep.py TAKES OUTDIR [--scenes a,b] : the chosen takes (choice.json), as the files the game plays. Nothing is squeezed: a shout stays far above a whisper.
Each is trimmed, rolled off under 60 Hz, and moved as a whole to the loudness its brief asks for. A line is filed under its own words (V_ and a number).
Without --scenes it also says which lines in the script nobody has performed."""
import json, re, shutil, subprocess, sys
from pathlib import Path
import numpy as np, soundfile as sf
HERE, A = Path(__file__).resolve().parent, sys.argv[1:]; T, OUT = Path(A[0]), Path(A[1]); OUT.mkdir(parents=True, exist_ok=True); WANT = A[A.index('--scenes') + 1].split(',') if '--scenes' in A else None
PICK = json.loads((T / 'choice.json').read_text('utf8')); AS = {'You': 'Ansel', 'You, Emil': 'Emil', 'You, Asha': 'Asha', 'You, Helmi': 'Helmi', 'You, Ambrose': 'Ambrose', 'You, Clement': 'Passer-by', 'You, Maud': 'Maud', 'You, Maud, old': 'Old Maud', 'You, Wilf': 'Wilf', 'You, Lucian': 'Lucian Ferrar', 'You, Juno': 'Juno', 'You, Cornelius': 'Cornelius Thrale', 'You, Ivo': 'Ivo', 'You, Theodora': 'Theodora', 'You, Gideon': 'Gideon', 'You, Merle': 'Merle', 'Radio': 'Clock', 'Boy outside': 'Anton', 'Him': 'Marek', 'Somebody': 'Stranger'}

ALL = json.loads((HERE / 'scenes.json').read_text('utf8'))
def script():
    """(who the words are filed under, the words, whose voice it is): whoever you are now, you have his voice."""
    src = lambda f: (HERE / f'../../Source/FiveFortyOne/{f}.cpp').read_text('utf8'); o = src('FFOpening'); T = r'TEXT\("([^"]+)"\)'
    L = [(w, t, w) for w, t in re.findall(rf'(?:Say|Call)\({T}, {T}', o)] + [('Emil', t, 'Emil') for t in re.findall(rf'Say\(Emil, {T}', o)]
    L += [(w.capitalize(), t.replace('%s', 'Halloran'), w.capitalize()) for w, t in re.findall(rf'Line\(this, ([A-Z]+), (?:\*FString::Printf\()?{T}', o)]
    for f, me in [('FFWorker', 'You, Emil'), ('FFMedic', 'You, Asha'), ('FFBaker', 'You, Helmi'), ('FFWriter', 'You, Ambrose'), ('FFClerk', 'You, Wilf'), ('FFEvader', 'You, Lucian')]:
        s = src(f); L += [(w, t, me if w == 'You' else w) for w, t in re.findall(rf'(?:Say|Call)\({T}, (?:Chance\([^)]*\) \? )?{T}', s)]
        L += [('Odile', t, 'Odile') for t in re.findall(r'Say\(TEXT\("Odile"\), Chance\([^)]*\) \? TEXT\("[^"]+"\) : TEXT\("([^"]+)"\)', s)]
        for a, b in re.findall(rf'Chat\(this, O, {T}, {T}', s): L += [('Odile', a, 'Odile'), ('You', b, me)]
    L += [(w, t, w) for w, t in re.findall(rf'S\.Call\({T}, {T}', src('FFFight'))]   # what is shouted in the fight, from whatever you just did
    m = src('FFMedic'); L += [('Clock', t, 'Clock') for t in re.findall(rf'await Clock\({T}\)', m)] + [(w or 'Ines', t, w or 'Ines') for t, w in re.findall(rf'Tell\({T}, Wd->\w+(?:, {T})?\)', m)]
    b = src('FFBaker'); L += [(w, t, w) for w, k in (('Man', 'His'), ('Woman', 'Hers')) for t in re.findall(T, re.search(rf'{k}\[\] = \{{([^}}]*)\}}', b)[1])]
    L += [('Mr Ledger', t, 'Mr Ledger') for t in re.findall(T, re.search(r'Says\[\] = \{([^}]*)\}', src('FFClerk'))[1])]
    L += [('You', t, 'You, Lucian') for t in re.findall(T, re.search(r'L\[\] = \{(.*?)\}\};', src('FFEvader'))[1])]
    c = src('FFCensor'); L += [(w, t, 'You, Clement' if w == 'You' else w) for w, a in re.findall(rf'(?:Say|Call)\({T}, ([^;]*);', c) for t in re.findall(T, a.split('co_await Say')[0].split('C.Run(')[0])] + [('Miss Pardoe', t, 'Miss Pardoe') for t in re.findall(rf'\{{{T}, (?:On|Spot)\(', c)]
    for me, q in zip(('You, Maud', 'You, Maud, old'), src('FFKin').split('// ---- old ----')): L += [(w, t, me if w == 'You' else w) for w, t in re.findall(rf'Say\({T}, {T}', q)] + [(w, t, w) for w, t in re.findall(rf'Years\(\d+, TEXT\("[^"]*"\), (?:nullptr|TEXT\("[^"]*"\)), {T}, {T}\);', q)]
    # everything written since: what the scene list says, as long as the script really says it
    for n, f in {'under1': 'FFLimbo', 'under2': 'FFLimbo', 'under3': 'FFLimbo', 'asked': 'FFLimbo', 'table': 'FFBoard', 'sand': 'FFColonel', 'pitch': 'FFFounder', 'owner': 'FFOwner', 'plan': 'FFPlan', 'senate': 'FFSenate', 'rally': 'FFRally', 'top': 'FFTop'}.items():
        if n not in ALL or not (HERE / f'../../Source/FiveFortyOne/{f}.cpp').exists(): continue
        s, me = src(f), {'Juno': 'You, Juno', 'Cornelius Thrale': 'You, Cornelius', 'Ivo': 'You, Ivo', 'Theodora': 'You, Theodora', 'Gideon': 'You, Gideon', 'Merle': 'You, Merle'}
        for w, t, *_ in ALL[n]['lines']: L.append(('You' if w in me else w, t, me.get(w, w))) if f'TEXT("{t}")' in s else print('NOT IN THE SCRIPT', n, '|', w, '|', t)
    # the last lives: whoever you are in them has a file of your own (You@Map), and somebody borrowed from another life keeps his voice under the name he goes by here
    FILED = {'count': {'Inge': ['You@Count']}, 'silo': {'Osgood': ['You@Silo'], 'Dill': ['Ensign Dill'], 'Mr Crisp': ['The pipe']}, 'note': {'Rémy': ['You@Note'], 'Gideon': ['Overhead'], 'Crowd man': ['Someone, a long way off']},
             'quick': {'Conductor': ['You@Train'], 'Operator': ['You@Exchange'], 'Statue': ['You@Statue'], 'Hangman': ['You@Gallows'], 'Mrs Aske': ['Mrs Aske', 'You@Queue'], 'Crowd man': ['Someone below'], 'Crowd woman': ['Someone below'], 'Helmi': ['The hatch']}, 'date': {}, 'bed': {'Everard': ['You@Bed'], 'Decoy': ['Nights']}, 'up': {'Ansel': ['You@Set'], 'Marek': ['Him'], 'Winder': ['Tobias']}}
    every = ''.join(f.read_text('utf8') for f in (HERE / '../../Source/FiveFortyOne').resolve().glob('*.cpp')); wait = 0
    for n, m in FILED.items():
        for w, t, *_ in ALL.get(n, {'lines': []})['lines']: L += [(k, t, w) for k in m.get(w, [w])]; wait += f'TEXT("{t}")' not in every
    if wait: print(wait, 'lines wait for a scene that is still being written')
    seen = {}; [print('TWO PEOPLE SHARE A FILE', w, '|', t, '|', seen[(w, t)], v) for w, t, v in L if seen.setdefault((w, t), v) != v]
    return list({(w, t): (w, t, v) for w, t, v in L}.values())

def mark(s):
    h = 2166136261
    for b in s.encode('utf8'): h = ((h ^ b) * 16777619) & 0xffffffff
    return f'{h:08x}'

def loud(f): return float(re.findall(r'I:\s+(-?[\d.]+) LUFS', subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-i', f, '-af', 'apad=pad_dur=1,ebur128', '-f', 'null', '-'], capture_output=True, text=True).stderr)[-1])
who_of, n, miss = {}, 0, []; ART, KF = HERE / '../../Art/voice', T / 'kept.json'; KEPT = json.loads(KF.read_text('utf8')) if KF.exists() else {}
for w, t, v in script(): who_of.setdefault((AS.get(v, v), t), []).append(f'{w}|{t}')
have = {(p['who'], p['text']) for p in PICK.values()}; miss = [k for k in who_of if k not in have]
for key, p in PICK.items():
    if WANT and key.split('/')[0] not in WANT: continue
    files = who_of.get((p['who'], p['text']))
    if not files: print('NOBODY SAYS', p['who'], p['text']); continue
    raw0 = T / 'full' / f"{key.replace('/', '_')}-{p['take']}.wav"; same = f"{raw0.name} {raw0.stat().st_mtime:.0f} {p['want']}"; old = [ART / f'V_{mark(k)}.wav' for k in files]
    if all(KEPT.get(o.name) == same and o.exists() for o in old): [shutil.copy2(o, OUT / o.name) for o in old]; n += len(old); continue   # nothing about it has changed: two ffmpegs a line, for all of them after every handful, was minutes (12-28)
    KEPT.update({o.name: same for o in old}); y, sr = sf.read(raw0, dtype='float64'); e = np.sqrt(np.convolve(y ** 2, np.ones(int(.01 * sr)) / int(.01 * sr), 'same')); on = np.where(e > max(e.max() * 10 ** (-46 / 20), 2e-4))[0]
    y = y[max(0, on[0] - int(.03 * sr)): on[-1] + int(.10 * sr)]; y[:int(.004 * sr)] *= np.linspace(0, 1, int(.004 * sr)); y[-int(.05 * sr):] *= np.linspace(1, 0, int(.05 * sr))
    raw = T / 'raw.wav'; sf.write(raw, y, sr, subtype='FLOAT'); aim = -14.5 if p['want'] > .8 else -15.5 if p['want'] > .7 else -18 if p['want'] > .5 else -19.5 if p['want'] > .35 else -20.5; gain = aim - loud(raw)
    for k in files: subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', raw, '-af', f'highpass=f=60,volume={gain:.2f}dB,alimiter=limit=0.87:attack=2:release=60:level=false', '-ar', '44100', '-ac', '1', '-sample_fmt', 's16', OUT / f'V_{mark(k)}.wav'], check=True); n += 1
    raw.unlink()
KF.write_text(json.dumps(KEPT), 'utf8'); print(f'{n} files kept'); [print('NOT PERFORMED', *m) for m in ([] if WANT else miss)]
