# pack2.py : what a soldier carries on his back, with everything on it: the bag, its flap and pocket, two straps with buckles, two side pouches, a rolled blanket, a tin mug, a spade.
# In the browser's own space (metres, y up, he faces +z, so his back is towards -z). Gives points, normals, triangles, colour class (5 cloth, 3 leather, 4 painted steel, 6 bare iron) and surface coordinates
import numpy as np
def _grid(h,r,k,m): return np.unique(np.round(np.r_[np.linspace(-h,-h+r,k+1),np.linspace(-h+r,h-r,m+1),np.linspace(h-r,h,k+1)],6))
def rbox(c,h,r,k=2,m=4,bulge=0.,crease=0.,turn=None):
    c,h=np.array(c,float),np.array(h,float); r=min(r,h.min()*.999); PP,NN,II=[],[],[]; o=0
    for a in range(3):
        b,d=[q for q in range(3) if q!=a]; gb,gd=_grid(h[b],min(r,h[b]*.98),k,m),_grid(h[d],min(r,h[d]*.98),k,m); B,D=np.meshgrid(gb,gd,indexing='ij')
        for s in (-1,1):
            q=np.zeros(B.shape+(3,)); q[...,a]=s*h[a]; q[...,b]=B; q[...,d]=D; inn=np.clip(q,-(h-r),h-r); v=q-inn; L=np.linalg.norm(v,axis=-1,keepdims=True); n=v/np.maximum(L,1e-9); p=inn+n*r
            f=np.cos(np.pi/2*np.clip(B/h[b],-1,1))**.6*np.cos(np.pi/2*np.clip(D/h[d],-1,1))**.6; p=p+n*(bulge*f)[...,None]
            if crease: w=(np.sin(B*61+D*23+a)*np.sin(D*47-B*19+2*a)+.6*np.sin(B*131+D*97))*crease*f; p=p+n*w[...,None]
            i=np.arange(B.size).reshape(B.shape)+o; t=np.concatenate([np.stack([i[:-1,:-1],i[1:,:-1],i[1:,1:]],-1).reshape(-1,3),np.stack([i[:-1,:-1],i[1:,1:],i[:-1,1:]],-1).reshape(-1,3)]); P=p.reshape(-1,3); N=n.reshape(-1,3); u=t[0]-o; cr=np.cross(P[u[1]]-P[u[0]],P[u[2]]-P[u[0]])
            if (cr*N[u[0]]).sum()<0: t=t[:,::-1]
            PP.append(P); NN.append(N); II.append(t); o+=len(P)
    P,N,I=np.concatenate(PP),np.concatenate(NN),np.concatenate(II)
    if turn is not None: P,N=P@turn.T,N@turn.T
    return P+c,N,I
def tube(a,b,r,n=16,m=2,dome=.12,wave=0.):
    a,b=np.array(a,float),np.array(b,float); ax=(b-a); L=np.linalg.norm(ax); ax/=L; e=np.cross(ax,[0,1,0] if abs(ax[1])<.9 else [1,0,0]); e/=np.linalg.norm(e); f=np.cross(ax,e); th=np.linspace(0,2*np.pi,n,endpoint=False); ts=np.r_[0.,np.linspace(0,1,m+1),1.]; rs=np.r_[0.,np.ones(m+1),0.]; off=np.r_[-dome*r,np.zeros(m+1),dome*r]; P=[]; N=[]
    for j,(t,q,z) in enumerate(zip(ts,rs,off)):
        w=1+wave*(np.sin(3*th+t*9)+.7*np.sin(5*th-t*31)+.8*np.sin(t*44)); d=np.outer(np.cos(th),e)+np.outer(np.sin(th),f); P.append(a+ax*(t*L+z)+d*(r*q*w)[:,None]); N.append(np.repeat([(-ax if j==0 else ax)],n,0) if q==0 else d)
    # the two ends have an edge of their own, or the light runs round it
    P=[P[0],P[1]]+P[1:-1]+[P[-2],P[-1]]; N=[N[0],np.repeat([-ax],n,0)]+N[1:-1]+[np.repeat([ax],n,0),N[-1]]; P,N=np.concatenate(P),np.concatenate(N); R=len(P)//n; I=[]
    for j in range(R-1):
        i=j*n+np.arange(n); k=j*n+(np.arange(n)+1)%n; I+=[np.stack([i,k,k+n],-1),np.stack([i,k+n,i+n],-1)]
    I=np.concatenate(I); g=np.cross(P[I[:,1]]-P[I[:,0]],P[I[:,2]]-P[I[:,0]]); ok=np.linalg.norm(g,axis=1)>1e-12; I=I[ok]; g=g[ok]; fl=(g*N[I].mean(1)).sum(1)<0; I[fl]=I[fl][:,::-1]; return P,N,I
def pack2():
    S=[]; cloth,lea,steel,iron=5,3,4,6
    S.append((rbox((0,1.235,-.19),(.148,.165,.078),.034,bulge=.013,crease=.0022,m=6),cloth,0)); S.append((rbox((0,1.337,-.197),(.157,.073,.086),.030,bulge=.008,crease=.0016,k=2,m=5),cloth,0)); S.append((rbox((0,1.150,-.276),(.092,.060,.022),.017,bulge=.007,crease=.0014,k=2,m=4),cloth,0)); S.append((rbox((0,1.203,-.283),(.096,.021,.024),.010,k=2,m=3,bulge=.003),cloth,0))
    for s in (-1,1):
        S.append((rbox((s*.170,1.172,-.19),(.030,.074,.052),.019,k=2,m=3,bulge=.005,crease=.0014),cloth,0)); S.append((rbox((s*.171,1.232,-.19),(.033,.020,.055),.012,k=2,m=2,bulge=.002),cloth,0))
        S.append((rbox((s*.074,1.338,-.2955),(.0115,.074,.0042),.003,k=1,m=3),lea,0)); S.append((rbox((s*.074,1.226,-.3150),(.0115,.046,.0040),.003,k=1,m=3),lea,0)); S.append((rbox((s*.074,1.4105,-.205),(.0115,.0042,.083),.003,k=1,m=3),lea,0))
        for d,h in (((0,.0150,0),(.0185,.0030,.0030)),((0,-.0150,0),(.0185,.0030,.0030)),((.0160,0,0),(.0030,.0170,.0030)),((-.0160,0,0),(.0030,.0170,.0030)),((0,0,-.0015),(.0018,.0160,.0018))): S.append((rbox((s*.074+d[0],1.236+d[1],-.3205+d[2]),h,.0024,k=1,m=1),iron,0))
        S.append((tube((s*.092-.0115,1.443,-.198),(s*.092+.0115,1.443,-.198),.0575,n=16,m=1,dome=.0),lea,0))
    S.append((tube((-.172,1.443,-.198),(.172,1.443,-.198),.0535,n=16,m=9,dome=.10,wave=.022),cloth,1)); S.append((tube((-.1745,1.443,-.198),(.1745,1.443,-.198),.0300,n=14,m=1,dome=.12,wave=.03),cloth,1))   # the blanket, and the end of its roll
    S.append((tube((.128,1.062,-.292),(.120,1.132,-.306),.0360,n=12,m=1,dome=.03),iron,0)); S.append((tube((.1235,1.112,-.330),(.1265,1.080,-.324),.0040,n=6,m=1),iron,0)); S.append((tube((-.196,1.420,-.215),(-.203,1.060,-.205),.0125,n=10,m=2),lea,0)); S.append((rbox((-.2035,1.005,-.204),(.0050,.066,.047),.0045,k=1,m=3),iron,0))
    P=np.concatenate([g[0] for g,_,_ in S]).astype(np.float32); N=np.concatenate([g[1] for g,_,_ in S]).astype(np.float32); o=np.cumsum([0]+[len(g[0]) for g,_,_ in S]); I=np.concatenate([g[2]+o[j] for j,(g,_,_) in enumerate(S)]).astype(int); C=np.concatenate([np.full(len(g[0]),c) for g,c,_ in S]).astype(int); K=np.concatenate([np.full(len(g[2]),k) for g,_,k in S]); return P,N,I,C,boxuv(P,N,I,K)
def boxuv(P,N,I,K=0,scale=4.):   # four to the metre, laid on from whichever side it faces; two along is the blanket's wool
    T=P[I]; n=np.abs(N[I].mean(1)); a=n.argmax(1); U=np.empty((len(I),3,2),np.float32)
    for k,(u,v) in enumerate(((2,1),(0,2),(0,1))): m=a==k; U[m,:,0]=T[m][...,u]*scale; U[m,:,1]=-T[m][...,v]*scale
    U[...,1]-=np.floor(U[...,1].mean()); U[...,0]+=2*np.broadcast_to(np.asarray(K),(len(I),))[:,None]; return U
if __name__=='__main__':
    P,N,I,C,U=pack2(); print(len(P),'points',len(I),'triangles',P.min(0).round(3),P.max(0).round(3),'classes',np.unique(C,return_counts=True)); g=np.cross(P[I[:,1]]-P[I[:,0]],P[I[:,2]]-P[I[:,0]]); print('inside out',int(((g*N[I].mean(1)).sum(1)<0).sum()),'u',U[...,0].min().round(2),U[...,0].max().round(2))
