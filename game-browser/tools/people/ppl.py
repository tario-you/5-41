# Real people for 5:41. In: a rigged FBX and its textures (Microsoft Rocketbox, MIT). Out: one small binary per person and three atlases.
import bpy,sys,os,glob,json,struct,math,time,subprocess
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
HERE=os.path.dirname(os.path.abspath(__file__))+'/'; ROOT=os.environ.get('PPL_SRC','/tmp/541/rb/src/'); OUT=HERE+'../../public/assets/ppl/'
os.makedirs(OUT,exist_ok=True); T0=time.time()
AW,AH,S=4096,2560,2048 # body left, head right, everything else in a strip along the top
MORPH=[('blink',['AK_09_EyeBlinkLeft','AK_10_EyeBlinkRight']),('jaw',['AK_25_JawOpen']),('brow',['AK_03_BrowInnerUp']),('angry',['AK_01_BrowDownLeft','AK_02_BrowDownRight']),('frown',['AK_30_MouthFrownLeft','AK_31_MouthFrownRight']),('smile',['AK_44_MouthSmileLeft','AK_45_MouthSmileRight']),('wide',['AK_21_EyeWideLeft','AK_22_EyeWideRight']),('round',['AK_32_MouthFunnel'])]
BN=['hips','spine','head','armL','foreL','armR','foreR','thighL','shinL','thighR','shinR','handL','handR','footL','footR','eyeL','eyeR']; BI={b:i for i,b in enumerate(BN)}
R=json.load(open(os.path.dirname(os.path.abspath(__file__))+'/recipes.json'))
lin=lambda c: np.where(c<=.04045,c/12.92,((np.maximum(c,0)+.055)/1.055)**2.4).astype(np.float32)
srgb=lambda c: np.where(c<=.0031308,c*12.92,1.055*np.clip(c,1e-9,None)**(1/2.4)-.055).astype(np.float32)
LUM=np.array([.2126,.7152,.0722],np.float32); lum=lambda c: c@LUM
def load(path,n):
    im=bpy.data.images.load(path); w,h=im.size; ch=im.channels; a=np.empty(w*h*ch,np.float32); im.pixels.foreach_get(a); bpy.data.images.remove(im); a=a.reshape(h,w,ch)
    if h<w: a=np.repeat(a,w//h,0)
    if w<h: a=np.repeat(a,h//w,1)
    while a.shape[0]>n: a=(a[0::2,0::2]+a[1::2,0::2]+a[0::2,1::2]+a[1::2,1::2])/4
    while a.shape[0]<n: a=np.repeat(np.repeat(a,2,0),2,1)
    return a
def blur(a,s): # wide blurs are done small
    n=a.shape[0]; c=1
    while s/c>4 and n//c>64: c*=2
    if c>1: b=a.reshape(n//c,c,n//c,c).mean((1,3)); b=blur(b,s/c); y=(np.arange(n)+.5)/c-.5; i0=np.clip(np.floor(y).astype(int),0,n//c-1); i1=np.clip(i0+1,0,n//c-1); f=np.clip(y-i0,0,1).astype(np.float32); b=b[i0]*(1-f)[:,None]+b[i1]*f[:,None]; return b[:,i0]*(1-f)+b[:,i1]*f
    r=max(1,int(s*2.5)); k=np.exp(-.5*(np.arange(-r,r+1)/s)**2).astype(np.float32); k/=k.sum(); o=np.zeros_like(a); p=np.pad(a,((r,r),(0,0)),'wrap')
    for i,w in enumerate(k): o+=w*p[i:i+n]
    p=np.pad(o,((0,0),(r,r)),'wrap'); o=np.zeros_like(a)
    for i,w in enumerate(k): o+=w*p[:,i:i+n]
    return o
def raster(uv,P,C,n): # where on the body each texel is, and which limb
    o=np.full((n,n,4),np.nan,np.float32)
    for t in range(len(uv)):
        a=uv[t]*n; x0,y0=np.floor(a.min(0)).astype(int)-1; x1,y1=np.ceil(a.max(0)).astype(int)+1
        if x1-x0>n or y1-y0>n: continue
        (ax,ay),(bx,by),(cx,cy)=a; d=(by-cy)*(ax-cx)+(cx-bx)*(ay-cy)
        if abs(d)<1e-9: continue
        X,Y=np.meshgrid(np.arange(x0,x1),np.arange(y0,y1)); px,py=X+.5,Y+.5; u=((by-cy)*(px-cx)+(cx-bx)*(py-cy))/d; v=((cy-ay)*(px-cx)+(ax-cx)*(py-cy))/d; w=1-u-v; m=(u>-.05)&(v>-.05)&(w>-.05)
        if m.any(): um,vm,wm=u[m][:,None],v[m][:,None],w[m][:,None]; q=um*P[t,0]+vm*P[t,1]+wm*P[t,2]; o[Y[m]%n,X[m]%n]=np.c_[q,np.full(len(q),C[t])]
    return o
def fill(o,k=8):
    for _ in range(k):
        for ax,sh in ((0,1),(0,-1),(1,1),(1,-1)):
            m=np.isnan(o[...,0])
            if not m.any(): return o
            s=np.roll(o,sh,ax); f=m&~np.isnan(s[...,0]); o[f]=s[f]
    return o
up=lambda a,n: a if a.shape[0]==n else np.repeat(np.repeat(a,n//a.shape[0],0),n//a.shape[0],1)
def write(path,a,q=3,fmt='yuvj420p'): # rows come bottom first
    h,w=a.shape[:2]; b=(np.clip(a[::-1],0,1)*255+.5).astype(np.uint8).tobytes(); ext=['-pix_fmt','rgb24','-compression_level','6'] if path.endswith('png') else ['-q:v',str(q),'-pix_fmt',fmt]
    subprocess.run(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{w}x{h}','-i','-']+ext+[path],input=b,check=True)
def shrink(a,k): h,w,c=a.shape; return a.reshape(h//k,k,w//k,k,c).mean((1,3))
nrm=lambda v: v/max(np.linalg.norm(v),1e-9)
def rot(a,b): # shortest turn from a to b
    a,b=nrm(a),nrm(b); v=np.cross(a,b); c=a@b; K=np.array([[0,-v[2],v[1]],[v[2],0,-v[0]],[-v[1],v[0],0]]); return np.eye(3)+K+K@K/(1+c+1e-9)
def ax(a,t): a=nrm(a); K=np.array([[0,-a[2],a[1]],[a[2],0,-a[0]],[-a[1],a[0],0]]); return np.eye(3)+math.sin(t)*K+(1-math.cos(t))*K@K
def mat(Rm,frm,to): M=np.eye(4); M[:3,:3]=Rm; M[:3,3]=np.asarray(to)-Rm@np.asarray(frm); return M
def rig(name):
    D=ROOT+name; bpy.ops.import_scene.fbx(filepath=f'{D}/{name}_facial.fbx',use_anim=False); arm=[o for o in bpy.context.selected_objects if o.type=='ARMATURE'][0]; ob=max((o for o in bpy.context.selected_objects if o.type=='MESH'),key=lambda o:len(o.data.vertices)); return arm,ob
class Body:
    def __init__(s,name):
        s.name=name; s.r=R.get(name,{}); s.arm,s.ob=rig(name); s.me=s.ob.data; s.MW=np.array(s.ob.matrix_world); A=np.array(s.arm.matrix_world); s.B=[b.name.replace('Bip01 ','').replace(' ','') for b in s.arm.data.bones]; s.ix={b:i for i,b in enumerate(s.B)}; J=s.conv((np.c_[np.array([b.head_local[:] for b in s.arm.data.bones]),np.ones(len(s.B))]@A.T)[:,:3]); e=(J[s.ix['LEye']]+J[s.ix['REye']])/2; s.s=1.6325/e[1]; s.off=np.array([-e[0]*s.s,0,.0715-e[2]*s.s]); s.J=J*s.s+s.off; s.par=[s.arm.data.bones.find(b.parent.name) if b.parent else -1 for b in s.arm.data.bones]; s.parts=[m.name.split('.')[0].split('_')[-1] if m else 'x' for m in s.me.materials]; s.gi=[s.ix.get(g.name.replace('Bip01 ','').replace(' ',''),s.ix['Head']) for g in s.ob.vertex_groups]; s.pose()
    conv=staticmethod(lambda p: np.stack([p[:,0],p[:,2],-p[:,1]],1))
    wo=lambda s,c: s.conv((np.c_[c,np.ones(len(c))]@s.MW.T)[:,:3])
    def pose(s): # hang the arms where ours hang, and let the hands go loose
        J,ix=s.J,s.ix; M=np.tile(np.eye(4),(len(s.B),1,1)); G=M.copy(); s.V={}; s.palm={}
        for L,g in (('L',1),('R',-1)):
            S0,E0,H0=J[ix[L+'UpperArm']],J[ix[L+'Forearm']],J[ix[L+'Hand']]; F=[[J[ix[f'{L}Finger{i}{k}']] for k in ('','1','2')] for i in range(5)]
            E1=S0+np.linalg.norm(E0-S0)*nrm(np.array([g*.082,-.24,-.004])); H1=E1+np.linalg.norm(H0-E0)*nrm(np.array([g*.052,-.215,.034])); Ru=rot(E0-S0,E1-S0); Rf=rot(Ru@(H0-E0),H1-E1)@Ru; hd=Rf@(F[2][0]-H0); Rh=rot(hd,np.array([g*.012,-1,.13]))@Rf
            M[ix[L+'UpperArm']]=mat(Ru,S0,S0); M[ix[L+'Forearm']]=mat(Rf,E0,E1); MH=mat(Rh,H0,H1); M[ix[L+'Hand']]=MH; G[ix[L+'Hand']]=MH
            q=lambda p: MH[:3,:3]@p+MH[:3,3]; F1=[[q(p) for p in f] for f in F]; fw=nrm(F1[2][0]-H1); ac=nrm(F1[4][0]-F1[1][0]); n=nrm(np.cross(fw,ac)); n=n if n[0]*g<0 else -n # the palm looks at the thigh
            for i in range(5):
                for tag,X,cu in ((0,M,[.20,.34,.24]),(1,G,[1.02,1.30,.85])):
                    c=MH.copy(); A3=np.eye(4)
                    for k in range(3):
                        p=F1[i][k]; d=nrm((F1[i][k+1] if k<2 else 2*F1[i][2]-F1[i][1])-p)
                        a=np.cross(d,n) if i else np.cross(d,nrm(n*.75+ac*.65)); t=cu[k]*(1+.10*(i-2)*(1-tag) if i else [.35,.55][tag])
                        A3=A3@mat(ax(a,t),p,p); X[ix[f'{L}Finger{i}'+('','1','2')[k]]]=A3@MH
            s.V[L]=(S0,E1,H1); s.palm[L]=H1+fw*.082+n*.030
            s.hand=getattr(s,'hand',{}); s.hand[L]=dict(H=H1,fw=fw,ac=ac,n=n,F=F1)
        s.M,s.G=M,G
        mp={}
        for i,b in enumerate(s.B):
            L=b[0]; k=b[1:]
            if b=='Pelvis': m={'hips':1}
            elif b=='Spine': m={'hips':.6,'spine':.4}
            elif b=='Spine1': m={'hips':.12,'spine':.88}
            elif b=='Spine2': m={'spine':1}
            elif b=='Neck': m={'spine':.42,'head':.58}
            elif b in('LEye','REye'): m={'eye'+L:1}
            elif L in 'LR' and k=='Clavicle': m={'spine':.74,'arm'+L:.26}
            elif L in 'LR' and k=='UpperArm': m={'arm'+L:1}
            elif L in 'LR' and k=='Forearm': m={'fore'+L:1}
            elif L in 'LR' and (k=='Hand' or k.startswith('Finger')): m={'hand'+L:1}
            elif L in 'LR' and k=='Thigh': m={'thigh'+L:1}
            elif L in 'LR' and k=='Calf': m={'shin'+L:1}
            elif L in 'LR' and k in('Foot','Toe0'): m={'foot'+L:1}
            else: m={'head':1}
            mp[i]=np.array([m.get(n,0) for n in BN],np.float32)
        s.mp=np.stack([mp[i] for i in range(len(s.B))]); z=s.off[2]
        s.bp=[[0,.95,0],[0,1.08,0],[0,1.49,-.004],s.V['L'][0],s.V['L'][1],s.V['R'][0],s.V['R'][1],[.085,.92,0],[.098,.494,.004],[-.085,.92,0],[-.098,.494,.004],s.V['L'][2],s.V['R'][2],J[ix['LFoot']],J[ix['RFoot']],J[ix['LEye']],J[ix['REye']]]; s.pr=[-1,0,1,1,3,1,5,0,7,0,9,4,6,8,10,2,2]
    def weights(s,mesh,n):
        W=np.zeros((n,len(s.B)),np.float32)
        for v in mesh.vertices:
            for g in v.groups: W[v.index,s.gi[g.group]]+=g.weight
        z=W.sum(1)<1e-6; W[z,s.ix['Head']]=1; return W/W.sum(1,keepdims=True)
    def verts(s,mesh): c=np.empty(len(mesh.vertices)*3,np.float32); mesh.vertices.foreach_get('co',c); return s.wo(c.reshape(-1,3))*s.s+s.off
    def soup(s,mesh):
        mesh.calc_loop_triangles(); nt=len(mesh.loop_triangles); L=np.empty(nt*3,np.int32); mesh.loop_triangles.foreach_get('loops',L); mi=np.empty(nt,np.int32); mesh.loop_triangles.foreach_get('material_index',mi); vi=np.empty(len(mesh.loops),np.int32); mesh.loops.foreach_get('vertex_index',vi); uv=np.empty(len(mesh.loops)*2,np.float32); mesh.uv_layers[0].data.foreach_get('uv',uv); no=np.empty(len(mesh.loops)*3,np.float32); mesh.corner_normals.foreach_get('vector',no); R3=s.MW[:3,:3]/np.linalg.norm(s.MW[:3,0]); no=s.conv(no.reshape(-1,3)@R3.T); return L.reshape(-1,3),mi,vi,uv.reshape(-1,2),no
    def bend(s,V,W,M): Mv=np.einsum('vb,bij->vij',W,M.astype(np.float32)); return np.einsum('vij,vj->vi',Mv[:,:3,:3],V)+Mv[:,:3,3],Mv[:,:3,:3]
BOOT=[.46]
def islands(L,vi,uv,V): # which triangles belong to a shoe
    key={}; par=list(range(len(L)))
    def f(a):
        while par[a]!=a: par[a]=par[par[a]]; a=par[a]
        return a
    q=np.round(uv[L]*4096).astype(int); w=vi[L]
    for t in range(len(L)):
        for j in range(3):
            k=(w[t,j],q[t,j,0],q[t,j,1]); o=key.setdefault(k,t); a,b=f(o),f(t)
            if a!=b: par[a]=b
    g=np.array([f(t) for t in range(len(L))]); y=V[w][...,1]; o=np.zeros(len(L),bool)
    for i in np.unique(g):
        m=g==i; o[m]=(y[m].max()<BOOT[0])&(y[m].min()<.035)
    return o
CLS={'Pelvis':0,'Spine':0,'Spine1':0,'Spine2':0,'Clavicle':0,'UpperArm':1,'Forearm':2,'Hand':3,'Thigh':4,'Calf':5,'Foot':6,'Toe0':6,'Neck':7}
def cls(b): k=b if b in CLS else b[1:]; return 9 if b in('LEye','REye') else 3 if 'Finger' in b else CLS.get(k,8)
def one(name):
    t0=time.time(); r=R.get(name,{}); BOOT[0]=r.get('boot',.46); bpy.ops.wm.read_factory_settings(use_empty=True); b=Body(r.get('src',name)); b.r=r; hb=Body(r['head']) if r.get('head') else b; G=[]; atlasC=np.zeros((AH,AW,3),np.float32); atlasN=np.zeros((AH,AW,3),np.float32); atlasN[...]=(.5,.5,1); atlasM=np.zeros((AH//2,AW//2,3),np.float32); info={}; px=0; skin=None; means=[.2,.2,.2]
    drop=set(r.get('drop',[])); W=b.weights(b.me,len(b.me.vertices)); V=b.verts(b.me); L,mi,vi,uv,no=b.soup(b.me); vc=np.array([cls(x) for x in b.B])[W.argmax(1)]
    if hb is not b: hW=hb.weights(hb.me,len(hb.me.vertices)); hV=hb.verts(hb.me); hL,hmi,hvi,huv,hno=hb.soup(hb.me)
    use=[]; src={}
    for p in dict.fromkeys(b.parts):
        if p in drop or (hb is not b and p in('head','opacity','hair')) or not (mi==b.parts.index(p)).any(): continue
        use.append(p); src[p]=(b,V,W,L,mi,vi,uv)
    if hb is not b:
        for p in dict.fromkeys(hb.parts):
            if p in('head','opacity','hair') and (hmi==hb.parts.index(p)).any(): use.append(p); src[p]=(hb,hV,hW,hL,hmi,hvi,huv)
    find=lambda bb,p,k: next((f for f in sorted(glob.glob(f'{ROOT}{bb.name}/*.tga'),key=len) if f'_{p}_' in os.path.basename(f) and k in os.path.basename(f)),None)
    # --- the face
    bb,VV,WW,LL,mm,vv,uu=src['head']; T=mm==bb.parts.index('head'); a=load(find(bb,'head','color'),S); tv=vv[LL[T]]; pm=up(fill(raster(uu[LL[T]],VV[tv],(np.array([cls(q) for q in bb.B])[WW.argmax(1)][tv]==9).all(1)*9.,1024)),S); c=lin(a[...,:3]); E=[bb.J[bb.ix['LEye']],bb.J[bb.ix['REye']]]; x,y,z=pm[...,0],pm[...,1],pm[...,2]; nz=lambda q,v: np.nan_to_num(q,nan=v)
    ck=(np.abs(nz(y,0)-(E[0][1]-.045))<.012)&(np.abs(np.abs(nz(x,0))-.036)<.012)&(nz(z,-1)>.03); hsk=np.median(c[ck],0) if ck.sum()>30 else np.median(c[~np.isnan(x)],0); skin=hsk.copy(); lu=lum(c); mx=c.max(2); sat=(mx-c.min(2))/np.maximum(mx,1e-4); ch=c/np.maximum(c.sum(2,keepdims=True),1e-4); ref=hsk/hsk.sum(); near=np.linalg.norm(ch-ref,axis=2)
    eye=np.minimum(np.linalg.norm(pm[...,:3]-E[0],axis=2),np.linalg.norm(pm[...,:3]-E[1],axis=2)); ball=nz(pm[...,3],0)>4.5; ballz=ball&(nz(eye,9)<.02)
    hat=np.zeros((S,S),bool)
    if 'cap' in r: k=r['cap']; hat=(nz(y,0)>k[0]+k[1]*(nz(z,0)-.0)) 
    if 'cap' in r and r.get('camo'): hat=hat|((near>.085)&(nz(y,0)>1.650)&(lu>.03)&~ball); hat=blur(hat.astype(np.float32),5)>.42
    if 'hood' in r: hat=((near>.10)|(lu<lum(hsk)*.18))&~ball&(nz(y,2)<9)
    hy=r.get('hair',1.685); hair=~hat&~ball&(nz(y,0)>1.50)&((nz(y,0)>hy-.30*np.clip(.07-nz(z,0),0,.2))|(nz(z,0)<.02))&(lu<lum(hsk)*r.get('hairlum',.42))
    hair=blur(hair.astype(np.float32),3)>.5
    for e in E: # not slept
        d=np.linalg.norm((pm[...,:3]-(e+np.array([0,-.0125,.012])))*np.array([1,1.35,1]),axis=2); d=nz(d,9); q=nz(np.linalg.norm(pm[...,:3]-e,axis=2),9); k=np.clip((.030-d)/.019,0,1); k=k*k*(3-2*k)*.50*(~ball); c*=1-k[...,None]*(1-np.array([.68,.49,.55],np.float32)); pass
    wh=ball&(lum(c)>.10)&(sat<.45); c=np.where(wh[...,None],c*np.array([.80,.66,.62],np.float32),c)
    lh=nz(lu,0)[hat].mean() if hat.any() else .2; means[0]=lh if hat.any() else means[0]
    if hat.any() and r.get('camo'): wide=blur(np.where(hat,lu,lh),40); c=np.where(hat[...,None],(np.clip(1+.5*(wide/lh-1)+.55*(lu-blur(lu,3))/lh,.3,1.8)*lh)[...,None],c)
    atlasC[:S,S:]=c; hm=np.stack([hat,hair,~hat&~hair&~ball],2).astype(np.float32); atlasM[:S//2,S//2:]=shrink(np.stack([blur(hm[...,i],1.5) for i in range(3)],2),2); f=find(bb,'head','normal'); atlasN[:S,S:]=load(f,S)[...,:3] if f else atlasN[:S,S:]; hatmean=float(lh)
    info['head']=[.5,0,.5,S/AH]
    # --- the clothes
    bodymeans=[.2,.2]
    for p in use:
        if p=='head': continue
        bb,VV,WW,LL,mm,vv,uu=src[p]; cf=find(bb,p,'color')
        if not cf: use=[q for q in use if q!=p]; continue
        if p!='body':
            n=512; a=load(cf,n); al=a[...,3] if a.shape[2]>3 else np.ones((n,n),np.float32); at=px; px+=n; c=lin(a[...,:3]); nf=find(bb,p,'normal'); N=load(nf,n)[...,:3].copy() if nf else np.full((n,n,3),.5,np.float32); N[...,2]=al; atlasC[S:S+n,at:at+n]=c; atlasN[S:S+n,at:at+n]=N; m=np.zeros((n,n,3),np.float32); lu=lum(c); isH=p in('opacity','hair'); me=float(lu.mean()); info[p]=[at/AW,S/AH,n/AW,n/AH]
            if isH: m[...,0]=1; m[...,1]=1
            elif r.get('kit','two')=='two':
                if r.get('camo'): lo=blur(lu,14); atlasC[S:S+n,at:at+n]=(np.clip(1+.5*(lo/me-1)+.6*(lu-blur(lu,1.5))/me,.3,1.8)*bodymeans[1])[...,None]
                else: atlasC[S:S+n,at:at+n]=c*bodymeans[1]/me
                m[...,1]=1
            atlasM[S//2:(S+n)//2,at//2:(at+n)//2]=shrink(m,2); continue
        a=load(cf,S); c=lin(a[...,:3]); T=mm==bb.parts.index(p); tv=vv[LL[T]]; pm=up(fill(raster(uu[LL[T]],VV[tv],np.array([np.bincount(q,minlength=10).argmax() for q in vc[tv]])+16*islands(LL[T],vv,uu,VV),1024),12),S); y=nz(pm[...,1],.7); x=np.abs(nz(pm[...,0],0)); K=nz(pm[...,3],0).round().astype(int); isl=K>=16; K=K%16; lu=lum(c); mx=c.max(2); sat=(mx-c.min(2))/np.maximum(mx,1e-4); ch=c/np.maximum(c.sum(2,keepdims=True),1e-4); near=np.linalg.norm(ch-hsk/hsk.sum(),axis=2)
        sk=np.zeros((S,S),bool); sl=r.get('sleeve',3); bare=set(r.get('bare',[]))
        if not r.get('gloves'): sk|=(K==3)&(near<r.get('hand',.17))&(sat>.10)
        nk=near<r.get('near',.10); sk|=nk&(lu>lum(hsk)*.2)&((K==7)|(y>1.43)|np.isin(K,list(bare)))
        if r.get('nude'): sk=np.isin(K,[3,7,8]+([6] if r.get('feet') else []))|(y>r.get('neck',1.452))
        sk=blur(sk.astype(np.float32),3)>.5; shoe=(isl if isl.any() else (((K==6)&(y<.16))|(y<.10)))&~sk&(not r.get('feet'))
        if 5 in bare: foot=((K==6)|(y<.14))&(y<.2); lg=foot&nk&(lu>lum(hsk)*.45); lg=blur(lg.astype(np.float32),4)>.5; sk=sk|lg; shoe=foot&~lg&~sk
        mode=r.get('mode','one'); wa=r.get('waist',.985)
        if mode=='legs': two=(y<wa)&(K!=2)&(K!=3)|np.isin(K,[4,5])
        elif mode=='shirt': two=(lu>r.get('light',.10))&(sat<r.get('dull',.24))&(y>1.12)&(K!=3)
        elif mode=='both': two=((y<wa)&(K!=2)|np.isin(K,[4,5]))|((lu>r.get('light',.10))&(sat<r.get('dull',.24))&(y>1.12)&(K!=3))
        elif mode=='dark': two=((lu<r.get('light',.12))&(y<1.0)&(K!=2)&(K!=3))|((y<r.get('waist',.60))&np.isin(K,[4,5]))
        elif mode=='all2': two=np.ones((S,S),bool)
        else: two=np.zeros((S,S),bool)
        clo=~sk&~shoe; two=blur((two&clo).astype(np.float32),r.get('clean',7))/np.maximum(blur(clo.astype(np.float32),r.get('clean',7)),.02)>.5
        for i,k in enumerate((~two&clo,two&clo)):
            if k.sum()<200: continue
            me=float(max(np.percentile(lu[k],80)*.72,lu[k].mean()*.8)); 
            if r.get('camo'): wide=blur(np.where(k,lu,me),52); fine=lu-blur(np.where(k,lu,me),4); c=np.where(k[...,None],(np.clip(1+.55*(wide/me-1)+.75*fine/me,.25,2)*me)[...,None],c)
            bodymeans[i]=me
        if not (two&clo).sum()>=200: bodymeans[1]=bodymeans[0]
        if r.get('low',.1)>0 and shoe.any(): sg=np.clip(lu/max(float(lu[shoe].mean()),1e-3),.25,2.2); c=np.where(shoe[...,None],lin(np.array(r.get('boots',[.205,.150,.110]),np.float32))*sg[...,None],c)
        atlasC[:S,:S]=c; bm=np.stack([clo&~two,clo&two,sk],2).astype(np.float32); atlasM[:S//2,:S//2]=shrink(np.stack([blur(bm[...,i],1.6) for i in range(3)],2),2); f=find(bb,p,'normal'); atlasN[:S,:S]=load(f,S)[...,:3] if f else atlasN[:S,:S]; info['body']=[0,0,.5,S/AH]
    atlasN[:S,:,2]=1; 
    write(f'{OUT}{name}_c.jpg',srgb(atlasC),3); write(f'{OUT}{name}_n.jpg',atlasN,3,'yuvj444p'); write(f'{OUT}{name}_m.png',atlasM); write(f'{OUT}{name}_cs.jpg',srgb(shrink(atlasC,4)),3); write(f'{OUT}{name}_ns.jpg',shrink(atlasN,4),3,'yuvj444p')
    # --- the bodies
    H=[]; blob=[]; at=0
    def put(a):
        nonlocal at; q=a.tobytes(); q+=b'\0'*(-len(q)%4); o=at; blob.append(q); at+=len(q); return [o,int(a.size)]
    def shapes(bb,mesh_n):
        K=bb.me.shape_keys.key_blocks if bb.me.shape_keys else {}; o=[]; base=np.empty(mesh_n*3,np.float32)
        if K: K[0].data.foreach_get('co',base)
        for _,ks in MORPH:
            d=np.zeros((mesh_n,3),np.float32)
            for k in ks:
                if k in K: q=np.empty(mesh_n*3,np.float32); K[k].data.foreach_get('co',q); d+=(bb.wo(q.reshape(-1,3))-bb.wo(base.reshape(-1,3)))*bb.s
            o.append(d)
        return o
    def emit(tag,meshes):
        P=[];N=[];U=[];SI=[];SW=[];I=[];Mo=[];n0=0;pt=[]
        for bb,mesh,ps in meshes:
            nv=len(mesh.vertices); V=bb.verts(mesh); W=bb.weights(mesh,nv); L,mi,vi,uv,no=bb.soup(mesh); V1,Rv=bb.bend(V,W,bb.M); mo=None
            if tag==0: V2,_=bb.bend(V,W,bb.G); mo=shapes(bb,nv)+[V2-V1]
            W17=W@bb.mp
            for p in ps:
                if p not in bb.parts: continue
                T=L[mi==bb.parts.index(p)]
                if p in r.get('cut',{}): q=r['cut'][p]; cc=V[vi[T]].mean(1); T=T[(cc[:,1]>q[0])&(cc[:,1]<q[1])&(np.abs(cc[:,0])<q[2])&(cc[:,2]>q[3])]
                if not len(T): continue
                u=uv[T]; u=u-np.floor(u.mean(1,keepdims=True)*.99999); l=T.ravel(); u=u.reshape(-1,2); x0,y0,sx,sy=info[p]; u=np.clip(u,.0005,.9995)*[sx,sy]+[x0,y0]; key=np.c_[vi[l],np.round(u*16384).astype(np.int64),np.round(no[l]*100).astype(np.int64)]; _,f,inv=np.unique(key,axis=0,return_index=True,return_inverse=True); l=l[f]; v=vi[l]; nn=np.einsum('vij,vj->vi',Rv[v],no[l]); nn/=np.maximum(np.linalg.norm(nn,axis=1,keepdims=True),1e-6)
                w=W17[v]; o=np.argsort(-w,1)[:,:4]; ww=np.take_along_axis(w,o,1); ww/=ww.sum(1,keepdims=True); P.append(V1[v]); N.append(nn); U.append(u[f]); SI.append(o); SW.append(ww); pt.append([p,sum(map(len,I)),len(inv.ravel())]); I.append(inv.ravel()+n0); n0+=len(v)
                if mo: Mo.append(np.stack([m[v] for m in mo]))
        P=np.concatenate(P).astype(np.float32); N=np.concatenate(N); I=np.concatenate(I); tr=I.reshape(-1,3); tree=BVHTree.FromPolygons([Vector(p) for p in P.tolist()],tr.tolist()); ao=np.ones(len(P),np.float32); g=np.random.default_rng(3); D=g.normal(size=(40,3)); D/=np.linalg.norm(D,axis=1,keepdims=True); m=.22
        if tag<4:
            for i in range(len(P)):
                h=0;k=0; n=N[i]; o=Vector((P[i]+n*.006).tolist())
                for d in D[:28 if tag==0 else 14]:
                    c=d@n
                    if c<.12: d=d-2*c*n if c<-.12 else None
                    if d is None: continue
                    k+=1; q=tree.ray_cast(o,Vector(d.tolist()),m)
                    if q[3] is not None: h+=1-q[3]/m
                ao[i]=1-h/max(k,1)
        e={'lod':tag,'parts':pt,'n':len(P),'p':put(P),'no':put(np.c_[np.round(N*127),np.zeros(len(N))].astype(np.int8)),'uv':put(np.round(np.concatenate(U)*65535).astype(np.uint16)),'si':put(np.concatenate(SI).astype(np.uint8)),'sw':put(np.round(np.concatenate(SW)*255).astype(np.uint8)),'ao':put(np.round(ao*255).astype(np.uint8)),'i':put(I.astype(np.uint16))}
        if Mo: d=np.concatenate(Mo,1); k=float(np.abs(d).max()); e['mo']=put(np.round(d/k*32767).astype(np.int16)); e['mk']=k
        H.append(e)
    bodyp=[p for p in use if src[p][0] is b]; headp=[p for p in use if src[p][0] is hb and hb is not b]; emit(0,[(b,b.me,bodyp)]+([(hb,hb.me,headp)] if headp else []))
    for bb in {id(b):b,id(hb):hb}.values():
        if bb.me.shape_keys: bb.ob.shape_key_clear()
        for m in bb.ob.modifiers: m.show_viewport=False
    for tag,ratio in ((3,.30),(4,.10)):
        ms=[]
        for bb,ps in ((b,bodyp),(hb,headp)):
            if not ps: continue
            m=bb.ob.modifiers.new('d','DECIMATE'); m.ratio=ratio; dg=bpy.context.evaluated_depsgraph_get(); dg.update(); me2=bpy.data.meshes.new_from_object(bb.ob.evaluated_get(dg)); bb.ob.modifiers.remove(m); ms.append((bb,me2,[p for p in ps if not(tag==4 and p in('opacity','glasses','stetoskop'))]))
        emit(tag,ms)
    hx=lambda c: '#'+''.join('%02x'%int(np.clip(v,0,1)*255+.5) for v in srgb(np.asarray(c,np.float32)))
    F=b.hand; hd={L:{k:([[p.round(5).tolist() for p in f] for f in F[L]['F']] if k=='F' else F[L][k].round(5).tolist()) for k in ('H','fw','ac','n','F')} for L in 'LR'}
    head=json.dumps({'name':name,'bones':[[BN[i],b.pr[i],[round(float(v),5) for v in b.bp[i]]] for i in range(17)],'palm':[b.palm['L'].round(4).tolist(),b.palm['R'].round(4).tolist()],'hand':hd,'morphs':[m[0] for m in MORPH]+['grip'],'skin':hx(skin),'cap':r.get('cap'),'mode':r.get('mode','one'),'mean':[round(float(v),4) for v in bodymeans]+[round(hatmean,4)],'lods':H},separators=(',',':')).encode(); head+=b' '*(-(len(head)+4)%4); open(f'{OUT}{name}.ppl','wb').write(struct.pack('<I',len(head))+head+b''.join(blob))
    print('DONE',name,'%.1fs'%(time.time()-t0),'parts',use,'verts',H[0]['n'],'tris',[h['i'][1]//3 for h in H],'skin',hx(skin),'means',[round(v,3) for v in bodymeans],'kb',(len(head)+at)//1024,'z',round(float(b.off[2]),3))
for n in sys.argv[sys.argv.index('--')+1:]:
    try: one(n)
    except Exception as e:
        import traceback; print('FAIL',n,e); traceback.print_exc()
