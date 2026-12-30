# tunic.py : makes the coat one of 1917. Takes the pockets off the sleeves and the slanted flaps off the breast (in the shape and in the picture of its folds), puts on two breast pockets with a buttoned flap, a sewn front edge and seven brass buttons
from body import *
from PIL import Image
from scipy.interpolate import RBFInterpolator
from scipy.ndimage import gaussian_filter
G="./Art/people/soldier_Military_Male_05_"
UV=D['uv'].astype(float); own=JJ[:,0]; px=lambda u: np.stack([u[...,0]*2600,(1-u[...,1])*2600-1300],-1)   # the coat's pattern in small squares, 7.2 to the centimetre
q=px(UV); left=(UV[...,0].max(1)<.5); at={}
for t in np.nonzero(left)[0]:
    for k in range(3): at.setdefault(int(T[t,k]),q[t,k])
ids=np.array(sorted(at)); xy=np.array([at[i] for i in ids]); V=V0.copy(); nm=np.array([NAMES[o] for o in own[ids]])
weld=np.arange(len(V0)); new_uv={}
def flat(box, field, smooth):   # what lies in the box goes back onto the cloth round it
    x0,y0,x1,y1=box; inn=(xy[:,0]>x0)&(xy[:,0]<x1)&(xy[:,1]>y0)&(xy[:,1]<y1); X0,Y0,X1,Y1=field; ring=~inn&(xy[:,0]>X0)&(xy[:,0]<X1)&(xy[:,1]>Y0)&(xy[:,1]<Y1); u,j=np.unique(xy[ring].round(1),axis=0,return_index=True); f=RBFInterpolator(u,V0[ids[ring][j]],kernel='thin_plate_spline',smoothing=smooth); I=np.nonzero(inn)[0]; g=np.arange(len(I)); dd=np.linalg.norm(xy[I][:,None]-xy[I][None],axis=2)
    for a in range(len(I)):
        for b in range(a): 
            if dd[a,b]<10: g[g==g[a]]=g[b]
    for c in np.unique(g): m=I[g==c]; p=xy[m].mean(0); V[ids[m]]=f(p[None])[0]; weld[ids[m]]=ids[m[0]]; [new_uv.__setitem__(int(ids[x]),p) for x in m]
    print('laid flat',len(I),'points to',len(np.unique(g)),', by',len(u))
for b,f in (((160,645,282,805),(0,610,380,930)),((1026,645,1140,805),(920,610,1300,930)),((530,732,614,856),(445,670,628,960)),((690,732,776,856),(650,670,856,960))): flat(b,f,2.)
def one(box, a0, a1):   # doubled edges (the tab on the cuff) become one: the point nearest the arm stays
    x0,y0,x1,y1=box; I=np.nonzero((xy[:,0]>x0)&(xy[:,0]<x1)&(xy[:,1]>y0)&(xy[:,1]<y1))[0]; g=np.arange(len(I)); dd=np.linalg.norm(xy[I][:,None]-xy[I][None],axis=2); ax=(a1-a0)/np.linalg.norm(a1-a0)
    for a in range(len(I)):
        for b in range(a):
            if dd[a,b]<10: g[g==g[a]]=g[b]
    for c in np.unique(g):
        m=I[g==c]; w=V0[ids[m]]-a0; r=np.linalg.norm(w-(w@ax)[:,None]*ax,axis=1); b=m[r.argmin()]; V[ids[m]]=V0[ids[b]]; weld[ids[m]]=ids[b]; [new_uv.__setitem__(int(ids[x]),xy[b]) for x in m]
    print('doubled edges',len(I),'points to',len(np.unique(g)))
h_=D['head']
for S_,b in (('R',(140,1026,312,1062)),('L',(988,1026,1160,1062))): one(b,h_[IX[f'Bip01 {S_} Forearm']],h_[IX[f'Bip01 {S_} Hand']])
# the picture of the folds
n=np.array(Image.open(G+'normal.png').convert('RGB')).astype(np.float32)/127.5-1; S=n.shape[0]; h=S//2; k=h/1300; P=n[h:,:h]; sx,sy=-P[...,0]/np.maximum(P[...,2],.2),-P[...,1]/np.maximum(P[...,2],.2); yy,xx=np.mgrid[0:h,0:h]/k; W=np.zeros((h,h),np.float32)
for x0,y0,x1,y1 in ((158,640,284,808),(1024,640,1142,808),(118,1002,322,1070),(978,1002,1182,1070),(518,690,628,858),(642,690,790,858)): W=np.maximum(W,np.clip(1-np.maximum.reduce([x0-xx,xx-x1,y0-yy,yy-y1])/12,0,1))
fr=(xx>440)&(xx<860)&(yy>650)&(yy<1095); sl=((xx<385)|(xx>915))&(yy>600)&(yy<1095); keep=1-W
def fill(a,s): return gaussian_filter(a*keep,s)/np.maximum(gaussian_filter(keep,s),1e-3)
sx,sy=[np.where(W>0,gaussian_filter(a,2.)*(1-W)+fill(a,42.)*W,gaussian_filter(a,1.6)) for a in (sx,sy)]
cm=7.2; H=np.zeros((h,h),np.float32); AO=np.ones((h,h),np.float32); st=lambda d,w: 1/(1+np.exp(np.clip(d/w,-30,30)))   # d: centimetres outside the edge
def rr(cx,cy,w,hh,r): dx,dy=np.abs(xx-cx)/cm-w/2+r,np.abs(yy-cy)/cm-hh/2+r; return np.hypot(np.maximum(dx,0),np.maximum(dy,0))+np.minimum(np.maximum(dx,dy),0)-r
CX=656; BUT=[]; TOPY=772
for s in (-1,1):
    cx=CX+s*76; d=rr(cx,TOPY+8.0*cm,12.0,15.,1.2); H+=.13*st(d,.05); AO*=1-.42*np.exp(-np.clip(d,0,9)/.22)*(d>-.05); H-=.035*np.exp(-((d+.45)/.07)**2); pl=np.abs(np.abs(xx-cx)/cm-1.6); H+=.07*st(np.abs(xx-cx)/cm-1.6,.05)*st(d,.05); AO*=1-.25*np.exp(-pl/.12)*(d<0)
    u=(xx-cx)/cm; low=5.0+1.5*np.clip(1-np.abs(u)/6.2,0,1); v=(yy-TOPY)/cm; f=np.maximum.reduce([np.abs(u)-6.2,v-low,-v-.1]); H+=.17*st(f,.05); AO*=1-.5*np.exp(-np.clip(f,0,9)/.28)*(f>-.03)*(v>0); H-=.035*np.exp(-((f+.45)/.07)**2); BUT.append((cx,TOPY+4.9*cm,.72))
# the front edge is where it was; a seam along it, five buttons down the middle
H-=.04*np.exp(-((xx-(CX-11))/cm/.09)**2)*((yy>690)&(yy<1090)); BUT+=[(CX+4,y,.98) for y in (700,765,830,895,960)]
for x,y,r in BUT: d=np.hypot(xx-x,yy-y)/cm-r; AO*=1-.45*np.exp(-np.clip(d,0,9)/.18)*(d>0); H-=.05*np.exp(-np.clip(d,0,9)/.35)
gy,gx=np.gradient(H); f=cm*k; sx+=1.5*gx*f; sy+=-1.5*gy*f; L=np.sqrt(sx*sx+sy*sy+1); coat=fr|sl; out=n.copy(); O=out[h:,:h]; new=np.stack([-sx/L,-sy/L,1/L],-1); O[coat]=new[coat]; Image.fromarray(((out+1)*127.5).clip(0,255).astype(np.uint8)).save(G+'normal2.png')
c=np.array(Image.open(G+'colour3.png').convert('RGB')).astype(np.float32); Q=c[h:,:h]; base=np.stack([gaussian_filter(Q[...,i],26) for i in range(3)],-1); a=np.where(fr[...,None],Q*(1-W[...,None])+base*W[...,None],Q); a=np.where(sl[...,None],Q*(1-W[...,None])+base*W[...,None],a); a=a*np.where(fr,AO,1)[...,None]; c[h:,:h]=np.where(coat[...,None],a,Q); Image.fromarray(c.clip(0,255).astype(np.uint8)).save(G+'colour4.png')
# the buttons themselves, sewn to the cloth: they go where the three points round them go
bv,bj,bk,bt=[],[],[],[]
prof=[(0,.36),(.45,.34),(.8,.25),(.97,.12),(1.,.02),(.98,-.25)]; m=14
for x,y,r in BUT:
    for t in np.nonzero(left)[0]:
        a,b,c_=q[t]; dn=(b[0]-a[0])*(c_[1]-a[1])-(c_[0]-a[0])*(b[1]-a[1])
        if abs(dn)<1e-6: continue
        u=((x-a[0])*(c_[1]-a[1])-(c_[0]-a[0])*(y-a[1]))/dn; v=((b[0]-a[0])*(y-a[1])-(x-a[0])*(b[1]-a[1]))/dn
        if u>=-1e-6 and v>=-1e-6 and u+v<=1+1e-6: break
    else: print('no cloth at',x,y); continue
    w=np.array([1-u-v,u,v]); p=w@V[T[t]]; nn=np.cross(V[T[t,1]]-V[T[t,0]],V[T[t,2]]-V[T[t,0]]); nn/=np.linalg.norm(nn); nn=nn if nn[1]>0 else -nn; e1=np.cross([0,0,1.],nn); e1/=np.linalg.norm(e1); e2=np.cross(nn,e1); acc={}
    for i,wi in zip(T[t],w):
        for j,kk in zip(JJ[i],KK[i]): acc[int(j)]=acc.get(int(j),0)+wi*float(kk)
    top=sorted(acc.items(),key=lambda z:-z[1])[:6]; top+=[(0,0.)]*(6-len(top)); s=sum(z[1] for z in top); o=sum(len(z) for z in bv); vv=[p+nn*(prof[0][1]*r+.12)]
    for a_,z in prof[1:]: vv+=[p+(e1*np.cos(g)+e2*np.sin(g))*a_*r+nn*(z*r+.12) for g in np.linspace(0,2*np.pi,m,endpoint=False)]
    bv.append(np.array(vv)); bj.append(np.tile([z[0] for z in top],(len(vv),1))); bk.append(np.tile([z[1]/s for z in top],(len(vv),1))); bt+=[(o,o+1+i,o+1+(i+1)%m) for i in range(m)]; print('button',(round(x),round(y)),'at',p.round(1))
    for g in range(len(prof)-2): A_,B_=o+1+g*m,o+1+(g+1)*m; bt+=[(A_+i,B_+i,B_+(i+1)%m) for i in range(m)]+[(A_+i,B_+(i+1)%m,A_+(i+1)%m) for i in range(m)]
UV2=UV.copy()
for t in np.nonzero(left)[0]:
    for k_ in range(3):
        p=new_uv.get(int(T[t,k_]))
        if p is not None and np.hypot(*(p-q[t,k_]))<14: UV2[t,k_]=(p[0]/2600,1-(p[1]+1300)/2600)
bare=np.where(left,(q[...,1].min(1)>1098)&np.array(['Hand' in NAMES[own[a]] or 'Finger' in NAMES[own[a]] for a in T[:,0]]),np.array([any(z in NAMES[own[a]] for z in ('Neck','Head')) or (len(NAMES[own[a]])>7 and NAMES[own[a]][6] in 'RLM' and NAMES[own[a]][7]!=' ') for a in T[:,0]]))
np.savez(B+'tunic.npz',weld=weld,uv=UV2,bare=bare,V=V,bv=np.concatenate(bv),bj=np.concatenate(bj),bk=np.concatenate(bk),bt=np.array(bt))
