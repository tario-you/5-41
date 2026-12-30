# /// script
# dependencies = ["numpy","opencv-python-headless","scipy"]
# ///
# eye.py OUT.png MESHDIR LOOK CAM... : the field as the game would draw it, near enough to judge its grain by: the real shape, the real mud, sun, shadow, sky, haze; on one core. LOOK: old, clay or new
import sys, json, struct, numpy as np, cv2; from scipy.ndimage import map_coordinates as mc; cv2.setNumThreads(1)
W='/tmp/541/541u/place/'; OUT,MD,LOOK=sys.argv[1:4]; WI,HE,F=994,559,389.
def grid():
    X0,Z0=np.arange(-45,45,.05),np.arange(-97.6,0,.05); o=np.zeros((5,len(Z0),len(X0)),np.float32)
    for i in range(8):
        b=open(f'{MD}/field{i}.glb','rb').read(); L=struct.unpack('<I',b[12:16])[0]; j=json.loads(b[20:20+L]); B=b[28+L:]; n=j['accessors'][0]['count']; P=np.frombuffer(B,'<f4',n*3,0).reshape(-1,3); C=np.frombuffer(B,np.uint8,n*4,j['bufferViews'][3]['byteOffset']).reshape(-1,4); nx=int(np.argmax(P[1:,2]!=P[0,2]))+1; P=P.reshape(-1,nx,3); C=C.reshape(-1,nx,4)/255.; x,z=P[0,:,0],P[:,0,2]; m=(Z0>=z[0]-1e-3)&(Z0<=z[-1]+1e-3); q=np.meshgrid(np.interp(Z0[m],z,np.arange(len(z))),np.interp(X0,x,np.arange(nx)),indexing='ij')
        o[0][m]=mc(P[...,1],q,order=1); [o.__setitem__((k+1,m),mc(C[...,k],q,order=1).astype(np.float32)) for k in range(4)]
    return X0,Z0,o
X0,Z0,G=grid(); H=G[0]; at=lambda a,x,z,o=1: mc(a,[(z-Z0[0])/.05,(x-X0[0])/.05],order=o,mode='nearest')
nx,nz=np.gradient(H,.05,axis=1),np.gradient(H,.05,axis=0)
def tex(f): a=cv2.imread(W+'mud/'+f,-1).astype(np.float32)/255; return a[...,[2,1,0]+([3] if a.shape[2]==4 else [])]
c=tex('mud_c.png'); c=np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4).astype(np.float32); n=tex('mud_n.png')[...,:3]*2-1; p=tex('mud_p.png')
def pyr(a): o=[a]; [o.append(cv2.resize(o[-1],None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA)) for _ in range(9)]; return o
C_,N_,P_=pyr(c),pyr(n),pyr(p)
def lev(Y,x,z,L,per=8.):   # trilinear, wrapping
    L=np.broadcast_to(np.clip(L,0,8.99),x.shape); r=np.zeros(x.shape+(Y[0].shape[2],),np.float32)
    for l in range(10):
        w=np.clip(1-np.abs(L-l),0,1); m=w>0
        if m.any(): a=Y[l]; s=a.shape[0]; u,v=(x[m]/per*s-.5),(z[m]/per*s-.5); r[m]+=w[m][:,None]*np.stack([mc(a[...,k],[v,u],order=1,mode='grid-wrap') for k in range(a.shape[2])],-1)
    return r
S=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1)); lerp=lambda a,b,t:a+(b-a)*t
K=json.load(open(__file__.replace('eye.py','look.json')))[LOOK]; sd=np.array([-np.cos(np.radians(81.5))*np.cos(np.radians(9)),np.sin(np.radians(9)),-np.sin(np.radians(81.5))*np.cos(np.radians(9))])
def shot(cx,cy,cz,yaw,pit):
    u,v=np.meshgrid((np.arange(WI)-WI/2+.5)/F,(HE/2-np.arange(HE)-.5)/F); d=np.stack([u*np.cos(yaw)*1.0-np.sin(yaw)*(np.cos(pit)-v*np.sin(pit)),np.sin(pit)+v*np.cos(pit),-u*np.sin(yaw)-np.cos(yaw)*(np.cos(pit)-v*np.sin(pit))],-1); d/=np.linalg.norm(d,axis=-1,keepdims=True); im=np.zeros((HE,WI,3),np.float32)
    band=np.array(K['sky']); el=np.degrees(np.arcsin(np.clip(d[...,1],-1,1))); im[:]=band; im*=(1-K['up']*S(5,30,el))[...,None]
    m=d[...,1]<.02; D=d[m]; T=np.full(len(D),np.nan); t=np.geomspace(.6,140,900); live=np.arange(len(D)); last=np.full(len(D),.6)
    for a in t:
        q=np.array([cx,cy,cz])+D[live]*a; ins=(q[:,2]>-97.6)&(q[:,2]<0)&(np.abs(q[:,0])<44.9); h=at(H,q[:,0],q[:,2]); hit=ins&(q[:,1]<h); T[live[hit]]=a-(a-last[live[hit]])*.5; last[live]=a; live=live[~hit&(q[:,2]>-97.6)&(np.abs(q[:,0])<44.9)]
        if not len(live): break
    ok=~np.isnan(T); D=D[ok]; T=T[ok]; x,z=cx+D[:,0]*T,cz+D[:,2]*T; N=np.stack([-at(nx,x,z),np.ones(len(x)),-at(nz,x,z)],-1); N/=np.linalg.norm(N,axis=-1,keepdims=True); V,Gb,B,A=(at(G[k],x,z) for k in (1,2,3,4)); PD=T*100; L=np.log2(np.maximum(T/F*4096/8*1.6,1))
    al=lev(C_,x,z,L); nn=lev(N_,x,z,L); pp=lev(P_,x,z,L); fx,fz=(x*.829-z*.559)*.231+.37*8,(x*.559+z*.829)*.231+.37*8
    if K['calm']:
        k=K['cal']; cal=k[0]+k[1]*S(150,450,PD)+k[2]*S(1500,5000,PD); k=K['caln']; caln=k[0]+k[1]*S(150,450,PD)+k[2]*S(1500,5000,PD); Lc=6+2.5*np.clip((PD-1200)/5000,0,1); al=lerp(al,lev(C_,x,z,Lc),cal[:,None]); q=lev(P_,x,z,Lc); nn=lerp(nn,np.array([0,0,1.]),caln[:,None]); g_=lerp(pp[:,1],.88,cal); a_=lerp(pp[:,3],q[:,3],cal); Qf=lev(P_,fx,fz,K['qf']); water=V; way=A; wl=.85; fl=0*A; boot=0*A
        if 'wayk' in K:
            wx,wz=x*100,z*100; bx,bz=wx/34,wz/62; ix,iz=np.floor(bx),np.floor(bz); fr=lambda q:q-np.floor(q); h1=fr(np.sin(ix*12.99+iz*78.23)*4375.5); h2=fr(np.sin(ix*39.35+iz*11.14)*4375.5); dx=(bx-ix-.5-(h1-.5)*.35)*34; dz=(bz-iz-.5-(h2-.5)*.35)*62; ba=(h1-.5)*.7; dx,dz=dx*np.cos(ba)-dz*np.sin(ba),dx*np.sin(ba)+dz*np.cos(ba); boot=(h2>=.3)*(1-S(.72,1.08,np.hypot(dx/5.5,dz/14.5)))*(1-S(600,1300,PD)); way=S(.42,.60,A+(Qf[:,0]-.40)*.9+(K['pam']-a_)*.9+boot*.30)*S(.02,.20,A)*lerp(.55,1,S(.86,.97,N[:,1])); wl=.45
        wet=np.clip(a_*.75+B*.65-.10+(Qf[:,0]-.40)*K['wetk'],0,1)*(1-wl*way); burnt=np.clip(Gb*1.15+(Qf[:,1]-.75)*.5*Gb,0,1); mac=lerp(K['mac'][0],K['mac'][1],np.clip((Qf[:,0]-.40)*K['mac'][2]+.5,0,1))
        co=al*np.array(K['tint'])*mac[:,None]; g=co@np.array([.3,.59,.11]); co=lerp(co,g[:,None]*np.array([.97,1,1.04]),.35); co=lerp(co,g[:,None]*np.array([.26,.27,.29]),(burnt*.85)[:,None]); co*=(lerp(1.05,.58,wet)*K['dark'])[:,None]; tr=np.array(K['trod'])*lerp(1,al@np.array([.3,.59,.11])/.0625,.35)[:,None]*lerp(.92,1.08,np.clip(Qf[:,0]*2-.3,0,1))[:,None]; cf=S(170,500,PD); W_='wayk' in K; co=co*(lerp(1,K['wayk'],way)*(1-.28*boot*np.clip(A*3,0,1)))[:,None] if W_ else lerp(co,tr,(way*.9)[:,None]); r=lerp(.88,lerp(.60,.70,cf),wet) if W_ else lerp(.86,lerp(.42,.60,cf),wet); r=lerp(r,.90,way); sp=(lerp(.20,.26,wet) if W_ else lerp(.26,.40,wet))*g_*(1-.55*cf)
        lu=co@np.array([.3,.59,.11]); dry=V<.1; mw=(A>.9)&dry; mm=(A<.02)&dry; print('albedo way %.4f mud %.4f ratio %.2f'%(lu[mw].mean(),lu[mm].mean(),lu[mw].mean()/lu[mm].mean()),'hue way',np.round(co[mw].mean(0)/lu[mw].mean(),2),'mud',np.round(co[mm].mean(0)/lu[mm].mean(),2),'a mean %.3f'%a_.mean(),'Qf %.3f'%Qf[:,0].mean())
    else:
        Qf=lev(P_,fx,fz,np.maximum(L-2.1,0)); flat=S(.975,.996,N[:,1]); water=np.clip(np.maximum(V,pp[:,2]*flat*lerp(.55,1.,A)),0,1); wet=np.clip(pp[:,3]*.75+B*.65-.10+(Qf[:,0]-.45)*.5,0,1); burnt=np.clip(Gb*1.15,0,1); g_=pp[:,1]; co=al*np.array([1.16,.99,.80])*lerp(.72,1.30,np.clip(Qf[:,0]*1.7-.25,0,1))[:,None]; g=co@np.array([.3,.59,.11]); co=lerp(co,g[:,None]*np.array([.30,.28,.27]),(burnt*.85)[:,None])*lerp(1.12,.56,wet)[:,None]; r=lerp(.80,.36,wet); sp=lerp(.30,.50,wet)*g_
    co=lerp(co,np.array(K['deep']),water[:,None]); r=lerp(np.clip(r+(1-g_)*.12,0,1),.07,water); sp=lerp(sp,.26,water); g_=lerp(g_,1,water)
    b=N+np.stack([nn[:,0],0*x,nn[:,1]],-1)*1.1*(1-water)[:,None]; b=lerp(b,np.array([0,1.,0]),water[:,None]); b/=np.linalg.norm(b,axis=-1,keepdims=True); E=-D
    sh=np.zeros(len(x))
    for e in (-1,0,1):
        s2=sd+np.array([0,np.tan(np.radians(e*K['soft']/2)),0]); lit=np.ones(len(x),bool); y=at(H,x,z)
        for a in np.geomspace(.12,26,46): lit&=~(at(H,np.clip(x+s2[0]*a,-44.9,44.9),np.clip(z+s2[2]*a,-97.5,-.1))>y+s2[1]*a+.012)
        sh+=lit/3
    nl=np.clip(b@sd,0,1); h_=E+sd; h_/=np.linalg.norm(h_,axis=-1,keepdims=True); nh=np.clip((b*h_).sum(-1),0,1); vh=np.clip((E*h_).sum(-1),0,1); nv=np.clip((b*E).sum(-1),.03,1); al2=np.maximum(r,.12)**4; Dg=al2/(np.pi*(nh*nh*(al2-1)+1)**2); f0=.08*sp; fr=f0+(1-f0)*(1-vh)**5; k_=np.maximum(r,.12)**2/2; gv=.25/((nl*(1-k_)+k_)*(nv*(1-k_)+k_)); sun=np.array(K['suncol'])*K['sun']
    fe=f0+(np.maximum(1-r,f0)-f0)*(1-nv)**5; up=.5+.5*b[:,1]; skyc=band*K['amb']
    co=lerp((co@np.array([.3,.59,.11]))[:,None]*np.ones(3),co,.62); ou=co/np.pi*sun*(nl*sh)[:,None]*1.0+co*skyc*(up*g_)[:,None]+(Dg*fr*gv*nl*sh)[:,None]*sun+(fe*g_)[:,None]*band*.8
    w0=np.where(m)[0][ok],np.where(m)[1][ok]; MA=np.full((HE,WI,2),np.nan,np.float32); MA[w0]=np.stack([np.where(V>.05,.5,A),PD],-1); np.save(W+'see/mask-%d.npy'%int(-cz*10),MA)
    fog=1-np.exp(-T*K['fog']); ou=lerp(ou,band*K['haze'],fog[:,None]); w=np.where(m)[0][ok],np.where(m)[1][ok]; im[w]=ou; miss=np.where(m)[0][~ok],np.where(m)[1][~ok]; el_=d[miss][:,1]; im[miss]=np.where((el_<-.012)[:,None],lerp(np.array([.05,.05,.05]),band*K['haze'],1-np.exp(-115*K['fog'])),band)
    y=im*K['exp']; y=np.clip(y*(2.51*y+.03)/(y*(2.43*y+.59)+.14),0,1); return (y**(1/2.2)*255).astype(np.uint8)
cams=[tuple(map(float,s.split('/'))) for s in open(W+'cams994.txt').read().split(',')]; pick=[int(a) for a in sys.argv[4:]] or [0,1,2,3]
cv2.imwrite(OUT,np.vstack([shot(*cams[i]) for i in pick])[...,::-1])
