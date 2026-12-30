# checkher.py : what comes how close to what, over the whole shot
from look import *; from scipy.spatial import cKDTree; import grip as G_
from body import PAWN
Zl=np.load(B+'look.npz'); P,R,c,Rg=Zl['P'],Zl['R'],Zl['c'],Zl['Rg']; HR=part('R Hand','R Finger'); HL=part('L Hand','L Finger'); FC=part('Head') | np.isin(JJ[:,0],[i for i,n in enumerate(NAMES) if any(x in n for x in ('Eye','Mouth','Lip','Cheek','Jaw'))]); FR=part('R Forearm'); FL=part('L Forearm'); TR=part('Spine','Pelvis','Clavicle','Neck'); G_.PRO=np.array(PAWN,float); o={k:[] for k in ('hR-glasses','hL-glasses','face-glasses','hR-hL','hands-face','hR-pawn','arms-trunk','low','glasses-table','glasses-pawn')}
gv=np.concatenate([np.concatenate([lathe(BARREL,24)[0]@np.array([[1,0,0],[0,0,1],[0,1,0]]).T*1.+np.array([s*GAP,0,0]) for s in (-1,1)])])
fr=list(range(0,N,2))
for i in fr:
    v=skin(P[i],R[i],RF); q=(v-c[i])@Rg[i]; b=lambda m: min(bar(q[m])[0].min(),bar(q[m],1)[0].min()); o['hR-glasses'].append(b(HR)); o['hL-glasses'].append(b(HL)); o['face-glasses'].append(b(FC)); o['hR-hL'].append(cKDTree(v[HL]).query(v[HR])[0].min()); o['hands-face'].append(cKDTree(v[FC]).query(v[HR|HL])[0].min()); o['hR-pawn'].append(G_.sdf(v[HR],BSQ)[0].min()); o['arms-trunk'].append(cKDTree(v[TR&(V0[:,2]<138)]).query(v[FR|FL|HR|HL])[0].min()); m=(v[:,1]>19)&(HR|HL|FR|FL|part('UpperArm')); on=(np.abs(v[:,0])<22)&(v[:,1]>34.3); o['low'].append(min((v[m&~on][:,2]-TT).min(), (v[m&on][:,2]-BT).min() if (m&on).any() else 9)); g=gv@Rg[i].T+c[i]; o['glasses-table'].append((g[:,2]-BT).min()); o['glasses-pawn'].append(G_.sdf(g,BSQ)[0].min())
for k,v in o.items(): v=np.array(v); print('%-14s least %6.2f at %3d'%(k,v.min(),fr[int(v.argmin())]))
d=np.linalg.norm(np.diff(P[:,hR],axis=0),axis=1); print('jerk', np.abs(np.diff(P[:,hR],n=3,axis=0)).max().round(3), 'eyes move', np.linalg.norm(np.diff(P[:,EY[0]],axis=0),axis=1).max().round(2)); print('glasses to eyes at 120', np.linalg.norm(c[120]-eyemid(P[120])).round(2))
