import rooms as RM
def calm():   # the lantern's own metal stands a hand from the flame and burnt out white: the lamp's light passes it by, only the flame one sees and the walls light it
    q=bpy.data.objects['lantern']; q.visible_shadow=False; k=bpy.data.collections.new('lit'); [k.objects.link(o) for o in bpy.data.objects if o.type=='MESH' and o.name not in('lantern','lantern_glass')]
    for o in bpy.data.objects:
        if o.type=='LIGHT' and o.data.type=='POINT' and not o.hide_render: o.light_linking.receiver_collection=k
if what!='props':
    T.land(); H=T.town(); BR=T.bridge(); before=set(bpy.data.objects); CK=T.clock(); CLK=[o for o in bpy.data.objects if o not in before]; m=MB(); R=random.Random(7)
    for k in range(4):
        s=(-1,1)[k%2]; e=(-1,1)[k//2]
        for i in range(12): T.poplar(m,e*(52+i*7.5+R.uniform(-1,1)),s*(21+R.uniform(-1.5,1.5)),0,R.uniform(12,17),R)
    m.obj('trees'); [model('street_lamp_01',(x,s*12.2,0),0 if s<0 else math.pi,1) for s in (-1,1) for x in (-20.8,-12.6,4.2,19.9,27.4)]
    his=RM.room(True); hers=RM.room(False); UP=T.UP; F=17
    EXP=1.5; INH=lambda x,y,z:(-x,-F-y,UP+z); INE=lambda x,y,z:(x,F+y,UP+z); fh,fe=RM.flame_at(True),RM.flame_at(False); LH=light('POINT',(-fh.x,-F-fh.y,fh.z),30,WARM,.012); LE=light('POINT',(fe.x,F+fe.y,fe.z),30,WARM,.012)
if what=='day': sky((.55,.65,.8),1.0); light('SUN',(0,0,50),3.2,(1,.93,.82),.02,to=(28,34,0)); cam((-62,-4,24),(8,2,0),32)
else: sky((.030,.050,.085),.55); light('SUN',(0,0,50),.34,(.55,.70,1),.02,to=(22,14,24))
if what=='river': cam((-28,-1.2,3.6),(10,.6,2.2),24)
if what=='his': cam(INH(-.47,3.66,1.60),INH(-.52,.40,1.08),21.5)
if what=='hers': cam(INE(.42,3.10,1.56),INE(.20,.40,1.08),21.5)
if what=='seen': cam((.10,-F-.30,UP+1.52),(.02,F+.5,UP+1.16),410)
if what=='cellar':
    keep=set(bpy.data.objects); c=RM.cellar(H,[BR]+CLK)
    for o in keep: o.hide_render=True
    light('POINT',(-.42,.55,1.60+.125),36,WARM,.013); cam((-.52,-1.72,1.92),(.05,.62,1.16),21); calm()
if what=='cash':
    keep=set(bpy.data.objects); c=RM.cellar(H,[BR]+CLK)
    for o in keep: o.hide_render=True
    light('POINT',(.1,.1,1.725),15,WARM,.013); cam((.25,-.75,1.25),(.66,-.25,.82),35)
if what=='closeup':
    keep=set(bpy.data.objects); c=RM.cellar(H,[BR]+CLK)
    for o in keep: o.hide_render=True
    light('POINT',(-.36,.62,1.80+.125),40,WARM,.013); cam((-.25,-.75,1.30),(.12,.02,.85),32); bpy.data.objects['lantern'].visible_shadow=False
    print('541|',[(o.name,[round(v,3) for v in o.matrix_world.translation],o.hide_render) for o in bpy.data.objects if o.name.startswith('small_') and ('bridge' in o.name or 'clock' in o.name)])

if what=='his2': cam(INH(-.07-1.22,RM.IN+.86+.98,1.22),INH(-.07-.24,RM.IN+.86-.05,.97),32)   # where the film of him stands: his body and hand are not here, only the room
if what=='hers2': cam(INE(-1.05,.55,1.12),INE(.25,1.75,.98),32)
