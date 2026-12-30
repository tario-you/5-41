# town.py : the river, its two banks, the bridge with the clock, sixty-one houses. x along the river (right, seen from HIS window), y from his bank (-) to hers (+), z up; the quays lie at 0
import random,math
from kit import *
FILES=dict(a=(-34.4,8.0),b=(-25.0,8.4),c=(-16.6,6.8),d=(-8.3,8.2),e=(0,8.2),f=(8.3,8.0),g=(23.0,8.2),h=(31.4,8.2)); BX=15.6; CKX=11.60; CKZ=7.60   # the street of the bridge runs between f and g
ROWS=(17.0,30.5,43.5,56.5); QUAY=11.0; WATER=-2.2; UP=3.35; CEIL=6.05   # the windows' floor and ceiling
def ground(y): a=abs(y); return 0 if a<28 else (a-28)*.115
BAKERY=('d',5); STANDS={('b',5):(-25.6,8.0),('c',5):(-17.7,6.8),('d',5):(-9.2,8.4)}   # the bakery beside her house, about a metre free on both its sides: it comes down in a film
EMPTY={('c',7),('c',2)}   # her bank's church green, his bank's well: a square with no house
def windows(w,n,z0,h,ww=.95): return [((i+.5)/n*w-w/2-ww/2,(i+.5)/n*w-w/2+ww/2,z0,z0+h) for i in range(n)]
def facade(m,w,z1,holes,skin,y=0,t=.35,z0=-.6,x0=None):
    x0=-w/2 if x0 is None else x0; xs=sorted({x0,x0+w,*[a for h in holes for a in h[:2]]}); zs=sorted({z0,z1,*[a for h in holes for a in h[2:4]]})
    for a,b in zip(xs,xs[1:]):
        for c,d in zip(zs,zs[1:]):
            if any(h[0]<(a+b)/2<h[1] and h[2]<(c+d)/2<h[3] for h in holes): continue
            m.poly(skin,[(a,y,c),(b,y,c),(b,y,d),(a,y,d)]); m.poly('lime',[(b,y+t,c),(a,y+t,c),(a,y+t,d),(b,y+t,d)])
    for a,b,c,d in [h[:4] for h in holes]:   # the depth of the wall
        for q in ([(a,y,c),(a,y+t,c),(a,y+t,d),(a,y,d)][::-1],[(b,y,c),(b,y+t,c),(b,y+t,d),(b,y,d)],[(a,y,d),(b,y,d),(b,y+t,d),(a,y+t,d)][::-1],[(a,y,c),(b,y,c),(b,y+t,c),(a,y+t,c)]): m.poly(skin,q[::-1])
def casement(m,a,b,c,d,paint,y=.14,back=True):   # frame, two leaves, bars, glass
    f=.055; m.box(paint,(a,y,c),(a+f,y+.07,d)); m.box(paint,(b-f,y,c),(b,y+.07,d)); m.box(paint,(a,y,d-f),(b,y+.07,d)); m.box(paint,(a,y,c),(b,y+.07,c+f)); x=(a+b)/2; m.box(paint,(x-.045,y-.012,c),(x+.045,y+.06,d))
    for k in (1,2): z=c+(d-c)*k/3; m.box(paint,(a+f,y+.012,z-.014),(b-f,y+.045,z+.014))
    m.poly('glass',[(a+f,y+.03,c+f),(b-f,y+.03,c+f),(b-f,y+.03,d-f),(a+f,y+.03,d-f)])
    if back: m.poly('dark',[(a,y+.2,c),(b,y+.2,c),(b,y+.2,d),(a,y+.2,d)])
def shutter(m,a,b,c,d,paint,how):
    w=(b-a)/2
    for s in (0,1):
        if how=='shut': x0=a+w*s; q=(x0+.004,-.05,c-.02,x0+w-.004,-.012,d+.02)
        else: x0=a-w-.03 if s==0 else b+.03; q=(x0,-.055,c-.02,x0+w,-.018,d+.02)
        n=max(3,round(w/.13)); [m.box(paint,(q[0]+(q[3]-q[0])*i/n+.003,q[1]+.012,q[2]),(q[0]+(q[3]-q[0])*(i+1)/n-.003,q[4],q[5]),skip='b') for i in range(n)]
        for z in (q[2]+.16,q[5]-.24): m.box(paint,(q[0]+.02,q[1]-.006,z),(q[3]-.02,q[1]+.014,z+.09))
def chimney(m,x,y,z0,z1,w=.62,d=.46,pots=2):
    m.box('brick_dark',(x-w/2,y-d/2,z0),(x+w/2,y+d/2,z1),skip='d'); m.box('brick_dark',(x-w/2-.06,y-d/2-.06,z1-.32),(x+w/2+.06,y+d/2+.06,z1-.18)); m.box('stone',(x-w/2-.05,y-d/2-.05,z1),(x+w/2+.05,y+d/2+.05,z1+.07))
    for i in range(pots): m.lathe('clay',[(.13,0),(.115,.05),(.10,.34),(.125,.36),(.125,.42),(.085,.42),(.085,.1)],(x+(i-(pots-1)/2)*.30,y,z1+.07),12)
def roof(m,w,d,ze,zr,skin,over=.32,side=.12,course=.27):
    h=d/2; L=math.hypot(h,zr-ze); sl=(zr-ze)/h
    for s in (0,1):   # laid in courses from the eaves up, each a little over the one below
        Y=lambda t:(-over+(h+over)*t) if s==0 else (d+over-(h+over)*t); Z=lambda t:ze-over*sl+(zr-ze+over*sl)*t; n=max(4,round(L*(1+over/h)/course))
        for i in range(n):
            a,b=i/n,(i+1)/n+.004; o=.030; p=[(-w/2-side,Y(a),Z(a)+o),(w/2+side,Y(a),Z(a)+o),(w/2+side,Y(b),Z(b)+.004),(-w/2-side,Y(b),Z(b)+.004)]; q=[(-w/2-side,Y(a),Z(a)-.01),(w/2+side,Y(a),Z(a)-.01),p[1],p[0]]
            if s: p=p[::-1]; q=q[::-1]
            m.poly(skin,p); m.poly(skin,q)
        e=[(-w/2-side,Y(0),Z(0)-.09),(w/2+side,Y(0),Z(0)-.09),(w/2+side,Y(1),Z(1)-.09),(-w/2-side,Y(1),Z(1)-.09)]; m.poly('planks_dark',e[::-1] if not s else e)
        y0=Y(0); m.box('zinc',(-w/2-side,min(y0,y0+(-.11 if s==0 else .11)),Z(0)-.10),(w/2+side,max(y0,y0+(-.11 if s==0 else .11)),Z(0)+.0))
        for g in (-1,1):   # the boards along the gable
            x=g*(w/2+side); q=[(x,Y(0),Z(0)-.16),(x,Y(1),Z(1)-.16),(x,Y(1),Z(1)+.05),(x,Y(0),Z(0)+.05)]; m.poly('planks_dark',q if (g>0)==(s==0) else q[::-1])
    m.tube(skin,[(-w/2-side,h,zr+.02),(w/2+side,h,zr+.02)],.12,8)
def dormer(m,x,d,ze,zr,skin,paint,roofskin):
    w,hh=1.15,1.25; h=d/2; sl=(zr-ze)/h; y=.55; z=ze+sl*y; top=z+hh; yb=(top-ze)/sl; m.box(skin,(x-w/2,y,z-.4),(x+w/2,yb,top),skip='bd'); casement(m,x-.36,x+.36,z+.22,top-.12,paint,y=y-.05,back=False); m.poly('dark',[(x-.36,y-.004,z+.22),(x+.36,y-.004,z+.22),(x+.36,y-.004,top-.12),(x-.36,y-.004,top-.12)])
    r=top+.5; yr=min((r-ze)/sl,h); m.poly(skin,[(x-w/2,y,top),(x+w/2,y,top),(x,y,r)])
    for s in (-1,1): q=[(x+s*(w/2+.14),y-.16,top-.09),(x+s*(w/2+.14),yb-.1,top-.09),(x,yr+.1,r+.03),(x,y-.16,r+.03)]; m.poly(roofskin,q if s>0 else q[::-1]); m.poly('planks_dark',[(a,b,c-.03) for a,b,c in (q if s<0 else q[::-1])])
SKINS=['render_cream','render_grey','render_ochre','render_white','render_rose','brick','brick','brick_white','render_grey','render_cream']; ROOFS=['slate','tile','tile_old','slate','tile_old']; PAINTS=['paint_green','paint_blue','paint_brown','paint_brown','paint_green']
def house(name,w,d,seed,floors=2,skin=None,roofs=None,open_room=False,bakery=False,col=None):
    R=random.Random(seed); skin=skin or R.choice(SKINS); rf=roofs or R.choice(ROOFS); paint=R.choice(PAINTS); m=MB(); m.off=(0,0) if bakery else m.off; ze={1:3.5,2:5.95,3:8.4}[floors]+R.uniform(-.2,.35); 
    if open_room: ze=6.35
    if bakery: ze=6.0
    zr=ze+(d/2)*R.uniform(.86,1.12)
    if bakery: zr=10.2
    n=2 if w<7.4 else R.choice([2,3,3]); holes=[]; kinds=[]
    door=R.randrange(n) if not bakery else 2; ww=.98
    if bakery: n=3
    for i,(a,b,c,e) in enumerate(windows(w,n,.95,1.45,ww)):
        if bakery and i<2:
            if i==0: a,b=-w/2+.75,-w/2+4.55; holes.append((a,b,.75,2.45)); kinds.append('shop')
        elif i==door: holes.append((a,b,.06,2.35)); kinds.append('door')
        else: holes.append((a,b,c,e)); kinds.append('win')
    for f in range(1,floors):
        for i,(a,b,c,e) in enumerate(windows(w,3 if open_room else n,.95+2.45*f+(.75 if open_room else 0),1.45,ww)):
            if open_room and i==1: holes.append((-.65,.65,UP+.75,UP+2.05)); kinds.append('hers')
            else: holes.append((a,b,c,min(e,ze-.35))); kinds.append('win')
    facade(m,w,ze,holes,skin)
    # back and sides; the gables
    m.poly(skin,[(w/2,d,-.8),(-w/2,d,-.8),(-w/2,d,ze),(w/2,d,ze)])
    for s in (-1,1): q=[(s*w/2,0,-.8),(s*w/2,d,-.8),(s*w/2,d,ze),(s*w/2,d/2,zr-.05),(s*w/2,0,ze)]; m.poly(skin,q if s>0 else q[::-1])
    for (a,b,c,e),k in zip([h[:4] for h in holes],kinds):
        if skin.startswith('brick'): m.box('stone',(a-.12,-.03,e),(b+.12,.05,e+.2))
        elif k!='door': pass
        if k in('win','hers'): m.box('stone',(a-.09,-.09,c-.10),(b+.09,.13,c))
        if k=='win':
            casement(m,a,b,c,e,'paint_white' if R.random()<.6 else paint); shutter(m,a,b,c,e,paint,'shut' if R.random()<.72 else 'open')
        elif k=='hers': shutter(m,a,b,c,e,paint,'open')
        elif k=='shop':
            casement(m,a,(a+b)/2,c,e,paint,back=False); casement(m,(a+b)/2,b,c,e,paint,back=False); m.box('stone',(a-.1,-.10,c-.12),(b+.1,.13,c)); m.poly('oven',[(a,1.4,c),(b,1.4,c),(b,1.4,e),(a,1.4,e)]); m.box('planks_dark',(a,.55,c+.45),(b,.85,c+.49)); m.box('planks_dark',(a,.55,c+1.0),(b,.85,c+1.04))
            for j in range(14): x=a+.2+j*.26; [m.lathe('crust',[(0,0),(.10,.02),(.115,.06),(.08,.11),(0,.125)],(x,.7,z),10) for z in (c+.49,c+1.04) if x<b-.1]
        elif k=='door':
            m.box('stone',(a-.1,-.42,-.25),(b+.1,.2,.05)); m.box('stone',(a-.14,-.02,.05),(a,.16,e+.14)); m.box('stone',(b,-.02,.05),(b+.14,.16,e+.14)); m.box('stone',(a-.14,-.02,e),(b+.14,.16,e+.16)); n_=6; [m.box(paint,(a+(b-a)*j/n_+.003,.15,.06),(a+(b-a)*(j+1)/n_-.003,.2,e-.42)) for j in range(n_)]; m.box(paint,(a,.13,e-.44),(b,.2,e-.38)); m.poly('dark',[(a,.2,e-.4),(b,.2,e-.4),(b,.2,e),(a,.2,e)]); m.lathe('iron',[(0,0),(.028,.0),(.028,.03),(0,.045)],(b-.14,.12,1.08),10,'y')
    m.box('ashlar',(-w/2-.03,-.05,-.8),(w/2+.03,.02,.42),skip='') if R.random()<.7 and not bakery else None
    if R.random()<.55 or skin.startswith('render'): m.box('stone',(-w/2-.02,-.07,ze-.30),(w/2+.02,.02,ze-.08))
    m.box('zinc',(w/2-.18,-.13,.0),(w/2-.09,-.03,ze-.1))
    roof(m,w,d,ze,zr,rf)
    if bakery: chimney(m,-w/2+.9,d-1.5,3,14.0,1.2,1.2,1)
    else:
        chimney(m,w/2-.75,d/2+R.uniform(-.8,.8),ze,zr+R.uniform(.9,1.5)); 
        if R.random()<.45: chimney(m,-w/2+.7,d/2+R.uniform(-.8,.8),ze,zr+R.uniform(.8,1.3))
    if not bakery and not open_room and R.random()<.6: [dormer(m,x,d,ze,zr,skin,paint,rf) for x in ([0] if R.random()<.5 else [-w*.22,w*.22])]
    if open_room: m.box('planks',(-w/2+.05,.36,CEIL+.12),(w/2-.05,d-.05,CEIL+.24))
    return m.obj(name,col=col)
def church(col=None):
    m=MB(); w,d=8.2,11; m.box('ashlar',(-w/2,2.6,-1),(w/2,2.6+d,6.2),skip='u'); 
    for s in (-1,1): m.poly('ashlar',[(-w/2,2.6 if s<0 else 2.6+d,6.2),(w/2,2.6 if s<0 else 2.6+d,6.2),(0,2.6 if s<0 else 2.6+d,11.4)][::(1 if s<0 else -1)])
    for s in (-1,1): q=[(s*(w/2+.3),2.4,5.85),(s*(w/2+.3),2.8+d,5.85),(0,2.8+d,11.5),(0,2.4,11.5)]; m.poly('slate',q if s>0 else q[::-1])
    m.box('ashlar',(-1.9,-.6,-1),(1.9,3.2,13.4)); m.box('stone',(-2.05,-.75,13.2),(2.05,3.35,13.5)); T=(0,1.3,23.5); q=[(-2.0,-.7,13.5),(2.0,-.7,13.5),(2.0,3.3,13.5),(-2.0,3.3,13.5)]; [m.poly('slate',[q[i],q[(i+1)%4],T]) for i in range(4)]
    for z in (10.2,): [m.poly('dark',[(x-.35,-.61,z),(x+.35,-.61,z),(x+.35,-.61,z+2),(x,-.61,z+2.35),(x-.35,-.61,z+2)]) for x in (-.7,.7)]
    m.tube('iron',[(0,1.3,23.4),(0,1.3,24.9)],.03); m.tube('iron',[(-.32,1.3,24.5),(.32,1.3,24.5)],.03); return m.obj('church',col=col)
def bridge(col=None):   # three round arches of stone; on the middle, over the water, the clock
    m=MB(); W=2.9; span=4.2; pier=1.1; mid_=2.7; crown=1.15; road=lambda y:crown*(1-(y/14.5)**2)+.02 if abs(y)<14.5 else .02
    c=[-(mid_/2+span*1.5+pier),-(mid_/2+span/2),mid_/2+span/2,mid_/2+span*1.5+pier]; r=span/2; spring=WATER+.95
    under=lambda y:next((spring+math.sqrt(max(0,r*r-(y-k)**2))*.98 for k in c if abs(y-k)<r),None)
    ys=sorted({-14.5,14.5,*[k+s*r for k in c for s in(-1,1)],*[k+r*math.cos(math.pi*i/22) for k in c for i in range(23)],*[i*.5-14.5 for i in range(59)]})
    for s in (-1,1):
        x=BX+s*W
        for a,b in zip(ys,ys[1:]):
            if b-a<1e-4: continue
            mid=(a+b)/2; ua=under(a+1e-5) if under(mid) else None; ub=under(b-1e-5) if under(mid) else None; lo=(ua,ub) if under(mid) else (WATER-1.5,)*2; q=[(x,a,lo[0]),(x,b,lo[1]),(x,b,road(b)),(x,a,road(a))]; m.poly('ashlar',q if s>0 else q[::-1])
            # parapet with its coping
            t=.34; i,o=(x-s*t,x); hi=.98; f=[(o,a,road(a)),(o,b,road(b)),(o,b,road(b)+hi),(o,a,road(a)+hi)]; g=[(i,b,road(b)-.1),(i,a,road(a)-.1),(i,a,road(a)+hi),(i,b,road(b)+hi)]; m.poly('ashlar',f if s>0 else f[::-1]); m.poly('ashlar',g if s>0 else g[::-1]); e0,e1=x-s*(t+.06),x+s*.07
            cp=[(min(e0,e1),a,road(a)+hi),(max(e0,e1),a,road(a)+hi),(max(e0,e1),b,road(b)+hi),(min(e0,e1),b,road(b)+hi)]; k=.13; m.poly('stone',[(p[0],p[1],p[2]+k) for p in cp]); 
            for u,v,w_ in ((1,2,1),(3,0,-1)): m.poly('stone',[cp[u],cp[v],(cp[v][0],cp[v][1],cp[v][2]+k),(cp[u][0],cp[u][1],cp[u][2]+k)])
        for k in c:   # the ring of long stones round each arch
            for i in range(23):
                a,b=math.pi*i/23+.012,math.pi*(i+1)/23-.012; P=lambda t,R:(x+s*.05,k+R*math.cos(t),spring+R*math.sin(t)*.98); q=[P(a,r),P(a,r+.42),P(b,r+.42),P(b,r)]; m.poly('stone',q if s>0 else q[::-1]); [m.poly('stone',z) for z in ([(BX+s*W,*q[1][1:]),q[1],q[2],(BX+s*W,*q[2][1:])],[(BX+s*W,*q[1][1:]),q[1],q[2],(BX+s*W,*q[2][1:])][::-1])]
        for k in (-(mid_/2+span+pier/2),mid_/2+span+pier/2):   # cutwaters
            p=[(x,k-pier/2,0),(x+s*1.05,k,0),(x,k+pier/2,0)]; zt=-.15
            for a,b in ((0,1),(1,2)): q=[(*p[a][:2],WATER-1.5),(*p[b][:2],WATER-1.5),(*p[b][:2],zt),(*p[a][:2],zt)]; m.poly('ashlar',q if s>0 else q[::-1])
            tp=[(*p[0][:2],zt),(*p[1][:2],zt),(*p[2][:2],zt)]; ap=(x,k,zt+.75); [m.poly('stone',(q if s>0 else q[::-1])) for q in ([tp[0],tp[1],ap],[tp[1],tp[2],ap])]
    for a,b in zip(ys,ys[1:]):
        if b-a<1e-4: continue
        m.poly('cobble',[(BX-W,a,road(a)),(BX+W,a,road(a)),(BX+W,b,road(b)),(BX-W,b,road(b))])
        if under((a+b)/2): m.poly('ashlar',[(BX+W,a,under(a+1e-5)),(BX-W,a,under(a+1e-5)),(BX-W,b,under(b-1e-5)),(BX+W,b,under(b-1e-5))])
        else: m.poly('ashlar',[(BX+W,a,WATER-1.5),(BX-W,a,WATER-1.5),(BX-W,b,WATER-1.5),(BX+W,b,WATER-1.5)])
    return m.obj('bridge',col=col)
def clock(col=None,minute=41,hour=5):   # a slender tower of stone on the upstream parapet of the middle arch, after the one on Geneva's Pont de l'Ile; four dials of opal glass, lit from within by gas
    m=MB(); x,y=CKX,0; h=1.70; z0=WATER-1.5; m.box('ashlar',(x-h-.12,y-h-.12,z0),(x+h+.12,y+h+.12,2.2)); m.box('stone',(x-h-.2,y-h-.2,2.2),(x+h+.2,y+h+.2,2.38)); m.box('ashlar',(x-h,y-h,2.38),(x+h,y+h,9.6)); m.box('stone',(x-h-.12,y-h-.12,5.75),(x+h+.12,y+h+.12,5.93)); m.box('stone',(x-h-.2,y-h-.2,9.6),(x+h+.2,y+h+.2,9.82)); 
    T=(x,y,13.6); q=[(x-h-.3,y-h-.3,9.82),(x+h+.3,y-h-.3,9.82),(x+h+.3,y+h+.3,9.82),(x-h-.3,y+h+.3,9.82)]; [m.poly('slate',[q[i],q[(i+1)%4],T]) for i in range(4)]; m.tube('iron',[(x,y,13.5),(x,y,14.6)],.025); m.lathe('brass',[(0,0),(.09,.04),(.11,.11),(.09,.18),(0,.22)],(x,y,13.75),12)
    o=m.obj('clock',col=col); zc=CKZ; r=1.45
    for i in range(4):
        d=MB(); c=Matrix.Translation((x,y,zc))@Matrix.Rotation(i*math.pi/2,4,'Z')@Matrix.Translation((0,-h-.02,0)); d.M=c
        n=48; d.poly('dial',[(r*math.cos(2*math.pi*k/n),0,r*math.sin(2*math.pi*k/n)) for k in range(n)])
        for k in range(n): a,b=2*math.pi*k/n,2*math.pi*(k+1)/n; Q=lambda R,t,yy:(R*math.cos(t),yy,R*math.sin(t)); d.poly('stone',[Q(r,a,-.10),Q(r+.17,a,-.10),Q(r+.17,b,-.10),Q(r,b,-.10)]); d.poly('stone',[Q(r+.17,a,-.10),Q(r+.17,a,.04),Q(r+.17,b,.04),Q(r+.17,b,-.10)]); d.poly('iron',[Q(r,a,0),Q(r,a,-.10),Q(r,b,-.10),Q(r,b,0)]); d.poly('black',[Q(r*.965,a,-.004),Q(r*.985,a,-.004),Q(r*.985,b,-.004),Q(r*.965,b,-.004)])
        def bar(t,r0,r1,w,yy=-.012,w1=None):
            w1=w if w1 is None else w1; w*=1.5; w1*=1.5; u=Vector((math.sin(t),0,math.cos(t))); v=Vector((math.cos(t),0,-math.sin(t))); d.poly('black',[tuple(u*r0-v*w/2+Vector((0,yy,0))),tuple(u*r0+v*w/2+Vector((0,yy,0))),tuple(u*r1+v*w1/2+Vector((0,yy,0))),tuple(u*r1-v*w1/2+Vector((0,yy,0)))])
        for k in range(60): bar(2*math.pi*k/60,r*(.74 if k%5==0 else .915),r*.965,(.075 if k%15==0 else .052) if k%5==0 else .014)
        mt=2*math.pi*minute/60; ht=2*math.pi*(hour+minute/60)/12; d.lathe('black',[(.10,-.055),(.10,0)],(0,0,0),14,'y'); d.poly('black',[(.10*math.cos(2*math.pi*k/14),-.056,.10*math.sin(2*math.pi*k/14)) for k in range(14)]); d.obj('dial%d'%i,col=col)
        for nm,ang,r0,r1,w0,w1,yy in (('hour',ht,-.24,r*.56,.20,.11,-.03),('minute',mt,-.32,r*.90,.135,.075,-.045)): g=MB(); q=[(-w0/2,yy,r0),(w0/2,yy,r0),(w0/2,yy,0),(w1/2,yy,r1),(-w1/2,yy,r1),(-w0/2,yy,0)]; g.poly('black',q); g.poly('black',[(a,yy+.008,z) for a,_,z in q][::-1]); go=g.obj('hand_%s%d'%(nm,i),col=col); go.matrix_world=c@Matrix.Rotation(ang,4,'Y')
    return o
def land(col=None):
    m=MB(); far=420
    def strip(n,ya,yb,za,zb,xs): 
        for a,b in zip(xs,xs[1:]): m.poly(n,[(a,ya,za),(b,ya,za),(b,yb,zb),(a,yb,zb)] if yb>ya else [(b,ya,za),(a,ya,za),(a,yb,zb),(b,yb,zb)])
    town=[x for x in range(-60,61,6)]; wide=[-far,-300,-220,-160,-110,-80,-60]; out=wide+town[1:]+[80,110,160,220,300,far]
    for s in (-1,1):
        strip('cobble',s*QUAY,s*28,0,0,town); strip('cobble',s*28,s*66,0,ground(66),town)
        for xs in (wide,[-w for w in wide][::-1]): strip('earth',s*(QUAY-.4),s*15,WATER-.5,-.1,xs); strip('grass',s*15,s*28,-.1,0,xs); strip('grass',s*28,s*66,0,ground(66),xs)
        strip('grass',s*66,s*140,ground(66),10,out); strip('grass',s*140,s*far,10,34,out)
        for a,b in zip(town,town[1:]):   # the wall of the quay
            q=[(a,s*QUAY,WATER-1.6),(b,s*QUAY,WATER-1.6),(b,s*QUAY,0),(a,s*QUAY,0)]; m.poly('ashlar',q[::-1] if s<0 else q); 
            if abs((a+b)/2-BX)>4: lo,hi=sorted((s*(QUAY-.08),s*(QUAY+.5))); m.box('stone',(a,lo,-.02),(b,hi,.17))
    o=m.obj('land',col=col); w=MB(); w.poly('water',[(-far,-QUAY-.02,WATER),(far,-QUAY-.02,WATER),(far,QUAY+.02,WATER),(-far,QUAY+.02,WATER)]); w.obj('water',col=col); return o
def poplar(m,x,y,z,h,R):   # bare, in winter: a stem and steep twigs
    m.tube('planks_dark',[(x,y,z-.3),(x+.05*h*.1,y,z+h*.5),(x,y,z+h)],[.16,.10,.02],5)
    for i in range(26):
        t=R.uniform(.16,.95); a=R.uniform(0,6.28); L=h*(.26*(1-t)+.05); p=Vector((x,y,z+h*t)); q=p+Vector((math.cos(a)*L*.28,math.sin(a)*L*.28,L)); m.tube('planks_dark',[p,(p+q)/2+Vector((math.cos(a),math.sin(a),0))*L*.05,q],[.035*(1.1-t),.02,.004],3)
def town(col=None,near=True,far=True):
    n=0; out={}
    for s in (-1,1):
        for r,y in enumerate(ROWS):
            for i,(f,(x_,w_)) in enumerate(FILES.items()):
                rank=(4-r) if s<0 else 5+r; key=(f,rank)
                if key in EMPTY: continue
                x,w=STANDS.get(key,(x_,w_))
                sd=hash((i*7+3,rank*13+1))%99991; R=random.Random(sd); d=9 if r==0 else R.uniform(7.6,9.2); dx=0 if r==0 else R.uniform(-.25,.25); wx=w if r==0 else w-R.uniform(.2,1.2); seat=(f=='e' and r==0); bak=key==BAKERY
                if key==('d',7): o=church(col)
                else: o=house(f'{f}{rank}',wx,d,sd,3 if (r==0 and f in 'dh' and s<0) or (r==0 and f=='g' and s>0) else (2 if r<2 or R.random()<.6 else 1),skin='render_cream' if bak else ('render_grey' if seat and s<0 else 'render_white' if seat else None),roofs='tile' if bak else None,open_room=seat,bakery=bak,col=col)
                o.name=f'{f}{rank}' if not bak else 'bakery'; o.location=(x+dx,s*y,ground(y)); o.rotation_euler=(0,0,0 if s>0 else math.pi); out[key]=o; n+=1
    print('541| houses',n); return out
