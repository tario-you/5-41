# touch.py look|turns : do her sleeves and hands touch pieces they are not holding? Depth inside each piece (cm, minus is inside), picture by picture
import numpy as np, sys; from body import *; import pieces as pc; from dent import dent; LAID=len(sys.argv)>2; SK=((7.5,63.5),(-17.5,43.5)) if sys.argv[1]=='turns' else ((-2.5,53.5),); MO=[]
Z=np.load(sys.argv[1]+'.npz'); r=ref(); P,R=Z['P'],Z['R']; own=np.array([NAMES[i] for i in JJ[np.arange(len(JJ)),KK.argmax(1)]]); arm=np.array([any(x in o for x in ('Forearm','Hand','Finger','UpperArm')) for o in own]); BT=80.4; out={}
for L_ in (pc.WHITE,pc.BLACK):
    for n,pr,at in L_:
        at=np.array([-at[0],112-at[1]],float); pr=np.array(pr); o=np.argsort(pr[:,1],kind='stable'); zz,rr=pr[o,1],pr[o,0]; w=(9,0,0)
        for k in range(0,len(P),2):
            if k==0 or k%2==0:
                v=CACHE[k] if (globals().setdefault('CACHE',{})).get(k) is not None else CACHE.setdefault(k,(lambda q: (MO.append(q[1]), q[0])[1])(dent(skin(P[k],R[k],r),own,P[k],IX,SK) if LAID else (skin(P[k],R[k],r),0))[arm])
                h=v[:,2]-BT; m=(h>0)&(h<zz.max()+.5); 
                if not m.any(): continue
                d=np.linalg.norm(v[m,:2]-at,axis=1)-np.interp(h[m],zz,rr); i=d.argmin()
                if d[i]<w[0]: w=(round(float(d[i]),2),k,own[arm][m][i],round(float(h[m][i]),1))
        out[(n,tuple(at.tolist()))]=w
for q,w in sorted(out.items(),key=lambda z:z[1][0])[:9]: print(q,w)
print('deepest dent, cm',max(MO))
