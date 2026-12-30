#!/usr/bin/env -S uv run --quiet --script
# /// script
# requires-python = ">=3.11,<3.13"
# dependencies = ["torch", "transformers>=4.45,<5", "soundfile", "numpy", "scipy"]
# ///
"""feel.py OUT.json FILE.wav...  or  feel.py --listen : how much feeling a voice carries, from 0 to 1: arousal (asleep to beside himself), dominance, valence (misery to joy).
With --listen it stays, reads one file name a line and answers each with its three numbers. (wav2vec2 on MSP-Podcast by audeering, on the processor; used here only to choose between takes.)"""
import json, os, sys
import aside   # stands still while the game is open
os.environ.setdefault('HF_HUB_OFFLINE', '1')
import numpy as np, soundfile as sf, torch, torch.nn as nn
from math import gcd
from scipy.signal import resample_poly
from transformers import Wav2Vec2Processor
from transformers.models.wav2vec2.modeling_wav2vec2 import Wav2Vec2Model, Wav2Vec2PreTrainedModel
class Head(nn.Module):
    def __init__(s, c): super().__init__(); s.dense = nn.Linear(c.hidden_size, c.hidden_size); s.dropout = nn.Dropout(c.final_dropout); s.out_proj = nn.Linear(c.hidden_size, c.num_labels)
    def forward(s, x): return s.out_proj(s.dropout(torch.tanh(s.dense(s.dropout(x)))))
class Ears(Wav2Vec2PreTrainedModel):
    _tied_weights_keys = []
    def __init__(s, c): super().__init__(c); s.wav2vec2 = Wav2Vec2Model(c); s.classifier = Head(c); s.init_weights()
    def forward(s, x): return s.classifier(s.wav2vec2(x)[0].mean(1))
torch.set_num_threads(2); N = 'audeering/wav2vec2-large-robust-12-ft-emotion-msp-dim'; P = Wav2Vec2Processor.from_pretrained(N); M = Ears.from_pretrained(N).eval()
def feel(f):
    y, sr = sf.read(f, dtype='float32'); y = y if y.ndim == 1 else y.mean(1); g = gcd(sr, 16000); y = resample_poly(y, 16000 // g, sr // g).astype(np.float32); y = np.pad(y, (0, max(0, 8000 - len(y))))
    with torch.no_grad(): a, d, v = M(torch.from_numpy(P(y, sampling_rate=16000).input_values[0].reshape(1, -1)))[0].tolist()
    return [round(a, 3), round(d, 3), round(v, 3)]
if sys.argv[1] == '--listen':
    print('ready', flush=True)
    for line in sys.stdin: print(json.dumps(feel(line.strip())), flush=True)
else: json.dump({f.split('/')[-1]: feel(f) for f in sys.argv[2:]}, open(sys.argv[1], 'w')); print(len(sys.argv) - 2, 'clips heard')
