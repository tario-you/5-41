# steps.py NAME... : the way of a sound from the hand to the device, in ms, from the engine's own log (hear.sh with STEPS=): the game asks (the tape, tied to the clock by the nearest line written in the same breath, "no sound X"), the engine takes it up, its beginning is read, it is in the mix; the mix has at most two buffers (43 ms) in hand before the device
import re,sys,datetime,statistics as st
X='/tmp/541/541u/sound/game/'; ts=lambda s:datetime.datetime.strptime(s,'%Y.%m.%d-%H.%M.%S:%f').timestamp()*1e3; Every=[]
for n in sys.argv[1:]:
    L=open(X+n+'.txt',errors='replace').read().splitlines(); M={}; A={}; got=[]
    for l in L:
        m=re.match(r'\[([\d.:-]+)\]\[ *\d+\]LogTemp: Warning: 541\| no sound (\S+)',l)
        if m: M.setdefault(m[2],[]).append(ts(m[1])); continue
        m=re.match(r'\[([\d.:-]+)\]\[ *\d+\]LogAudioTiming: Verbose: (.*?)(?:Name|Wave)=([\w]+)',l)
        if not m or 'PostLoad' in l: continue
        t,w,k=ts(m[1]),m[2],m[3]
        if 'PrepareForInitialization' in w: A[k]=[t]
        elif 'FMixerSource::Init' in w and k in A and len(A[k])==1: A[k].append(t)
        elif 'ComputeSourceBuffer' in w and k in A and len(A[k])==2: got.append((k,A[k][0],A[k][1],t)); del A[k]
    T=[l.rstrip('\n').split('\t') for l in open(X+n+'/sound.txt') if l.count('\t')>=3]; tie=[]
    for k,v in M.items():
        c=[float(l[0]) for l in T if l[1]=='?sfx' and l[2]==k]
        if len(c)==len(v): tie+=[(a*1e3,b) for a,b in zip(c,v)]
    print(n)
    if not tie:   # every sound is in the game: nothing ties the clocks, so only the engine's own part, from taking it up (a frame after the hand at most) to the device
        for k,x,y,z in got: Every.append(z-x+43); print(f'   {k:20} read {y-x:4.0f}, in the mix {z-x:4.0f}, at the device by {z-x+43:4.0f} after it was taken up')
        continue
    for l in T:
        if l[1]!='sfx': continue
        g=next((g for g in got if g[0]==l[2]),None)
        if not g: continue
        got.remove(g); a=float(l[0])*1e3; c,b=min(tie,key=lambda q:abs(q[0]-a)); ask=b+a-c; mix=g[3]-ask; near=abs(a-c)<200; near and Every.append(mix+43); print(f'   {l[2]:20} (line {abs(a-c)/1e3:.1f} s away) taken up {g[1]-ask:4.0f}, read {g[2]-ask:4.0f}, in the mix {mix:4.0f}, at the device by {mix+43:4.0f}')
if Every: print(f'{len(Every)} sounds (those whose line is within .2 s, or that have none): median {st.median(Every):.0f}, from {min(Every):.0f} to {max(Every):.0f} ms')
