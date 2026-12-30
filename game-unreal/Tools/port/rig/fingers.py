from scene import *
from grip import seg, RAD
F=np.load(B+'done.npz'); P,R,pawn=F['P'],F['R'],F['pawn']; N=len(P); out={}
for S in 'RL':
    J=[np.stack([P[:,IX[f'Bip01 {S} Finger{f}{e}']] for e in ('','1','2')]+[P[:,IX[f'Bip01 {S} Finger{f}2']]+np.einsum('nij,j->ni',R[:,IX[f'Bip01 {S} Finger{f}2']]@RF.R[IX[f'Bip01 {S} Finger{f}2']].T,(TIP[f]-J0[f][2])*(1 if S=='R' else np.array([-1,1,1])))],1) for f in range(5)]
    for a,b in ((1,2),(2,3),(3,4),(0,1),(0,2)):
        w=min((round(float((seg(J[a][:,i],J[a][:,i+1],J[b][:,j],J[b][:,j+1])-RAD[a]*.92-RAD[b]*.92).min()),2),int((seg(J[a][:,i],J[a][:,i+1],J[b][:,j],J[b][:,j+1])-RAD[a]*.92-RAD[b]*.92).argmin())) for i in (1,2) for j in (1,2)); out[S+str(a)+str(b)]=w
print('room between fingers, cm (least, picture):',out)
h=P[:,hR]; v=np.linalg.norm(np.diff(h,axis=0),axis=1); c=np.convolve(v,np.ones(30),'valid'); print('fastest second starts at picture',int(c.argmax()),'way',round(float(c.max()),1),'cm'); print('hand speed by picture',v.round(1).tolist()[10:125])
