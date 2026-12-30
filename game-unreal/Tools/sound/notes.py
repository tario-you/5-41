"""notes.py : writes Notes/sound.md, which recording every sound is made from, from what make.py wrote down while it made them."""
import json, re, sys; from pathlib import Path; G = Path(__file__).resolve().parents[2]; M = json.loads((G / 'Tools/sound/made-of.json').read_text()); sys.path.insert(0, str(G / 'Tools/sound')); import make
fam = {}
for k, v in M.items():
    if not v: continue   # the music: not made from a recording
    b = re.sub(r'(?<=[a-z_])\d+$', '', k); f = fam.setdefault(b, [[], set()]); f[0].append(k); f[1].update(v)
nm = {'i': 'iLife', 'm': 'iMovie', 'u': 'Unreal', 'v': 'our voices'}; say = lambda s: f"{s.split(':', 1)[1].replace('|', ': ')} ({nm[s[0]]})"
here = {p.stem for p in (G / 'Art/sound').glob('*.wav')}; left = sorted(k for k in here - set(M) if not k.startswith(('boots', 'step', 'bare', 'heart', 'loop_feet', 'music', 'card_', 'hum_')))
T = f"""# The sounds, and what each is made from
Since 12-28 every effect and loop below is cut, layered and filtered out of real recordings that were already on this Mac. Nothing was downloaded, none of these makes a tone or a hiss of its own.

- **iLife** and **iMovie**: `/Applications/iMovie.app/Contents/Resources/iLife Sound Effects` and `.../iMovie Sound Effects`. Apple's licence lets them be used inside a work of one's own; not handed on as sounds by themselves.
- **Unreal**: `UE_5.9/Engine/Plugins/Runtime/NetworkPredictionExtras/Content/Audio` and `UE_5.9/Templates/TemplateResources/Standard`, Epic's own content, for use in things made with Unreal.
- **our voices**: lines out of `Art/voice`, for breath and for men too far off to be understood.

Make them again: `Tools/sound/make.py [family...]` with a Python that has numpy, scipy and soundfile (7 s for all of them); then `LIGHT=1 SLOT=in6 Tools/run/all.sh "ue sound stuff.py sound"`. The recipes are in `make.py`, one short function a family; `kit.py` holds the scissors. The same numbers in give the same sounds out.

Look and measure: `see.py OUT.png FILES` draws them, `loud.py FILES` measures them, `ear.py FILES` asks the two listening models on this Mac what they hear, `charge.py TAPE OUT.wav FROM TO` lays a stretch of the charge out from the list a test run writes (`album/NAME/sound.txt`; one is kept as `charge-tape.txt`), with `old` as the computed ones had it. `engine.sh TAPE OUT.wav FROM TO [voice|rest]` plays the same list through Unreal's own mixer and writes what it makes to a file; that sound device has no speaker, so nothing is heard. `in.py` says whether every sound made is in the game, and `in.py aside` puts the plain old ones away.\n\nHow loud: Unreal takes 6 dB off everything on a Mac (`PlatformHeadroomDB`) and 3 more off a sound in the middle, so the loudest forty seconds of the fight peak near -5 dB full scale. Nothing has to be turned down for clipping. It plays 32 sounds at once and drops the quietest beyond that.

The computed ones are kept in `Art/sound-computed`.

**Versions.** `Sound(name)` plays `name` when there is one, else one of `name1`, `name2`, ... So a name with versions has no plain file. To add one, add a number.

| sound | versions | made from |
|---|---|---|
"""
for b in sorted(fam): ks, s = fam[b]; T += f"| `{b}` | {len(ks) if ks != [b] else 'one'} | {', '.join(say(x) for x in sorted(s, key=lambda x: ('umiv'.index(x[0]), x)))} |\n"
T += f"\n**Left as they were:** footsteps and the heartbeat (switched off or turned down in the code), the music but for `music_charge` (its deep drum hit, one every 1.07 s, is taken out; the first one is in `Art/sound-computed`), and {', '.join(f'`{k}`' for k in left)}.\n"; T += """
**The music of the book (since 12-29).** No recording of anybody's playing is in it, and nothing was downloaded.
- `organ_passes`, `loop_organ`: the rag cart's barrel organ, built pipe by pipe (`Tools/sound/organ.py`); Schubert, Der Leiermann, 1827, notes after OpenScore's free edition (`leier.py`).
- `card_hs_a` to `card_hs_r`, `card_et_a` to `card_et_q`, `card_draw`: the chess by post, on a low and a high stop of the same organ; Bach, Canon a 2 cancrizans, 1747 (`chess.py`). A bar is a card.
- `hum_two_bars`, `hum_whole`: Maud's cradle song, the Coventry Carol, 16th century, laid out of the closed-mouth sounds in her own recorded lines (`hum.py`).
- The eight old tunes (`music_*`) are not heard any more.
"""; (G / 'Notes/sound.md').write_text(T); print(len(fam), 'families,', len(M), 'files; left:', left)
