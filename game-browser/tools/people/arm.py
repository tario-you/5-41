# One good right arm, straightened, smoothed, with fingers that still bend. Fingers +z, palm -y, thumb +x, middle of the palm at the origin
import sys,os; sys.argv=sys.argv[:1]+['--']; exec(open(os.path.dirname(os.path.abspath(__file__))+'/ppl.py').read().split("for n in sys.argv[sys.argv.index('--')+1:]:")[0])
import bmesh
def arm(name,out,lv=2):
    bpy.ops.wm.read_factory_settings(use_empty=True); b=Body(name); ob,me=b.ob,b.me; L='R'; J,ix=b.J,b.ix
    if me.shape_keys: ob.shape_key_clear()
    for m in ob.modifiers: m.show_viewport=False
    want=[L+'UpperArm',L+'Forearm',L+'Hand']+[f'{L}Finger{i}{k}' for i in range(5) for k in ('','1','2')]; wi={ix[w]:k for k,w in enumerate(want)}
    W=b.weights(me,len(me.vertices)); on=W[:,[ix[w] for w in want]].sum(1)>.5; bm=bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table(); body=b.parts.index('body')
    bmesh.ops.delete(bm,geom=[f for f in bm.faces if f.material_index!=body or not all(on[v.index] for v in f.verts)],context='FACES'); bmesh.ops.delete(bm,geom=[v for v in bm.verts if not v.link_faces],context='VERTS')
    bmesh.ops.join_triangles(bm,faces=bm.faces[:],angle_face_threshold=.7,angle_shape_threshold=.7); bm.to_mesh(me); bm.free(); me=ob.data
    m=ob.modifiers.new('s','SUBSURF'); m.levels=lv; m.boundary_smooth='PRESERVE_CORNERS'; m.uv_smooth='PRESERVE_CORNERS'; dg=bpy.context.evaluated_depsgraph_get(); dg.update(); me2=bpy.data.meshes.new_from_object(ob.evaluated_get(dg)); V=b.verts(me2); W=b.weights(me2,len(me2.vertices)); T,mi,vi,uv,no=b.soup(me2)
    H,E,S0=J[ix[L+'Hand']],J[ix[L+'Forearm']],J[ix[L+'UpperArm']]; F=[[J[ix[f'{L}Finger{i}{k}']] for k in ('','1','2')] for i in range(5)]; fw=nrm(F[2][0]-H); ac=F[4][0]-F[1][0]; ac=nrm(ac-fw*(ac@fw)); n=np.cross(fw,ac); 
    if n[1]>0: n=-n # palm down
    th=np.cross(fw,n); assert th@(F[0][1]-H)>0,'thumb on the wrong side'
    Rh=np.stack([th,-n,fw]) # rows: thumb to x, back of the hand to y, fingers to z
    Z=np.array([0,0,1.]); o=np.array([0,0,-.054]); Rf=rot(Rh@(H-E),Z)@Rh; E1=o-Z*np.linalg.norm(H-E); Ru=rot(Rf@(E-S0),Z)@Rf; S1=E1-Z*np.linalg.norm(E-S0); M=np.tile(np.eye(4),(len(b.B),1,1)); M[ix[L+'Hand']]=MH=mat(Rh,H,o); M[ix[L+'Forearm']]=mat(Rf,E,E1); M[ix[L+'UpperArm']]=mat(Ru,S0,S1)
    for i in range(5):
        for k in ('','1','2'): M[ix[f'{L}Finger{i}{k}']]=MH
    keep=[ix[w] for w in want]; w=W[:,keep]; w=w/np.maximum(w.sum(1,keepdims=True),1e-6); V1,Rv=b.bend(V,w,M[keep]); q=lambda p: (MH[:3,:3]@p+MH[:3,3]); F1=[[q(p) for p in f] for f in F]
    l=T.ravel(); key=np.c_[vi[l],np.round(uv[l]*16384).astype(np.int64)]; _,f,inv=np.unique(key,axis=0,return_index=True,return_inverse=True); l=l[f]; v=vi[l]; I=inv.ravel(); P=V1[v]; nn=np.einsum('vij,vj->vi',Rv[v],no[l]); nn/=np.maximum(np.linalg.norm(nn,axis=1,keepdims=True),1e-6); u=uv[l]*[.5,S/AH]
    od=np.argsort(-w[v],1)[:,:4]; ww=np.take_along_axis(w[v],od,1); ww/=ww.sum(1,keepdims=True)
    tree=BVHTree.FromPolygons([Vector(p) for p in P.tolist()],I.reshape(-1,3).tolist()); ao=np.ones(len(P),np.float32); g=np.random.default_rng(3); D=g.normal(size=(20,3)); D/=np.linalg.norm(D,axis=1,keepdims=True)
    for i in range(len(P)):
        h=k=0; o3=Vector((P[i]+nn[i]*.002).tolist())
        for d in D:
            c=d@nn[i]
            if c<0: d=-d
            k+=1; r=tree.ray_cast(o3,Vector(d.tolist()),.05)
            if r[3] is not None: h+=1-r[3]/.05
        ao[i]=1-h/k
    blob=[];at=0
    def put(a):
        nonlocal at; s=a.tobytes(); s+=b'\0'*(-len(s)%4); r=[at,int(a.size)]; blob.append(s); at+=len(s); return r
    e={'n':len(P),'p':put(P.astype(np.float32)),'no':put(np.c_[np.round(nn*127),np.zeros(len(nn))].astype(np.int8)),'uv':put(np.round(np.clip(u,0,1)*65535).astype(np.uint16)),'si':put(od.astype(np.uint8)),'sw':put(np.round(ww*255).astype(np.uint8)),'ao':put(np.round(ao*255).astype(np.uint8)),'i':put(I.astype(np.uint32)),'who':name,'F':[[p.round(5).tolist() for p in f] for f in F1],'len':float(E1[2])}
    h=json.dumps(e,separators=(',',':')).encode(); h+=b' '*(-(len(h)+4)%4); open(OUT+out,'wb').write(struct.pack('<I',len(h))+h+b''.join(blob)); print('DONE arm',name,'verts',len(P),'tris',len(I)//3,'kb',(len(h)+at)//1024,'z',P[:,2].min().round(3),P[:,2].max().round(3),'thumb',F1[0][2])
arm('Business_Male_06','arm.ppl')
