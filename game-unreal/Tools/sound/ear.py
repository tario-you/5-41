"""ear.py FILE.wav... : what a listener who knows nothing of the game hears in each file: the AudioSet tagger and CLAP, both already on this Mac, on the processor (no graphics).
AST=1 only the tagger. Prints one line a file: seconds, peak, LUFS, the tagger's best six. With SAY='a rifle shot|a synthesizer beep' CLAP says which of the sentences fits best."""
import os, sys, warnings; warnings.filterwarnings('ignore'); os.environ.setdefault('HF_HUB_OFFLINE', '1'); os.environ.setdefault('TRANSFORMERS_VERBOSITY', 'error')
import numpy as np, soundfile as sf, torch; from math import gcd; from scipy.signal import resample_poly
torch.set_num_threads(int(os.environ.get('T', 2))); from transformers import ASTForAudioClassification, ASTFeatureExtractor, ClapModel, ClapProcessor
N = 'MIT/ast-finetuned-audioset-10-10-0.4593'; fx = ASTFeatureExtractor.from_pretrained(N); m = ASTForAudioClassification.from_pretrained(N).eval(); L = m.config.id2label
say = [s for s in os.environ.get('SAY', '').split('|') if s]
if say: cp = ClapProcessor.from_pretrained('laion/clap-htsat-unfused'); cm = ClapModel.from_pretrained('laion/clap-htsat-unfused').eval()
def at(x, r, to): g = gcd(r, to); return resample_poly(x, to // g, r // g).astype(np.float32) if r != to else x.astype(np.float32)
for f in sys.argv[1:]:
    try: x, r = sf.read(f, always_2d=True)
    except Exception as e: print(f, 'NO', e); continue
    x = x.mean(1); d = len(x) / r; pk = np.abs(x).max() + 1e-9
    if len(x) < r * .1: x = np.pad(x, (0, int(r * .1)))
    y = at(x[:r * 10], r, 16000) / pk * .7
    with torch.no_grad(): p = torch.sigmoid(m(**fx(y, sampling_rate=16000, return_tensors='pt')).logits)[0]
    t = p.topk(6); s = ', '.join(f'{L[int(i)]} {v:.2f}' for v, i in zip(t.values, t.indices))
    if say:
        z = at(x[:r * 10], r, 48000) / pk * .7
        with torch.no_grad(): q = cm(**cp(text=say, audio=z, sampling_rate=48000, return_tensors='pt', padding=True)).logits_per_audio[0].softmax(-1)
        s += '  || ' + ', '.join(f'{say[i][:44]} {q[i]:.2f}' for i in q.argsort(descending=True)[:3].tolist())
    print(f"{os.path.basename(f)[:-4]:34} {d:6.2f}s pk {20*np.log10(pk):5.1f} | {s}", flush=True)
