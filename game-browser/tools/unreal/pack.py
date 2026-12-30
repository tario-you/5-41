# blender -b --factory-startup --python pack.py -- DIR PUB OUT : turns one moment frozen by ../light/lift.mjs into OUT/scene.gltf, which Unreal imports as a level
# DIR holds scene.json, scene.bin and browser.png; PUB is ../../public. Same axes and metres as the game. People keep their pose; their dyed clothes are painted into one sheet each.
import bpy, sys, json, os, re, math, shutil, numpy as np
D,PUB,OUT=sys.argv[sys.argv.index('--')+1:][:3]; HERE=os.path.dirname(os.path.abspath(__file__)); os.makedirs(OUT+'/tex',exist_ok=True)
src=open(HERE+'/../light/imp.py').read(); sys.argv=['x','--',D,PUB,OUT]; exec(src[:src.index('detail=None')].replace("open(D+'/scene.json')","open(D+'/scene.json')"))   # its readers and its cloth dyer (atlas)
near={}; cp=np.array(man['cam'][12:15])
for d in man['draws']: near[d['m']]=min(near.get(d['m'],99),float(np.linalg.norm(np.array(d['x'][12:15])-cp)))
G={'asset':{'version':'2.0','generator':'5:41 pack.py'},'extensionsUsed':['KHR_lights_punctual','KHR_texture_transform','KHR_materials_emissive_strength','KHR_materials_unlit'],'scene':0,'nodes':[],'meshes':[],'materials':[],'accessors':[],'bufferViews':[],'textures':[],'images':[],'samplers':[{'wrapS':10497,'wrapT':10497,'magFilter':9729,'minFilter':9987}],'cameras':[],'extensions':{'KHR_lights_punctual':{'lights':[]}}}
bin_=open(OUT+'/scene.bin','wb'); at_=0
def put(a,tgt,kind,comp,mm=False):
    global at_
    b=a.tobytes(); G['bufferViews'].append({'buffer':0,'byteOffset':at_,'byteLength':len(b),'target':tgt}); bin_.write(b); p=-len(b)%4; bin_.write(b'\0'*p); at_+=len(b)+p
    e={'bufferView':len(G['bufferViews'])-1,'componentType':comp,'count':len(a) if a.ndim>1 else a.size,'type':kind}
    if mm: e['min']=a.min(0).tolist(); e['max']=a.max(0).tolist()
    G['accessors'].append(e); return len(G['accessors'])-1
texs={}
def tex(file,name):
    if name not in texs:
        o=f'{OUT}/tex/{name}'
        if file!=o: shutil.copyfile(file,o)
        G['images'].append({'uri':'tex/'+name}); G['textures'].append({'source':len(G['images'])-1,'sampler':0,'name':name}); texs[name]=len(G['textures'])-1
    return texs[name]
def ref(i,**k):   # a game texture, with its own repeat
    t=man['tex'][i]
    if 'none' in t: return None
    f=path(t); r={'index':tex(f,re.sub(r'[^\w.-]','_',t['url'].strip('/').replace('assets/','').replace('/','-')) if 'url' in t else f'{TAG}-{i}.png'),**k}; sx,sy=t['rep']; ox,oy=t['off']; oy=1-sy-oy if t['flip'] else oy
    if (sx,sy,ox,oy)!=(1,1,0,0): r['extensions']={'KHR_texture_transform':{'scale':[sx,sy],'offset':[ox,oy]}}
    return r
TAG=os.path.basename(D.rstrip('/')); T8=[1,1,1]
def save(a,name,col):   # rows arrive bottom first, as Blender keeps them
    m=newim(name,a,*a.shape[:2],col); m.filepath_raw=f'{OUT}/tex/{name}.png'; m.file_format='PNG'; m.save(); bpy.data.images.remove(m); return tex(f'{OUT}/tex/{name}.png',name+'.png')
sheets={}
def person(i,m,c,t):
    u=m['u']; flat={1:(u['uSk'],.52,0),2:(u['uH'],.6,0),3:((.055,.040,.030),.42,0),4:(u['uE'],.46,.55),6:((.032,.034,.033),.38,0)}
    if c!=8: q=flat.get(c,(u['uC2'],.93,0)); return {'name':f'{TAG}_{i}_{["","skin","hair","leather","brass","cloth2","iron","cloth3"][c] if c<8 else c}','pbrMetallicRoughness':{'baseColorFactor':[*map(float,np.clip(q[0],0,1)),1],'roughnessFactor':q[1],'metallicFactor':q[2]}}
    k=(i,tuple(t))
    if k not in sheets:
        h,w,a,b,kk,n,fl=atlas(i,m); one=np.ones((h,w,1),np.float32); base=np.clip(a[...,:3]*np.array(t,np.float32)+b[...,:3],0,1); s=f'{TAG}_person{len(sheets)}'
        sheets[k]=(save(np.concatenate([base,b[...,3:]],2),s+'_colour',True),save(np.concatenate([one,kk[...,1:2],one*0,one],2),s+'_orm',False),save(n,s+'_normal',False)); raws.clear()
    q=sheets[k]; return {'name':f'{TAG}_{i}_person','pbrMetallicRoughness':{'baseColorTexture':{'index':q[0]},'metallicRoughnessTexture':{'index':q[1]},'metallicFactor':0},'normalTexture':{'index':q[2]},'alphaMode':'MASK','alphaCutoff':.4,'doubleSided':True}
mats={}
def material(i,c,t):
    m=man['mats'][i]; t=[round(float(v)*6)/6 for v in t]; k=(i,c,tuple(t))
    if k in mats: return mats[k]
    if m['kind']=='real' and c is not None: e=person(i,m,c,t)
    else:
        col=[min(1,max(0,m['color'][j]*t[j])) for j in range(3)]; op=m['op'] if m['op'] is not None else 1; e={'name':f'{TAG}_{i}','pbrMetallicRoughness':{'baseColorFactor':[*col,op],'roughnessFactor':min(1,m['rough']),'metallicFactor':min(1,m['metal'])}}; p=e['pbrMetallicRoughness']
        if m['map']>=0 and (r:=ref(m['map'])): p['baseColorTexture']=r
        if m['arm']>=0 and (r:=ref(m['arm'])): p['metallicRoughnessTexture']=r; e['occlusionTexture']=ref(m['arm'])
        if m['nor']>=0 and (r:=ref(m['nor'],scale=abs(m['ns']))): e['normalTexture']=r
        s=max(m['em'])
        if s>0:
            e['emissiveFactor']=[v/max(1,s) for v in m['em']]
            if s>1: e['extensions']={'KHR_materials_emissive_strength':{'emissiveStrength':s}}
            if m['emap']>=0 and (r:=ref(m['emap'])): e['emissiveTexture']=r
        if m['at']: e['alphaMode']='MASK'; e['alphaCutoff']=m['at']
        elif m['transp']: e['alphaMode']='BLEND'
        if m['side']==2 or m['kind']=='canvas': e['doubleSided']=True
        if m['type']=='MeshBasicMaterial': e.setdefault('extensions',{})['KHR_materials_unlit']={}
        e['extras']={'kind':m['kind'],'alphaMap':m['amap'] if m['amap']>=0 else None}
    G['materials'].append(e); mats[k]=len(G['materials'])-1; return mats[k]
geo={}
def verts(gi,flip):
    k=(gi,flip)
    if k not in geo:
        g=man['geos'][gi]; Pp=F(g['p']).reshape(-1,3); n=F(g['n']).reshape(-1,3).copy(); l=np.linalg.norm(n,axis=1,keepdims=True); n=np.where(l>1e-6,n/np.maximum(l,1e-6),[0,1,0]).astype(np.float32); a={'POSITION':put(Pp.astype(np.float32),34962,'VEC3',5126,True),'NORMAL':put(n,34962,'VEC3',5126)}
        if 'uv' in g: uv=F(g['uv']).reshape(-1,2).copy(); uv[:,1]=1-uv[:,1] if flip else uv[:,1]; a['TEXCOORD_0']=put(np.nan_to_num(uv).astype(np.float32),34962,'VEC2',5126)
        if 'c' in g: c=F(g['c']).reshape(len(Pp),-1)[:,:3]; a['COLOR_0']=put(np.clip(c,0,1).astype(np.float32),34962,'VEC3',5126)
        geo[k]=a
    return geo[k]
idx={}
def tris(gi,c):   # c: one class of a person's mesh, or None for all of it
    if (gi,c) not in idx:
        g=man['geos'][gi]; n=int(g['p'][1])//3; ix=I(g['i']); ix=ix[:len(ix)//3*3].reshape(-1,3); ix=ix[(ix[:,0]!=ix[:,1])&(ix[:,1]!=ix[:,2])&(ix[:,0]!=ix[:,2])&(ix.max(1)<n)] if len(ix) else ix
        if c is not None and len(ix): q=np.rint(F(g['m'])).astype(np.int32)[ix[:,0]]; ix=ix[np.where(q>7,8,q)==c]
        idx[gi,c]=put(ix.astype(np.uint32).ravel(),34963,'SCALAR',5125) if len(ix) else None
    return idx[gi,c]
ms={}; top=[]; count=0
EMPTY='empty' in sys.argv or os.environ.get('EMPTY'); LIVE=set(os.environ.get('LIVE','door,tape,teeth,slide').split(','))   # EMPTY=1: the set without anybody in it, and without the door, which the game builds and unzips itself
for k,d in enumerate(man['draws']):
    if EMPTY and (man['mats'][d['m']]['amap']>=0 or d.get('who') or d.get('herd') or man['mats'][d['m']]['kind']=='real' or d.get('ue') in LIVE or (man['mats'][d['m']]['type']=='MeshBasicMaterial' and man['mats'][d['m']]['map']<0 and min(man['mats'][d['m']]['color'])>.99)): continue
    if d.get('herd') and math.dist(d['x'][12:15],cp)>90: continue
    m=man['mats'][d['m']]; g=man['geos'][d['g']]; real_=m['kind']=='real'; fl=man['tex'][m['u']['tC']['tex']]['flip'] if real_ else next((man['tex'][m[q]]['flip'] for q in('map','nor','arm','emap') if m[q]>=0),1); cl=[8,0,1,2,3,4,5,6] if real_ and 'm' in g else [None]; pr=[]
    for c in cl:
        i=tris(d['g'],c)
        if i is not None: pr.append({'attributes':verts(d['g'],fl),'indices':i,'material':material(d['m'],8 if real_ and c is None else c,d['t'])})
    if not pr: continue
    key=json.dumps(pr,sort_keys=True)
    if key not in ms: G['meshes'].append({'name':f'{TAG}_mesh{len(ms)}','primitives':pr}); ms[key]=len(G['meshes'])-1
    G['nodes'].append({'name':(d.get('ue') or ('person' if real_ else m['kind']))+f'_{k}','mesh':ms[key],'matrix':d['x']}); top.append(len(G['nodes'])-1); count+=1
def aim(p,to):   # a node whose -Z looks from p to `to`
    z=np.array(p,float)-np.array(to,float); z/=np.linalg.norm(z); x=np.cross([0,1,0],z); x=x/np.linalg.norm(x) if np.linalg.norm(x)>1e-6 else np.array([1,0,0]); y=np.cross(z,x); return [*x,0,*y,0,*z,0,*map(float,p),1]
for l in man['lights']:
    k={'DirectionalLight':'directional','PointLight':'point','SpotLight':'spot'}.get(l['type'])
    if not k or l['int']<=0: continue
    q={'type':k,'color':[min(1,v) for v in l['color']],'intensity':l['int'],'name':l['type']}
    if k!='directional' and l['dist']: q['range']=l['dist']
    if k=='spot': q['spot']={'outerConeAngle':min(l['angle'],1.55),'innerConeAngle':min(l['angle'],1.55)*.5}
    L=G['extensions']['KHR_lights_punctual']['lights']; L.append(q); G['nodes'].append({'name':l['type'],'matrix':[float(v) for v in aim(l['pos'],l.get('to') or [l['pos'][0],l['pos'][1]-1,l['pos'][2]])],'extensions':{'KHR_lights_punctual':{'light':len(L)-1}}}); top.append(len(G['nodes'])-1)
G['cameras'].append({'type':'perspective','perspective':{'yfov':math.radians(man['fov']),'znear':man['near'],'zfar':man['far'],'aspectRatio':1512/860}}); G['nodes'].append({'name':'his_eyes','camera':0,'matrix':man['cam']}); top.append(len(G['nodes'])-1); G['scenes']=[{'nodes':top,'name':TAG}]
bin_.close(); G['buffers']=[{'uri':'scene.bin','byteLength':at_}]
if not G['extensions']['KHR_lights_punctual']['lights']: del G['extensions']; G['extensionsUsed'].remove('KHR_lights_punctual')
s=json.dumps(G); G['extensionsUsed']=[e for e in G['extensionsUsed'] if s.count(e)>1]; json.dump(G,open(OUT+'/scene.gltf','w'),separators=(',',':'))
json.dump({k:man.get(k) for k in('fog','env','bg','rot','sun','ae','post','cam','fov','lights')},open(OUT+'/look.json','w'),indent=1); shutil.copyfile(D+'/browser.png',OUT+'/browser.png')
tri=sum(G['accessors'][p['indices']]['count']//3 for n in G['nodes'] if 'mesh' in n for p in G['meshes'][n['mesh']]['primitives'])
print(f'PACKED {TAG}: {count} things, {len(G["meshes"])} meshes, {tri} triangles, {len(G["materials"])} surfaces, {len(G["images"])} pictures, {at_/1048576:.0f} MB of shapes')
