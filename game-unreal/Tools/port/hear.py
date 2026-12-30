# /// script
# requires-python = ">=3.12"
# dependencies = ["pillow", "numpy", "soundfile"]
# ///
"""hear.py VOICES OUT.mp4 SCENE[,SCENE] STILL... : whole scenes as they were performed, one line answering the next, with who speaks on screen. VOICES is keep.py's folder."""
import json, subprocess, sys, textwrap
from pathlib import Path
import numpy as np, soundfile as sf
from PIL import Image, ImageDraw, ImageEnhance, ImageFont
HERE = Path(__file__).resolve().parent; V, OUT, WANT, STILLS = Path(sys.argv[1]), sys.argv[2], sys.argv[3].split(','), sys.argv[4:]; W, H = 1280, 720; D = V / 'cards'; D.mkdir(exist_ok=True)
S = json.loads((HERE / 'scenes.json').read_text('utf8')); FILE = {'Ansel': ['You', 'Ansel'], 'Emil': ['Emil', 'You'], 'Marek': ['Him'], 'Stranger': ['Somebody'], 'Asha': ['You']}; NAME = {'Ansel': 'You (Ansel)', 'Marek': 'The enemy', 'Stranger': 'Somebody', 'Asha': 'You (Asha)', 'Clock': 'The clock', 'Wounded': 'The man without a leg'}
def mark(s):
    h = 2166136261
    for b in s.encode('utf8'): h = ((h ^ b) * 16777619) & 0xffffffff
    return f'{h:08x}'
F = lambda n, s: ImageFont.truetype(str(HERE.parents[1] / 'Content/Fonts' / n), s); L = [(sc, *l[:2]) for sc in WANT for l in S[sc]['lines']]; sound, t, cues = [], 0., []
for i, (sc, who, text) in enumerate(L):
    y, sr = sf.read(next(f for w in FILE.get(who, [who]) if (f := V / f'V_{mark(f"{w}|{text}")}.wav').exists()), dtype='float32'); new = i and L[i - 1][0] != sc; y = np.concatenate([np.zeros(int((.9 if new else .12) * sr)), y, np.zeros(int(.22 * sr))]).astype('float32'); sound.append(y)
    im = Image.open(STILLS[WANT.index(sc) % len(STILLS)] if len(STILLS) == len(WANT) else STILLS[i * len(STILLS) // len(L)]).convert('RGB'); w, h = im.size; k = max(W / w, H / h); im = im.resize((round(w * k), round(h * k))); im = im.crop(((im.width - W) // 2, (im.height - H) // 2, (im.width + W) // 2, (im.height + H) // 2)); im = ImageEnhance.Brightness(im).enhance(.55)
    d = ImageDraw.Draw(im, 'RGBA'); q = textwrap.wrap(text, 38); y0 = H - 70 - 60 * len(q); d.rectangle((0, y0 - 66, W, H), fill=(0, 0, 0, 130)); d.text((70, y0 - 48), NAME.get(who, who), font=F('CourierPrime-Bold.ttf', 28), fill=(232, 178, 92)); [d.text((70, y0 + 58 * j), s, font=F('Besley-Medium.ttf', 46), fill=(242, 236, 222)) for j, s in enumerate(q)]
    im.save(D / f'{i:02}.png'); cues.append(f"file '{D}/{i:02}.png'\nduration {len(y) / sr:.4f}"); t += len(y) / sr
sf.write(D / 'all.wav', np.concatenate(sound), sr); (D / 'list.txt').write_text('\n'.join(cues) + f"\nfile '{D}/{len(L) - 1:02}.png'\n")
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', D / 'list.txt', '-i', D / 'all.wav', '-vf', 'fps=10,format=yuv420p', '-c:v', 'libx264', '-crf', '20', '-preset', 'veryfast', '-tune', 'stillimage', '-threads', '1', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', OUT], check=True); print(OUT, f'{t:.1f} s, {len(L)} lines')
