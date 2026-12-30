# rooms.py : the two rooms over the river, the cellar, and every thing in them. A room is built as its house is: the river at y<0, the wall with the window at y 0 to .36, the floor at UP
from kit import *
from town import UP,CEIL,facade,FILES,ROWS
POS='5rk1/p1q1bpp1/1p5p/3p4/8/1QPB1P2/PP6/2KR4'   # the filmed game (faces.md), before f3-f4 Be7-d6 Qb3xd5 Bd6xf4+ Kc1-b1 Qc7-c4: d5 the bakery, f4 the stretcher bearer, c4 the house with the cellar
WS=.56; SQ=.058   # how low the window begins, so that who looks over sees the men on the table; a square of the two boards
SILL=.74
REAL=model   # the export puts a stand-in in its place; the china lamp comes along all the same
FOOT=[(.0,0),(6.6,0),(6.75,.12),(6.75,.55),(6.55,.7),(6.2,.8),(4.6,1.5),(2.6,2.9),(1.75,4.6),(1.45,7.0),(1.45,10.4),(1.7,11.4),(2.6,12.2),(4.7,12.9),(5.15,13.2),(5.2,13.35),(5.2,13.8),(5.32,13.9),(5.2,14.0),(5.2,16.6),(5.32,16.7),(5.2,16.8),(5.2,17.2),(5.1,17.4),(4.6,17.75),(2.5,18.6),(1.9,18.8),(0,18.9)]
BURN=[(1.9,18.7),(2.05,18.8),(2.05,19.5),(1.8,19.7),(1.8,20.3),(2.7,20.8),(3.1,21.3),(3.1,22.1),(2.95,22.2),(1.6,22.4),(.55,23.2),(.5,23.9),(0,23.9)]
CHIM=[(2.75,22.0),(2.75,22.9),(3.0,24.0),(3.45,25.7),(3.4,27.4),(2.75,29.6),(2.15,32.0),(1.95,35.0),(1.95,41.5),(2.02,41.8)]
FLAM=[(0,0),(.62,.15),(.98,.7),(1.02,1.3),(.80,2.0),(.42,2.9),(.16,3.6),(0,4.1)]
def lamp(name,at,col=None,tin=False,turn=0):   # the two filmed lamps: his of plain tin, hers of painted china on a brass foot; the burner, the chimney and the flame are the same
    k=1.0 if tin else 1.12; base=18.7 if tin else 22.0; sc_=lambda p:[(r*k/100,((z-18.7)*k+base)/100) for r,z in p]; m=MB()
    if tin: m.lathe('tin',[(r/100,z/100) for r,z in FOOT],seg=40)
    m.lathe('brass',sc_(BURN),seg=32); w=((20.4-18.7)*k+base)/100; m.tube('brass',[(.012*k,0,w),(.042*k,0,w)],.0015); m.lathe('brass',[(0,.039*k),(.0095*k,.039*k),(.0095*k,.043*k),(0,.043*k)],(0,0,w),18,'x'); o=m.obj(name if tin else name+'_top',smooth=True,col=col)
    if not tin:
        import bmesh; before=set(bpy.data.objects); e=REAL('vintage_oil_lamp',(0,0,0),math.radians(200),.60); bpy.context.view_layer.update(); new=[q for q in bpy.data.objects if q not in before]; b_=next(q for q in new if q.type=='MESH' and 'glass' not in q.name and 'flame' not in q.name); M=b_.matrix_world.copy(); me=b_.data.copy(); me.transform(M); bm=bmesh.new(); bm.from_mesh(me); bmesh.ops.delete(bm,geom=[f for f in bm.faces if f.calc_center_median().z>.221],context='FACES'); bm.to_mesh(me); bm.free()
        c_=me.materials[0]; c_.name='lamp_china'; body=bpy.data.objects.new(name,me); (col or bpy.context.scene.collection).objects.link(body); [bpy.data.objects.remove(q) for q in new]; [x.select_set(False) for x in bpy.context.selected_objects]; dg=bpy.context.evaluated_depsgraph_get(); q=o.evaluated_get(dg); tm=bpy.data.meshes.new_from_object(q); o.modifiers.clear(); o.data=tm; body.select_set(True); o.select_set(True); bpy.context.view_layer.objects.active=body; bpy.ops.object.join(); o=body
    g=MB(); g.lathe('glass',sc_(CHIM),seg=40); q=g.obj(name+'_glass',smooth=True,col=col); q.parent=o; f=MB(); z0=((23.8-18.7)*k+base)/100; f.lathe('flame',[(r*k/100,z0+z*k/100) for r,z in FLAM],seg=16); e=f.obj(name+'_flame',smooth=True,col=col); e.parent=o; e.scale=(1,.32,1); q.visible_shadow=False; e.visible_shadow=False; o.location=at; o.rotation_euler=(0,0,turn); return o
def flame_at(his): L=HISL if his else HERL; return Vector((L[0],L[1],UP+(.755 if his else .79)+(.255 if his else ((25.5-18.7)*1.12+22)/100)))   # in the room
def table(name,w,d,h,skin='wood_table',col=None):
    m=MB(); n=5; 
    for i in range(n): m.box(skin,(-w/2,-d/2+d*i/n+.0015,h-.028),(w/2,-d/2+d*(i+1)/n-.0015,h))
    a=.055; m.box(skin,(-w/2+a,-d/2+a,h-.12),(w/2-a,-d/2+a+.02,h-.028)); m.box(skin,(-w/2+a,d/2-a-.02,h-.12),(w/2-a,d/2-a,h-.028)); [m.box(skin,(x,-d/2+a,h-.12),(x+.02,d/2-a,h-.028)) for x in (-w/2+a,w/2-a-.02)]
    for x in (-w/2+a,w/2-a):
        for y in (-d/2+a,d/2-a): sx=1 if x<0 else -1; sy=1 if y<0 else -1; m.lathe(skin,[(0,0),(.018,0),(.020,.05),(.027,.30),(.030,h-.20),(.022,h-.185),(.034,h-.17),(.034,h-.15)],(x+sx*.03,y+sy*.03,0),16); m.box(skin,(x+sx*.03-.032,y+sy*.03-.032,h-.16),(x+sx*.03+.032,y+sy*.03+.032,h-.03))
    return m.obj(name,bevel=.0025,col=col)
def chair(name,at,rot,col=None):   # Thonet's No. 14 of 1859: six pieces of bent beech and a seat of cane. It looks along +y
    m=MB(); k='bent'; h=.46; r=.0145; ring=[(.205*math.cos(a),.20*math.sin(a),h) for a in [2*math.pi*i/40 for i in range(41)]]; m.tube(k,ring,.021,8); m.lathe('cane',[(0,h+.006),(.19,h+.004)],seg=36); m.lathe('cane',[(.19,h-.004),(0,h-.006)],seg=36)
    outer=bezier([(-.215,-.26,0),(-.195,-.205,.25),(-.185,-.185,.46),(-.195,-.235,.70),(-.15,-.285,.86),(0,-.305,.905),(.15,-.285,.86),(.195,-.235,.70),(.185,-.185,.46),(.195,-.205,.25),(.215,-.26,0)],10); m.tube(k,outer,r,8)
    inner=bezier([(-.120,-.17,.46),(-.122,-.21,.60),(-.105,-.245,.72),(-.055,-.268,.785),(0,-.274,.80),(.055,-.268,.785),(.105,-.245,.72),(.122,-.21,.60),(.120,-.17,.46)],10); m.tube(k,inner,r*.82,8)
    for s in (-1,1): m.tube(k,bezier([(s*.145,.135,.455),(s*.160,.155,.25),(s*.185,.19,0)],10),[.0165-.004*i/20 for i in range(21)],8)
    m.tube(k,[(.150*math.cos(a),.02+.150*math.sin(a),.235) for a in [2*math.pi*i/36 for i in range(37)]],.0095,8); o=m.obj(name,smooth=True,col=col); o.location=at; o.rotation_euler=(0,0,rot); return o
PROF=dict(p=[(0,0),(.0150,0),(.0155,.0035),(.0145,.0065),(.0125,.0085),(.0130,.011),(.0085,.0155),(.0060,.026),(.0055,.032),(.0098,.0345),(.0090,.0365),(.0055,.0375),(.0080,.041),(.0094,.0455),(.0085,.0505),(.0050,.054),(0,.055)],
 r=[(0,0),(.0185,0),(.019,.004),(.018,.0075),(.0155,.0095),(.016,.0125),(.0115,.017),(.0095,.030),(.0090,.041),(.0125,.0435),(.0120,.046),(.0130,.049),(.0135,.059),(.0105,.059),(.0100,.055),(0,.055)],
 b=[(0,0),(.0178,0),(.0182,.004),(.0172,.0075),(.0148,.0095),(.0152,.0125),(.0100,.018),(.0070,.032),(.0062,.045),(.0122,.0475),(.0115,.0495),(.0065,.051),(.0088,.0555),(.0098,.061),(.0082,.068),(.0040,.0735),(.0026,.075),(.0036,.0775),(.0024,.0800),(0,.0805)],
 q=[(0,0),(.0200,0),(.0205,.0045),(.0195,.0085),(.0168,.0105),(.0172,.014),(.0115,.021),(.0078,.040),(.0068,.058),(.0138,.0605),(.0130,.063),(.0075,.0648),(.0085,.071),(.0118,.082),(.0092,.0815),(.0080,.080),(.0045,.0835),(.0030,.0850),(.0036,.0875),(.0022,.0898),(0,.0900)],
 k=[(0,0),(.0205,0),(.0210,.0045),(.0200,.0085),(.0172,.0105),(.0176,.014),(.0120,.021),(.0084,.042),(.0074,.062),(.0145,.0645),(.0136,.067),(.0080,.0690),(.0090,.076),(.0118,.0865),(.0090,.0905),(.0035,.0915),(0,.0918)])
HEAD=[(-.011,.020),(.0125,.020),(.0105,.029),(.0075,.036),(.0085,.0405),(.0130,.0420),(.0172,.0455),(.0168,.0500),(.0125,.0555),(.0090,.0625),(.0055,.0665),(.0035,.0715),(.0010,.0668),(-.0045,.0650),(-.0095,.0590),(-.0125,.0500),(-.0128,.0400),(-.0125,.0300)]
MEN={}
def man(c):   # one shape of each, used again and again
    if c in MEN: return MEN[c]
    n='boxwood' if c.isupper() else 'ebony'; k=c.lower(); m=MB()
    if k=='n':
        m.lathe(n,[(0,0),(.0182,0),(.0186,.004),(.0176,.0075),(.0152,.0095),(.0156,.0125),(.0130,.0175),(.0118,.0205),(0,.0208)],seg=28); L=[(-.0088,.72),(-.0072,.90),(-.0030,1.0),(.0030,1.0),(.0072,.90),(.0088,.72)]; cx,cz=-.0005,.042; R=[[(cx+(x-cx)*s,t*(1.0 if z<.05 else .72),cz+(z-cz)*(s if z>.021 else 1)) for x,z in HEAD] for t,s in L]
        for a,b in zip(R,R[1:]): N=len(HEAD); [m.poly(n,[a[i],a[(i+1)%N],b[(i+1)%N],b[i]][::-1]) for i in range(N)]
        m.poly(n,R[0]); m.poly(n,R[-1][::-1]); o=m.obj('man_'+c,smooth=True)
    else:
        m.lathe(n,PROF[k],seg=28)
        if k=='k': m.box(n,(-.0018,-.0016,.0905),(.0018,.0016,.1035)); m.box(n,(-.0050,-.0016,.0955),(.0050,.0016,.0990))
        if k=='r': [m.box(n,(-.0022,-.0022,0),(.0022,.0022,.0058),M=Matrix.Rotation(i*math.pi/3,4,'Z')@Matrix.Translation((.0116,0,.0585))) for i in range(6)]
        if k=='q': [m.lathe(n,[(0,0),(.0019,.0010),(.0019,.0026),(0,.0036)],(.0104*math.cos(i*math.pi/4),.0104*math.sin(i*math.pi/4),.0815),8) for i in range(8)]
        o=m.obj('man_'+c,smooth=True)
    o.hide_render=True; MEN[c]=o; return o
def men(fen,at,sq,rot=0,size=1,parent=None,col=None):   # rank 1 at -y before turning
    out=[]; b=Matrix.Translation(at)@Matrix.Rotation(rot,4,'Z')
    for r,row in enumerate(fen.split('/')):
        x=0
        for c in row:
            if c.isdigit(): x+=int(c); continue
            o=man(c).copy(); o.hide_render=False; (col or bpy.context.scene.collection).objects.link(o); j=random.Random(r*8+x); o.matrix_world=b@Matrix.Translation(((x-3.5)*sq+j.uniform(-.002,.002),(3.5-r)*sq+j.uniform(-.002,.002),0))@Matrix.Rotation((0 if c.isupper() else math.pi)+(math.pi/2 if c.lower()=='n' else 0)+j.uniform(-.15,.15),4,'Z')@Matrix.Scale(size,4); o.name='m_'+c; out.append(o); x+=1
    return out
def board(name,at,sq=.050,col=None):   # squares let into a frame, no letters
    m=MB(); h=4*sq; e=.026; t=.020
    for i in range(8):
        for j in range(8): x,y=(i-4)*sq,(j-4)*sq; m.poly('field_d' if (i+j)%2==0 else 'field_l',[(x,y,t),(x+sq,y,t),(x+sq,y+sq,t),(x,y+sq,t)])
    m.box('bent',(-h-e,-h-e,0),(h+e,-h,t+.003)); m.box('bent',(-h-e,h,0),(h+e,h+e,t+.003)); m.box('bent',(-h-e,-h,0),(-h,h,t+.003)); m.box('bent',(h,-h,0),(h+e,h,t+.003)); o=m.obj(name,bevel=.0015,col=col); o.location=at; return o
def glasses(name,at,rot,big=True,col=None):   # field glasses (big) or opera glasses
    m=MB(); L,r0,r1,gap=(.125,.019,.027,.034) if big else (.062,.011,.0185,.0235); k='leather' if big else 'porcelain'; b='black' if big else 'brass'
    for s in (-1,1): m.lathe(b,[(0,0),(r0,0),(r0,.010),(r0*.86,.012),(r0*.86,L*.24)],(s*gap,0,0),24,'y'); m.lathe(k,[(r0*.95,L*.24),(r1*.98,L*.94)],(s*gap,0,0),24,'y'); m.lathe(b,[(r1,L*.94),(r1*1.05,L*.95),(r1*1.05,L),(r1*.9,L),(r1*.9,L*.95),(0,L*.94)],(s*gap,0,0),24,'y'); m.lathe('glass_oil',[(r1*.9,L*.955),(0,L*.965)],(s*gap,0,0),24,'y')
    for y in (.14,.62): m.box(b,(-gap,L*y,-.004),(gap,L*y+.010,.004))
    m.lathe('brass' if not big else 'black',[(0,L*.20),(.006,L*.20),(.006,L*.52),(0,L*.52)],seg=16,axis='y'); m.lathe('brass' if not big else 'black',[(0,L*.32),(.0105,L*.32),(.0105,L*.42),(0,L*.42)],seg=20,axis='y'); o=m.obj(name,smooth=True,col=col); o.location=(at[0],at[1],at[2]+r1*1.05); o.rotation_euler=(0,0,rot); return o
def leaf(m,hinge,s,ang,z0,z1,w=.70):   # one leaf of the window, swung in against the wall
    M=Matrix.Translation((hinge,.375,0))@Matrix.Rotation(ang,4,'Z'); f=.05; k='paint_white'; X=lambda a,b:(min(s*a,s*b),max(s*a,s*b))
    for a,b,c,d in ((0,f,z0,z1),(w-f,w,z0,z1),(0,w,z0,z0+.075),(0,w,z1-f,z1)): x=X(a,b); m.box(k,(x[0],-.018,c),(x[1],.018,d),M=M)
    for q in (1,2): z=z0+(z1-z0)*q/3; x=X(f,w-f); m.box(k,(x[0],-.010,z-.011),(x[1],.010,z+.011),M=M)
    x=X(f,w-f); m.poly('glass',[M@Vector(p) for p in ((x[0],0,z0+.07),(x[1],0,z0+.07),(x[1],0,z1-f),(x[0],0,z1-f))])
IN=.362; HOLE=(-.65,.65,.75,2.05); BEDX=-2.17; HISL=(-.07-.75,IN+.86-.42); HERL=(-.40,IN+1.18-.50)   # inner face of the window's wall; the window; the bed; the two lamps
SETS={True:(-2.67,.69,3.822),False:(-3.85,1.90,3.192)}   # his and her filmed rooms: from, to along the river, how deep
def room(his,col=None):   # the two rooms as filmed (faces' sets, 12-30): X,Y of those sets are how far to the river side and how far before the one who sits. He sits with the river at his left, she looks out over it
    X0,X1,DEEP=SETS[his]; m=MB(); wall='his_wall' if his else 'her_paper'; z0,z1=UP,CEIL; hole=(HOLE[0],HOLE[1],UP+HOLE[2],UP+HOLE[3]); w=X1-X0; DA=.86 if not his else 0   # hers: panelling below, paper above
    at=(lambda X,Y,Z:(-.07-Y/100,IN+(86-X)/100,UP+Z/100)) if his else (lambda X,Y,Z:(X/100,IN+(118-Y)/100,UP+Z/100))
    def B(M_,n,a,b): p,q=at(*a),at(*b); M_.box(n,tuple(map(min,p,q)),tuple(map(max,p,q)))
    def face(n,q,up=(z0,z1)):   # a wall between two points, seen from the room, papered above and painted below
        (xa,ya),(xb,yb)=q; lo,hi=up
        for n_,c,d in (((n,lo,hi),) if his or lo>=z0+DA else (('cream',lo,min(hi,z0+DA)),(n,z0+DA,hi))):
            if d>c: m.poly(n_,[(xa,ya,c),(xb,yb,c),(xb,yb,d),(xa,ya,d)])
    xs=[X0,hole[0],hole[1],X1]; zs=[z0,hole[2],hole[3],z1]
    for i in range(3):
        for j in range(3):
            if not(i==1 and j==1): face(wall,((xs[i+1],IN),(xs[i],IN)),(zs[j],zs[j+1]))
    rv='his_wall' if his else 'cream'
    for q in ([(hole[0],.10,hole[2]),(hole[0],IN,hole[2]),(hole[0],IN,hole[3]),(hole[0],.10,hole[3])],[(hole[1],IN,hole[2]),(hole[1],.10,hole[2]),(hole[1],.10,hole[3]),(hole[1],IN,hole[3])],[(hole[0],.10,hole[3]),(hole[0],IN,hole[3]),(hole[1],IN,hole[3]),(hole[1],.10,hole[3])]): m.poly(rv,[(x*.998,y,z-.002*(z==hole[3])) for x,y,z in q])
    s_='sash' if his else 'cream'; m.box(s_,(hole[0]-.05,.06,hole[2]-.03),(hole[1]+.05,IN+.07,hole[2]))   # the board of the sill
    y0,y1=.205,.255; f=.05
    for a,b,c,d in ((hole[0],hole[0]+f,hole[2],hole[3]),(hole[1]-f,hole[1],hole[2],hole[3]),(hole[0]+f,hole[1]-f,hole[2],hole[2]+f),(hole[0]+f,hole[1]-f,hole[3]-f,hole[3])): m.box(s_,(a,y0,c),(b,y1,d))
    m.box(s_,(-.025,y0-.004,hole[2]+f),(.025,y1+.004,hole[3]-f)); [m.box(s_,(hole[0]+f,y0+.012,hole[2]+z),(hole[1]-f,y1-.008,hole[2]+z+.024)) for z in (.38,.75)]; m.box('brass' if not his else 'iron',(.004,y1+.004,hole[2]+.52),(.018,y1+.022,hole[2]+.66)); m.box('brass' if not his else 'iron',(-.004,y1+.022,hole[2]+.575),(.026,y1+.034,hole[2]+.595))
    gm=MB(); gm.poly('glass',[(hole[0]+f,.23,hole[2]+f),(hole[1]-f,.23,hole[2]+f),(hole[1]-f,.23,hole[3]-f),(hole[0]+f,.23,hole[3]-f)])
    for a,b,c,d in ((hole[0]-.07,hole[0],hole[2]-.03,hole[3]+.07),(hole[1],hole[1]+(.07 if not his else .039),hole[2]-.03,hole[3]+.07),(hole[0],hole[1],hole[3],hole[3]+.07)): m.box(s_,(a,IN-.004,c),(b,IN+.02,d))
    # the other three walls, the door in one of them: his at his back, beside the window's wall; hers in the wall behind her
    dh=z0+(2.06 if his else 2.08); door=(1.592,2.492) if his else (-1.32,-.50)
    face(wall,((X0,IN),(X0,DEEP)))
    if his:
        face(wall,((X1,door[0]),(X1,IN))); face(wall,((X1,DEEP),(X1,door[1]))); face(wall,((X1,door[1]),(X1,door[0])),(dh,z1)); face(wall,((X0,DEEP),(X1,DEEP)))
    else: face(wall,((X1,DEEP),(X1,IN))); face(wall,((X0,DEEP),(door[0],DEEP))); face(wall,((door[1],DEEP),(X1,DEEP))); face(wall,((door[0],DEEP),(door[1],DEEP)),(dh,z1))
    n=round(w/.195); fl='floor_dark' if his else 'oak'
    for i in range(n): a=X0+w*i/n; m.box(fl,(a+.0025,IN,z0-.03),(a+w/n-.0025,DEEP,z0-(.002*((i*7)%3)/2)),skip='dfb')
    m.poly('dark',[(X0,IN,z0-.02),(X1,IN,z0-.02),(X1,DEEP,z0-.02),(X0,DEEP,z0-.02)]); m.poly('his_wall' if his else 'cream',[(X0,DEEP,z1),(X1,DEEP,z1),(X1,IN,z1),(X0,IN,z1)])
    if his:
        [m.box('planks_dark',(X0,y-.07,z1-.17),(X1,y+.07,z1)) for y in (1.0,2.1,3.2)]; m.box('sash',(X0,DEEP-.025,z0),(X1,DEEP,z0+.14)); m.box('sash',(X0,IN,z0),(X0+.025,DEEP,z0+.14)); m.box('sash',(X0,IN,z0),(X1,IN+.025,z0+.14)); [m.box('sash',(X1-.025,a,z0),(X1,b,z0+.14)) for a,b in ((IN,door[0]-.09),(door[1]+.09,DEEP))]
        m.box('oak',(X0,DEEP-.03,z0+1.76),(X1,DEEP,z0+1.80)); [m.box('oak',(-.07-y/100-.01,DEEP-.08,z0+1.72),(-.07-y/100+.01,DEEP-.03,z0+1.74)) for y in (-30,-6,18,42,66,90)]
    else:
        def panels(p,q,d,skip=()):   # rail and raised panels along a wall from p to q; d looks into the room
            p,q,d=Vector((*p,0)),Vector((*q,0)),Vector((*d,0)); L=(q-p).length; u=(q-p)/L; F=Matrix(((u.x,d.x,0,p.x),(u.y,d.y,0,p.y),(0,0,1,z0),(0,0,0,1)))
            def bx(a,b,c0,c1,t0,t1): c=[F@Vector(v) for v in ((a,t0,c0),(b,t1,c1))]; m.box('cream',tuple(map(min,*c)),tuple(map(max,*c)))
            bx(0,L,.84,.89,0,.036); bx(0,L,0,.12,0,.022); k_=int(L/.5); o_=(L-k_*.5)/2; [bx(o_+i*.5+.05,o_+i*.5+.45,.16,.76,0,.026) for i in range(k_)]
        panels((X0,DEEP),(door[0]-.09,DEEP),(0,-1)); panels((door[1]+.09,DEEP),(X1,DEEP),(0,-1)); panels((X0,IN),(X0,DEEP),(1,0)); panels((X1,IN),(X1,DEEP),(-1,0)); panels((X0,IN),(-.72,IN),(0,1)); panels((.72,IN),(X1,IN),(0,1))
        [m.box('cream',a,b) for a,b in (((X0,IN,z1-.09),(X1,IN+.06,z1)),((X0,DEEP-.06,z1-.09),(X1,DEEP,z1)),((X0,IN,z1-.09),(X0+.06,DEEP,z1)),((X1-.06,IN,z1-.09),(X1,DEEP,z1)))]
    who='his' if his else 'her'; out=[m.obj(who+'_room',col=col),gm.obj(who+'_window_glass',col=col)]; k='paint_brown' if his else 'cream'; hw=(door[1]-door[0])/2; mid_=(door[0]+door[1])/2
    D=Matrix.Translation((X1,mid_,z0))@Matrix.Rotation(-math.pi/2,4,'Z') if his else Matrix.Translation((mid_,DEEP,z0))   # drawn as if in a wall across; the room is at -y
    f=MB(); f.M=D; H=dh-z0; [f.box(k,(x0,-.03 if his else -.06,0),(x1,.12,H)) for x0,x1 in ((-hw-.09,-hw),(hw,hw+.09))]; f.box(k,(-hw-.09,-.03 if his else -.06,H),(hw+.09,.12,H+.09)); f.poly(fl,[(-hw,0,-.004),(hw,0,-.004),(hw,1.2,-.004),(-hw,1.2,-.004)]); out.append(f.obj(who+'_doorframe',bevel=.003,col=col))
    d=MB(); a,b=.004,2*hw-.004; y0,y1=(.030,.066) if his else (-.028,.008)   # the leaf: it hangs on its hinges, so it can swing
    if his: d.box(k,(a,y0+.012,.008),(b,y1,H-.004)); [d.box(k,(x0,y0,.008),(x1,y0+.014,H-.004)) for x0,x1 in ((a,a+.105),(b-.105,b),((a+b)/2-.05,(a+b)/2+.05))]; [d.box(k,(x0+.0006,y0+.0008,c0+.0006),(x1-.0006,y0+.0135,c1-.0006)) for c0,c1 in ((.008,.22),(.86,1.03),(H-.115,H-.004)) for x0,x1 in ((a+.105,(a+b)/2-.05),((a+b)/2+.05,b-.105))]; d.box('iron',(b-.17,y0-.028,.93),(b-.02,y0,1.04))
    else: d.box(k,(a,y0,.006),(b,y1,H-.003)); [d.box(k,(x0,y0-.013,c0),(x1,y0,c1)) for x0,x1 in ((a+.09,a+.37),(b-.37,b-.09)) for c0,c1 in ((.14,.84),(1.00,1.96))]
    d.lathe('brass',[(0,-.066),(.023,-.061),(.029,-.048),(.023,-.034),(.010,-.022),(.012,-.008),(.012,0)],(b-.06 if not his else b-.125,y0 if not his else y0-.026,1.01 if not his else .985),24,'y'); [d.box('iron' if his else 'brass',(a-.012,y0-.01,z),(a+.012,y0+.004,z+.09)) for z in (.25,1.72)]; o=d.obj(who+'_door',bevel=.003,col=col); o.matrix_world=D@Matrix.Translation((-hw,0,0)); out.append(o)
    # the table, with the board on it, the lamp, the chair
    TT=75.5 if his else 79.; TX=((-82,19),(74,104)) if his else ((-74,19),(74,100)); t=MB(); c_=at((TX[0][0]+TX[1][0])/2,(TX[0][1]+TX[1][1])/2,0); piece=lambda n,a,b:t.box(n,*(lambda p,q:(tuple(min(u,v)-o_ for u,v,o_ in zip(p,q,c_)),tuple(max(u,v)-o_ for u,v,o_ in zip(p,q,c_))))(at(*a),at(*b)))
    (ax,ay),(bx_,by_)=TX; piece('table_dark',(ax,ay,TT-3.6),(bx_,by_,TT)); [piece('oak',(x,y,0),(x+6,y+6,TT-3.6)) for x in (ax+4,bx_-10) for y in (ay+5,by_-10)]; [piece('oak',(ax+8,y,TT-13),(bx_-8,y+2,TT-3.6)) for y in (ay+6,by_-8)]; [piece('oak',(x,ay+8,TT-13),(x+2,by_-8,TT-3.6)) for x in (ax+5,bx_-7)]; o=t.obj(who+'_table',bevel=.004,col=col); o.location=c_; out.append(o)
    top=UP+TT/100; bc=at(0,56,0); g_=MB(); g_.box('sq_d',(-.22,-.22,0),(.22,.22,.0135)); [g_.box('sq_l' if (i+j)%2 else 'sq_d',(-.20+.05*i+.0002,-.20+.05*j+.0002,.010),(-.15+.05*i-.0002,-.15+.05*j-.0002,.014),skip='d') for i in range(8) for j in range(8)]; tr=math.pi/2 if his else 0; o=g_.obj(who+'_board',col=col); o.location=(bc[0],bc[1],top); o.rotation_euler=(0,0,tr); out.append(o)
    out+=men(POS,(bc[0],bc[1],top+.014),.05,tr,1,col=col)   # white at his side, black at hers
    L=HISL if his else HERL; out.append(lamp(who+'_lamp',(L[0],L[1],top),col,tin=his,turn=0 if his else math.radians(55)))
    q=at(-52,70,0) if his else at(38,84,0); out.append(glasses('field_glasses' if his else 'opera_glasses',(q[0],q[1],top),.5 if his else -.6,his,col))
    if his:   # a chair with a ladder back
        c=MB(); z_=lambda n,a,b:c.box(n,*(lambda p,q:(tuple(min(u,v)-o_ for u,v,o_ in zip(p,q,at(0,0,0))),tuple(max(u,v)-o_ for u,v,o_ in zip(p,q,at(0,0,0)))))(at(*a),at(*b))); z_('oak',(-22,-24,43.5),(22,20,46.5)); [z_('oak',(x-2,-28,0),(x+2,-24.5,101)) for x in (-19.5,19.5)]; [z_('oak',(-19,-27.4,z),(19,-25.4,z+7.5)) for z in (60,76,92)]; [z_('oak',(x-2,14,0),(x+2,18,44)) for x in (-19.5,19.5)]; [z_('oak',(x-1,-25,z),(x+1,15,z+2)) for x in (-19.5,19.5) for z in (16,30)]; o=c.obj('his_chair',bevel=.004,col=col); o.location=at(0,0,0); out.append(o)
    else: q=at(0,-4,0); out.append(chair('her_chair',(q[0],q[1],UP),math.pi,col))
    if his:
        e=model('old_bed_frame',(BEDX,1.50,UP),0,1,col); out.append(e); b=MB(); n=14; g=lambda x,y:.055*math.sin(7*x+3*y)*math.sin(5*y)+.02*math.sin(19*x+7*y)
        b.box('linen',(BEDX-.41,.57,UP+.44),(BEDX+.41,2.43,UP+.57)); 
        Z=lambda x,y:UP+.605+.016*math.sin(6*x+2.2*y)+.012*math.sin(11*y-4*x)-.05*max(0,abs(x-BEDX)-.36)/.08; X=[BEDX-.46+.92*i/n for i in range(n+1)]; Y=[1.02+1.45*i/18 for i in range(19)]
        for i in range(n):
            for j in range(18): b.poly('wool',[(X[i],Y[j],Z(X[i],Y[j])),(X[i+1],Y[j],Z(X[i+1],Y[j])),(X[i+1],Y[j+1],Z(X[i+1],Y[j+1])),(X[i],Y[j+1],Z(X[i],Y[j+1]))])
        for x in (BEDX-.46,BEDX+.46): [b.poly('wool',[(x,Y[j],Z(x,Y[j])),(x,Y[j+1],Z(x,Y[j+1])),(x+(-.02 if x<BEDX else .02),Y[j+1],UP+.30+.015*math.sin(9*Y[j+1])),(x+(-.02 if x<BEDX else .02),Y[j],UP+.30+.015*math.sin(9*Y[j]))][::(1 if x<BEDX else -1)]) for j in range(18)]
        out.append(b.obj('blanket',smooth=True,col=col)); p=MB(); PZ=lambda u,v:.055*(1-abs(u)**3)*(1-abs(v)**3); [p.poly('linen',[(BEDX+.33*u,.80+.20*v,UP+.60+PZ(u,v)) for u,v in ((-1+2*i/12,-1+2*j/8),(-1+2*(i+1)/12,-1+2*j/8),(-1+2*(i+1)/12,-1+2*(j+1)/8),(-1+2*i/12,-1+2*(j+1)/8))]) for i in range(12) for j in range(8)]; out.append(p.obj('pillow',smooth=True,col=col))
    else:
        s=MB(); x,y=1.42,1.05; s.lathe('iron',[(0,.13),(.20,.13),(.215,.16),(.20,.19),(.185,.21),(.185,.66),(.21,.68),(.215,.71),(.20,.73),(.10,.76),(0,.765)],(x,y,UP),32); [s.lathe('iron',[(0,0),(.016,0),(.024,.10),(.03,.15)],(x+.14*math.cos(a),y+.14*math.sin(a),UP),10) for a in (.8,2.4,3.9,5.5)]; s.tube('iron',bezier([(x+.02,y,UP+.74),(x+.02,y,UP+1.5),(x+.02,y,UP+1.98),(x+.10,y,UP+2.12),(X1+.05,y,UP+2.14)],10),.055,16); s.box('iron',(x-.195,y-.075,UP+.30),(x-.175,y+.075,UP+.46)); s.poly('oven',[(x-.1965,y-.05,UP+.335),(x-.1965,y+.05,UP+.335),(x-.1965,y+.05,UP+.355),(x-.1965,y-.05,UP+.355)][::-1]); s.box('zinc',(x-.45,y-.40,UP+.001),(X1-.02,y+.40,UP+.008)); out.append(s.obj('stove',smooth=True,col=col))
        c=MB(); c.tube('brass',[(-1.18,.47,UP+2.47),(1.18,.47,UP+2.47)],.010,10); [c.lathe('brass',[(0,-.02),(.018,-.012),(.022,0),(.018,.012),(0,.02)],(s_*1.19,.47,UP+2.47),14,'x') for s_ in (-1,1)]
        for s_ in (-1,1):   # two lengths of linen, drawn aside
            N=60; f=lambda u:(s_*(.80+.30*u),.47+.030*math.sin(u*34)+.008*math.sin(u*71)); H=[UP+2.455,UP+1.7,UP+.95,UP+.22]
            for i in range(N):
                for j in range(3): a,b=f(i/N),f((i+1)/N); q=[(a[0],a[1],H[j+1]),(b[0],b[1],H[j+1]),(b[0],b[1],H[j]),(a[0],a[1],H[j])]; c.poly('linen',q)
        out.append(c.obj('curtains',smooth=True,col=col))
    e=bpy.data.objects.new('HIS' if his else 'HER',None); (col or bpy.context.scene.collection).objects.link(e)
    for o in out:
        if o.parent is None: o.parent=e
    e.location=(FILES['e'][0],-ROWS[0] if his else ROWS[0],0); e.rotation_euler=(0,0,math.pi if his else 0); return e
def telephone(name,at,rot,col=None):   # an oak box on a board: two bells, a mouthpiece on an arm, the crank on the right, the receiver on its hook on the left
    m=MB(); k='wood_red'; m.box(k,(-.125,-.022,-.33),(.125,0,.33)); m.box(k,(-.105,-.155,-.03),(.105,-.022,.235)); m.box(k,(-.115,-.17,.235),(.115,-.022,.252)); m.box(k,(-.115,-.165,-.045),(.115,-.022,-.03)); q=[(-.115,-.235,-.105),(.115,-.235,-.105),(.115,-.03,-.055),(-.115,-.03,-.055)]; m.poly(k,q); m.poly(k,[(x,y,z-.016) for x,y,z in q][::-1]); m.poly(k,[(-.115,-.235,-.121),(.115,-.235,-.121),(.115,-.235,-.105),(-.115,-.235,-.105)]); m.box(k,(-.085,-.11,-.30),(.085,-.022,-.125))
    o=m.obj(name,bevel=.003,col=col); b=MB(); [b.lathe('nickel',[(.034,-.004),(.036,0),(.033,.013),(.022,.024),(.008,.029),(0,.030)][::1],(s*.046,-.168,.185),28,'y') for s in ()]
    for s in (-1,1): b.lathe('nickel',[(0,-.031),(.009,-.030),(.023,-.024),(.034,-.012),(.037,0),(.034,.004)],(s*.046,-.160,.185),28,'y')
    b.tube('nickel',[(0,-.158,.13),(0,-.172,.150),(0,-.176,.176)],.0022); b.lathe('nickel',[(0,-.007),(.006,-.004),(.007,0),(.006,.004),(0,.007)],(0,-.176,.180),12,'z')
    b.tube('nickel',bezier([(0,-.155,.055),(0,-.20,.050),(0,-.245,.062)],8),.010,12); b.lathe('black',[(0,-.052),(.012,-.050),(.034,-.050),(.036,-.040),(.018,-.020),(.022,-.005),(.026,.010),(.026,.024),(0,.026)],(0,-.262,.068),28,'y')
    b.tube('nickel',[(.105,-.085,.10),(.135,-.085,.10)],.006); b.box('nickel',(.132,-.091,.040),(.139,-.079,.106)); b.tube('black',[(.139,-.085,.046),(.180,-.085,.046)],.009,14)
    b.tube('nickel',bezier([(-.105,-.090,.150),(-.140,-.090,.150),(-.152,-.105,.146),(-.152,-.125,.152)],8),.0045); b.tube('nickel',bezier([(-.140,-.090,.150),(-.152,-.075,.146),(-.152,-.058,.152)],8),.0045)
    b.lathe('black',[(0,-.150),(.030,-.150),(.032,-.140),(.022,-.118),(.0135,-.085),(.0125,-.020),(.016,-.006),(.013,.006),(0,.008)],(-.152,-.090,.150),24); b.tube('cotton',bezier([(-.152,-.090,.158),(-.175,-.09,.20),(-.190,-.08,.10),(-.180,-.07,-.12),(-.120,-.05,-.20),(-.085,-.06,-.21)],12),.0032,8); b.poly('dark',[(-.012,-.1565,.105),(.012,-.1565,.105),(.012,-.1565,.13),(-.012,-.1565,.13)])
    [b.tube('cotton',bezier([(s*.018,-.012,-.33),(s*.022,-.010,-.55),(s*.014,-.010,-.90),(s*.020,-.010,-1.35)],10),.0035,8) for s in (-1,1)]; [b.lathe('porcelain',[(0,-.034),(.010,-.032),(.013,-.020),(.008,-.014),(.013,-.008),(.013,0)],(0,0,z),16,'y') for z in (-.60,-.98)]
    p=b.obj(name+'_metal',smooth=True,col=col); p.parent=o; o.location=at; o.rotation_euler=(0,0,rot); return o
def lantern(name,at,col=None):   # a storm lantern: tank, two tubes, a globe, the bail
    m=MB(); k='lantern_tin'; m.lathe(k,[(0,0),(.078,0),(.082,.006),(.080,.045),(.060,.058),(.030,.062),(.030,.082),(.042,.088),(.042,.096)],seg=32); m.lathe(k,[(.036,.222),(.044,.226),(.044,.240),(.030,.252),(.030,.272),(.040,.276),(.036,.290),(0,.296)],seg=32)
    for s in (-1,1): m.tube(k,bezier([(s*.072,0,.045),(s*.096,0,.080),(s*.100,0,.160),(s*.092,0,.235),(s*.060,0,.268),(s*.028,0,.262)],8),.0085,12); m.tube('iron',bezier([(s*.098,0,.17),(s*.108,0,.24),(s*.085,0,.36),(0,0,.42)],10),.002,6)
    [m.tube('iron',[(.047*math.cos(a),.047*math.sin(a),.10),(.058*math.cos(a),.058*math.sin(a),.155),(.047*math.cos(a),.047*math.sin(a),.215)],.0014,6) for a in (.78,2.36,3.93,5.5)]; m.tube('iron',[(0,0,.42),(0,0,.60)],.003,8); o=m.obj(name,smooth=True,col=col)
    g=MB(); g.lathe('glass',[(.036,.094),(.050,.120),(.056,.155),(.050,.192),(.038,.224)],seg=32); q=g.obj(name+'_glass',smooth=True,col=col); q.parent=o; q.visible_shadow=False; f=MB(); f.lathe('flame',[(0,.094),(.009,.100),(.013,.116),(.009,.140),(0,.160)],seg=14); e=f.obj(name+'_flame',smooth=True,col=col); e.parent=o; e.visible_shadow=False; o.location=at; return o
def cask(m,x,y,z,r=.34,L=.95,ax='y'):
    P=lambda t:r*(1-.17*(2*t-1)**2); m.lathe('planks_dark',[(0,-L/2+.03),(P(0)-.025,-L/2+.03),(P(0)-.02,-L/2)]+[(P(i/12),-L/2+L*i/12) for i in range(13)]+[(P(1)-.02,L/2),(P(1)-.025,L/2-.03),(0,L/2-.03)],(x,y,z),30,ax)
    for t in (.03,.14,.30,.70,.86,.97): m.lathe('iron',[(P(t)+.001,-L/2+L*t-.018),(P(t)+.005,-L/2+L*t-.018),(P(t)+.005,-L/2+L*t+.018),(P(t)+.001,-L/2+L*t+.018)],(x,y,z),30,ax)
def cellar(houses,extra,C=Vector((0,0,-40)),col=None):   # bricks, one lantern, one table; and on it the town, small, upon a chessboard
    m=MB(); X,Y0,Y1=2.35,-3.0,3.0; sp=1.25; rise=1.25; n=26; arc=lambda a:(X*math.cos(a),sp+rise*math.sin(a)); L=0; pt=[arc(math.pi*i/n) for i in range(n+1)]
    for i in range(n):
        a,b=pt[i],pt[i+1]; l=math.dist(a,b); k=S['limed'][2]; q=[(a[0],Y0,a[1]),(a[0],Y1,a[1]),(b[0],Y1,b[1]),(b[0],Y0,b[1])]; m.poly('limed',q[::-1],[(Y0/k,L/k),(Y1/k,L/k),(Y1/k,(L+l)/k),(Y0/k,(L+l)/k)][::-1]); L+=l
    for s in (-1,1): q=[(s*X,Y0,0),(s*X,Y1,0),(s*X,Y1,sp),(s*X,Y0,sp)]; m.poly('limed',q if s<0 else q[::-1])
    end=[(-X,sp),(-X,0),(X,0),(X,sp)]+pt[1:-1]; m.poly('limed',[(x,Y1,z) for x,z in end]); m.poly('limed',[(x,Y0,z) for x,z in end][::-1])
    m.poly('brick_dark',[(-X,Y0,0),(X,Y0,0),(X,Y1,0),(-X,Y1,0)]); o=[m.obj('cellar',col=col)]
    b=MB(); [b.box('planks_dark',(-X+.12,-2.6+j*2.45,.0),(-X+.26,-2.48+j*2.45,.30)) for j in (0,1)]; b.box('planks_dark',(-X+.10,-2.75,.24),(-X+.22,.1,.34)); b.box('planks_dark',(-X+.62,-2.75,.24),(-X+.74,.1,.34)); [cask(b,-X+.45,y,.66) for y in (-2.15,-1.05)]; b.obj('casks',smooth=True,col=col); 
    t=table('cellar_table',1.62,1.40,.80,'wood_table',col); o.append(t); sq=.115; R=.060; B=MB(); th=.035; top=.80+th; YY=lambda j:(j-4)*sq+(R/2 if j>=4 else -R/2)
    for i in range(8):
        for j in range(8): x,y=(i-4)*sq,YY(j)if j>=4 else (j-4)*sq-R/2; B.poly('field_d' if (i+j)%2==0 else 'field_l',[(x,y,top),(x+sq,y,top),(x+sq,y+sq,top),(x,y+sq,top)])
    H=4*sq; V=H+R/2; e=.035; B.poly('river_paint',[(-H,-R/2,top-.004),(H,-R/2,top-.004),(H,R/2,top-.004),(-H,R/2,top-.004)]); B.box('bent',(-H-e,-V-e,.80),(H+e,-V,top+.004)); B.box('bent',(-H-e,V,.80),(H+e,V+e,top+.004)); B.box('bent',(-H-e,-V,.80),(-H,V,top+.004)); B.box('bent',(H,-V,.80),(H+e,V,top+.004)); B.obj('cellar_board',bevel=.0015,col=col)
    WOOD=lambda n:'lime_roof' if n in('slate','tile','tile_old','planks_dark','zinc') or n.startswith('paint') else 'dark' if n in('dark','oven') else 'lime_roof' if n in('clay','brick_dark') else 'black' if n in ('iron','black') else 'boxwood' if n=='dial' else 'lime_wood'
    BAKE=lambda n:'boxwood' if n in('oven','crust','glass') else WOOD(n)   # its shop window is let in with light wood
    k=.0065
    def small(src,M,WOOD=WOOD):
        q=src.copy(); q.name='small_'+src.name; (col or bpy.context.scene.collection).objects.link(q); q.parent=None
        for sl in q.material_slots: nm=sl.material.name; sl.link='OBJECT'; sl.material=mat(WOOD(nm))
        q.matrix_world=M; return q
    for (f,r),h in houses.items():
        i='abcdefgh'.index(f); j=r-1; s=1 if j>=4 else -1; y=(j-3.5)*sq+s*R/2; bak=h.name=='bakery'; kz=k*(.36 if h.name=='church' else .60 if bak else .5); h_=small(h,Matrix.Translation((((i-3.5)*sq),y+.016-s*.029,top))@(Matrix.Rotation(math.pi,4,'Z') if s<0 else Matrix.Identity(4))@Matrix.Diagonal((k*1.03,k*.92,kz,1)),BAKE if bak else WOOD)
    b_=MB(); x_,y_=(3-3.5)*sq-.034,(4-3.5)*sq+R/2+.032; b_.box('lime_roof',(x_-.009,y_-.009,top+.02),(x_+.009,y_+.009,top+.066)); b_.box('lime_roof',(x_-.0115,y_-.0115,top+.058),(x_+.0115,y_+.0115,top+.062)); b_.box('dark',(x_-.006,y_-.006,top+.0655),(x_+.006,y_+.006,top+.0664)); b_.obj('small_bakery_chimney',bevel=.0008,col=col)   # so thick that one knows the house at a glance
    bx=2*sq; [small(q,Matrix.Translation((bx,0,top+.002))@Matrix.Diagonal((k*.62,R*1.22/29,k*.8,1))@Matrix.Translation((-15.6,0,0))) for q in extra if q.name.startswith('bridge')]; ck=[q for q in extra if not q.name.startswith('bridge')]; [small(q,Matrix.Translation((bx,0,top+.004))@Matrix.Scale(k*.66,4)@Matrix.Translation((-15.6-(11.60-15.6)*.30,0,.4))@Matrix.Identity(4)@q.matrix_world) for q in ck]
    for r_,row in enumerate(POS.split('/')):   # the same game as on the two boards over the river; each man stands before the house of his square
        i=0
        for ch in row:
            if ch.isdigit(): i+=int(ch); continue
            j=7-r_; o_=man(ch).copy(); o_.hide_render=False; (col or bpy.context.scene.collection).objects.link(o_); o_.matrix_world=Matrix.Translation(((i-3.5)*sq+(.030 if (i,j)==(3,4) else 0),(j-3.5)*sq+(1 if j>=4 else -1)*R/2-sq/2+.033,top))@Matrix.Rotation((math.pi/2 if ch in 'Nn' else 0)+(0 if ch.isupper() else math.pi),4,'Z')@Matrix.Scale(1.42,4); o_.name='s_'+ch; i+=1
    telephone('telephone',(.66,Y1,1.45),0,col); lantern('lantern',(-.42,.55,1.60),col)
    N=MB()   # money, from both sides: bundles with a paper band, one heap on each bank's side of the table, and a few loose on top
    def note(c,M):
        hx,hy=(.080,.0475) if c=='note_a' else (.070,.045); q=[M@Vector(p) for p in ((-hx,-hy,0),(hx,-hy,0),(hx,hy,0),(-hx,hy,0))]; u=[(0,0),(1,0),(1,1),(0,1)]; up=M.to_3x3()@Vector((0,0,.0004)); N.poly(c,[p+up for p in q],u); N.poly(c,q[::-1],u[::-1])
    def bundle(c,x,y,z,a,k):
        hx,hy=(.080,.0475) if c=='note_a' else (.070,.045); J=random.Random(k); M=Matrix.Translation((x,y,z))@Matrix.Rotation(a,4,'Z')
        for i in range(12): note(c,M@Matrix.Translation((J.uniform(-.0012,.0012),J.uniform(-.0010,.0010),.0011*i+.0004))@Matrix.Rotation(J.uniform(-.008,.008),4,'Z'))
        N.box('band',(-.013,-hy-.0012,-.0002),(.013,hy+.0012,.0136),M=M); return .0140
    for c,x,y,a in (('note_a',.685,-.40,math.pi/2+.06),('note_a',.700,-.215,math.pi/2-.10),('note_b',.690,.235,math.pi/2+.05),('note_b',.700,.40,math.pi/2-.07)):
        z=.8002
        for k in range(4 if c=='note_a' else 3): z+=bundle(c,x+.004*((k*7)%3-1),y+.004*((k*5)%3-1),z,a+.05*((k*3)%3-1),k)
    for c,x,y,a in (('note_a',.665,-.56,2.0),('note_b',.675,.545,1.2)): note(c,Matrix.Translation((x,y,.8012))@Matrix.Rotation(a,4,'Z'))
    N.obj('money',col=col)
    e=bpy.data.objects.new('CELLAR',None); (col or bpy.context.scene.collection).objects.link(e); return e
