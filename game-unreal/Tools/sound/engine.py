# engine.py TAPE OUT.wav FROM TO [voice|rest] : the engine's own mix of a stretch of play, written to a file. Unreal opens with -DeterministicAudio, a sound device that has no speaker behind it: nothing is ever heard.
# Start it only with Tools/sound/engine.sh. With no TAPE it plays nothing and says which device it was given.
import unreal, sys, os, re, random
log = lambda *a: unreal.log('541| ' + ' '.join(map(str, a))); A = sys.argv[1:]; K = unreal.EditorPythonScripting; W = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world(); GS, E = unreal.GameplayStatics, unreal.EditorAssetLibrary; MIX = next(getattr(unreal, n) for n in dir(unreal) if n.startswith('AudioMixer') and hasattr(getattr(unreal, n), 'start_recording_output'))
if len(A) < 4: log('dry run: nothing played')
else:
    T, OUT, T0, T1 = A[0], os.path.abspath(A[1]), float(A[2]), float(A[3]); ONLY = A[4] if len(A) > 4 else ''; random.seed(5); have = {p.rsplit('/', 1)[1].split('.')[0] for p in E.list_assets('/Game/Sound', True)}; last = {}
    def which(k):   # as AFFStage::Sound does; and never one twice running, as it should
        if k.startswith('V_'): return '/Game/Sound/Voice/' + k if k in have else None
        if k in have and not re.fullmatch(r'.*?\d', k): return '/Game/Sound/' + k
        b = re.sub(r'\d$', '', k); n = 0
        while f'{b}{n + 1}' in have: n += 1
        if not n: return '/Game/Sound/' + b if b in have else None
        i = random.randint(1, n - 1 if n > 1 and b in last else n); i += b in last and n > 1 and i >= last[b]; last[b] = i; return f'/Game/Sound/{b}{i}'
    L = [l.rstrip('\n').split('\t') for l in open(T)]; ev = sorted(((float(p[0]), p[1], p[2], *map(float, p[3:6])) for p in L if float(p[0]) <= T1), key=lambda e: e[0]); S = {}
    def load(k): k in S or S.__setitem__(k, E.load_asset(k)); return S[k]
    early = [e for e in ev if e[0] < T0]; ev = [e for e in ev if e[0] >= T0]; on = {}
    for e in early:   # what was already going when the stretch begins
        if e[1] == 'loop': on[e[2]] = e
        elif e[1] == 'hush': on = {k: v for k, v in on.items() if e[2] not in (k, '*')} if e[2] else on
        elif e[1] == 'music': on.pop('music', None); e[2] and on.__setitem__('music', (e[0], 'music', e[2], .62, 0, 1))
    ev = [(T0, *v[1:]) for v in on.values()] + ev; ev = [(e, which(e[2]) if e[1] in ('sfx', 'loop', 'music') and e[2] else None) for e in ev]; [load(p) for _, p in ev if p]; log('to play', len(ev), 'of them missing', sorted({e[2] for e, p in ev if not p and e[1] == 'sfx'}))
    near = unreal.new_object(unreal.SoundAttenuation); at = near.get_editor_property('attenuation'); at.set_editor_property('attenuate', False); at.set_editor_property('spatialize', True); near.set_editor_property('attenuation', at)
    st = dict(t=T0 - .5, i=0, n=0, done=False, band=None); loops, said = {}, {}
    def play(e, p):
        t, kind, k, v, pan, pit = e; s = load(p) if p else None
        if ONLY and kind != "cut" and (ONLY == "voice") != k.startswith("V_"): return   # one side alone, to weigh them
        if kind == 'sfx' and s:
            st['n'] += 1; q = pit * (1 if k.startswith(('bell', 'organ', 'clocks', 'card_', 'hum_')) else random.uniform(.97, 1.03))
            if k.startswith('V_'): said[k] = GS.spawn_sound2d(W, s, v)
            elif abs(pan) < .03: GS.play_sound2d(W, s, v, q)
            else: P = max(-1, min(1, pan)); GS.play_sound_at_location(W, s, unreal.Vector((1 - P * P) ** .5 * 200, P * 200, 0), unreal.Rotator(), v, q, 0, near)
        elif kind == 'cut' and said.get(k): said.pop(k).fade_out(.05, 0)
        elif kind == 'loop' and s:
            if k in loops: loops[k].adjust_volume(.7, v)
            else: c = GS.create_sound2d(W, s, 1, 1, 0, None, False, False); c.fade_in(.8, v, random.random() * 5); loops[k] = c
        elif kind == 'hush': [loops.pop(q).fade_out(.7, 0) for q in list(loops) if not k or k in (q, '*')]
        elif kind == 'music':
            st['band'] and st['band'].fade_out(1.6, 0); st['band'] = None
            if s: c = GS.create_sound2d(W, s, 1, 1, 0, None, False, False); c.fade_in(.8, .62); st['band'] = c
    def tick(dt):
        if st['done']: return
        if st['i'] == 0 and st['t'] == T0 - .5: MIX.start_recording_output(W, T1 - T0 + 2); log('the clock ticks by', round(dt, 4))
        st['t'] += 1 / 30
        while st['i'] < len(ev) and ev[st['i']][0][0] <= st['t']: play(*ev[st['i']]); st['i'] += 1
        if st['t'] > T1: st['done'] = True; unreal.unregister_slate_post_tick_callback(h); K.set_keep_python_script_alive(False); MIX.stop_recording_output(W, unreal.AudioRecordingExportType.WAV_FILE, os.path.basename(OUT)[:-4], ''); log('played', st['n'], 'sounds in', round(T1 - T0, 1), 'seconds')
    K.set_keep_python_script_alive(True); h = unreal.register_slate_post_tick_callback(tick)
