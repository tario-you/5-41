#!/usr/bin/env -S uv run --quiet --script
# /// script
# requires-python = ">=3.12,<3.13"
# dependencies = ["mlx-audio==0.6.13", "soundfile", "scipy", "cmudict"]
# ///
"""faces.py [-all] [V_xxxxxxxx ...] : what a face does while each recorded line is spoken -> Content/Data/faces.json, which FFFace.cpp plays in time with the sound.
Only lines whose recording is new are listened to; -all works every line out again (its hearing is kept, so that takes seconds too).
Mouth, thirty a second, five bytes: jaw, lips wide or round (128 is neither), lips pressed together, teeth on the lip, and the nod of a stressed word.
Feeling: when it changes, how much of each in FEEL. Moments: when somebody sighs, laughs, gasps, winces and so on."""
import base64, json, os, re, subprocess, sys
import aside   # stands still while the game is open
os.environ.setdefault('MLX_MAX_OPS_PER_BUFFER', '8'); os.environ.setdefault('MLX_MAX_MB_PER_BUFFER', '10'); os.environ.setdefault('HF_HUB_OFFLINE', '1')
from pathlib import Path
from math import gcd
import cmudict, numpy as np, soundfile as sf
from scipy.ndimage import gaussian_filter1d as soft
from scipy.signal import resample_poly
HERE = Path(__file__).resolve().parent; G = HERE.parent.parent; VOICE, OUT, HEARD = G / 'Art/voice', G / 'Content/Data/faces.json', Path.home() / '.local/state/541-game/v1/times.json'
FPS, STEP = 30, 100   # a face, and an ear

# ---------------------------------------------------------------- whose words, with which note
def stamp(s):
    h = 2166136261
    for b in s.encode('utf8'): h = ((h ^ b) * 16777619) & 0xffffffff
    return f'{h:08x}'
def lines():
    S = json.loads((HERE / 'scenes.json').read_text('utf8')); L = [l for s in S.values() for l in s['lines']]; files = {f.stem[2:] for f in VOICE.glob('V_*.wav')}; got = {}
    names = {l[0] for l in L} | set(re.findall(r"'([A-Z][^'\n]{1,30})'", (HERE / 'keep.py').read_text('utf8'))) | {'You'} | {'You@' + m.stem for m in (G / 'Content/Maps').glob('*.umap')}
    for own in (True, False):   # his own name first: two people may say the same words, each his own way
        for w, t, how in L:
            for n in ([w] if own else names):
                k = stamp(f'{n}|{t}')
                if k in files: got.setdefault(k, (w, t, how))
    return got, files

# ---------------------------------------------------------------- sounds of English, and the mouth of each: jaw, wide (+) or round (-), pressed, teeth; and how long it likes to be
MOUTH = {k: v for ks, v in {
    'AA': (.85, .05, 0, 0, 1.5), 'AE': (.80, .45, 0, 0, 1.5), 'AH': (.52, .05, 0, 0, 1.0), 'AO': (.68, -.55, 0, 0, 1.5), 'EH': (.58, .40, 0, 0, 1.2), 'ER': (.36, -.40, 0, 0, 1.4), 'IH': (.36, .45, 0, 0, .9), 'IY': (.24, .85, 0, 0, 1.3), 'UH': (.36, -.50, 0, 0, 1.0), 'UW': (.24, -.95, 0, 0, 1.4),
    'M B P': (.04, 0, 1, 0, .8), 'F V': (.12, .1, 0, 1, .9), 'W': (.16, -.95, 0, 0, .7), 'R': (.22, -.50, 0, 0, .7), 'L': (.30, .10, 0, 0, .7), 'N D T': (.20, .15, 0, 0, .6), 'S Z': (.09, .38, 0, 0, 1.0), 'SH ZH CH JH': (.16, -.60, 0, 0, 1.0), 'TH DH': (.24, .10, 0, 0, .7), 'K G NG': (.32, .05, 0, 0, .7), 'HH': (.38, .05, 0, 0, .6), 'Y': (.20, .60, 0, 0, .5)}.items() for k in ks.split()}
SLIDE = {'AY': ('AA', 'IY'), 'AW': ('AA', 'UW'), 'EY': ('EH', 'IY'), 'OW': ('AO', 'UW'), 'OY': ('AO', 'IY')}
KIND = {k: c for c, ks in {'v': 'AA AE AH AO EH ER IH IY UH UW', 'h': 'S Z SH ZH CH JH', 'f': 'F V TH DH HH', 's': 'P B T D K G', 'n': 'M N NG L R W Y'}.items() for k in ks.split()}
DICT = cmudict.dict()
RULES = [('tion', 'SH AH N'), ('ough', 'AO'), ('igh', 'AA IY'), ('tch', 'CH'), ('sch', 'SH'), ('ck', 'K'), ('ch', 'CH'), ('sh', 'SH'), ('th', 'TH'), ('ph', 'F'), ('ng', 'NG'), ('qu', 'K W'), ('wh', 'W'), ('ee', 'IY'), ('ea', 'IY'), ('oo', 'UW'), ('ou', 'AA UW'), ('ow', 'AO UW'), ('ai', 'EH IY'), ('ay', 'EH IY'), ('oi', 'AO IY'), ('au', 'AO'), ('aw', 'AO'), ('ar', 'AA R'), ('er', 'ER'), ('ir', 'ER'), ('ur', 'ER'), ('or', 'AO R'),
         *[(a, b) for a, b in zip('abcdefghijklmnopqrstuvwxyz', 'AE;B;K;D;EH;F;G;HH;IH;JH;K;L;M;N;AA;P;K;R;S;T;AH;V;W;K S;IH;Z'.split(';'))]]
ONES = 'zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen'.split(); TENS = '. . twenty thirty forty fifty sixty seventy eighty ninety'.split()
def count(n): return [ONES[n]] if n < 20 else [TENS[n // 10]] + ([ONES[n % 10]] if n % 10 else []) if n < 100 else [ONES[n // 100], 'hundred'] + (['and'] + count(n % 100) if n % 100 else []) if n < 1000 else count(n // 1000) + ['thousand'] + (count(n % 1000) if n % 1000 else []) if n < 1000000 else ['million']
def sounds(word):
    """-> [(sound, stressed)]"""
    out = []
    for w in re.findall(r"[a-z']+|\d+", word.lower().replace('’', "'")):
        if w.isdigit(): [out.extend(sounds(x)) for x in count(int(w))]; continue
        p = DICT.get(w) or DICT.get(w.strip("'")) or (DICT.get(w[:-2]) and [DICT[w[:-2]][0] + ['Z']] if w.endswith("'s") else None)
        if p: q = [(x.rstrip('012'), x[-1] == '1') for x in p[0]]
        else:
            q, i, w = [], 0, w.replace("'", '')
            while i < len(w): a, b = next((a, b) for a, b in RULES if w.startswith(a, i)) if w[i].isascii() else (w[i], 'AH'); q += [(x, False) for x in b.split()]; i += len(a)
            v = next((i for i, x in enumerate(q) if KIND.get(x[0]) == 'v'), None); q = [(x, i == v) for i, (x, _) in enumerate(q)]
        for x, st in q: out += [(y, st) for y in SLIDE.get(x, (x,))]
    return out

# ---------------------------------------------------------------- hearing
def hear(todo, H, size):
    """every word and when it is said; kept as it goes, so being stopped costs nothing"""
    if not todo: return {}
    import subprocess, time
    while subprocess.run(['pgrep', '-f', r'5-41-pla[y]/FiveFortyOne.uproject.*-fullscree[n]|^/(Users|Applications)/([^ ]| [^-])*5-41[.]app/Contents/MacOS/FiveFortyOn[e]'], stdout=subprocess.DEVNULL).returncode == 0: time.sleep(4)   # (nothing of ours on the graphics chip while he plays)
    import mlx.core as mx
    from mlx_audio.stt.utils import load_model
    E, got = load_model('mlx-community/parakeet-tdt-0.6b-v3'), {}
    for k in todo:
        y, sr = sf.read(VOICE / f'V_{k}.wav', dtype='float32'); g = gcd(sr, 16000); z = resample_poly(y, 16000 // g, sr // g).astype(np.float32); pad = max(0, 9600 - len(z)); r = E.generate(mx.array(np.pad(z / max(1e-4, np.abs(z).max()) * .7, (0, pad))))
        W = []
        for t in (t for s in r.sentences for t in s.tokens):
            if t.text.startswith((' ', '▁')) or not W: W.append([t.text.strip(' ▁'), round(float(t.start), 3), round(float(t.end), 3)])
            else: W[-1][0] += t.text; W[-1][2] = round(float(t.end), 3)
        got[k] = [w for w in W if re.search(r'\w', w[0])]; H[k] = [size[k], got[k]]
        if len(got) % 40 == 0: HEARD.write_text(json.dumps(H, ensure_ascii=False), 'utf8'); print(len(got), 'heard', flush=True)
    HEARD.write_text(json.dumps(H, ensure_ascii=False), 'utf8'); return got

def feel_of(b):
    """a note in brackets -> how much of each feeling"""
    b = b.lower(); return [max((v for pat, v in L if re.search(pat, b)), default=0.) for L in FEEL.values()]
FEEL = {   # structural: the words the acting notes are written in, and how much of a feeling each asks a face for
    'anger': [(r'furious|rage|raging|snarl|livid', 1), (r'angry|anger|bellow|barking|dangerous|threat|bitter', .8), (r'offended|scandalis|indignant|icy|through (his|her)? ?teeth|snapp|sharp|cold\b', .55), (r'stern|final|cross\b|impatient|frown|firm|gruff|urgent|suspicious|insisting|scoff|upset|disapprov|huffy|scold|tense|tighter|complain|warning|grim', .35)],
    'fear': [(r'terror|terrified|panic|hysteri|scream', 1), (r'frightened|afraid|scared|alarm|horrif|desperate|begging', .8), (r'uneasy|nervous|worried|shaking|shaken|anxious|pleading|breathless|panting|stunned|bewildered|timid|short of breath|wary|horror|shock|distress|shaky|winded|braced', .5), (r'careful|hesita|unsure|flustered|embarrass|mortified|shy|concerned|ominous|caught out|straining|brave|tense', .3)],
    'grief': [(r'sob|crying(?! out)|tears|weeping|broken|breaking', 1), (r'grie|heartbroken|sad\b|hollow|dying|bereft|voice (cracks|going)', .75), (r'sorry|regret|ashamed|hurt|wounded|touched|wistful|disappointed|remembering|lonely|apolog|solemn|rueful|confess|admitting|aching|dropping', .5), (r'quiet|low|numb|empty|faint', .2)],
    'warmth': [(r'tender|loving|fond|affection', .9), (r'warm|kind|gentle|soothing|reassur|friendly|proud|coax|sympath|motherly|sweet|earnest', .7), (r'pleased|satisfied|relie|hopeful|courteous|pleasant|sincere|helpful|happy|cheerful|admiring|eager|bright|soft|polite|approving|generous|hospitable|gracious|comfortable|honest|concerned', .45)],
    'amusement': [(r'laughing|delighted|thrilled|triumph|ecstatic|giggl|gleeful', 1), (r'laugh|amused|teasing|playful|chuckl|enjoying|grin|gossipy|sly|smug|overjoyed|excited|relish|mock', .75), (r'smil|cheerful|breezy|bright|airy|dry\b|wry|happy|pleased|jolly|chatty|casual|silky|knife|sing-song|light\b', .4)],
    'disgust': [(r'disgust|revolt|sicken|contempt|sneer', 1), (r'tutting|prim\b|unimpressed|scoff|disdain|distaste|withering|her teeth|shudder|disapprov', .6), (r'dry\b|bored|scandalis', .25)],
    'tiredness': [(r'exhausted|dead tired|dying|barely|half asleep|worn out', 1), (r'tired|weary|weak|waking|dazed|drows|hoarse|bored|yawn', .7), (r'sigh|slow|flat|patient|faint|numb|idle|automatic|drawling|unbothered', .35)],
    'whisper': [(r'whisper', 1), (r'hushed|under (his|her) breath|confiding|barely|mutter|confidential|discreet', .7), (r'quiet|soft|low\b|close', .3)],
    'shout': [(r'scream|roar|bellow|shouting|yell|bawl', 1), (r'calling|crying out|over the noise|loud|shout', .8), (r'raising|projecting|booming|announc', .5)],
    'wonder': [(r'amazed|astonish|wondering|baffled|awe|bewildered|fascinated', 1), (r'surprised|puzzled|curious|impressed|scandalis|suddenly|stunned|disbelie|taken aback|excited|interested|sudden|reverent|doubtful|thrill', .7), (r'admiring|bright|hopeful|eager|questioning', .3)]}
MOMENT = {'sigh': 0, 'laugh': 1, 'chuckl': 1, 'giggl': 1, 'gasp': 2, 'winc': 3, 'clears': 4, 'scoff': 5, 'sniff': 6, 'cough': 7, 'swallow': 8, 'groan': 0, 'breath': 0, 'yawn': 0, 'shudder': 3, 'pants': 2}

# ---------------------------------------------------------------- where each sound is: the best way through the whole line, given what every moment of it sounds like
def features(y, sr):
    h = sr // STEP; n = int(.025 * sr); f = np.lib.stride_tricks.sliding_window_view(np.pad(y, (n // 2, n + h)), n)[::h]; P = np.abs(np.fft.rfft(f * np.hanning(n), 1024 if n <= 1024 else 2048)) ** 2; fr = np.fft.rfftfreq(1024 if n <= 1024 else 2048, 1 / sr); band = lambda a, b: P[:, (fr >= a) & (fr < b)].sum(1) + 1e-9
    d = lambda x: 10 * np.log10(x); lo, mid, hi = band(80, 400), band(400, 3500), band(4200, 11000); al = lo + mid + hi; top = np.percentile(d(al), 97); return d(al) - top, d(mid) - d(lo), d(hi) - d(lo + mid), d(mid) - np.percentile(d(mid), 97)
def score(c, F):
    al, open_, hiss, mid = F; g = lambda x, m, s: -.5 * ((x - m) / s) ** 2
    if c == '_': return -.5 * (np.maximum(0, al + 34) / 5) ** 2 + .3
    if c == 'v': return g(np.minimum(mid, -3), -3, 7) + g(np.minimum(hiss, -14), -14, 7)
    if c == 'h': return g(np.maximum(-18, np.minimum(al, -8)), -8, 8) + g(np.minimum(hiss, 2), 2, 7)
    if c == 'f': return g(al, -20, 8) + g(np.clip(hiss, -12, 0), -4, 10)
    if c == 's': return g(np.maximum(al, -30), -28, 8) - .2
    return g(mid, -13, 7) + g(np.minimum(hiss, -14), -14, 8)
def align(words, F, secs):
    """-> [(sound, stressed, from, to, word)], hundredths. Every sound has a length it likes, at the pace of this line; between two words there may be nothing, or a breath, or a laugh"""
    N = len(F[0]); St, sc = [('_', False, -1)], {c: np.maximum(score(c, F), -4. if c == '_' else -7.) for c in '_vhfsn'}
    for i, (w, a, b) in enumerate(words): St += [(x, s, i) for x, s in sounds(w)] + [('_', False, -1)]
    t = np.arange(N) / STEP; talk = max(.3, sum(min(.9, (words[i + 1][1] if i + 1 < len(words) else secs) - w[1]) for i, w in enumerate(words))); pace = np.clip(talk * STEP / max(1, sum(MOUTH[x][4] * (1.25 if s else 1) for x, s, _ in St if x != '_')), 5, 11); LONG = 45; d = np.arange(LONG + 1)
    best = np.full(N + 1, -1e9); best[0] = 0; back = []; at = np.arange(N + 1)[:, None] - d; ok = at >= 0; at = np.maximum(at, 0)
    for x, s, i in St:
        q = sc['_' if x == '_' else KIND[x]]
        if x == '_':   # as long as it lasts, or not at all
            c = np.r_[0, np.cumsum(q)]; g = best - c - .6; run = np.maximum.accumulate(g); since = np.maximum.accumulate(np.where(g >= run, np.arange(N + 1), 0)); new = c + run; none = best >= new; back.append(np.where(none, np.arange(N + 1), since)); best = np.where(none, best, new); continue
        a, b = words[i][1], words[i + 1][1] if i + 1 < len(words) else secs; b = min(b, words[i][2] + .3); c = np.r_[0, np.cumsum(q - 14 * (np.maximum(0, a - .16 - t) + np.maximum(0, t - b - .06)))]; m = pace * MOUTH[x][4] * (1.25 if s else 1); D = np.where(d >= (3 if KIND[x] == 'v' else 2), -2.2 * np.log(np.maximum(d, 1) / m) ** 2, -1e9)
        T = np.where(ok, best[at] - c[at] + D, -1e9); k = T.argmax(1); back.append(np.arange(N + 1) - k); best = c + T[np.arange(N + 1), k]
    n, out = N, []
    for j in range(len(St) - 1, -1, -1): f = int(back[j][n]); n > f and out.append((*St[j][:2], f, n, St[j][2])); n = f
    return out[::-1]

# ---------------------------------------------------------------- a line
def act(k, who, text, how, heard):
    y, sr = sf.read(VOICE / f'V_{k}.wav', dtype='float32'); y = y if y.ndim == 1 else y.mean(1); secs = len(y) / sr; F = features(y, sr); N = len(F[0]); words = heard or [[w, secs * i / max(1, len(text.split())), secs * (i + 1) / max(1, len(text.split()))] for i, w in enumerate(text.split())]
    A = align(words, F, secs); jaw, wide, press, teeth, nod = (np.zeros(N) for _ in range(5)); loud = np.clip(1 + soft(F[0], 4) / 26, 0, 1)
    for x, st, a, b, i in A:
        if x == '_': jaw[a:b] = np.where(F[0][a:b] > -27, .55, 0); continue   # a laugh or a breath between two words
        m = MOUTH[x]; jaw[a:b] = m[0] * (1.12 if st else .92); wide[a:b] = m[1]
        if m[2]: c = (a + b) // 2; press[max(0, min(a, c - 3)):max(b, c + 3)] = 1
        if m[3]: teeth[a:max(b, a + 5)] = 1
        if st and KIND[x] == 'v': c = min(N - 1, (a + b) // 2); nod += np.exp(-.5 * ((np.arange(N) - c + 3) / 9) ** 2) * max(0, loud[c] - .45) * 1.6
    jaw = soft(jaw * (.42 + .75 * loud), 3.2); jaw *= 1 - .92 * soft(press, 1.6); wide = np.roll(soft(wide, 5), -4); press, teeth = soft(press, 1.7), soft(teeth, 2.2); nod = np.clip(nod, 0, 1)
    # which note holds where: a bracket stands before a word of the tagged text; that word was heard at some time
    tag = re.sub(r'(?i)\bfive forty-(one|two|three)\b', lambda m: m[0].replace(' ', '-'), how); at, feel, moments, pos = 0, [], [], 0; n_all = max(1, len(re.findall(r"[\w’'-]+", re.sub(r'\[[^\]]*\]|</?\w+>', ' ', tag)))); when = lambda i: words[min(len(words) - 1, round(i / n_all * len(words)))][1] if i < n_all else words[-1][2]
    for m in re.finditer(r"\[([^\]]*)\]|<(/?)(\w+)>|[\w’'-]+", tag):
        if m[1] is not None:
            t = when(at) if at else 0.; v = feel_of(m[1]); ms = [n for w, n in MOMENT.items() if re.search(r'\b' + w, m[1].lower())]
            if ms and len(m[1].split()) <= 3:   # something he does, not a way of saying it
                q = np.where(F[0][:max(1, int(t * STEP))] > -30)[0]; e = max(.45, t - (words[max(0, min(len(words) - 1, round(at / n_all * len(words))) - 1)][2] if at else 0)); moments.append([round(max(0., t - e), 2), ms[0], round(min(2.2, e + .15), 2)])
                if feel or not any(v): continue
            feel.append([round(max(0., t - .12), 2), v] if any(v) or not feel else [round(max(0., t - .12), 2), [max(x * .5, z) for x, z in zip(feel[-1][1], v)]])
        elif m[3] and m[3].lower() in ('whisper', 'soft'): base = feel[0][1] if feel else [0.] * len(FEEL); w = list(base); w[7] = 0 if m[2] else (1 if m[3] == 'whisper' else .5); feel.append([round(max(0., when(at) - .08), 2), w])
        elif not m[3]: at += 1
    take = lambda x: x[np.minimum(N - 1, np.round(np.arange(int(np.ceil(secs * FPS))) * STEP / FPS).astype(int))]; b8 = lambda x: np.clip(np.round(x * 255), 0, 255).astype(np.uint8)
    M = np.stack([b8(take(jaw)), b8(take(wide) * .5 + .5), b8(take(press)), b8(take(teeth)), b8(take(nod))], 1)
    return {'who': who, 'n': len(M), 'm': base64.b64encode(M.tobytes()).decode(), 'f': [[t, *[round(x, 2) for x in v]] for t, v in feel] or [[0, *[0] * len(FEEL)]], 'e': moments}, A, words

if __name__ == '__main__':
    got, files = lines(); H = json.loads(HEARD.read_text('utf8')) if HEARD.exists() else {}; size = {k: (VOICE / f'V_{k}.wav').stat().st_size for k in files}; todo = [k for k in sorted(files) if H.get(k, [0])[0] != size[k]]; new = hear(todo, H, size)
    old = json.loads(OUT.read_text('utf8'))['lines'] if OUT.exists() and '-all' not in sys.argv else {}; named = [a.removeprefix('V_') for a in sys.argv[1:] if not a.startswith('-')]; R = {}
    for k in sorted(files):
        if k in old and k not in new and k not in named: R[k] = old[k]; continue
        w, t, how = got.get(k, ('', ' '.join(x[0] for x in H[k][1]), '')); R[k], A, W = act(k, w, t, how, H[k][1])
        if k in named: print(k, w, '|', t, '|', how, '|', H[k][1], '\n ', ' '.join(f'{x}{"*" if s else ""}@{a / 100:.2f}' for x, s, a, b, _ in A), '\n ', R[k]['f'], R[k]['e'])
    OUT.write_text(json.dumps({'fps': FPS, 'feel': list(FEEL), 'lines': R}, ensure_ascii=False, separators=(',', ':')), 'utf8'); print(f'{len(R)} faces ({len(new)} newly heard, {len(files - set(got))} with nobody\'s note), {OUT.stat().st_size // 1024} KB')
