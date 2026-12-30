#!/usr/bin/env -S uv run --quiet --script
# /// script
# requires-python = ">=3.11"
# dependencies = ["numpy"]
# ///
"""act.py [-all] [V_xxxxxxxx ...] : gives lines of Content/Data/faces.json the whole face, `x`: 36 controls thirty times a second (EFFActs in FFFace.h), from Epic's Speech2Face, which listens to the recording on this Mac and draws nothing.
Without names: every line of the lists (scenes.json, book.json) that has a recording in Art/voice, a mouth in faces.json and no `x` yet. The mood comes out of the note the actor was given.
-dry: only says what it would do. -from FILE: takes what speak.py wrote before."""
import base64, json, os, subprocess, sys
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parent; G = HERE.parent.parent; OUT = G / 'Content/Data/faces.json'; W = Path('/tmp/541/541u'); LAB = W / 'faces/mh'
C = 'jawOpen|mouthLipsTogetherUL mouthLipsTogetherUR mouthLipsTogetherDL mouthLipsTogetherDR|mouthFunnelUL mouthFunnelUR mouthFunnelDL mouthFunnelDR|mouthLipsPurseUL mouthLipsPurseUR mouthLipsPurseDL mouthLipsPurseDR|mouthCornerPullL|mouthCornerPullR|mouthStretchL|mouthStretchR|mouthCornerDepressL|mouthCornerDepressR|mouthUpperLipRaiseL|mouthUpperLipRaiseR|mouthLowerLipDepressL mouthLowerLipDepressR|mouthLowerLipBiteL mouthLowerLipBiteR|browRaiseInL|browRaiseInR|browRaiseOuterL|browRaiseOuterR|browDownL|browDownR|browLateralL browLateralR|eyeBlinkL|eyeBlinkR|eyeWidenL|eyeWidenR|eyeSquintInnerL|eyeSquintInnerR|eyeCheekRaiseL|eyeCheekRaiseR|noseWrinkleL noseWrinkleR|jawChinRaiseDL jawChinRaiseDR|mouthDimpleL mouthDimpleR'.split('|')
MOOD = [('Playful', 'playful wry teas cheek mischie smil'), ('Happy', 'delight laugh happy joy proud pleased beam glad warm tender fond kind gentle'), ('Fear', 'fear afraid terrif panic scared trembl shak'), ('Anger', 'angry anger furious fierce snap shout bark rage cold hard'), ('Sad', 'sad grief cry sob tear weep broken mourn asham sorry weak dying gone empty hollow quiet'), ('Surprise', 'surpris astonish startl gasp wonder'), ('Confused', 'puzzl confus lost doubt unsure'), ('Bored', 'bored flat tired worn weary sleep dead'), ('Confident', 'brisk sure firm steady confident official'), ('Disgust', 'disgust sick sour'), ('Excited', 'excit eager breathless')]
def mood(how):
    """the first bracket is how he begins; whichever word stands first in it counts"""
    a = how[how.find('[') + 1:how.find(']')].lower() if '[' in how else ''; hit = [(a.find(w), m) for m, ws in MOOD for w in ws.split() if w in a]; return min(hit)[1] if hit else 'Auto'
def track(r, n):
    """36 bytes a picture. The head's own resting place is taken out by two thirds: he is turned to somebody"""
    K, t = r['curves'], np.arange(n) / 30.; at = lambda k: np.interp(t, *K[k]) if k in K else np.zeros(n); e = lambda k: at('CTRL_expressions_' + k); X = [np.mean([e(k) for k in ks.split()], 0) for ks in C]
    X.append(e('mouthLeft') - e('mouthRight')); X += [np.radians(v - .66 * v.mean()) for v in (at('HeadPitch'), at('HeadYaw'), at('HeadRoll'))]; X = np.stack(X, 1); X[:, :32] = np.clip(X[:, :32], 0, 1) * 255; X[:, 32:] = 128 + np.clip(X[:, 32:], -1, 1) * 127; return np.round(X).astype(np.uint8)
if __name__ == '__main__':
    sys.path.insert(0, str(HERE)); A = sys.argv[1:]; J = json.loads(OUT.read_text('utf8')); L = J['lines']; want = [a.removeprefix('V_').lower() for a in A if a.startswith('V_')]
    def stamp(s):
        h = 2166136261
        for b in s.encode('utf8'): h = ((h ^ b) * 16777619) & 0xffffffff
        return f'{h:08x}'
    note = {}; names = ['You@' + m.stem for m in (G / 'Content/Maps').glob('*.umap')] + ['You']
    for f in ('scenes.json', 'book.json'):
        for s in json.loads((HERE / f).read_text('utf8')).values():
            for w, words, how in s['lines']:
                for n in [w] + names: note.setdefault(stamp(f'{n}|{words}'), how)
    todo = [k for k in (want or L) if k in L and (want or '-all' in A or 'x' not in L[k]) and (G / f'Art/voice/V_{k}.wav').exists()]; from collections import Counter; print(len(todo), 'lines', Counter(mood(note.get(k, '')) for k in todo))
    if '-dry' in A or not todo: sys.exit()
    if '-from' in A: got = json.loads(Path(A[A.index('-from') + 1]).read_text('utf8'))
    else:
        got = {}
        for i in range(0, len(todo), 120):   # an editor without a picture, a hundred and twenty lines at a time
            lst, out = LAB / 'act.txt', LAB / 'act.json'; lst.write_text('\n'.join(f'{G}/Art/voice/V_{k}.wav|{mood(note.get(k, ""))}|.85' for k in todo[i:i + 120])); out.unlink(missing_ok=True)
            subprocess.run([str(G / 'Tools/ue.sh'), 'act', 'mh/speak.py', str(out), str(lst)], env=dict(os.environ, PROJ=str(LAB / 'Lab.uproject'), LIGHT='2', SLOT='in7', CORES=os.environ.get('CORES', '5')), stdout=subprocess.DEVNULL); got |= json.loads(out.read_text('utf8')) if out.exists() else {}; print(i + len(todo[i:i + 120]), 'of', len(todo), flush=True)
    n = 0
    for name, r in got.items():
        k = name.split('_')[1].lower()
        if k in L and k in todo: L[k]['x'] = base64.b64encode(track(r, len(base64.b64decode(L[k]['m'])) // 5).tobytes()).decode(); n += 1
    dst = Path(A[A.index('-to') + 1]) if '-to' in A else OUT; dst.write_text(json.dumps(J, separators=(',', ':'), ensure_ascii=False), 'utf8'); print(n, 'lines have a whole face now ->', dst, f'{dst.stat().st_size / 1e6:.1f} MB')
