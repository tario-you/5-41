# blender -b --factory-startup --python imp.py -- DIR PUB OUT.blend : rebuild one frozen moment from the browser game
import bpy, sys, json, math, time, os, resource, gc, numpy as np
mem=lambda:'%d MB'%(int(os.popen('ps -o rss= -p %d'%os.getpid()).read())//1024)
from mathutils import Matrix, Vector
D,PUB,OUT=sys.argv[sys.argv.index('--')+1:][:3]; t0=time.time(); man=json.load(open(D+'/scene.json')); buf=open(D+'/scene.bin','rb').read()
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
C=Matrix(((1,0,0,0),(0,0,-1,0),(0,1,0,0),(0,0,0,1)))
F=lambda r:np.frombuffer(buf,dtype=np.float32,count=int(r[1]),offset=int(r[0])); I=lambda r:np.frombuffer(buf,dtype=np.uint32,count=int(r[1]),offset=int(r[0]))
path=lambda t: PUB+t['url'] if 'url' in t else D+'/'+t['file']; ims={}
def im(i):
    if i in ims: return ims[i]
    t=man['tex'][i]; m=bpy.data.images.load(path(t),check_existing=True); m.colorspace_settings.name='sRGB' if t['srgb'] else 'Non-Color'; ims[i]=m; return m
raws={}
def raw(i):   # (h,w,3) of the file's own values, bottom row first, linear if it is a colour
    if i in raws: return raws[i]
    t=man['tex'][i]; m=bpy.data.images.load(path(t)); m.colorspace_settings.name='Non-Color'
    if m.size[0]>1024: m.scale(1024,round(m.size[1]*1024/m.size[0]))
    w,h=m.size; a=np.empty(w*h*4,np.float32); m.pixels.foreach_get(a); a=a.reshape(h,w,4)[...,:3].copy(); bpy.data.images.remove(m)
    if t['srgb']: a=np.where(a<=.04045,a/12.92,((a+.055)/1.055)**2.4).astype(np.float32)
    raws[i]=a; return a
def fit(a,h,w):
    if a.shape[:2]==(h,w): return a
    y=(np.arange(h)*a.shape[0]//h); x=(np.arange(w)*a.shape[1]//w); return a[y][:,x]
def newim(name,a,h,w,col=True):
    a=np.array(a,dtype=np.float32); m=bpy.data.images.new(name,w,h,alpha=True); m.alpha_mode='CHANNEL_PACKED'
    if col: q=np.clip(a[...,:3],0,1); a[...,:3]=np.where(q<=.0031308,q*12.92,1.055*q**(1/2.4)-.055); m.colorspace_settings.name='sRGB'
    else: m.colorspace_settings.name='Non-Color'
    m.pixels.foreach_set(a.ravel()); m.pack(); return m
class N:   # small helper for node graphs
    def __init__(s,name):
        s.m=bpy.data.materials.new(name); s.m.use_nodes=True; s.t=s.m.node_tree; s.t.nodes.clear(); s.o=s.a('ShaderNodeOutputMaterial'); s.p=s.a('ShaderNodeBsdfPrincipled'); s.l(s.p.outputs[0],s.o.inputs[0])
    def a(s,k,**kw):
        n=s.t.nodes.new(k)
        for q,v in kw.items(): setattr(n,q,v)
        return n
    def l(s,a,b): s.t.links.new(a,b)
    def put(s,sock,v):
        if hasattr(v,'is_output'): s.l(v,sock)
        else: sock.default_value=v
    def math(s,op,a,b=0.,c=None,clamp=False):
        n=s.a('ShaderNodeMath',operation=op,use_clamp=clamp); s.put(n.inputs[0],a); s.put(n.inputs[1],b)
        if c is not None: s.put(n.inputs[2],c)
        return n.outputs[0]
    def mix(s,f,a,b,kind='MIX'):
        n=s.a('ShaderNodeMix',data_type='RGBA',blend_type=kind,clamp_factor=True); s.put(n.inputs[0],f); s.put(n.inputs[6],a if hasattr(a,'is_output') else (*a,1)); s.put(n.inputs[7],b if hasattr(b,'is_output') else (*b,1)); return n.outputs[2]
    def tex(s,img,uv=None,interp='Linear'):
        n=s.a('ShaderNodeTexImage',image=img,interpolation=interp)
        if uv is not None: s.l(uv,n.inputs[0])
        return n
    def uv(s,rep=(1,1),off=(0,0),flip=1):
        u=s.a('ShaderNodeUVMap'); u.uv_map='UV'; m=s.a('ShaderNodeMapping'); s.l(u.outputs[0],m.inputs[0]); m.inputs['Scale'].default_value=(rep[0],rep[1] if flip else -rep[1],1); m.inputs['Location'].default_value=(off[0],off[1] if flip else 1-off[1],0); return m.outputs[0]
    def step(s,v,a,b):
        n=s.a('ShaderNodeMapRange',interpolation_type='SMOOTHSTEP'); s.put(n.inputs[0],v); n.inputs[1].default_value=a; n.inputs[2].default_value=b; n.inputs[3].default_value=0; n.inputs[4].default_value=1; return n.outputs[0]
    def noise(s,scale,seed):
        g=s.a('ShaderNodeNewGeometry'); v=s.a('ShaderNodeVectorMath',operation='ADD'); s.l(g.outputs['Position'],v.inputs[0]); v.inputs[1].default_value=(seed,seed*.7,seed*1.3); n=s.a('ShaderNodeTexNoise'); s.l(v.outputs[0],n.inputs['Vector']); n.inputs['Scale'].default_value=scale; n.inputs['Detail'].default_value=2; return n.outputs[0]
def dirt(n,base,rough,u,keep=None):   # mud climbs from the boots, blood sits where it sat in the game
    g=n.a('ShaderNodeNewGeometry'); z=n.a('ShaderNodeSeparateXYZ'); n.l(g.outputs['Position'],z.inputs[0]); a=n.noise(7,u['uSeed']); b=n.noise(31,u['uSeed']+3); mud=u.get('uMud') or 0
    h=n.step(n.math('MULTIPLY_ADD',n.math('SUBTRACT',a,.5),.9,z.outputs[2]),1.35,.05); w=n.step(n.math('MULTIPLY_ADD',a,.6,n.math('MULTIPLY_ADD',b,.5,mud*.12)),.28,.62); md=n.math('MULTIPLY',n.math('MULTIPLY',h,w),mud,clamp=True); md2=n.math('MULTIPLY',n.step(n.math('MULTIPLY_ADD',a,.6,n.math('MULTIPLY',b,.5)),.52,.80),mud*.55,clamp=True); md=n.math('MAXIMUM',md,md2)
    if keep is not None: md=n.math('MULTIPLY',md,keep)
    base=n.mix(md,base,(.085*.95,.062*.95,.042*.95)); rough=n.math('ADD',n.math('MULTIPLY',rough,n.math('SUBTRACT',1,md)),n.math('MULTIPLY',md,.50)); bl=u.get('uBl') or 0
    if bl>0:
        k=n.step(n.math('MULTIPLY_ADD',n.noise(3.4,u['uSeed']+9),.62,n.math('MULTIPLY',n.noise(11,u['uSeed']+5),.38)),1-bl*.85,1.06-bl*.85); k=n.math('MULTIPLY',k,.9); base=n.mix(k,base,(.048,.003,.0024)); rough=n.math('ADD',n.math('MULTIPLY',rough,n.math('SUBTRACT',1,k)),n.math('MULTIPLY',k,.32))
    return base,rough
at={}
def atlas(i,m):   # the head-and-body sheet, tinted the way the game's shader tints it
    u=m['u']; tc,tm,tn=u['tC']['tex'],u['tM']['tex'],m['nor']; c=raw(tc); h,w=c.shape[:2]; W0=2048 if near.get(i,99)<4.5 else 1024; (h,w)=(h,w) if w<=W0 else (h*W0//w,W0); c=fit(c,h,w).copy(); raws.pop(tc,None); k=fit(raw(tm),h,w).copy(); raws.pop(tm,None); nn=fit(raw(tn),h,w).copy(); raws.pop(tn,None); fl=man['tex'][tc]['flip']; v=((np.arange(h)+.5)/h).astype(np.float32); v=v if fl else 1-v; V=np.repeat(v[:,None],w,1); U=np.repeat(((np.arange(w)+.5)/w).astype(np.float32)[None],h,0); L=(c*np.array([.2126,.7152,.0722],np.float32)).sum(-1); V3=lambda q:np.array(q,np.float32); g=u['uGrey']; mean=u['uMean']
    top=V>.8; face=(~top)&(U>.5); body=(~top)&(U<=.5); cloth=np.zeros_like(c); rest=np.zeros_like(c); K=np.zeros((h,w),np.float32); R=np.full((h,w),.9,np.float32); CL=np.zeros((h,w),np.float32); al=np.ones((h,w),np.float32); mx=lambda a,b,t:a*(1-t)+b*t; sc=lambda q:np.clip(mx(1.,L/q,.85),.12,2.3)[...,None]; grey=(L*2.4+.045)[...,None]*V3([1,.97,.91])
    hair=top&(k[...,0]>.5)&(k[...,1]>.5); cb=top&~hair&(k[...,1]>.5); oth=top&~hair&~cb; rest[hair]=mx(c,grey,g)[hair]; R[hair]=.62; cloth[cb]=(V3(u['uB'])*sc(mean[1]))[cb]; CL[cb]=1; rest[oth]=(mx(L[...,None],c,.55)*.42)[oth]; R[oth]=.62; al[top]=nn[...,2][top]
    s,r,t=k[...,2],k[...,1],k[...,0]; e=np.clip(1-s-r-t,0,1); gm=np.clip((.62-L/u['uSkL'])/.32,0,1)[...,None]*g; f=mx(L[...,None],c,.9)*V3(u['uK'])*s[...,None]+mx(c,grey,gm)*r[...,None]+V3(u['uHt'])*sc(mean[2])*t[...,None]+c*e[...,None]; rest[face]=f[face]; K[face]=s[face]; CL[face]=t[face]; R[face]=(.44*s+.66*r+.92*t+.07*e)[face]
    ww=np.clip(1-k.sum(-1),0,1); b=(V3(u['uA'])*sc(mean[0])*k[...,0:1]+V3(u['uB'])*sc(mean[1])*k[...,1:2]); cloth[body]=b[body]; b2=c*V3(u['uK'])*k[...,2:3]+mx(L[...,None],c,.75)*ww[...,None]; rest[body]=b2[body]; K[body]=k[...,2][body]; CL[body]=(k[...,0]+k[...,1])[body]; R[body]=(.93*np.clip(k[...,0]+k[...,1],0,1)+.52*k[...,2]+.56*ww)[body]
    X=lambda a,q:np.dstack([a,q]).astype(np.float32); x,y=nn[...,0]*2-1,nn[...,1]*2-1; y=y if man['tex'][tn]['flip'] else -y; z=np.sqrt(np.clip(1-x*x-y*y,.05,1)); return h,w,X(cloth,CL),X(rest,al),X(np.dstack([K,R,CL]),np.ones((h,w))),X(np.dstack([x*.5+.5,y*.5+.5,z*.5+.5]),np.ones((h,w))),fl
detail=None
def real(i,m,cls):
    u=m['u']; n=N(f'r{i}_{cls}'); p=n.p; info=n.a('ShaderNodeObjectInfo')
    if cls==8:
        key=(m['u']['tC']['tex'],m['u']['tM']['tex'],m['nor'],tuple(u['uA']),tuple(u['uB']),tuple(u['uHt']),tuple(u['uK']),u['uGrey'])
        if key not in at: h,w,a,b,c,d,fl=atlas(i,m); at[key]=(newim(f'c{i}',a,h,w),newim(f's{i}',b,h,w),newim(f'k{i}',c,h,w,False),newim(f'n{i}',d,h,w,False),fl); raws.clear(); gc.collect()
        ic,ir,ik,inn,fl=at[key]; uv=n.uv(flip=fl); tc,tr,tk,tn=[n.tex(q,uv) for q in (ic,ir,ik,inn)]; ks=n.a('ShaderNodeSeparateColor'); n.l(tk.outputs[0],ks.inputs[0]); add=n.a('ShaderNodeVectorMath',operation='MULTIPLY_ADD'); n.l(tc.outputs[0],add.inputs[0]); n.l(info.outputs['Color'],add.inputs[1]); n.l(tr.outputs[0],add.inputs[2]); base,rough=dirt(n,add.outputs[0],ks.outputs[1],u); n.put(p.inputs['Base Color'],base); n.put(p.inputs['Roughness'],rough); n.l(tr.outputs[1],p.inputs['Alpha'])
        n.put(p.inputs['Subsurface Weight'],n.math('MULTIPLY',ks.outputs[0],.30)); p.inputs['Subsurface Radius'].default_value=(1,.32,.16); p.inputs['Subsurface Scale'].default_value=.007; n.put(p.inputs['Sheen Weight'],n.math('MULTIPLY',ks.outputs[2],.35)); p.inputs['Sheen Roughness'].default_value=.45; p.inputs['Sheen Tint'].default_value=(.75,.68,.55,1)
        d=n.tex(im(u['tD']['tex']),n.uv((34,42))); dv=n.a('ShaderNodeVectorMath',operation='SUBTRACT'); n.l(d.outputs[0],dv.inputs[0]); dv.inputs[1].default_value=(.5,.5,.5); q=n.a('ShaderNodeVectorMath',operation='SCALE'); n.l(dv.outputs[0],q.inputs[0]); n.put(q.inputs['Scale'],n.math('MULTIPLY',ks.outputs[2],.42)); ad=n.a('ShaderNodeVectorMath',operation='ADD'); n.l(tn.outputs[0],ad.inputs[0]); n.l(q.outputs[0],ad.inputs[1]); nm=n.a('ShaderNodeNormalMap'); nm.uv_map='UV'; n.l(ad.outputs[0],nm.inputs[1]); n.l(nm.outputs[0],p.inputs['Normal']); return n.m
    T={1:(u['uSk'],.52,0),2:(u['uH'],.6,0),3:((.055,.040,.030),.42,0),4:(u['uE'],.46,.55),6:((.032,.034,.033),.38,0)}.get(cls,(u['uC2'],.93,0)); v=n.noise(31,u['uSeed']); base=n.mix(1,T[0],n.mix(v,(.72,.72,.72),(1.12,1.12,1.12)),'MULTIPLY'); r=T[1]; base,r=dirt(n,base,n.math('ADD',r,0),u); n.put(p.inputs['Base Color'],base); n.put(p.inputs['Roughness'],r); p.inputs['Metallic'].default_value=T[2]
    if cls==1: p.inputs['Subsurface Weight'].default_value=.3; p.inputs['Subsurface Radius'].default_value=(1,.32,.16); p.inputs['Subsurface Scale'].default_value=.007
    if cls in (3,4): b=n.a('ShaderNodeBump'); b.inputs['Strength'].default_value=.12; b.inputs['Distance'].default_value=.002; n.put(b.inputs['Height'],n.noise(240,1)); n.l(b.outputs[0],p.inputs['Normal'])
    return n.m
def std(i,m):
    n=N(f's{i}'); p=n.p; info=n.a('ShaderNodeObjectInfo'); base=n.mix(1,m['color'],info.outputs['Color'],'MULTIPLY'); T=man['tex']; mt=None; g=lambda k:n.uv(T[k]['rep'],T[k]['off'],T[k]['flip'])
    if m['map']>=0: mt=n.tex(im(m['map']),g(m['map'])); base=n.mix(1,base,mt.outputs[0],'MULTIPLY')
    if m['vc']: vc=n.a('ShaderNodeVertexColor',layer_name='Col'); base=n.mix(1,base,vc.outputs[0],'MULTIPLY')
    if m['type']=='MeshBasicMaterial':
        e=n.a('ShaderNodeEmission'); n.put(e.inputs[0],base); e.inputs[1].default_value=.6; n.l(e.outputs[0],n.o.inputs[0]); return n.m
    n.put(p.inputs['Base Color'],base); p.inputs['Roughness'].default_value=min(1,m['rough']); p.inputs['Metallic'].default_value=m['metal']
    if m['arm']>=0:
        a=n.tex(im(m['arm']),g(m['arm'])); s=n.a('ShaderNodeSeparateColor'); n.l(a.outputs[0],s.inputs[0]); n.put(p.inputs['Roughness'],n.math('MULTIPLY',s.outputs[1],m['rough'],clamp=True)); n.put(p.inputs['Metallic'],n.math('MULTIPLY',s.outputs[2],m['metal'],clamp=True))
    if m['nor']>=0: a=n.tex(im(m['nor']),g(m['nor'])); nm=n.a('ShaderNodeNormalMap'); nm.uv_map='UV'; nm.inputs[0].default_value=abs(m['ns']); n.l(a.outputs[0],nm.inputs[1]); n.l(nm.outputs[0],p.inputs['Normal'])
    if max(m['em'])>0:
        q=n.mix(1,m['em'],n.tex(im(m['emap']),g(m['emap'])).outputs[0],'MULTIPLY') if m['emap']>=0 else None; n.put(p.inputs['Emission Color'],q if q is not None else (*m['em'],1)); p.inputs['Emission Strength'].default_value=1
    if m['transp'] or m['at']:
        al=n.math('ADD',m['op'] if m['op'] is not None else 1,0)
        if m['amap']>=0: s=n.a('ShaderNodeSeparateColor'); n.l(n.tex(im(m['amap']),g(m['amap'])).outputs[0],s.inputs[0]); al=n.math('MULTIPLY',al,s.outputs[1])
        if mt is not None: al=n.math('MULTIPLY',al,mt.outputs[1])
        n.put(p.inputs['Alpha'],al)
    if m['kind']=='canvas': p.inputs['Transmission Weight'].default_value=0; tr=n.a('ShaderNodeBsdfTranslucent'); n.put(tr.inputs[0],base); mx=n.a('ShaderNodeMixShader'); mx.inputs[0].default_value=.45; n.l(p.outputs[0],mx.inputs[1]); n.l(tr.outputs[0],mx.inputs[2]); n.l(mx.outputs[0],n.o.inputs[0])
    return n.m
CLS=[8,0,1,2,3,4,5,6]; meshes={}; seen=set()
def mesh(gi,mi):
    m=man['mats'][mi]; key=(gi,mi if m['kind']=='real' else -1)
    if key in meshes: return meshes[key]
    g=man['geos'][gi]; P=F(g['p']); n=len(P)//3; ix=I(g['i']); ix=ix[:len(ix)//3*3].reshape(-1,3)[:,[0,2,1]].astype(np.int32); ix=ix[(ix[:,0]!=ix[:,1])&(ix[:,1]!=ix[:,2])&(ix[:,0]!=ix[:,2])&(ix.max(1)<n)]; me=bpy.data.meshes.new(f'g{gi}'); me.vertices.add(n); me.vertices.foreach_set('co',P); t=len(ix); me.loops.add(t*3); me.loops.foreach_set('vertex_index',ix.ravel()); me.polygons.add(t); me.polygons.foreach_set('loop_start',np.arange(0,t*3,3,dtype=np.int32)); me.polygons.foreach_set('use_smooth',np.ones(t,bool))
    if 'uv' in g: uv=F(g['uv']).reshape(-1,2)[ix.ravel()]; l=me.uv_layers.new(name='UV'); l.data.foreach_set('uv',np.ascontiguousarray(uv).ravel())
    if 'c' in g: c=F(g['c']).reshape(n,-1); q=np.ones((n,4),np.float32); q[:,:3]=c[:,:3]; a=me.color_attributes.new('Col','FLOAT_COLOR','POINT'); a.data.foreach_set('color',q.ravel())
    if m['kind']=='real' and 'm' in g:
        k=np.rint(F(g['m'])).astype(np.int32)[ix[:,0]]; k=np.where(k>7,8,k); used=[c for c in CLS if (k==c).any()]; pi=np.zeros(t,np.int32)
        for s,c in enumerate(used): me.materials.append(mat(mi,c)); pi[k==c]=s
        me.polygons.foreach_set('material_index',pi)
    me.update(calc_edges=True); q=me.attributes.new('custom_normal','FLOAT_VECTOR','POINT'); q.data.foreach_set('vector',F(g['n'])); meshes[key]=me; return me
mm={}
def mat(i,c=None):
    k=(i,c)
    if k not in mm: m=man['mats'][i]; mm[k]=real(i,m,c) if m['kind']=='real' else std(i,m)
    return mm[k]
near={}; cp=np.array(man['cam'][12:15])
for d in man['draws']:
    e=d['x']; g=man['geos'][d['g']]; v=np.frombuffer(buf,np.float32,3,int(g['p'][0])+12*(int(g['p'][1])//6)); w0=np.array([e[0]*v[0]+e[4]*v[1]+e[8]*v[2]+e[12],e[1]*v[0]+e[5]*v[1]+e[9]*v[2]+e[13],e[2]*v[0]+e[6]*v[1]+e[10]*v[2]+e[14]]); near[d['m']]=min(near.get(d['m'],99),float(np.linalg.norm(w0-cp)))
sc=bpy.context.scene; col=sc.collection; X=lambda e:Matrix([[e[0],e[4],e[8],e[12]],[e[1],e[5],e[9],e[13]],[e[2],e[6],e[10],e[14]],[e[3],e[7],e[11],e[15]]])
for k,d in enumerate(man['draws']):
    if (d['g'],d['m']) not in seen: seen.add((d['g'],d['m'])); print('new',k,d['g'],d['m'],man['mats'][d['m']]['kind'],int(man['geos'][d['g']]['p'][1])//3,flush=True)
    if d.get('herd') and math.dist(d['x'][12:15],cp)>62: continue
    me=mesh(d['g'],d['m']); m=man['mats'][d['m']]; o=bpy.data.objects.new(f'd{k}',me); o.matrix_world=C@X(d['x']); o.color=(*d['t'],1); col.objects.link(o)
    if m['kind']!='real' or not len(me.materials):
        if not len(me.materials): me.materials.append(None)
        o.material_slots[0].link='OBJECT'; o.material_slots[0].material=mat(d['m'],8 if m['kind']=='real' else None)
    if not d['s'] and m['transp']: o.visible_shadow=False
    if k in (900,1000,1010,1020,1030,1040,1060) or k%150==0: print('at',k,mem(),len(meshes),len(mm),'%.0fs'%(time.time()-t0),flush=True)
print('objects',len(man['draws']),'meshes',len(meshes),'materials',len(mm),'%.0fs'%(time.time()-t0))
cd=bpy.data.cameras.new('cam'); cd.sensor_fit='VERTICAL'; cd.angle_y=math.radians(man['fov']); cd.clip_start=man['near']; cd.clip_end=2000; co=bpy.data.objects.new('cam',cd); co.matrix_world=C@X(man['cam']); col.objects.link(co); sc.camera=co
for l in man['lights']:
    if l['type']=='DirectionalLight': s=bpy.data.lights.new('sun','SUN'); s.energy=l['int']; s.color=l['color']; s.angle=math.radians(1.2); o=bpy.data.objects.new('sun',s); d=C.to_3x3()@(Vector(l['pos'])-Vector(l['to'])); o.rotation_euler=d.to_track_quat('Z','Y').to_euler(); col.objects.link(o)
    elif l['type']=='PointLight' and l['int']>0: s=bpy.data.lights.new('p','POINT'); s.energy=l['int']*4*math.pi; s.color=l['color']; s.shadow_soft_size=.08; o=bpy.data.objects.new('p',s); o.location=C.to_3x3()@Vector(l['pos']); col.objects.link(o)
bpy.ops.wm.save_as_mainfile(filepath=OUT,compress=False); print('saved %.0fs'%(time.time()-t0))
