# where the picture slides up or down at once and comes back within 5 frames: python slide.py THUMBS...
import sys, pathlib, numpy as np
H,Wd=36,64
def shift(a,b):                      # by how many rows b is moved against a (+: picture moved down = he looked up), and how well that explains it
    z=np.abs(a-b).mean(); best=(z,0)
    for s in range(1,25):
        for g in (s,-s):
            r=np.abs((a[:H-g]-b[g:]) if g>0 else (a[-g:]-b[:H+g])).mean()
            if r<best[0]: best=(r,g)
    return best[1],best[0],z
def run(f):
    a=np.fromfile(f,np.uint8).reshape(-1,H,Wd).astype(np.float32); n=len(a); d=np.abs(a[1:]-a[:-1]).mean((1,2)); out=[]; i=2
    while i<n-6:
        if d[i-1]>5 and d[i-2]<d[i-1]*.3:
            S=[shift(a[i-1],a[i+k]) for k in range(5)]; good=[(k,s) for k,(s,r,z) in enumerate(S) if abs(s)>=2 and r<z*.62]
            a0,b0,c0=(S[k][0]*(1 if S[0][0]>0 else -1) for k in range(3)); known=a0>=3 and 1<=b0 and .2*a0-1<=b0<=.6*a0+1 and 0<=c0<=b0 and abs(S[4][0])<=2      # the fault's own run, a third of the one before each time: it counts even where a blurred picture fits badly (28-Office, 175.93 s)
            if good or known:
                k0,s0=(0,S[0][0]) if known else max(good,key=lambda q:abs(q[1])); later=[S[k] for k in range(k0+1,5)]; end=min((abs(s) if r<z*.8 or s==0 else 99) for s,r,z in later) if later else 99
                if end<=abs(s0)*.6 and np.abs(a[i+4]-a[i-1]).mean()<d[i-1]*.85: out.append((abs(s0),i,s0,[s for s,_,_ in S])); i+=5; continue
        i+=1
    return out,n
if __name__=='__main__':
    for f in sys.argv[1:]:
        o,n=run(f); print(pathlib.Path(f).stem, f'{n/30:.0f}s', len(o), '; '.join(f'{i/30:.2f}s {S}' for _,i,s,S in sorted(o,reverse=True)[:14]), flush=True)
