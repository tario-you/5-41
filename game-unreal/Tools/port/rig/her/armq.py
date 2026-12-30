import numpy as np,sys; sys.path.insert(0,'/tmp/541/541u/faces/her'); from body import *; from dent import PCS, BT
Z=np.load('/tmp/541/541u/faces/her/turns.npz'); a,b,s=[Z['P'][:,IX['Bip01 R '+n]] for n in ('Forearm','Hand','UpperArm')]; out=[]
for at,pr in PCS:
    if min(np.hypot(*(at-x)) for x in ((7.5,63.5),(-17.5,43.5)))<.1: continue
    H=pr[-1,1]; w=(9,0)
    for k in range(len(a)):
        for A,E in ((a[k],b[k]),(s[k],a[k])):
            t=np.linspace(0,1,50)[:,None]; p=A*(1-t)+E*t; h=p[:,2]-BT; d=np.hypot(np.linalg.norm(p[:,:2]-at,axis=1),np.maximum(h-H,0)).min()
            if d<w[0]: w=(round(float(d),1),k)
    out.append((w,at.tolist(),round(float(H),1)))
print('arm axis to a piece, cm, at picture',sorted(out,key=lambda x:x[0][0])[:4]); k=54; print('54: shoulder',s[k].round(1),'elbow',a[k].round(1),'hand',b[k].round(1))
