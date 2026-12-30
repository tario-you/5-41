"""decode.py OUT : the takes voices.py has thought of (full/codes, one file a line) become sound (full/LINE-N.wav). The decoder alone, without the 24 GB of the actor, so it needs nobody's seat; all takes of a line at once.
It was half of every line's time while everybody who draws stood waiting for the seat (12-28, 6:33 AM). What has its sound already is left alone. listen.py calls it first."""
import json, os, sys, time
import aside   # stands still while the game is open
os.environ.setdefault('MLX_MAX_OPS_PER_BUFFER', '20'); os.environ.setdefault('MLX_MAX_MB_PER_BUFFER', '10'); os.environ.setdefault('HF_HUB_OFFLINE', '1')
from pathlib import Path
import numpy as np
FULL = Path(sys.argv[1]) / 'full'; todo = []
for f in sorted((FULL / 'codes').glob('*.npz')):
    if f.name[0] == '.': continue   # half written: the actor was sent out in the middle of it
    tag, seed = f.stem.rsplit('-', 1)
    if not all((FULL / f'{tag}-{int(seed) + int(k)}.wav').exists() for k in np.load(f).files): todo.append((f, tag, int(seed)))
if not todo: sys.exit(0)
# whoever has no voice yet goes first, and alone; what is only being done over waits for the next time (12-28, 11:10 AM: 59 new lines would have stood behind 88 weak ones)
heard = Path(sys.argv[1]) / 'choice.json'; heard = {k.replace('/', '_') for k in json.loads(heard.read_text('utf8'))} if heard.exists() else set(); new = {f.stem.rsplit('-', 1)[0] for f in (FULL / 'codes').glob('[!.]*.npz')} - heard; new = {t for t in new if not t.startswith('audition_')}; todo = [x for x in todo if x[1] in new or x[1].startswith('audition_')] if new else todo   # (also when the new ones have their sound and are only waiting to be heard)
if not todo: sys.exit(0)
import mlx.core as mx, soundfile as sf
from huggingface_hub import snapshot_download
from mlx_audio.codec.models.fish_s1_dac import DAC
mx.set_cache_limit(256 << 20); C = DAC.from_pretrained(str(Path(snapshot_download('mlx-community/fish-audio-drama-3-4bit', local_files_only=True)))); t = time.time()
def sound(many, step=8):
    """Several takes at once: the decoder never looks ahead, so silence behind a short one changes nothing in it."""
    n = max(c.shape[1] for c in many); x = np.stack([np.pad(c, ((0, 0), (0, n - c.shape[1])), mode='edge') for c in many]).astype(np.int32); C.reset_streaming_state(); parts = []
    for i in range(0, n, step): y = C.streaming_step(mx.array(x[:, :, i:i + step]))[:, 0]; mx.eval(y); parts.append(np.array(y, np.float32)); time.sleep(.004)
    y = np.concatenate(parts, 1); return [y[j, :c.shape[1] * C.frame_length] for j, c in enumerate(many)]
if __name__ == '__main__':
    for f, tag, seed in todo:
        z = np.load(f); K = sorted(z.files, key=int)
        for k, y in ((k, y) for i in range(0, len(K), 3) for k, y in zip(K[i:i + 3], sound([z[k] for k in K[i:i + 3]]))):   # three at once: half a gigabyte less than six and no slower
            g = FULL / f'.{tag}-{seed + int(k)}.wav'; sf.write(g, y * min(1, .98 / max(1e-4, float(np.abs(y).max()))), C.sample_rate, 'PCM_16'); g.replace(FULL / g.name[1:])
        mx.clear_cache()
    print(f'{len(todo)} lines made into sound in {time.time() - t:.0f} s, {mx.get_peak_memory() / 1e9:.1f} GB')
