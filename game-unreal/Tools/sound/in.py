"""in.py [aside] : is every sound that make.py made in the game, and newer there than its wav? With 'aside', a plain old sound whose name now has versions (NAME1, NAME2...) goes to Art/sound-computed/assets, or the game would go on playing it."""
import glob, json, os, shutil, sys; from pathlib import Path; G = Path(__file__).resolve().parents[2]; M = json.loads((G / 'Tools/sound/made-of.json').read_text()); C, A = G / 'Content/Sound', G / 'Art'
miss = [k for k in M if not (C / f'{k}.uasset').exists()]; old = [k for k in M if k not in miss and (A / f'sound/{k}.wav').stat().st_mtime > (C / f'{k}.uasset').stat().st_mtime]; way = [f for f in C.glob('*.uasset') if f'{f.stem}1' in M]
print(f'{len(M)} made; not in the game: {miss or "none"}; older there than here: {old or "none"}; in the way: {[f.stem for f in way] or "none"}')
if 'aside' in sys.argv and not miss: D = A / 'sound-computed/assets'; D.mkdir(exist_ok=True); [shutil.move(f, D / f.name) for f in way]; print('put aside', len(way))
sys.exit(bool(miss or old))
