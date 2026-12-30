# check.py : is it one movement of one body? steps between pictures, joints against a person's, nothing inside anything
from scene import *
import sys
from scipy.spatial import cKDTree
F=np.load(B+(sys.argv[1] if len(sys.argv)>1 else 'done.npz')); P,R,pawn=F['P'],F['R'],F['pawn']; N=len(P); V=np.stack([skin(a,b,RF) for a,b in zip(P,R)])
def ang(A,B_): return np.degrees(np.arccos(np.clip((np.einsum('nij,nij->n',A,B_)-1)/2,-1,1)))
print('fastest joint, cm a picture:',end=' ')
for n in ('Bip01 R Hand','Bip01 R Forearm','Bip01 R UpperArm','Bip01 Head','Bip01 Spine2','Bip01 L Hand','Bip01 L Forearm'): d=np.linalg.norm(np.diff(P[:,IX[n]],axis=0),axis=1); a=np.linalg.norm(np.diff(P[:,IX[n]],2,axis=0),axis=1); print(n[6:],round(float(d.max()),2),'@',int(d.argmax()),'change',round(float(a.max()),2),'@',int(a.argmax()),end='; ')
print(); w=[]; 
for i,n in enumerate(NAMES):
    u=UP[i]
    if u<0: continue
    L=np.einsum('nji,njk->nik',R[:,u],R[:,i]); s=ang(L[1:],L[:-1]); w.append((round(float(s.max()),1),n[6:],int(s.argmax())))
print('fastest turning, degrees a picture:',sorted(w,reverse=True)[:8])
b=np.array([[bent(P[k],R[k],S) for S in 'RL'] for k in range(N)]); print('wrist bent against the forearm, most:',b.max(0).round(1),'at',b.argmax(0))
E_=[P[:,IX[f'Bip01 {S} Forearm']] for S in 'RL']; print('elbows x', [(e[:,0].min().round(1),e[:,0].max().round(1)) for e in E_],'z',[(e[:,2].min().round(1),e[:,2].max().round(1)) for e in E_])
A=[angles(R[k]) for k in range(N)]; print('finger joints least..most',{f:[(min(a[f][j] for a in A),max(a[f][j] for a in A)) for j in range(3)] for f in range(5)})
# fingers and hand against the piece: every skin point and points between
hm=SK['handR']; tri=T[np.isin(T,np.nonzero(hm)[0]).all(1)]; W=np.array([[1,0,0],[0,1,0],[0,0,1],[.5,.5,0],[.5,0,.5],[0,.5,.5],[1/3]*3,[.6,.2,.2],[.2,.6,.2],[.2,.2,.6]]); deep=np.zeros(N); tb=np.zeros((N,4)); 
def inside(pts,k): f=pawn[k]; M=f[3:].reshape(3,3); q=(pts-f[:3])@M; near=(np.linalg.norm(q[:,:2],axis=1)<3)&(q[:,2]>-1)&(q[:,2]<6); return sdf(q[near],np.zeros(3))[0].min() if near.any() else 9
for k in range(N):
    v=V[k]; pts=np.einsum('wa,tad->twd',W,v[tri]).reshape(-1,3); deep[k]=inside(pts,k); on=(np.abs(pts[:,0])<22)&(pts[:,1]>BY)&(pts[:,1]<BY+44); 
    for j,(m) in enumerate(('handR','handL','foreR','foreL')): x=v[SK[m]]; bd=(np.abs(x[:,0])<22)&(x[:,1]>BY); h=np.where(bd,BT,TT); o=x[:,1]>19; tb[k,j]=(x[o,2]-h[o]).min() if o.any() else 9
print('hand into the piece, deepest mm',round(float(-deep.min()*10),2),'at',int(deep.argmin()),'| touching pictures',int((deep<.03).sum()),'first',int(np.argmax(deep<.03)),'last',int(N-1-np.argmax(deep[::-1]<.03))); print('over the wood, least cm: right hand, left hand, right sleeve, left sleeve',tb.min(0).round(2),'at',tb.argmin(0))
# arm and trunk: signed distance of arm points to the trunk's skin
nt=T[np.isin(T,np.nonzero(SK['trunk'])[0]).all(1)]
def pen(k,a,tris,rad=8):   # how deep points a are behind the nearest skin of tris
    v=V[k]; c=v[tris].mean(1); n=np.cross(v[tris[:,1]]-v[tris[:,0]],v[tris[:,2]]-v[tris[:,0]]); n/=np.maximum(np.linalg.norm(n,axis=1),1e-9)[:,None]; d,i=cKDTree(c).query(v[a]); s=((v[a]-c[i])*n[i]).sum(1); return s,d
cen=V[0][nt].mean(1); n0=np.cross(V[0][nt[:,1]]-V[0][nt[:,0]],V[0][nt[:,2]]-V[0][nt[:,0]]); sg=np.sign(((cen-cen.mean(0))*n0).sum(1).mean())
o=[]
for k in range(0,N,3):
    for nm,a in (('right forearm and hand',SK['foreR']|SK['handR']),('left forearm and hand',SK['foreL']|SK['handL'])): s,d=pen(k,np.nonzero(a)[0],nt); s=s*sg; o.append((round(float(np.where((d<9),s,9).min()),1),round(float(d.min()),1),nm,k))
print('arms off the trunk, cm (behind its skin below nought; nearest):',sorted(o)[:3], 'nearest',min(x[1] for x in o))
m=SK['handR']|SK['foreR']; worst=[]
for nm,pr,at in OTHERS:
    q=np.array(pr); z=V[:,m]-np.array([*at,BT]); r=np.linalg.norm(z[...,:2],axis=-1); in_=(z[...,2]>0)&(z[...,2]<q[-1,1]); rad=np.interp(z[...,2],q[1:,1],q[1:,0]); g=np.where(in_,r-rad,9); worst.append((round(float(g.min()),1),nm,at,int(g.min(1).argmin())))
print('right hand past the other pieces, nearest cm',sorted(worst)[:4]); rh,lh=SK['handR']|SK['foreR'],SK['handL']|SK['foreL']; print('right arm to left arm, nearest cm',min((round(float(cKDTree(V[k][lh]).query(V[k][rh])[0].min()),1),k) for k in range(0,N,3)))
