import json,sys,numpy as np
S=json.load(open(sys.argv[1]))['shots']
def turns(v,th):
    n=0; lo=hi=v[0]; d=0
    for x in v:
        hi=max(hi,x); lo=min(lo,x)
        if d>=0 and hi-x>th: n+=1; d=-1; lo=x; hi=x
        elif d<=0 and x-lo>th: n+=d<0; d=1; hi=x; lo=x
    return n
first=1
for k,s in S.items():
    b=s.get('bear')
    if first: print({q:(type(v).__name__, (len(v) if hasattr(v,'__len__') else v)) for q,v in s.items()}); first=0
    if b is None: continue
    if isinstance(b,dict): b=b.get('a') or b.get('keys') or list(b.values())[0]
    a=np.array(b,float).reshape(-1,26); H=a[:,[12,13,14]]; n=len(a)/30; sp=np.linalg.norm(np.gradient(H,axis=0),axis=1)*30
    print(f"{k:4s} {n:4.1f}s turns round a second, yaw {turns(H[:,0],.5)/n:4.2f} nod {turns(H[:,1],.5)/n:4.2f} lean {turns(H[:,2],.5)/n:4.2f} | fastest {sp.max():5.1f} deg/s | below 1.5 deg/s {np.mean(sp<1.5)*100:3.0f}% of the time")
