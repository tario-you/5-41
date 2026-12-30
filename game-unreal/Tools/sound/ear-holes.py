# holes.py NAME... : how often the engine did not deliver, per recording: runs of exact zeros with sound on both sides (as gap.py counts), without those where the Mac had made the whole game wait (NAME.f32.held)
import sys,os,numpy as np
X='/tmp/541/541u/sound/game/'
for n in sys.argv[1:]:
    a=np.fromfile(X+n+'.f32','f4'); a=np.abs(a[:len(a)//2*2].reshape(-1,2)).max(1); z=a<2e-6; d=np.flatnonzero(np.diff(np.r_[0,z.astype(int),0])); H=[tuple(float(v) for v in l.split()) for l in open(X+n+'.f32.held')] if os.path.exists(X+n+'.f32.held') else []
    ours=[]; theirs=[]
    for s,e in zip(d[::2],d[1::2]):
        L,R=a[max(0,s-2400):s],a[e:e+2400]
        if 48<=e-s<=48000 and len(L) and len(R) and L.max()>3e-4 and R.max()>3e-4: (theirs if any(s-4096<=h[0]<=e+4096 for h in H) else ours).append((s/48000,(e-s)/48))
    T=len(a)/48000; print(f'{n}: {T:.0f} s; the engine did not deliver {len(ours)} times, {sum(o[1] for o in ours):.0f} ms, longest {max([o[1] for o in ours],default=0):.0f} ms ({len(ours)/T*60:.1f} a minute); beside a standstill of the whole game {len(theirs)} times; the game was held {len(H)} times, {sum(h[1] for h in H):.2f} s')
