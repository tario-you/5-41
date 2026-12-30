#!/usr/bin/env -S uv run --quiet --script
# /// script
# requires-python = ">=3.12,<3.13"
# dependencies = ["mlx-audio==0.6.13", "soundfile", "scipy"]
# ///
"""listen.py OUT [--audition] : hears every take voices.py made and chooses. Three judges, all on this Mac: what words are in it, how much feeling (feel.py), and is it still the same person (cast.py).
Every take is heard once (OUT/heard.json, or auditions.json). The best of each line goes into OUT/choice.json; a line whose words nobody got right is named in OUT/again.txt, to be made again."""
import difflib, json, os, re, subprocess, sys, time
import aside   # stands still while the game is open
# Three models on the graphics chip: with the game open beside them the charge ran at 31 to 36 frames a second instead of 60 (12-28, 7:40 AM, on his own screen). So it hears nothing while he plays: it waits before it loads anything, and stops between two takes, with everything heard so far kept
HIS = lambda: subprocess.run(['pgrep', '-f', r'5-41-pla[y]/FiveFortyOne.uproject.*-fullscree[n]|^/(Users|Applications)/([^ ]| [^-])*5-41[.]app/Contents/MacOS/FiveFortyOn[e]'], stdout=subprocess.DEVNULL).returncode == 0
while HIS(): time.sleep(4)
os.environ.setdefault('MLX_MAX_OPS_PER_BUFFER', '8'); os.environ.setdefault('MLX_MAX_MB_PER_BUFFER', '10'); os.environ.setdefault('HF_HUB_OFFLINE', '1')
from math import gcd
from pathlib import Path
import mlx.core as mx, numpy as np, soundfile as sf
from scipy.signal import resample_poly
from mlx_audio.stt.utils import load_model as ears_of
HERE, OUT, AUD = Path(__file__).resolve().parent, Path(sys.argv[1]), '--audition' in sys.argv; subprocess.run([sys.executable, str(HERE / 'decode.py'), str(OUT)], check=True, stdout=sys.stderr); read = lambda f: json.loads(Path(f).read_text('utf8')) if Path(f).exists() else {}; SCENES, PEOPLE, MADE = read(HERE / 'scenes.json'), read(HERE / 'people.json'), read(OUT / 'full/made.json')
if '--scenes' in sys.argv: SCENES = read(sys.argv[sys.argv.index('--scenes') + 1])
up = lambda *a: subprocess.Popen(['uv', 'run', '--quiet', '--script', *map(str, a), '--listen'], stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True)
def ask(p, s): p.stdin.write(s + '\n'); p.stdin.flush()
ONES, TENS = 'zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen'.split(), 'twenty thirty forty fifty sixty seventy eighty ninety'.split()
def spell(n):   # the listener writes 9 for nine and "cue" for queue: that is not a word wrong (12-28: five good lines were made again for it)
    return ONES[n] if n < 20 else (TENS[n // 10 - 2] + (' ' + ONES[n % 10] if n % 10 else '')) if n < 100 else (spell(n // 100) + ' hundred' + (' and ' + spell(n % 100) if n % 100 else '')) if n < 1000 else spell(n // 1000) + ' thousand' + (' ' + spell(n % 1000) if n % 1000 else '') if n < 1000000 else spell(n // 1000000) + ' million' + (' ' + spell(n % 1000000) if n % 1000000 else '')
def plain(s, clock=False):   # clock: 815 is eight fifteen, 1915 nineteen fifteen
    if clock: s = re.sub(r"\b(\d{1,2})(\d\d)\b", lambda m: m[0] if m[2] == "00" else f"{m[1]} {int(m[2])}", s)
    s = re.sub(r'(?<=\d),(?=\d{3})', '', re.sub("[’']", '', s.lower())); s = re.sub(r'[$£](\d+)', r'\1 dollars', s).replace('%', ' percent '); s = re.sub(r'(\d+)([a-z]*)', lambda m: f" {spell(int(m[1])) if int(m[1]) < 10 ** 9 else m[1]}{'' if m[2] in ('s',) else ' '}{m[2]} ", s)
    return re.sub(r'\s+', ' ', re.sub(r'\b(cue|que)(s?)\b', r'queue\2', re.sub(r'[^a-z0-9 ]+', ' ', s))).strip()

alike = lambda a, b: max(difflib.SequenceMatcher(None, plain(a, c), plain(b, c)).ratio() for c in (False, True))

def asks(how):
    """(Ask for a shout and Drama 3 screams two octaves up in somebody else's voice; ask him to call out over the noise and it is him, just as stirred: 246 Hz against 320, 12-27.)
    What a brief asks for: how stirred (0 asleep, 1 beside himself), and how glad (None: does not say)."""
    b = how.lower(); s = .52
    if re.search('scream|shriek|hysteric|roaring|bellow|exploding|<forceful|call.*(terror|rage|panic|desperate|ecstatic)', b): s = .90
    elif re.search('shout|yell|bawl|calling|crying out|ecstatic|bursts|raging|triumph', b): s = .80
    elif re.search('dying|dead tired|numb|sinking|exhausted|weak', b): s = .28
    elif re.search('whisper|hushed|soft|quiet|low|tender', b): s = .40
    g = .70 if re.search('laugh|delight|joy|triumph|ecstatic|cheerful|proud|playful|teasing', b) else .22 if re.search('sob|terror|dying|horrif|numb|furious|rage|icy|disgust|begging|hysteric|frightened|desperate|tears|exhausted', b) else None
    return s, g

def moves(y, r):
    """How far the voice travels, in semitones, and how high it sits. (YIN: the first good repeat, not the nearest one.)"""
    n, h, top = int(.05 * r), int(.01 * r), int(r / 65)
    if len(y) < n + top + h: return 0., 0.
    f = np.lib.stride_tricks.sliding_window_view(y, n + top)[::h].astype(np.float64); e = 20 * np.log10(np.sqrt((f[:, :n] ** 2).mean(1)) + 1e-7); m = 2 ** int(np.ceil(np.log2(2 * n + top))); q = np.cumsum(np.pad(f ** 2, ((0, 0), (1, 0))), 1)
    c = np.fft.irfft(np.conj(np.fft.rfft(f[:, :n], m)) * np.fft.rfft(f, m), m)[:, :top]; d = q[:, n:n + 1] + (q[:, n:n + top] - q[:, :top]) - 2 * c; d[:, 0] = 0; k = d * np.arange(top) / (np.cumsum(d, 1) + 1e-9); k[:, 0] = 1; lo = int(r / 700); g = k[:, lo:]
    dip = (g < .18) & (g <= np.roll(g, 1, 1)) & (g <= np.roll(g, -1, 1)); v = dip.any(1) & (e > e.max() - 34); p = 12 * np.log2(r / (dip.argmax(1)[v] + lo) / 100) if v.sum() > 5 else np.zeros(1)
    return float(np.percentile(p, 95) - np.percentile(p, 5)), float(100 * 2 ** (np.median(p) / 12))

right = lambda text, same: same > (.93 if len(text.split()) > 2 else .72)   # a word or two alone is hard to read back

def judge(f, small, text, how, who=None, base=0, whole=True):
    y, sr = sf.read(f, dtype='float32'); g = gcd(sr, 16000); z = resample_poly(y, 16000 // g, sr // g).astype(np.float32); z = np.pad(z, (0, max(0, 9600 - len(z)))); sf.write(small, z / max(1e-4, np.abs(z).max()) * .7, 16000)
    ask(FEEL, str(small)); who and ask(SAME, f'{who}\t{small}'); said = E.generate(mx.array(z)).text.strip(); a, _, v = json.loads(FEEL.stdout.readline()); own = float(SAME.stdout.readline()) if who else None
    rng, hz = moves(z, 16000); s, g = asks(how); same = alike(said, text); loud = np.where(np.sqrt(np.convolve(z ** 2, np.ones(160) / 160, 'same')) > np.abs(z).max() * .004)[0]; secs = (loud[-1] - loud[0]) / 16000 if len(loud) else len(y) / sr
    off = max(0, abs(12 * np.log2(max(hz, 50) / base)) - (15 if s > .7 else 6)) if base else 0   # still the same man, however loud: a shout sits an octave over his talk, not two
    return dict(said=said, same=round(same, 3), feel=a, joy=v, want=s, glad=g, own=own, off=round(float(off), 1), range=round(rng, 1), hz=round(hz), secs=round(secs, 2), whole=whole)

def mark(h, text, how, running=False):
    """What a take is worth: the words, then that it is him, then that it is played as the notes ask, and that his voice goes up and down with it (12-27, his words on the first set: no emotion, no intonation)."""
    s, g, miss = h['want'], h['glad'], max(0, h['want'] - h['feel']) if h['want'] > .7 else abs(h['want'] - h['feel']); glad = 0 if g is None else max(0, (g - h['joy']) if g > .5 else (h['joy'] - g)); flat = re.search('flat|numb|dead tired|deadpan|hollow|dying', how.lower())
    long = max(0, h['secs'] - (.30 * len(text.split()) + .8 if running else .36 * len(text.split()) + .8 * how.count('[') + .3))   # left to itself it takes two or three times as long as anybody would (12-27: 7.6 s for a joke at a sprint)
    return (2 if right(text, h['same']) else 1.3 if h['same'] > .8 else h['same']) + 1.6 * (h['own'] or 0) - .09 * h['off'] - 1.7 * miss - .9 * glad + (.2 if flat else .8 * min(h['range'], 14) / 14 if h['range'] else .3) - (.45 if running else .2) * long - (0 if h['whole'] else .8)

file = 'auditions.json' if AUD else 'heard.json'; H = read(OUT / file); (OUT / 'takes').mkdir(exist_ok=True); E, FEEL, SAME = ears_of('mlx-community/parakeet-tdt-0.6b-v3'), up(HERE / 'feel.py'), None if AUD else up(HERE / 'cast.py', OUT); FEEL.stdout.readline(); SAME and SAME.stdout.readline()
LAST = [time.time()]
def aside(keep):
    if time.time() - LAST[0] < 1.5: return
    LAST[0] = time.time()
    if HIS(): keep(); print('he is playing: the rest later', flush=True); [p.stdin.close() for p in (FEEL, SAME) if p]; sys.exit(0)
def save(f, d): t = OUT / f'.{f}'; t.write_text(json.dumps(d, ensure_ascii=False, indent=1), 'utf8'); t.replace(OUT / f)   # whole or not at all: others read it meanwhile
if AUD:
    for k, whole in MADE.items():
        if not k.startswith('audition_') or whole is None or (n := k.removeprefix('audition_')) in H or not (OUT / 'full' / f'{k}.wav').exists(): continue
        aside(lambda: save(file, H)); p = PEOPLE[n.rsplit('-', 1)[0]]; H[n] = {**judge(OUT / 'full' / f'{k}.wav', OUT / 'auditions' / f'{n}.wav', p['says'], p['how'], whole=whole), 'want_hz': p['hz'], 'text': p['says']}; print(f"{n:12} {H[n]['hz']:3d} Hz (wanted {p['hz']})  stirred {H[n]['feel']:.2f}  words {H[n]['same']:.2f}", flush=True)
    save(file, H)
else:
    BY = {}; [BY.setdefault(k.rsplit('-', 1)[0], []).append((k, whole)) for k, whole in MADE.items() if whole is not None and (OUT / 'full' / f'{k}.wav').exists()]   # (one recorded while decode.py was at work has no sound yet: next time)
    cast, aud, pick, again = read(OUT / 'cast.json'), read(OUT / 'auditions.json'), read(OUT / 'choice.json'), []
    for s, x in SCENES.items():
        for i, (w, text, how) in enumerate(x['lines']):
            tag, mine, new = f'{s}_{i}', [], False
            for k, whole in BY.get(tag, []):
                if k not in H or H[k].get('how') != how: aside(lambda: (save(file, H), save('choice.json', pick))); new = True; H[k] = {**judge(OUT / 'full' / f'{k}.wav', OUT / 'takes' / f'{k}.wav', text, how, w, aud[cast[w]]['hz'], whole), 'how': how}
                H[k]['same'] = round(alike(H[k]['said'], text), 3)   # (heard once, but what counts as right may have changed since)
                mine.append((mark(H[k], text, how, x.get('running')), k))
            if not mine: continue
            k = max(mine)[1]; h = H[k]; pick[f'{s}/{i}'] = dict(who=w, text=text, take=int(k.rsplit('-', 1)[1]), of=len(mine), **h); ok = right(text, h['same']); ok or again.append(f'{s}/{i}'); new and (save(file, H), save('choice.json', pick))
            print(f"{w:9} {s + '/' + str(i):11} stirred {h['feel']:.2f} of {h['want']:.2f}  glad {h['joy']:.2f}{'' if h['glad'] is None else ' of %.2f' % h['glad']:8} moves {h['range']:4.1f}  himself {h['own']:.2f}  {h['hz']:3d} Hz  {h['secs']:4.1f} s  {'' if ok else 'WORDS '}| {h['said'][:90]}", flush=True)
    save(file, H); save('choice.json', pick)
    (OUT / 'again.txt').write_text(','.join(again)); print(len(pick), 'lines chosen,', len(again), 'to be made again', ','.join(again))
[p.stdin.close() for p in (FEEL, SAME) if p]
