from solve import *
F=np.load(B+'done.npz'); P,R=F['P'],F['R']; u=lambda n:n.replace(' ','-'); root=json.load(open(B+'ref.json'))['bones']; print([k for k in root if k not in [u(n) for n in NAMES]][:5], root.get('Skel'))
fr=[]
for k in range(len(P)):
    o=[]
    for i,n in enumerate(NAMES):
        if UP[i]<0: p,r=P[k,i],R[k,i]
        else: r0=R[k,UP[i]]; p,r=r0.T@(P[k,i]-P[k,UP[i]]),r0.T@R[k,i]
        o.append([round(float(v),6) for v in np.r_[p,mq(r)]])
    fr.append(o)
json.dump(dict(bones=[u(n) for n in NAMES],frames=fr,world={str(k):{u(n):P[k,IX[n]].round(4).tolist() for n in ('Bip01 R Hand','Bip01 R Finger12','Bip01 Head','Bip01 L Finger22')} for k in (0,45,60,100,149)}),open(B+'chess.json','w'))
