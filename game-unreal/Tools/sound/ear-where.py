# where.py NAME : each hole with its second of the clock, and what the game's log said around it
import sys,re,datetime,numpy as np
X='/tmp/541/541u/sound/game/'; n=sys.argv[1]; a=np.fromfile(X+n+'.f32','f4'); a=np.abs(a[:len(a)//2*2].reshape(-1,2)).max(1); z=a<2e-6; d=np.flatnonzero(np.diff(np.r_[0,z.astype(int),0])); W=np.array([[float(v) for v in l.split()] for l in open(X+n+'.f32.when') if len(l.split())==2]); f=lambda t:datetime.datetime.fromtimestamp(t,datetime.timezone.utc).strftime('%H.%M.%S.%f')[:-3]
H=[tuple(float(v) for v in l.split()) for l in open(X+n+'.f32.held')]
E=[(s,'hole %.0f ms'%((e-s)/48)) for s,e in zip(d[::2],d[1::2]) if 48<=e-s<=48000 and s>2400 and a[s-2400:s].max()>3e-4]+[(h[0],'HELD %.0f ms'%(h[1]*1e3)) for h in H]
for s,k in sorted(E): print(f'{s/48000:7.2f} s  {f(np.interp(s,W[:,0],W[:,1]))}  {k}')
