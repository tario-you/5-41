# bakery.py : the bakery's own numbers, read out of the finished model: openings, surfaces and where their pictures lie, roof
import sys; sys.path.insert(0,'/tmp/541/s/903036210996/scratchpad/town')
from kit import *; import kit, town as T, json
def plain(n): m=bpy.data.materials.get(n) or bpy.data.materials.new(n); return m
kit.mat=T.mat=plain; bpy.ops.wm.read_factory_settings(use_empty=True)
old=T.facade
def spy(m,w,z1,holes,skin,**k): print('541| facade width',w,'to',z1,'skin',skin); [print('541| hole',[round(v*100,1) for v in h[:4]]) for h in holes]; return old(m,w,z1,holes,skin,**k)
T.facade=spy; H=T.town(); B=H[T.BAKERY]; print('541| stands at',[round(v,3) for v in B.location],'seed paint',[m.name for m in B.data.materials])
me=B.data; u=me.uv_layers.active.data; by={}
for p in me.polygons:
    n=me.materials[p.material_index].name; by.setdefault(n,[]).append(p)
for n,ps in by.items():
    vs=[me.vertices[i].co for p in ps for i in p.vertices]; lo=[round(min(v[k] for v in vs)*100,1) for k in range(3)]; hi=[round(max(v[k] for v in vs)*100,1) for k in range(3)]; print('541| surface',n,len(ps),'faces from',lo,'to',hi)
seen=set()
for n in ('render_cream','tile','brick_dark','stone'):
    for p in by.get(n,[]):
        nr=tuple(round(v,2) for v in p.normal)
        if (n,nr) in seen or len(seen)>40: continue
        seen.add((n,nr)); k=S[n][2]; l=p.loop_indices[0]; c=me.vertices[me.loops[l].vertex_index].co; print('541| laid',n,nr,'at',[round(v*100,1) for v in c],'picture',[round(q,4) for q in u[l].uv],'one is',k)
for nb in (('c',5),('e',5),('b',5),('a',5)): o=H[nb]; w=o.bound_box; print('541|',nb,'from',round(o.location.x+min(v[0] for v in w),2),'to',round(o.location.x+max(v[0] for v in w),2))
