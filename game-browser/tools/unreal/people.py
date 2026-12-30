# blender -b --factory-startup --python people.py -- OUT soldier:Military_Male_04 enemy:Military_Male_05 ... : our people for Unreal
# Same cutting, dyeing and kit as ../people/ppl.py and public/js/real.js, but on the scan's own full skeleton and at full detail. Writes KIND_NAME.fbx and three 4K sheets each.
import sys, os; HERE=os.path.dirname(os.path.abspath(__file__)); src=open(HERE+'/../people/ppl.py').read(); __file__=HERE+'/../people/ppl.py'; exec(src[:src.index("for n in sys.argv[sys.argv.index('--')+1:]")])
ARG=sys.argv[sys.argv.index('--')+1:]; DST=ARG[0].rstrip('/')+'/'; os.makedirs(DST,exist_ok=True); FIG=HERE+'/../../public/assets/fig/'; sys.path.insert(0,os.path.abspath(HERE+'/../unreal')); from pack2 import pack2,boxuv   # a pack worth looking at the back of: the whole charge is spent behind them
hx3=lambda h: lin(np.array([int(h[i:i+2],16)/255 for i in (1,3,5)],np.float32))
KIND={ # the two cloths, the hat, the webbing, what they carry; under: how far the head shrinks to fit inside a mask
 'soldier':dict(a='#4b4a37',b='#5a5038',h='#17130f',c2=[.0685,.0612,.0356],acc=['helmet','pack']), 'enemy':dict(a='#30343f',b='#282a33',h='#17130f',c2=[.0194,.0212,.0296],acc=['enemy','pack'],under=.84),
 'masked':dict(a='#4b4a37',b='#5a5038',h='#17130f',c2=[.0685,.0612,.0356],acc=['gas','helmet','pack'],under=.84), 'muffled':dict(a='#4b4a37',b='#5a5038',h='#17130f',c2=[.0685,.0612,.0356],acc=['scarf','helmet','pack']),   # the crowd's own: nobody has to believe a face he cannot see
 'cook':dict(a='#a39b8b',b='#4f4a42',h='#a39b8b',c2=[.3,.28,.24],acc=[]), 'chaplain':dict(a='#17151a',b='#131216',h='#17151a',c2=[.01,.01,.012],acc=[]),
 'undressed':dict(a='#7e1f18',b='#7e1f18',h='#7e1f18',c2=[.0953,.007,.0052],acc=[]), 'blue':dict(a='#1c3a66',b='#1c3a66',h='#1c3a66',c2=[.02,.05,.13],acc=[]), 'worker':dict(a='#2b323c',b='#6d6555',h='#6d6555',c2=[.1,.09,.06],acc=[]), 'surgeon':dict(a='#7f8a85',b='#3c4543',h='#5d6b66',c2=[.045,.06,.055],acc=[]), 'workwoman':dict(a='#4f4a3c',b='#2c3540',h='#4f4a3c',c2=[.08,.07,.05],acc=[]),
 'man':dict(a='#3f3830',b='#2a2825',h='#33302c',c2=[.07,.04,.03],acc=[]), 'woman':dict(a='#4a3f40',b='#2a282b',h='#3a3338',c2=[.15,.07,.045],acc=[]), 'lady':dict(a='#33403f',b='#2b2a2c',h='#2e3a3c',c2=[.03,.05,.05],acc=[]), 'suit':dict(a='#2c2f38',b='#a39d8f',h='#23252c',c2=[.35,.31,.25],acc=[]), 'clerk':dict(a='#8f897a',b='#2c2b30',h='#2c2b30',c2=[.02,.02,.03],acc=[]), 'official':dict(a='#2f323b',b='#a9a492',h='#2b2d33',c2=[.36,.33,.26],acc=[]), 'granny':dict(a='#3f3438',b='#2b282c',h='#2f2c31',c2=[.25,.22,.17],acc=[],grey=.85)}
SLOT=['body','hair','kit_cloth','kit_leather','kit_metal','kit_iron']; CL={0:2,5:2,7:2,3:3,4:4,6:5,1:2,2:2}; TO={'hips':'Pelvis','spine':'Spine2','head':'Head','armL':'Spine2','armR':'Spine2'}
def img(p):
    im=bpy.data.images.load(p); w,h=im.size; a=np.empty(w*h*im.channels,np.float32); im.pixels.foreach_get(a); a=a.reshape(h,w,im.channels); bpy.data.images.remove(im); return a[...,:3]
def out(path,a,alpha=None): # bottom row first; squared up to 4096 so Unreal can stream it
    h,w=a.shape[:2]; q=np.zeros((w,w,4),np.float32); q[...,3]=1; q[:h,:,:3]=a; q[:h,:,3]=1 if alpha is None else alpha; b=(np.clip(q[::-1],0,1)*255+.5).astype(np.uint8).tobytes(); subprocess.run(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgba','-s',f'{w}x{w}','-i','-','-compression_level','1',path],input=b,check=True)
def dye(name,k,mean,skL): # real.js's dye, painted in
    c=lin(img(f'{OUT}{name}_c.jpg')); n=img(f'{OUT}{name}_n.jpg'); m=img(f'{OUT}{name}_m.png'); m=np.repeat(np.repeat(m,2,0),2,1); h,w=c.shape[:2]; V=((np.arange(h)+.5)/h)[:,None].repeat(w,1); U=((np.arange(w)+.5)/w)[None].repeat(h,0); L=lum(c); mx=lambda a,b,t:a*(1-t)+b*t; sc=lambda q:np.clip(mx(1.,L/max(q,.012),.85),.12,2.3)[...,None]
    A,B,H=hx3(k['a']),hx3(k['b']),hx3(k['h']); top=V>.8; face=~top&(U>.5); body=~top&(U<=.5); o=np.zeros_like(c); R=np.full((h,w),.9,np.float32); K=np.zeros((h,w),np.float32); Cl=np.zeros((h,w),np.float32); al=np.ones((h,w),np.float32); t,r,s=m[...,0],m[...,1],m[...,2]
    hair=top&(t>.5)&(r>.5); cb=top&~hair&(r>.5); oth=top&~hair&~cb; o[hair]=(mx(c,(L[...,None]*np.array([1.,.97,.92]))*2.4+.10,k.get('grey',0)))[hair]; R[hair]=.62; o[cb]=(B*sc(mean[1]))[cb]; Cl[cb]=1; o[oth]=(mx(L[...,None],c,.55)*.42)[oth]; R[oth]=.62; al[top]=n[...,2][top]
    e=np.clip(1-s-r-t,0,1); f=mx(L[...,None],c,.9)*s[...,None]+c*r[...,None]+H*sc(mean[2])*t[...,None]+c*e[...,None]; o[face]=f[face]; K[face]=s[face]; Cl[face]=t[face]; R[face]=(.44*s+.66*r+.92*t+.07*e)[face]
    ww=np.clip(1-m.sum(-1),0,1); b=A*sc(mean[0])*t[...,None]+B*sc(mean[1])*r[...,None]+c*s[...,None]+mx(L[...,None],c,.75)*ww[...,None]; o[body]=b[body]; K[body]=s[body]; Cl[body]=(t+r)[body]; R[body]=(.93*np.clip(t+r,0,1)+.52*s+.56*ww)[body]
    x,y=n[...,0]*2-1,n[...,1]*2-1; z=np.sqrt(np.clip(1-x*x-y*y,.05,1)); return srgb(np.clip(o,0,1)),np.stack([Cl,R,K],2),np.stack([x*.5+.5,.5-y*.5,z*.5+.5],2),al   # Unreal's green points down
def acc(name,q=1):
    b=open(f'{FIG}acc_{name}{q}.bin','rb').read(); n,ni=np.frombuffer(b,np.uint32,2); o=8; g=[]
    for T,c,l in ((np.float32,3,n),(np.float32,2,n),(np.uint32,1,ni),(np.uint8,4,n),(np.int8,4,n),(np.uint8,8,n)): a=np.frombuffer(b,T,int(c*l),o); o+=a.nbytes; g.append(a.reshape(-1,c))
    P,_,I,W,N,B=g; return P.astype(np.float32),N[:,:3]/127.,I.reshape(-1,3).astype(int),W/255.,B[:,:4].astype(int),B[:,4].astype(int)
def make(kind,name):
    t0=time.time(); k=KIND[kind]; r=R.get(name,{}); bpy.ops.wm.read_factory_settings(use_empty=True); b=Body(name); me=b.me; nv=len(me.vertices); hd=open(f'{OUT}{name}.ppl','rb').read(); head=json.loads(hd[4:4+struct.unpack('<I',hd[:4])[0]]); V=b.verts(me); W=b.weights(me,nv); L,mi,vi,uv,no=b.soup(me); drop=set(r.get('drop',[])); info={'head':[.5,0,.5,S/AH],'body':[0,0,.5,S/AH]}; px=0; keep=[]; mats=[]; UV=[]
    find=lambda p,q: next((f for f in sorted(glob.glob(f'{ROOT}{name}/*.tga'),key=len) if f'_{p}_' in os.path.basename(f) and q in os.path.basename(f)),None)
    for p in dict.fromkeys(b.parts):
        T=np.where(mi==b.parts.index(p))[0]
        if p in drop or not len(T): continue
        if p!='head' and not find(p,'color'): continue
        if p not in info: info[p]=[px/AW,S/AH,512/AW,512/AH]; px+=512
        if p in r.get('cut',{}): q=r['cut'][p]; cc=V[vi[L[T]]].mean(1); T=T[(cc[:,1]>q[0])&(cc[:,1]<q[1])&(np.abs(cc[:,0])<q[2])&(cc[:,2]>q[3])]
        if p=='head' and head.get('cap') and k['acc']: # no cap under a helmet
            pr=np.arange(nv)
            def f(a):
                while pr[a]!=a: pr[a]=pr[pr[a]]; a=pr[a]
                return a
            for t in vi[L[T]]: a=f(t[0]); pr[f(t[1])]=a; pr[f(t[2])]=a
            g=np.array([f(t) for t in vi[L[T]][:,0]]); lo={i:V[np.unique(vi[L[T[g==i]]])][:,1].min() for i in np.unique(g)}; T=T[np.array([lo[i]<=1.626 for i in g])]
        if not len(T): continue
        u=uv[L[T]]; u=u-np.floor(u.mean(1,keepdims=True)*.99999); x0,y0,sx,sy=info[p]; u=np.clip(u,.0005,.9995)*[sx,sy]+[x0,y0]; u[...,1]*=AH/AW; keep.append(T); UV.append(u); mats.append(np.full(len(T),1 if p in('opacity','hair') else 0))
    T=np.concatenate(keep); tri=vi[L[T]]; nn=no[L[T]]; used,inv=np.unique(tri,return_inverse=True); tri=inv.reshape(-1,3); P=V[used]; WW=W[used]; names=[q.name for q in b.arm.data.bones]; short=b.B; U=np.concatenate(UV); mat_=np.concatenate(mats)
    if k.get('under'): h=(U[...,0]>.5)&(U[...,1]<.8*AH/AW); vh=np.zeros(len(P),bool); vh[tri[h]]=True; vh&=P[:,1]>1.50; s_=k['under']; P[vh,0]*=s_; P[vh,1]=1.62+(P[vh,1]-1.62)*s_; P[vh,2]=(P[vh,2]+.02)*s_-.02
    keys=[]; sk=me.shape_keys.key_blocks if me.shape_keys else {}
    if sk:
        base=np.empty(nv*3,np.float32); sk[0].data.foreach_get('co',base)
        for _,ks in MORPH:
            for q in ks:
                if q in sk: a=np.empty(nv*3,np.float32); sk[q].data.foreach_get('co',a); keys.append((q[6:],((b.wo(a.reshape(-1,3))-b.wo(base.reshape(-1,3)))*b.s)[used]))
    for a in k['acc']:
        p2,n2,i2,w2,j2,c2=acc(a); u2=boxuv(p2,n2,i2)
        if a=='pack': p2,n2,i2,c2,u2=pack2(); w2=np.zeros((len(p2),4)); w2[:,0]=1; j2=np.full((len(p2),4),BN.index('spine'))
        w=np.zeros((len(p2),len(short)),np.float32)
        for q in range(4):
            for j,bn in enumerate(BN):
                m=(j2[:,q]==j)&(w2[:,q]>0)
                if m.any(): w[m,short.index(TO.get(bn,'Spine2'))]+=w2[m,q]
        o=len(P); P=np.r_[P,p2]; WW=np.r_[WW,w/np.maximum(w.sum(1,keepdims=True),1e-6)]; tri=np.r_[tri,i2+o]; nn=np.r_[nn,n2[i2]]; U=np.r_[U,u2]; mat_=np.r_[mat_,np.array([CL.get(int(c),2) for c in c2[i2[:,0]]])]; keys=[(q,np.r_[d,np.zeros((len(p2),3),np.float32)]) for q,d in keys]
    back=lambda q: np.stack([q[...,0],-q[...,2],q[...,1]],-1); sc=bpy.context.scene; sc.unit_settings.scale_length=.01; M=np.eye(4); M[:3,:3]*=b.s*100; M[:3,3]=back(np.asarray(b.off,float))*100
    from mathutils import Matrix
    for o in list(bpy.data.objects):
        if o.type=='MESH': bpy.data.objects.remove(o)
    arm=b.arm; arm.matrix_world=Matrix(M.tolist())@arm.matrix_world; bpy.context.view_layer.objects.active=arm; arm.select_set(True); bpy.ops.object.transform_apply(location=True,rotation=True,scale=True); arm.name='Skel'
    m2=bpy.data.meshes.new(f'{kind}_{name}'); m2.from_pydata((back(P)*100).tolist(),[],tri.tolist()); l=m2.uv_layers.new(name='uv'); l.data.foreach_set('uv',U.reshape(-1).astype(np.float32)); m2.polygons.foreach_set('material_index',mat_.astype(np.int32)); m2.polygons.foreach_set('use_smooth',np.ones(len(tri),bool)); q=back(nn.reshape(-1,3)); q=q/np.maximum(np.linalg.norm(q,axis=1,keepdims=True),1e-6); m2.normals_split_custom_set(q.tolist())
    for s_ in SLOT: m2.materials.append(bpy.data.materials.new(s_))
    ob=bpy.data.objects.new(f'{kind}_{name}',m2); sc.collection.objects.link(ob); ob.parent=arm; md=ob.modifiers.new('Skel','ARMATURE'); md.object=arm
    for j,nme in enumerate(names):
        m=np.where(WW[:,j]>.004)[0]
        if len(m):
            g=ob.vertex_groups.new(name=nme)
            for v in np.unique((WW[m,j]*255).round()): g.add(m[(WW[m,j]*255).round()==v].tolist(),float(v)/255,'REPLACE')
    if keys:
        ob.shape_key_add(name='Basis')
        for q,d in keys: s_=ob.shape_key_add(name=q); s_.data.foreach_set('co',(back(P+d)*100).reshape(-1).astype(np.float32))
    bpy.ops.object.select_all(action='DESELECT'); arm.select_set(True); ob.select_set(True); bpy.context.view_layer.objects.active=arm
    bpy.ops.export_scene.fbx(filepath=f'{DST}{kind}_{name}.fbx',use_selection=True,object_types={'ARMATURE','MESH'},add_leaf_bones=False,bake_anim=False,mesh_smooth_type='FACE',use_mesh_modifiers=False,use_tspace=False,path_mode='STRIP')
    if not os.environ.get('NOPIC'): c,m,n,al=dye(name,k,[max(v,.012) for v in head['mean']],0); [out(f'{DST}{kind}_{name}_{q}.png',a,x) for q,a,x in (('colour',c,al),('mask',m,None),('normal',n,None))]
    print('MADE',kind,name,f'{time.time()-t0:.0f}s',len(P),'points',len(tri),'triangles',{SLOT[i]:int((mat_==i).sum()) for i in range(6) if (mat_==i).any()},'height %.1f cm'%((P[:,1].max()-P[:,1].min())*100),'faces',[q for q,_ in keys][:4])
for a in ARG[1:]:
    try: make(*a.split(':'))
    except Exception as e: import traceback; print('FAIL',a,e); traceback.print_exc()
