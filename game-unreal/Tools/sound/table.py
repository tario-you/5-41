"""table.py : writes Content/Data/mix.json, the one place where it says how loud everything in the game is and how often it may be heard. FFMix.cpp plays by it; mix.py tries it out on the tape of a run without a sound.
Loudness is LUFS as it leaves the game (a voice: about -14). A row is [from this asked volume on, times what was asked, seconds before the same thing may come again, rank].
Rank 0 never; 1 only colours the place: when nobody speaks and nothing has been heard for a while; 2 means something, but gives way when two are sounding; 3 always (his own doing, or the story)."""
import collections, json, re; from pathlib import Path
G = Path(__file__).resolve().parents[2]; H = json.loads((G / 'Tools/sound/heard.json').read_text()); by = collections.defaultdict(list); [by[k if k.startswith(('loop', 'music', 'piano')) else re.sub(r'\d$', '', k)].append(v) for k, v in H.items()]
L = {k: sum(v[0] for v in r) / len(r) for k, r in by.items()}; S = {k: round(sum(v[2] for v in r) / len(r), 2) for k, r in by.items() if not k.startswith(('loop', 'music', 'piano'))}; at = lambda k, t: round(10 ** ((t - L[k]) / 20), 4)
LAND = -28
LIVES = sorted({re.sub(r'\d+$', '', p.stem) for p in (G / 'Art/sound').glob('*.wav') if re.match(r'(l\d|tune_l\d|bell_l\d)_', p.stem) or p.stem == 'clue'})   # the thread of the seven lives (movie/short/sound/loose.py): all of them made as loud as each other, so what the scene asks for is what is heard
# how much of what the scene asks for, so that each comes out as loud as in the movie (weighed on 12-29, 9:54 PM: the movie's own piece against the file, at the volume the life asks for). Before, the gun and the shot were 9 and 8 dB under it, the pipes 11, the march 8; the works going dead and the lamp over the yard 20 and 14 over
FILM = dict(l2_ears=.45, l2_goes_over=.59, l2_gun=2.84, l2_lanyard=.59, l2_shell_home=1.67, l2_shell_lifted=.45, l2_the_answer=1.26, l3_chair=.71, l3_shot=2.43, bell_l3_one=1.4, bell_l3_two=1.25, bell_l3_same=.68, l4_clock_over_the_works=.63, l4_lamp_over_the_yard=.2, l4_points=1.43, l4_two_trains=.52, l4_works_dead=.1, tune_l4_her_window=1.18,
    l5_clock_=1.6, l5_clock_tick=1.9, l5_table_turned=.59, l5_the_room=.23, tune_l5_march=2.38, tune_l5_march_back=2.52, tune_l5_roll=1.42, tune_l5_held=1.14, l6_card_out=.57, l6_letters=.72, l6_stamp_=1.57, l6_tube_takes_it=1.25, l6_up_the_pipes=2.22, tune_l6_pipes=3.69, tune_l6_=2.1, tune_l6_tube_=1.8, tune_l2_=2.1, tune_l3_=1.78, tune_l4_=1.4)
M = dict(voice=1.5, rest=2.5, most=2,
    # the tone of a room, under everything and never hushed: as loud as STILL in Tools/port/mix.py, -50 dB rms in the film, which is 2.5 dB up on the game; loop_room itself is at -44.67
    still=round(10 ** ((-50 - 2.5 + 44.67) / 20), 4),
    # one of them at a time, for as long as the place lasts: that there is air in it, no more
    beds={k: at('loop_' + k, t) for k, t in dict(room=-45, wind=-45, hum=-45, rain=-43, sea=-43, train=-43, fire=-43).items()}
    # chapter 1 of the book (book.py): the trench that may not laugh, the fists behind the iron; the organ and the cart where they stay
    | {'murmur_low': .4467, 'fists': .4467, 'organ': .3162, 'cart': .3981, 'tap': .5, 'days': 1.}   # days: as in the movie's s07 (it came out 7 dB under it, 12-29, 9:40 PM)
    # the seven lives: what runs on for as long as a hand is at work
    | {'l3_wire': .6, 'l3_river': .9, 'l4_belt': 1., 'l4_belt_gates': 1., 'l4_belt_bare': 1., 'l5_march': .4, 'l6_stamps': .4, 'l6_kettle': .5, 'l7_hall': .9, 'kettle': .5},
    # not beds: heard once when they begin (how loud, for how many seconds), and then only known of
    moments={'machines': [at('loop_machines', -36), 5], 'murmur': [at('loop_murmur', -36), 4], 'men': [0, 0], 'feet': [0, 0]},
    # no roar on the horizon: one gun a long way off (which sound, how loud, from how many to how many seconds apart)
    far={'guns': ['boom_far', at('boom_far', -34), 6, 11]},
    # the eight old tunes are out (Tario, 12-29: terrible). What sounds now belongs to somebody in the book and is called by name, as a sound; a scene without a theme of its own is silent. The names stay, at nothing, because the country's beds go by which was asked for
    music={k: [0, 0] for k in ('ash', 'warm', 'grand', 'rich', 'charge', 'sly', 'dread', 'chess')},
    # a place where nobody speaks has something under it all the time (12-28, 10:35 PM: the country came out at -36 between lives at -15). Beds: how loud, while which music is asked for, and 1 by day, -1 after dark, 0 always. Music: how loud, for how many seconds, and after how many it comes again
    places={'Land': {'beds': {'land': [at('loop_land', LAND), 'warm', 0], 'sea': [at('loop_sea', LAND), 'dread', 0], 'birds': [at('loop_birds', LAND - 3), 'warm', 1], 'crickets': [at('loop_crickets', LAND - 6), 'warm', -1], 'wind': [at('loop_wind', LAND), 'ash', 0]},
        'music': {}},
        # the restaurant: the other guests are heard under the whole dinner, 24 dB below the clock (at -43 the music covered them), and not at all in the game of silence, when the music is gone too (they were heard for four seconds of it: film, 12-29)
        'Date': {'beds': {'murmur': [at('loop_murmur', -36), 'warm', 0]}, 'music': {}}},
    sounds={
        '*': [[0, .7, .4, 2]],
        # the battle
        'gun': [[0, .7, .1, 3]], 'shot': [[.9, .6, 0, 3], [0, .5, 2.5, 1]], 'shot_far': [[.9, .6, 1, 2], [0, .5, 5, 1]], 'snap': [[.5, .7, 3, 2], [0, 0, 0, 0]], 'incoming': [[0, 1, 3, 2]], 'boom': [[1.25, .8, 0, 3], [0, .8, 1, 3]], 'boom_far': [[0, .3, 6, 1]],
        'squelch': [[1, 1, 3, 2], [0, 0, 0, 0]], 'slosh': [[.5, .8, 2, 2], [0, 0, 0, 0]], 'gasp': [[.7, .6, 5, 2], [0, .6, 9, 1]], 'pant': [[0, 0, 0, 0]], 'heart': [[0, 0, 0, 0]], 'bolt': [[.3, .5, .25, 3], [0, 0, 0, 0]], 'dry': [[0, 1, 4, 3]], 'grab': [[0, 1, .3, 3]], 'jam': [[0, .7, .5, 3]],
        'shove': [[.9, .9, 1, 2], [0, 0, 0, 0]], 'thud': [[.8, .8, .5, 2], [0, .8, 2, 2]], 'whoosh': [[0, .35, .6, 2]], 'whistle': [[.6, .5, 3, 3], [0, 0, 0, 0]], 'roar': [[0, .35, 9, 2]], 'clod': [[0, .5, 4, 1]],
        # the book: each of these is the story, and always heard. Cards of the chess: card_hs_a to _r, card_et_a to _q, and the draw
        **{k: [[0, 1, 1, 3]] for k in ('bell_far', 'bell_yard', 'bell_hill', 'bell_window')}, **{k: [[0, 1, 5, 3]] for k in ('organ_passes', 'clocks_ours', 'hum_two_bars', 'hum_whole', 'card_draw')}, **{f'card_{w}_{c}': [[0, 1, 1, 3]] for w, n in (('hs', 18), ('et', 17)) for c in 'abcdefghijklmnopqr'[:n]},
        'shell_tear': [[0, .9, 5, 3]], 'gate_shut': [[0, .8, 1, 3]], 'gate_bar': [[0, .8, 1, 3]], 'thud_through_canvas': [[0, .8, 5, 3]], 'bird': [[0, .8, 1, 3]],
        # the ward and Maud's kitchen: small things close by. The nib is under everything she says
        'nib': [[0, .9, 0, 2]], 'drip': [[0, .9, 1, 2]], 'strap': [[0, 1, .5, 3]], 'kettle': [[0, 1, 20, 3]], 'screw': [[0, .9, .3, 3]], 'lid_off': [[0, 1, 1, 3]], 'snip': [[0, 1, .1, 3]], 'thread': [[0, 1, .1, 3]], 'tram_by': [[0, 1, 5, 3]],
        # the chess by post: a wooden man set back into the board
        'peg': [[.6, 3.1, 0, 2], [.35, 4.5, 0, 2], [0, 1.5, 0, 2]],   # set down -25, a taken one laid by -28, lifted -40: as in the movie (they came out 10 dB under it, 12-29, 9:40 PM)
        # his own hands
        **{f'zip_{c}': [[0, 1, 0, 3]] for c in 'abcd'}, 'flap': [[0, .8, 1, 2]], 'sheet': [[0, .4, .8, 2]], 'click': [[0, 1, .1, 3]], 'flick': [[0, 1, .2, 3]], 'key': [[0, .8, .1, 2]], 'paper': [[.5, .8, .8, 2], [0, .6, 4, 1]], 'wring': [[0, .7, 2.5, 2]], 'saw': [[0, .7, .4, 3]], 'stamp': [[0, 1.6, .3, 3]], 'coin': [[0, .5, .5, 2]],
        # clocks: near by, or when it is the point; otherwise one is not listened to all night
        'tick': [[.9, 1, 0, 2], [0, .8, 4, 1]], 'tock': [[.9, 1, 0, 2], [0, .8, 4, 1]],
        # things with a bell, a horn or a crowd in them are made loud; they say what they say at half of it
        'bell': [[.75, .32, .6, 2], [0, .4, 2, 2]], 'ring': [[0, .4, 3, 2]], 'phone': [[0, .4, 3, 2]], 'siren': [[0, .3, 8, 2]], 'horn': [[0, .35, 5, 2]], 'dive': [[.5, .4, 6, 3], [0, .4, 6, 1]], 'sea': [[0, .35, 6, 2]], 'clap': [[0, .7, 6, 2]], 'clang': [[0, .45, .8, 2]], 'wood': [[0, .5, .5, 2]], 'glass': [[0, .45, .8, 2]], 'crack': [[0, .8, .4, 2]], 'knock': [[0, .6, 1, 3]],
        'ding': [[0, .45, .4, 2]], 'right': [[0, .6, .3, 2]], 'wrong': [[0, .7, .3, 2]], 'hiss': [[0, .5, 3, 2]], 'shred': [[0, .6, 1, 2]], 'squeak': [[0, .6, 4, 1]], 'cymbal': [[0, .6, .3, 3]], 'tri': [[0, .6, .3, 3]], 'snare': [[0, 1, 0, 3]], 'piano': [[0, .5, 0, 3]], 'anthem': [[0, .5, 0, 3]],
        # the seven lives: his own hands and the story, always heard, and the notes of the tune as quickly as he makes them
        **{k: [[0, FILM.get(k, 1), 0 if k.startswith(('tune_', 'bell_')) else .1, 3]] for k in LIVES}},
    heard={**S, 'gun': .12, 'piano': 1.2, **{k: 1 for k in ('organ_passes', 'clocks_ours', 'bell_far', 'bell_yard', 'bell_hill', 'bell_window', 'thud_through_canvas', 'kettle', 'tram_by')}, 'nib': .1, 'hum_two_bars': 9, 'hum_whole': 54, 'card_draw': 56})
assert not set(FILM) - set(LIVES), set(FILM) - set(LIVES)
if __name__ == '__main__':
    (G / 'Content/Data/mix.json').write_text(json.dumps(M, indent=1) if False else '{\n' + ',\n'.join(f' "{k}": ' + (json.dumps(v) if not isinstance(v, dict) or k == 'places' else '{\n' + ',\n'.join(f'  "{a}": {json.dumps(b)}' for a, b in v.items()) + '\n }') for k, v in M.items()) + '\n}\n'); print(len(M['sounds']), 'sounds,', len(M['beds']), 'beds')
