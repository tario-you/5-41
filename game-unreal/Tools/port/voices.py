#!/usr/bin/env -S uv run --quiet --script
# /// script
# requires-python = ">=3.12,<3.13"
# dependencies = ["mlx-audio==0.6.13", "soundfile", "scipy"]
# ///
"""voices.py OUT --model mlx-community/fish-audio-drama-3-4bit --audition [--who Milo,Bram] [--takes 6] [--seed 0]
   voices.py OUT --model mlx-community/fish-audio-drama-3-4bit [--who Milo,Bram] [--takes 6] [--seed 0] [--lines tent/3,after/0] [--scenes FILE] [--after 2] [--together]

Everybody in the game, performed by Fish Audio's Drama 3 on this Mac. Nothing is sent anywhere and nothing is paid for.
First the auditions: a voice for everybody in people.json from what is written about them, several tries each; cast.py chooses, so that no two people sound alike.
Then the lines in scenes.json, each with its own brief and several takes at once. The actor has only that person's own voice in his ear (with other people in it the model gives them all one: measured 12-27).
This only makes the takes, because the model is 24 GB and nothing should stand beside it. listen.py hears them once it has gone, and chooses.
OUT gets full/codes (every take as it was thought of; decode.py turns them into full/*.wav), full/made.json (whether each came to its own end) and auditions/WHO-N.npz (the codes of an audition: that is the voice)."""
import ctypes, fcntl, gc, json, os, re, sys, threading, time, zlib
# short graphics jobs, so his screen gets its turn between two of them
os.environ.setdefault('MLX_MAX_OPS_PER_BUFFER', '20'); os.environ.setdefault('MLX_MAX_MB_PER_BUFFER', '10'); os.environ.setdefault('HF_HUB_OFFLINE', '1')
from pathlib import Path
import mlx.core as mx, numpy as np, soundfile as sf
from huggingface_hub import snapshot_download as _snap; snapshot_download = lambda n: Path(_snap(n, local_files_only=True))
from mlx.utils import tree_flatten
from mlx_audio.tts.models.fish_drama3 import drama3 as D
from mlx_audio.tts.utils import load_model
D.PREFILL_CHUNK = 24; mx.set_cache_limit(256 << 20)   # give back what a line is finished with

HERE, A = Path(__file__).resolve().parent, sys.argv[1:]; opt = lambda n, d=None: A[A.index(n) + 1] if n in A else d; AUD = '--audition' in A; read = lambda f: json.loads(Path(f).read_text('utf8'))
OUT, SCENES, PEOPLE, TAKES, SEED = Path(A[0]), read(opt('--scenes', HERE / 'scenes.json')), read(HERE / 'people.json'), int(opt('--takes', 6)), int(opt('--seed', 0)); FULL = OUT / 'full'; [d.mkdir(parents=True, exist_ok=True) for d in (FULL, FULL / 'codes', OUT / 'auditions')]
WHO = (opt('--who') or ','.join(PEOPLE)).split(','); ONLY = opt('--lines').split(',') if '--lines' in A else None; HEAT, NARROW = float(opt('--heat', 1.0)), float(opt('--narrow', .9))
# 24 GB, brought in gently. Left alone, macOS tries to compress the model while the rest of it still comes in; it does not compress, so it lies in memory twice and the whole Mac feels it
# (12-27: tight five times, each time during the load; 5.6 GB in the compressor became 30). So it is pinned where it is, read past the file cache (55: F_GLOBAL_NOCACHE, for as long as
# these are open), a third of a gigabyte at a time, and only while the system says there is room. The pin holds only while the graphics chip has something to do, so it gets a crumb after
# every step.
mx.set_wired_limit(25 << 30)
STRAIGHT = [os.open(f, os.O_RDONLY) for f in snapshot_download(opt('--model')).glob('*.safetensors')]; [fcntl.fcntl(d, 55, 1) for d in STRAIGHT]
crumb = lambda: mx.eval(mx.ones(16) * 2)
def pressure():   # 1 is calm. Asked from in here: a sysctl for every look was 4,000 little processes in half a minute
    v, n = ctypes.c_int(1), ctypes.c_size_t(4); ctypes.CDLL(None).sysctlbyname(b'kern.memorystatus_vm_pressure_level', ctypes.byref(v), ctypes.byref(n), None, 0); return v.value
def gently(m, step=320 << 20):
    pile, n = [], 0
    for _, x in tree_flatten(m.parameters()):
        pile.append(x); n += x.nbytes
        if n > step: mx.eval(pile); pile, n = [], 0; [(time.sleep(.03), crumb()) for _ in range(2)]
        for _ in range(200):
            if n or pressure() == 1: break
            time.sleep(.1); crumb()
    mx.eval(pile); return m
t0 = time.time(); T = gently(load_model(opt('--model'), lazy=True)); gc.collect(); mx.clear_cache(); print(f'up in {time.time() - t0:.0f} s, {mx.get_peak_memory() / 1e9:.1f} GB', flush=True)

def rows(*parts):
    out = []
    for p in parts:
        if isinstance(p, str): i = T.tokenizer.encode(p).ids; b = np.zeros((len(i), 1 + T.num_codebooks), np.int32); b[:, 0] = i
        else: c = np.asarray(p, np.int32); b = np.concatenate([c[:1] + T.semantic_begin, c]).T
        out.append(b)
    return np.concatenate(out)
turn = lambda says: rows('<|im_start|>user\n', says, '<|im_end|>\n', '<|im_start|>assistant\n<|voice|>')

def takes(m, caches, cap, n):
    """n takes at once of the line the prompt ends with: the codes of each, until the model says it has finished."""
    c = tuple([D._copy_cache(x) for x in g] for g in caches); L = m.shape[0]; hidden = T._prefill(m, c, L - 1, L); wide = lambda x: mx.repeat(x, n, 0) if x is not None else None
    for g in c:
        for x in g:
            if hasattr(x, 'keys') and x.keys is not None: x.keys, x.values = wide(x.keys), wide(x.values)
            elif hasattr(x, 'cache'): x.cache = [wide(y) for y in x.cache]
    hidden = wide(hidden); frame = wide(m[None, -1:]); past = wide(m[None, -D.RAS_WINDOW:, 0])
    def step(hidden, frame, past):
        x = T.semantic_head(hidden[:, 0]).astype(mx.float32); first = T._candidate_ids[D.sample_top_k_top_p(x, HEAT, None, NARROW, keep_crossing=True)]; again = T._candidate_ids[D.sample_top_k_top_p(x, D.RAS_TEMPERATURE, D.RAS_TOP_K, D.RAS_TOP_P, keep_crossing=True)]
        main = mx.where((past == first[:, None]).any(-1) & T.tower.is_semantic(first), again, first); c0 = mx.clip(main - T.semantic_begin, 0, T.tower.vocab_size - 1)
        codes = T.tower.residual_codes(hidden, c0[:, None], T.tower.is_semantic(main)[:, None], frame, c[1], lambda g: D.sample_top_k_top_p(g[:, 0], HEAT, D.CODEBOOK_TOP_K, NARROW)[:, None]); new = mx.concatenate([main[:, None], *codes], -1)[:, None, :].astype(mx.int32)
        return new, T.backbone.model(None, cache=c[0], input_embeddings=T._embed(new)), mx.concatenate([past[:, 1:], main[:, None]], 1)
    now = step(hidden, frame, past); mx.async_eval(now); got, end = [], [None] * n
    for k in range(cap):
        frame, hidden, past = now; f = np.array(frame[:, 0]); got.append(f)
        for j in range(n):
            if end[j] is None and f[j, 0] == T.eos_id: end[j] = k
        if all(e is not None for e in end) or (len(up := [e for e in end if e is not None]) >= n - 2 and k > 1.5 * max(up) + 12): break   # one that rambles on is no use to anybody: do not wait for it
        time.sleep(EASE[0]); now = step(hidden, frame, past); mx.async_eval(now)
    g = np.stack(got, 2); out = []
    for j in range(n):
        e = end[j] if end[j] is not None else g.shape[2]; q = g[j, 1:, :e]
        if e and g[j, 0, e - 1] == T.semantic_begin: q = q[:, :-1]   # a click right before the end
        out.append((q, end[j] is not None))
    return out

EASE = [.008]   # a breath after every step, longer as soon as his screen starts to stutter (voices.sh reads it every two seconds): the model takes all the memory's speed while it works
def mind():
    seen = time.time()
    while True:
        time.sleep(.5); f = OUT / 'screen.txt'
        if not f.exists() or f.stat().st_mtime <= seen: continue
        seen = f.stat().st_mtime; last = f.read_text()[-300:].strip().splitlines()[-1]; late, away = re.search(r'"late":([\d.]+)', last), re.search(r'away (\d+)', last)
        EASE[0] = 0 if away and int(away[1]) > 120 else min(.05, EASE[0] * 2 + .01) if late and float(late[1]) > .022 else max(.004, EASE[0] * .7)   # nobody at the Mac: as fast as it goes
threading.Thread(target=mind, daemon=True).start()
MADE = read(FULL / 'made.json') if (FULL / 'made.json').exists() else {}
def keep(tag, got, aud=AUD):
    """Kept at once: he may be asked to make room at any moment. Only what was thought of (codes): decode.py makes the sound of it once the 24 GB have gone."""
    codes = {}
    for k, (c, whole) in enumerate(got):
        if c.shape[1] < 6: MADE[f'{tag}-{SEED + k}'] = None; continue
        codes[str(k)] = c.astype(np.int16); MADE[f'{tag}-{SEED + k}'] = whole
        if aud: np.savez(OUT / 'auditions' / f"{tag.removeprefix('audition_')}-{SEED + k}.npz", c=c.astype(np.int16), rate=T.sample_rate)
    if codes: f = FULL / 'codes' / f'.{tag}-{SEED}.npz'; np.savez(f, **codes); f.replace(f.with_name(f.name[1:]))
    f = FULL / '.made.json'; f.write_text(json.dumps(MADE, indent=0), 'utf8'); f.replace(FULL / 'made.json'); mx.clear_cache()
    if (FILM or '--gives-way' in sys.argv) and (OUT / 'pause').exists(): print('makes room for the import', flush=True); os._exit(75)   # hear-all.sh asks: Unreal opens only with 45% of the memory free
def act(head, base, more, seed, sec):
    m = mx.array(np.concatenate([head, more])); c = tuple([D._copy_cache(x) for x in g] for g in base); T._prefill(m, c, len(head) - 1, len(m) - 1); mx.random.seed(zlib.crc32(seed.encode()) % 100000 + SEED); return takes(m, c, int(21.6 * sec), TAKES)
def ready(head): c = (T.backbone.make_cache(), T.tower.make_cache()); T._prefill(mx.array(head), c, 0, len(head) - 1); return c   # all but the last row: the model wants to see what follows each

def audition(w):
    if f'audition_{w}-{SEED}' in MADE: return 0   # done already
    p = PEOPLE[w]; head = rows('<|im_start|>system\n', f"Scene: a camp behind the front line, long ago. {w} is talking to somebody close by.\nCharacters:\n- {w}: {p['is']}.\nVoice every line of the script in order, with <|audio_separator|> between consecutive lines.", '<|im_end|>\n')
    keep(f'audition_{w}', act(head, ready(head), turn(f"{w}: {p['how']} {p['says']}"), w, 14), True); return 1
def voice_of(w):
    """Whoever is still being chosen (hear-all.sh, beside this) is waited for; the crumbs keep the 24 GB where they are."""
    for k in range(6000):
        try: cast, aud = read(OUT / 'cast.json'), read(OUT / 'auditions.json'); return cast[w], aud[cast[w]].get('text') or aud[cast[w]]['said']
        except (KeyError, ValueError, FileNotFoundError):
            if not (FILM or '--gives-way' in sys.argv): raise
            time.sleep(.1); crumb()
    raise SystemExit(f'nobody has chosen a voice for {w} in ten minutes')
def before(w, key):
    """--after 2: what the same person said just before in this scene (the takes listen.py chose), as he said it, so that a long scene is one breath and not forty first lines. Only his own: with anybody else's voice in the history they all become one."""
    n = int(opt('--after', 0)); out = []
    if not n: return out
    s, i = key.split('/'); C = read(OUT / 'choice.json')
    for k in [k for k in range(int(i)) if SCENES[s]['lines'][k][0] == w and f'{s}/{k}' in C and C[f'{s}/{k}']['text'] == SCENES[s]['lines'][k][1]][-n:]:
        t = C[f'{s}/{k}']['take']; f = [z for z in (FULL / 'codes').glob(f'{s}_{k}-*.npz') if str(t - int(z.stem.rsplit('-', 1)[1])) in np.load(z).files]
        if f: f = max(f, key=lambda z: int(z.stem.rsplit('-', 1)[1])); out.append(np.concatenate([turn(f"<|speaker:0|> {SCENES[s]['lines'][k][2]}"), rows(np.load(f)[str(t - int(f.stem.rsplit('-', 1)[1]))], '<|im_end|>\n')]))
    return out
def lines_of(w, scenes):
    L = [(f'{s}/{i}', l[1], l[2]) for s in scenes for i, l in enumerate(SCENES[s]['lines']) if l[0] == w]; L = [l for l in L if (not ONLY or l[0] in ONLY) and f"{l[0].replace('/', '_')}-{SEED}" not in MADE]
    if not L: return 0
    c, said = voice_of(w); head = rows('<|im_start|>system\n', 'convert the provided text to speech reference to the following:', f"\n\n[Reference 1]\nText: <|speaker:0|> {said}\nSpeech: ", np.load(OUT / 'auditions' / f'{c}.npz')['c'], '<|im_end|>\n'); base = ready(head)
    for key, text, how in L: keep(key.replace('/', '_'), act(head, base, np.concatenate([*before(w, key), turn(f'<|speaker:0|> {how}')]), key, 4.5 + len(text.split()) * .8), False)
    return len(L)
def together(s, only=None):
    """--together: whole exchanges in one go, everybody in them with his own voice as a reference and a tag of his own (the way the model takes a conversation), so that one answers what the other has just done. SCENE.together: the numbers of the lines, exchange by exchange. duet.py hears them and says whether each stayed himself."""
    n = 0
    for g, I in enumerate(SCENES[s].get('together', [])):
        if f'{s}_t{g}-{SEED}' in MADE or (only and f'{s}/t{g}' not in only): continue
        L = [SCENES[s]['lines'][i] for i in I]; F = list(dict.fromkeys(l[0] for l in L))
        if not set(F) <= set(WHO): continue   # (somebody in it is not up today, or has no voice yet)
        parts = ['<|im_start|>system\n', 'convert the provided text to speech reference to the following:']
        for j, w in enumerate(F): c, said = voice_of(w); parts += [f"\n\n[Reference {j + 1}]\nText: <|speaker:{j}|> {said}\nSpeech: ", np.load(OUT / 'auditions' / f'{c}.npz')['c']]
        head = rows(*parts, '<|im_end|>\n'); keep(f'{s}_t{g}', act(head, ready(head), turn('\n'.join(f'<|speaker:{F.index(l[0])}|> {l[2]}' for l in L)), f'{s}/t{g}', 5 + sum(len(l[1].split()) for l in L) * .8 + 1.5 * len(L)), False); n += 1
    return n
def do(w, what, f, *a):
    t1 = time.time(); n = f(w, *a); n and print(f'{w:9} {n} x {TAKES} in {time.time() - t1:.0f} s{what}', flush=True)

FILM = [g.split() for g in opt('--film', '').split('/') if g]   # --film "count table sand/quick pitch owner/...": handful after handful in one go. The people of the next handful audition before the lines of this one, so that they are heard and chosen while it records
if FILM:
    CAST = json.loads((OUT / 'cast.json').read_text('utf8')); folk = [list(dict.fromkeys(l[0] for s in g for l in SCENES[s]['lines'])) for g in FILM]; todo = lambda g, F: [w for w in F if any(l[0] == w and f'{s}_{i}-{SEED}' not in MADE for s in g for i, l in enumerate(SCENES[s]['lines']))]
    for w in folk[0]: w in CAST or do(w, ' (audition)', audition)
    for k, g in enumerate(FILM):
        F, n, asked = todo(g, folk[k]), 0, False; many = {w: sum(l[0] == w for s in g for l in SCENES[s]['lines']) for w in F}
        for w in sorted(F, key=lambda w: -many[w]) + [None]:
            if not asked and (w is None or n >= .6 * sum(many.values())): asked = True; [v in CAST or do(v, ' (audition)', audition) for v in (folk[k + 1] if k + 1 < len(FILM) else [])]   # late enough that this handful is not kept waiting, early enough that they are chosen when it is done
            if w: do(w, '', lines_of, g); n += many[w]
        print(f"{time.strftime('%-I:%M:%S %p')} recorded: {' '.join(g)}", flush=True)
else:
    if '--together' in A: [do(s, ' (together)', together, ONLY) for s in SCENES if 'together' in SCENES[s]]
    for w in WHO: do(w, '', audition) if AUD else do(w, '', lines_of, list(SCENES))
print(f'done in {(time.time() - t0) / 60:.1f} min, peak {mx.get_peak_memory() / 1e9:.1f} GB')
