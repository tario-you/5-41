"""lives.py OUT.md : for every life, each sound its code asks for, how loud it was (LUFS as it left the game) and what the desk makes of it. Read out of the code, so it is never out of date."""
import collections, json, math, re, sys; from pathlib import Path
G = Path(__file__).resolve().parents[2]; M = json.loads((G / 'Content/Data/mix.json').read_text()); H = json.loads((G / 'Tools/sound/heard.json').read_text()); L = collections.defaultdict(list); [L[k if k.startswith(('loop', 'music')) else re.sub(r'\d+$', '', k)].append(v[0]) for k, v in H.items()]; lu = lambda k, v: sum(L[k]) / len(L[k]) + 20 * math.log10(max(v, 1e-4)) if k in L else None
NAME = dict(Again='the way up, a second in each life', Baker='the baker', Bed='the richest man', Board='the war table', Burn='the burning', Censor='the censor', Clerk='the clerk', Colonel='the sand table', Count='the chart', Country='building the land', Date='the date', Desk='the land, its desk', Dive='falling through somebody', Evader='the road', Fight='the opening: the fight', Founder='the pitch', Kin='the kitchen', Limbo='under it all', Medic='the ward', Note='the triangle', Opening='the opening', Owner='the owner', Plan='the plan', Quick='five quick lives', Rally='the rally', Reel='the reel and the piano', Senate='the senate', Silo='the silo', Survive='whoever survives', Title='the title', Top='the top floor', Up='the way up', Worker='the works', Writer='the writer', Stage='everywhere')
o = ['# Every sound, life by life', '', 'LUFS as it leaves the game; a voice was -9 and will be -14. "Only to colour": when nobody speaks and nothing has been heard for 2.5 s. The rules are in Content/Data/mix.json, written by Tools/sound/table.py.', '']
for f in sorted((G / 'Source/FiveFortyOne').glob('FF*.cpp')):
    if f.stem in ('FFMix',): continue
    s = f.read_text('utf8'); got = {}
    for k, v in re.findall(r'\bLoop\(TEXT\("([a-z_]+)"\), ([\d.]+)f?\)', s): got.setdefault(('loop', k), []).append(float(v))
    for k in re.findall(r'\bMusic\(TEXT\("([a-z]+)"\)\)', s): got.setdefault(('music', k), []).append(.62)
    for k, v in re.findall(r'\bSfx\(TEXT\("([a-z_]+?)\d*"\)(?:, ([\d.]+)f?)?', s): got.setdefault(('sfx', k), []).append(float(v or 1))
    if not got: continue
    o += [f'## {NAME.get(f.stem[2:], f.stem[2:])} ({f.name})', '', '| sound | asked | was | will be |', '|---|---|---|---|']; order = {'loop': 0, 'music': 1, 'sfx': 2}
    for (kind, k), v in sorted(got.items(), key=lambda q: (order[q[0][0]], q[0][1])):
        a = f'{min(v):g}' + (f' to {max(v):g}' if max(v) > min(v) else '') + (f', {len(v)}x' if len(v) > 1 else ''); n = {'loop': 'loop_' + k, 'music': 'music_' + k}.get(kind, k); was = lu(n, max(v)); was = '?' if was is None else f'{was:.0f}'
        if kind == 'loop':
            if k in M['beds']: w = f"{lu(n, M['beds'][k]):.0f}, the only bed, all the time"
            elif k in M['far']: q = M['far'][k]; w = f'cut; one gun far off every {q[2]} to {q[3]} s, {lu(q[0], q[1]):.0f}'
            else: q = M['moments'].get(k, [0, 0]); w = f'{lu(n, q[0]):.0f} for {q[1]} s when it begins, then nothing' if q[0] else 'cut'
            was += ', all the time'
        elif kind == 'music': q = M['music'].get(k, [0, 0]); w = f'{lu(n, q[0]):.0f} for {q[1]} s, then nothing' if q[0] else 'cut'; was += ', all the time'
        elif k.startswith(('step_', 'boots_', 'bare')): was, w = 'off already', 'off'
        else:
            R = M['sounds'].get(k) or M['sounds']['*']; T = []
            for x in sorted(set(v), reverse=True): r = next((r for r in R if x >= r[0]), R[-1]); T.append((r, x))
            w = '; '.join(('cut' if not r[3] else f"{lu(k, x * r[1]) or 0:.0f}" + (f', at most every {r[2]:g} s' if r[2] >= 1 else '') + (', only to colour' if r[3] == 1 else '')) + (f' (from {r[0]:g} on)' if len({id(t[0]) for t in T}) > 1 and r[0] else '') for i, (r, x) in enumerate(T) if i == 0 or T[i - 1][0] is not r)
        o.append(f'| {kind + " " if kind != "sfx" else ""}{k} | {a} | {was} | {w} |')
    o.append('')
Path(sys.argv[1]).write_text('\n'.join(o)); print(len(o), 'rows'); print('\n'.join(o[4:30]))
