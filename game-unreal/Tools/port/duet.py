"""duet.py OUT --scenes FILE : hears the exchanges voices.py --together made (full/SCENE_tN-K.wav): which words are where (parakeet, with the time of each), where one stops and the other begins, and whether each of them is himself in his own words and not the other (cast.py's prints).
Writes OUT/duet.json: SCENE/tN -> every take with its mark, best first, and for each of its lines [from, to] in seconds. The best take is worth using only if `right` is true."""
import difflib, json, os, subprocess, sys
import aside   # stands still while the game is open
os.environ.setdefault('MLX_MAX_OPS_PER_BUFFER', '8'); os.environ.setdefault('MLX_MAX_MB_PER_BUFFER', '10'); os.environ.setdefault('HF_HUB_OFFLINE', '1')
from math import gcd
from pathlib import Path
import mlx.core as mx, numpy as np, soundfile as sf
from scipy.signal import resample_poly
from mlx_audio.stt.utils import load_model
HERE, OUT = Path(__file__).resolve().parent, Path(sys.argv[1]); S = json.loads(Path(sys.argv[sys.argv.index('--scenes') + 1]).read_text('utf8')); subprocess.run([sys.executable, str(HERE / 'decode.py'), str(OUT)], check=True, stdout=sys.stderr)
norm = lambda s: ''.join(c for c in s.lower() if c.isalnum()); D = json.loads((OUT / 'duet.json').read_text('utf8')) if (OUT / 'duet.json').exists() else {}; MADE = json.loads((OUT / 'full/made.json').read_text('utf8'))
E = load_model('mlx-community/parakeet-tdt-0.6b-v3'); up = lambda *a: subprocess.Popen(['uv', 'run', '--quiet', '--script', *map(str, a), '--listen'], stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True)
SAME, FEEL = up(HERE / 'cast.py', OUT), up(HERE / 'feel.py'); SAME.stdout.readline(); FEEL.stdout.readline(); T = OUT / 'takes'; T.mkdir(exist_ok=True)
def ask(p, s): p.stdin.write(s + '\n'); p.stdin.flush(); return p.stdout.readline()
def words(r):
    out = []
    for s in r.sentences:
        for t in s.tokens:
            if t.text.startswith(' ') or not out: out.append([t.text, t.start, t.end])
            else: out[-1][0] += t.text; out[-1][2] = t.end
    return [(norm(w), a, b) for w, a, b in out if norm(w)]
for s, x in S.items():
    for g, I in enumerate(x.get('together', [])):
        L = [x['lines'][i] for i in I]; F = list(dict.fromkeys(l[0] for l in L)); want = [(norm(w), j) for j, l in enumerate(L) for w in l[1].replace('—', ' ').split() if norm(w)]; had = {t['take'] for t in D.get(f'{s}/t{g}', [])}; mine = list(D.get(f'{s}/t{g}', []))
        for k, whole in MADE.items():
            tag, n = k.rsplit('-', 1)
            if tag != f'{s}_t{g}' or whole is None or int(n) in had or not (OUT / f'full/{k}.wav').exists(): continue
            y, sr = sf.read(OUT / f'full/{k}.wav', dtype='float32'); d = gcd(sr, 16000); z = resample_poly(y, 16000 // d, sr // d).astype(np.float32); W = words(E.generate(mx.array(z))); m = difflib.SequenceMatcher(None, [w for w, _ in want], [w for w, *_ in W], autojunk=False)
            at = {}; [at.setdefault(want[a + q][1], []).append((W[b + q][1], W[b + q][2])) for a, b, c in m.get_matching_blocks() for q in range(c)]
            e = np.sqrt(np.convolve(z ** 2, np.ones(480) / 480, 'same')); on = np.where(e > e.max() * .01)[0]; cut = [max(0, on[0] / 16000 - .05)]
            for j in range(len(L) - 1):   # between the last word of one and the first of the next: where it is quietest
                a, b = (at[j][-1][1] if j in at else cut[-1]), (at[j + 1][0][0] if j + 1 in at else None); b = a + .6 if b is None else max(b, a + .02); q = e[int(a * 16000):int(b * 16000) + 1]; cut.append(a + int(np.argmin(q)) / 16000 if len(q) else a)
            cut.append(min(len(z) / 16000, on[-1] / 16000 + .15)); own, other, feel = [], [], []
            for j, l in enumerate(L):
                c = z[int(cut[j] * 16000):int(cut[j + 1] * 16000)]; c = np.pad(c, (0, max(0, 9600 - len(c)))); f = T / f'{k}-{j}.wav'; sf.write(f, c / max(1e-4, np.abs(c).max()) * .7, 16000); own.append(float(ask(SAME, f'{l[0]}\t{f}'))); other.append(max([float(ask(SAME, f'{v}\t{f}')) for v in F if v != l[0]] or [0])); feel.append(json.loads(ask(FEEL, str(f)))[0])
            got = 2 * sum(c for *_, c in m.get_matching_blocks()) / max(1, len(want) + len(W)); mix = sum(o <= v for o, v, l in zip(own, other, L) if len(l[1].split()) > 1); mine.append(dict(take=int(n), mark=round(2 * got + 1.5 * float(np.mean(np.array(own) - np.array(other))) + float(np.mean(own)) - .5 * mix - (0 if whole else .6), 3), right=bool(got > .9 and mix == 0 and whole), words=round(got, 3), wrong_voice=mix, own=[round(v, 2) for v in own], other=[round(v, 2) for v in other], feel=[round(v, 2) for v in feel], cut=[[round(cut[j], 3), round(cut[j + 1], 3)] for j in range(len(L))], secs=round(len(z) / 16000, 2), said=' '.join(w for w, *_ in W)))
        if not mine: continue
        mine.sort(key=lambda t: (-t['right'], -t['mark'])); D[f'{s}/t{g}'] = mine; b = mine[0]; (OUT / 'duet.json').write_text(json.dumps(D, ensure_ascii=False, indent=1), 'utf8'); print(f"{s}/t{g} lines {I[0]}-{I[-1]}: {sum(t['right'] for t in mine)} of {len(mine)} right; best {b['take']} mark {b['mark']} words {b['words']} own {b['own']} other {b['other']} {b['secs']} s", flush=True)
[p.stdin.close() for p in (SAME, FEEL)]
