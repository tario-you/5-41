# export.py : every piece of the town as a file of its own, each standing where it turns or hangs from. blender -b -P export.py [-- names]
import sys; sys.path.insert(0,'/tmp/541/s/903036210996/scratchpad/town')
from kit import *; import kit, town as T, rooms as RM, json
OUT='/tmp/541/541u/pack/props/'; want=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
_model=kit.model; kit.model=RM.model=lambda *a,**k:bpy.data.objects.new('not_here',None)   # what is a model already comes in by its own way
def plain(n):   # only a name: the surfaces are made over there
    m=bpy.data.materials.get(n) or bpy.data.materials.new(n); m.use_nodes=True; return m
kit.mat=plain
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; random.seed(541); I=Matrix.Identity(4)
T.land(); H=T.town(); T.bridge(); T.clock(); m=MB(); R=random.Random(7)
for k in range(4):
    s=(-1,1)[k%2]; e=(-1,1)[k//2]
    for i in range(12): T.poplar(m,e*(52+i*7.5+R.uniform(-1,1)),s*(21+R.uniform(-1.5,1.5)),0,R.uniform(12,17),R)
m.obj('trees'); O=bpy.data.objects; town_=set(O)
his=RM.room(True); hers=RM.room(False); RM.cellar(H,[o for o in O if o.name=='bridge']+[o for o in O if o.name in('clock',) or o.name.startswith(('dial','hand_'))])
bpy.context.view_layer.update(); L=[]; put={}; ch=bpy.data.materials.get('lamp_china'); ch and ch.node_tree and ch.node_tree.nodes.clear()   # only its name goes along
def out(name,objs,at=I):   # at: where its own nought lies
    objs=[o for o in objs if o is not None and o.type=='MESH']; assert objs,name; put[name]=[list(r) for r in at]
    if want and not any(name.startswith(w) for w in want): return
    dg=bpy.context.evaluated_depsgraph_get(); mats=[]; vs=[]; fs=[]; mi=[]; uv=[]; no=[]; inv=at.inverted()
    for o in objs:
        ev=o.evaluated_get(dg); me=ev.to_mesh(); M=inv@o.matrix_world; N=M.to_3x3().inverted().transposed(); flip=M.to_3x3().determinant()<0; base=len(vs); vs+=[tuple(M@v.co) for v in me.vertices]; u=me.uv_layers.active; cn=[Vector(c.vector) for c in me.corner_normals]
        names=[(s.material.name if s.material else 'dark') for s in o.material_slots] or ['dark']; idx=[]
        for n in names:
            if n not in mats: mats.append(n)
            idx.append(mats.index(n))
        for p in me.polygons:
            li=list(p.loop_indices); li=li[::-1] if flip else li; fs.append([base+me.loops[i].vertex_index for i in li]); mi.append(idx[min(p.material_index,len(idx)-1)]); uv+=[tuple(u.data[i].uv) if u else (0,0) for i in li]; no+=[tuple((N@cn[i]).normalized()) for i in li]
        ev.to_mesh_clear()
    used=sorted(set(mi)); mats=[mats[i] for i in used]; mi=[used.index(i) for i in mi]
    q=bpy.data.meshes.new(name); q.from_pydata(vs,[],fs); q.uv_layers.new(name='UVMap').data.foreach_set('uv',[c for p in uv for c in p]); [q.materials.append(bpy.data.materials.get(n) or bpy.data.materials.new(n)) for n in mats]; q.polygons.foreach_set('material_index',mi); q.polygons.foreach_set('use_smooth',[True]*len(q.polygons)); q.normals_split_custom_set(no); q.update()
    o=bpy.data.objects.new('X_'+name,q); sc.collection.objects.link(o); [x.select_set(False) for x in bpy.context.selected_objects]; o.select_set(True); bpy.context.view_layer.objects.active=o; d=OUT+'tw_'+name; os.makedirs(d,exist_ok=True)
    bpy.ops.export_scene.gltf(filepath=f'{d}/tw_{name}.glb',export_format='GLB',use_selection=True,export_yup=True,export_apply=False,export_animations=False,export_normals=True,export_tangents=False,export_materials='EXPORT'); L.append((name,len(q.polygons),mats)); bpy.data.objects.remove(o)
g=lambda *n:[O[k] for k in n]; pre=lambda *p:[o for o in O if o.name.startswith(p)]
out('land',g('land')); out('water',g('water')); out('trees',g('trees')); out('bridge',g('bridge')); out('clock',g('clock')+pre('dial'))
out('hand_hour',g('hand_hour0'),O['hand_hour0'].matrix_world); out('hand_minute',g('hand_minute0'),O['hand_minute0'].matrix_world)
B=H[T.BAKERY]; bw=B.matrix_world.copy(); seat={('e',4),('e',5)}
out('row_his',[h for k,h in H.items() if k[1]<5 and k not in seat]); out('row_hers',[h for k,h in H.items() if k[1]>4 and k not in seat and k!=T.BAKERY]); out('house_his',[H[('e',4)]],H[('e',4)].matrix_world.copy()); out('house_hers',[H[('e',5)]],H[('e',5)].matrix_world.copy())
# the bakery in four pieces, for the shell. Its nought: on the quay at the middle of its front
def part(o,f,name):
    c=o.copy(); c.data=o.data.copy(); c.name=name; sc.collection.objects.link(c); import bmesh; b=bmesh.new(); b.from_mesh(c.data); keep=lambda p:f(p,c.data.materials[p.material_index].name); bmesh.ops.delete(b,geom=[p for p in b.faces if not keep(p)],context='FACES'); b.to_mesh(c.data); b.free(); bpy.context.view_layer.update(); return c
w=T.STANDS[T.BAKERY][1]; stack=lambda p:p.calc_center_median().x<-w/2+1.6 and p.calc_center_median().y>6.75 and p.calc_center_median().y<8.25 and p.calc_center_median().z>2.9 
kind=lambda p,n:'chimney' if stack(p) and n in('brick_dark','clay','stone') else 'roof' if n in('tile','tile_old','slate') or (n=='planks_dark' and p.calc_center_median().z>5) or (n=='zinc' and p.calc_center_median().z>5) else 'wood' if n.startswith('paint') or n in('planks_dark','glass','crust','oven','dark','iron') else 'walls'
for k in ('walls','roof','chimney','wood'): out('bakery_'+k,[part(B,lambda p,n:kind(p,n)==k,'bk_'+k)],bw)
for who,e in (('his',his),('her',hers)):
    W=e.matrix_world.copy(); up=W@Matrix.Translation((0,0,T.UP)); out(who+'_room',g(who+'_room'),W); out(who+'_doorframe',g(who+'_doorframe'),W); out(who+'_window_glass',g(who+'_window_glass'),W); out(who+'_door',g(who+'_door'),O[who+'_door'].matrix_world.copy())
    for n in ('_table','_board','_chair'): out(who+n,g(who+n),O[who+n].matrix_world.copy())
    for n in ('','_glass','_flame'): out(who+'_lamp'+n,g(who+'_lamp'+n),O[who+'_lamp'].matrix_world.copy())
out('field_glasses',g('field_glasses'),O['field_glasses'].matrix_world.copy()); out('opera_glasses',g('opera_glasses'),O['opera_glasses'].matrix_world.copy()); out('bedding',g('blanket','pillow'),his.matrix_world.copy()); out('stove',g('stove'),hers.matrix_world.copy()); out('curtains',g('curtains'),hers.matrix_world.copy())
for c in 'PNRBQKpnrbqk':
    RM.man(c); bpy.context.view_layer.update(); dgx=None; out('man_'+('w' if c.isupper() else 'b')+c.lower(),[RM.MEN[c]])
out('cellar',g('cellar')); out('casks',g('casks')); out('cellar_table',g('cellar_table','cellar_board')); out('cellar_town',[o for o in O if o.name.startswith('small_') and 'hand_minute' not in o.name]); out('telephone',g('telephone','telephone_metal'),O['telephone'].matrix_world.copy()); [out('lantern'+n,g('lantern'+n),O['lantern'].matrix_world.copy()) for n in ('','_glass','_flame')]; out('money',g('money'))
for name,src,at,mp in (('bed','old_bed_frame',his.matrix_world@Matrix.Translation((RM.BEDX,1.50,T.UP)),dict(old_bed_frame='bed_paint')),('street_lamp','street_lamp_01',I,dict(street_lamp_01='lamp_iron',street_lamp_01_glass='pane',street_lamp_01_bulb='dark'))):
    before=set(bpy.data.objects); _model(src,(0,0,0)); new=[o for o in bpy.data.objects if o not in before]; bpy.context.view_layer.update()
    for o in new:
        for s in o.material_slots: k=mp.get(s.material.name.split('.')[0],'dark'); s.link='OBJECT'; s.material=plain(k)
    out(name,new); put[name]=[list(r) for r in at]
men=[]
for who,e in (('his',his),('her',hers)): men+=[(who,o.name[2],[round(v,4) for v in o.matrix_world.translation],round(o.matrix_world.to_euler().z,3),1) for o in O if o.name.startswith('m_') and o.parent is e]
men+=[('cellar',o.name[2],[round(v,4) for v in o.matrix_world.translation],round(o.matrix_world.to_euler().z,3),round(o.matrix_world.to_scale().z,3)) for o in O if o.name.startswith('s_')]
J_=dict(put=put,men=men,used={**(json.load(open(OUT+'../town.json')).get('used',{}) if want else {}),**{l[0]:l[2] for l in L}}); json.dump(J_,open(OUT+'../town.json','w'))
print('541|',len(L),'pieces',sum(l[1] for l in L),'faces'); [print('541|',*l) for l in L]; print('541| surfaces',sorted({m for l in L for m in l[2]}))
