#!/usr/bin/env -S uv run --quiet --script
# /// script
# requires-python = ">=3.11,<3.13"
# dependencies = ["torch<2.9", "torchaudio<2.9", "speechbrain>=1.0,<1.1", "soundfile", "numpy", "scipy", "huggingface_hub<1", "requests"]
# ///
"""cast.py OUT [--new A,B | --check | --listen] : chooses one audition for each person (OUT/cast.json), so that everybody has the words right, sits where a voice like theirs sits, and no two sound alike. With --new only these are chosen: everybody else keeps the voice they have.
With --check it listens to the finished lines instead: is each person themselves in every line, and nobody else?
With --listen it stays, reads "person<tab>file" a line and answers how much that sounds like them, 1 being the same breath. (ECAPA speaker prints, cosine.)"""
import json, sys, warnings; warnings.filterwarnings('ignore')
import aside   # stands still while the game is open
from pathlib import Path
import numpy as np, soundfile as sf, torch
from speechbrain.inference.speaker import EncoderClassifier
torch.set_num_threads(2); M = EncoderClassifier.from_hparams(source='speechbrain/spkrec-ecapa-voxceleb', savedir='/tmp/541/fish/ecapa'); D = Path(sys.argv[1])
def ear(f): y, _ = sf.read(f, dtype='float32'); v = M.encode_batch(torch.from_numpy(y)[None])[0, 0].numpy(); return v / np.linalg.norm(v)
if '--listen' in sys.argv:
    C = json.loads((D / 'cast.json').read_text('utf8')); R = {w: ear(D / 'auditions' / f'{k}.wav') for w, k in C.items()}; print('ready', flush=True)
    for line in sys.stdin: w, f = line.rstrip('\n').split('\t'); print(round(float(ear(f) @ R[w]), 3), flush=True)
elif '--check' not in sys.argv:
    A = json.loads((D / 'auditions.json').read_text('utf8')); W = list(dict.fromkeys(k.rsplit('-', 1)[0] for k in A)); E = {k: ear(D / 'auditions' / f'{k}.wav') for k in A}
    fit = lambda h: (2 if h['same'] > .9 else 1 if h['same'] > .75 else -2) + (.2 if h['whole'] else -1) - 1.6 * abs(np.log2(max(60, h['hz']) / h['want_hz'])) + min(h['range'], 16) / 40 - (0 if h['range'] else 2)   # no pitch at all is a whisper, not a voice (Wick, 12-28), and is written down as 100 Hz
    pick = {w: max((k for k in A if k.rsplit('-', 1)[0] == w), key=lambda k: fit(A[k])) for w in W}
    had = json.loads((D / 'cast.json').read_text('utf8')) if '--new' in sys.argv else {}; new = sys.argv[sys.argv.index('--new') + 1].split(',') if had else W; pick |= {w: k for w, k in had.items() if w not in new and k in A}
    for _ in range(6):   # each in turn takes the audition that is right for them and unlike everybody else's choice
        for w in new: rest = np.stack([E[pick[v]] for v in W if v != w]); pick[w] = max((k for k in A if k.rsplit('-', 1)[0] == w), key=lambda k: fit(A[k]) - 2.2 * max(0, float((rest @ E[k]).max()) - .22))
    for w in W: v = max((u for u in W if u != w), key=lambda u: float(E[pick[u]] @ E[pick[w]])); h = A[pick[w]]; print(f"{w:9} {pick[w]:12} {h['hz']:3d} Hz (wanted {h['want_hz']})  words {h['same']:.2f}  nearest {v} {float(E[pick[v]] @ E[pick[w]]):.2f}  | {h['said'][:80]}")
    (D / 'cast.json').write_text(json.dumps(pick, indent=1))
else:
    P, C = json.loads((D / 'choice.json').read_text('utf8')), json.loads((D / 'cast.json').read_text('utf8')); R = {w: ear(D / 'auditions' / f'{k}.wav') for w, k in C.items()}; ok = 0
    for k, h in P.items():
        v = ear(D / 'takes' / f"{k.replace('/', '_')}-{h['take']}.wav"); s = sorted(((float(v @ R[w]), w) for w in R), reverse=True); own = float(v @ R[h['who']]); ok += s[0][1] == h['who']
        if s[0][1] != h['who']: print(f"{k:11} {h['who']:9} is himself {own:.2f}, but nearer {s[0][1]} {s[0][0]:.2f}  ({h['secs']} s)")
    print(f'{ok} of {len(P)} lines sound most like the one who says them')
