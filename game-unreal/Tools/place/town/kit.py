# kit.py : what everything of the 1917 town is made with (Blender). A mesh builder that lays pictures on in real metres, the surfaces, and a few turned and bent things
import bpy,math,random,os
from mathutils import Vector,Matrix
TEX="../sleep-of-nations/public/assets/tex/"
MDL=TEX[:-4]+"mdl/"
OWN='./Tools/place/town/tex/'   # pictures drawn for the town
# name: picture, tint, how many metres one picture covers, roughness times, metal, light
S=dict(
 render_cream=('plaster_grey_04',(1.28,1.17,.95),2.4,1,0), render_grey=('plaster_grey_04',(.92,.93,.93),2.4,1,0), render_ochre=('plaster_grey_04',(1.22,.98,.62),2.4,1,0), render_white=('plaster_grey_04',(1.42,1.40,1.32),2.4,1,0), render_rose=('plaster_grey_04',(1.22,.94,.82),2.4,1,0),
 brick=('red_brick_03',(.92,.86,.82),1.07,1,0), brick_dark=('red_brick_03',(.60,.56,.55),1.07,1,0), brick_white=('red_brick_03',(1.15,1.22,1.25),1.07,1,0),
 stone=('concrete_wall_008',(1.02,.97,.87),2.6,1,0), ashlar=('concrete_wall_008',(.84,.80,.72),2.6,1,0),
 slate=('roof_slates_02',(.80,.86,.95),2.9,.9,0), tile=('roof_slates_02',(1.30,.76,.56),2.9,1,0), tile_old=('roof_slates_02',(1.02,.72,.58),2.9,1,0),
 cobble=('cobblestone_floor_04',(.80,.79,.77),2.2,.92,0), earth=('brown_mud_03',(.75,.74,.70),4,1,0), grass=('withered_grass',(.58,.66,.45),4,1,0),
 planks=('worn_planks',(.80,.70,.58),1.6,1,0), planks_dark=('dark_wooden_planks',(1.0,.92,.82),1.7,1,0), wood_table=('wood_table_worn',(.95,.85,.74),1.2,1,0), wood_red=('wood_table_worn',(.62,.42,.30),1.2,.8,0),
 paint_green=('worn_planks',(.17,.27,.22),1.3,.8,0), paint_blue=('worn_planks',(.22,.29,.36),1.3,.8,0), paint_brown=('worn_planks',(.34,.22,.15),1.3,.8,0), paint_white=('plaster_grey_04',(1.35,1.32,1.22),3,.62,0),
 paper=('decrepit_wallpaper',(1.0,.94,.80),1.6,1,0), limed=(('plaster_grey_04','red_brick_03'),(1.12,1.07,.95),1.07,1,0), lime=('plaster_grey_04',(1.35,1.30,1.17),2.2,1,0),
 his_wall=('plaster_grey_04',(.62,.60,.50),1.82,1,0), her_paper=(('her_paper','plaster_grey_04'),(1,1,1),.26,1.05,0), table_dark=('wood_table_worn',(.46,.47,.43),1.0,1,0), floor_dark=('dark_wooden_planks',(.6,.45,.35),1.67,1,0), sq_l=('wood_table_worn',(2.5,2.9,2.75),.435,1,0), sq_d=('wood_table_worn',(.20,.15,.11),.435,1,0), lamp_china=('mdl:vintage_oil_lamp',(1,1,1),1,1,0),   # the filmed rooms
 wool=('poly_wool_herringbone',(.42,.44,.42),.45,1,0), lamp_iron=('mdl:street_lamp_01',(1,1,1),1,1,0), bed_paint=('mdl:old_bed_frame',(1,1,1),1,1,0), note_a=(('note_a','plaster_grey_04'),(.92,.92,.92),1,1,0), note_b=(('note_b','plaster_grey_04'),(.92,.92,.92),1,1,0), linen=('poly_wool_herringbone',(1.7,1.66,1.55),.30,1,0),
)
P=dict( # plain: colour, rough, metal, light, clear
 iron=((.028,.028,.030),.48,.9,0,0), zinc=((.24,.26,.28),.45,.9,0,0), lantern_tin=((.060,.058,.052),.62,.35,0,0), brass=((.60,.40,.15),.30,1,0,0), nickel=((.62,.60,.56),.22,1,0,0), black=((.012,.012,.013),.32,0,0,0), dark=((.004,.004,.005),.9,0,0,0),
 boxwood=((.56,.39,.21),.55,0,0,0), ebony=((.026,.015,.010),.5,0,0,0), oak=((.10,.045,.02),.5,0,0,0), sash=((.20,.19,.16),.55,0,0,0), cream=((.30,.28,.22),.6,0,0,0), tin=((.30,.30,.29),.46,1,0,0), lime_wood=((.74,.62,.44),.62,0,0,0), lime_roof=((.42,.15,.07),.6,0,0,0), field_l=((.43,.30,.165),.8,0,0,0), field_d=((.095,.045,.025),.8,0,0,0), river_paint=((.030,.125,.19),.5,0,0,0),
 porcelain=((.82,.80,.74),.18,0,0,0), cane=((.55,.40,.20),.6,0,0,0), bent=((.060,.022,.010),.42,0,0,0), leather=((.055,.032,.020),.5,0,0,0), crust=((.42,.20,.07),.7,0,0,0), clay=((.36,.15,.08),.85,0,0,0),
 band=((.50,.45,.34),.8,0,0,0), cotton=((.10,.085,.06),.9,0,0,0),
 flame=((1,.55,.18),1,0,60,0), dial=((1,.86,.60),1,0,5.0,0), oven=((1,.42,.12),1,0,3.0,0), glass=((1,1,1),.02,0,0,1), glass_oil=((1,.80,.45),.02,0,0,1), water=((.010,.016,.018),.045,0,0,0))
def mat(n):
    m=bpy.data.materials.get(n)
    if m: return m
    m=bpy.data.materials.new(n); m.use_nodes=True; t=m.node_tree; b=t.nodes['Principled BSDF']; L=t.links.new
    if n in S:
        pic,tint,_,ro,me=S[n]
        def img(k,cs):
            q=t.nodes.new('ShaderNodeTexImage'); pc=pic if isinstance(pic,str) else pic[0 if k=='diff' else 1]; q.image=bpy.data.images.load((OWN if pc.startswith(('note','her_')) else TEX)+pc+'_'+k+'.jpg',check_existing=True); q.image.colorspace_settings.name=cs; return q
        d=img('diff','sRGB'); x=t.nodes.new('ShaderNodeMix'); x.data_type='RGBA'; x.blend_type='MULTIPLY'; x.inputs[0].default_value=1; x.clamp_result=False; L(d.outputs[0],x.inputs[6]); x.inputs[7].default_value=(*tint,1); L(x.outputs[2],b.inputs['Base Color'])
        no=img('nor','Non-Color'); nm=t.nodes.new('ShaderNodeNormalMap'); nm.inputs[0].default_value=.45 if 'plaster' in pic else .8; L(no.outputs[0],nm.inputs[1]); L(nm.outputs[0],b.inputs['Normal'])
        a=img('arm','Non-Color'); sp=t.nodes.new('ShaderNodeSeparateColor'); L(a.outputs[0],sp.inputs[0]); mu=t.nodes.new('ShaderNodeMath'); mu.operation='MULTIPLY'; mu.inputs[1].default_value=ro; L(sp.outputs[1],mu.inputs[0]); L(mu.outputs[0],b.inputs['Roughness'])
    else:
        c,ro,me,gl,cl=P[n]; b.inputs['Base Color'].default_value=(*c,1); b.inputs['Roughness'].default_value=ro; b.inputs['Metallic'].default_value=me
        if gl: b.inputs['Emission Color'].default_value=(*c,1); b.inputs['Emission Strength'].default_value=gl
        if cl: # thin glass that lets light through without bending it
            for q in list(t.nodes): t.nodes.remove(q)
            o=t.nodes.new('ShaderNodeOutputMaterial'); mx=t.nodes.new('ShaderNodeMixShader'); tr=t.nodes.new('ShaderNodeBsdfTransparent'); tr.inputs[0].default_value=(*c,1); g=t.nodes.new('ShaderNodeBsdfGlossy'); g.inputs['Roughness'].default_value=.03; f=t.nodes.new('ShaderNodeFresnel'); f.inputs[0].default_value=1.42; L(f.outputs[0],mx.inputs[0]); L(tr.outputs[0],mx.inputs[1]); L(g.outputs[0],mx.inputs[2]); L(mx.outputs[0],o.inputs[0])
        if n=='water':
            nz=t.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value=1.0; nz.inputs['Detail'].default_value=5; co=t.nodes.new('ShaderNodeTexCoord'); mp=t.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(.55,1.5,1); L(co.outputs['Object'],mp.inputs[0]); L(mp.outputs[0],nz.inputs['Vector']); bu=t.nodes.new('ShaderNodeBump'); bu.inputs['Strength'].default_value=.22; bu.inputs['Distance'].default_value=.05; L(nz.outputs[0],bu.inputs['Height']); L(bu.outputs[0],b.inputs['Normal'])
    return m
class MB:
    def __init__(s): s.v=[]; s.f=[]; s.m=[]; s.uv=[]; s.mats=[]; s.M=Matrix.Identity(4); s.off=(random.random()*7,random.random()*7)
    def mi(s,n):
        if n not in s.mats: s.mats.append(n)
        return s.mats.index(n)
    def poly(s,n,pts,uv=None):   # pts counter-clockwise seen from outside
        pts=[Vector(p) for p in pts]; k=S[n][2] if n in S else 1.0
        if uv is None:
            nr=(pts[1]-pts[0]).cross(pts[2]-pts[0]); nr=nr.normalized() if nr.length>1e-12 else Vector((0,0,1)); up=Vector((0,0,1))
            if abs(nr.z)>.97: a,b=Vector((1,0,0)),Vector((0,1,0))
            else: a=up.cross(nr).normalized(); b=nr.cross(a).normalized()
            uv=[(p.dot(a)/k+s.off[0],p.dot(b)/k+s.off[1]) for p in pts]
        i=len(s.v); s.v+=[tuple(s.M@p) for p in pts]; s.f.append(tuple(range(i,i+len(pts)))); s.m.append(s.mi(n)); s.uv+=uv
    def box(s,n,lo,hi,skip='',M=None):
        x0,y0,z0=lo; x1,y1,z1=hi; c=[(x0,y0,z0),(x1,y0,z0),(x1,y1,z0),(x0,y1,z0),(x0,y0,z1),(x1,y0,z1),(x1,y1,z1),(x0,y1,z1)]
        if M is not None: c=[tuple(M@Vector(q)) for q in c]
        for k,q in dict(f=(0,1,5,4),r=(1,2,6,5),b=(2,3,7,6),l=(3,0,4,7),u=(4,5,6,7),d=(3,2,1,0)).items():
            if k not in skip: s.poly(n,[c[i] for i in q])
    def lathe(s,n,prof,c=(0,0,0),seg=24,axis='z'):   # prof: (radius, height) from the bottom up
        ax={'z':lambda r,a,h:(r*math.cos(a),r*math.sin(a),h),'y':lambda r,a,h:(r*math.cos(a),h,-r*math.sin(a)),'x':lambda r,a,h:(h,r*math.cos(a),r*math.sin(a))}[axis]; c=Vector(c)
        for (r0,h0),(r1,h1) in zip(prof,prof[1:]):
            for i in range(seg):
                a,b=2*math.pi*i/seg,2*math.pi*(i+1)/seg; q=[ax(r0,a,h0),ax(r0,b,h0),ax(r1,b,h1),ax(r1,a,h1)]
                if r0<1e-6: q=[q[0],q[2],q[3]]
                elif r1<1e-6: q=q[:3]
                s.poly(n,[c+Vector(p) for p in q])
    def tube(s,n,pts,r,seg=8):   # something round along points
        pts=[Vector(p) for p in pts]; prev=None; sd=None
        for i,p in enumerate(pts):
            g=(pts[min(i+1,len(pts)-1)]-pts[max(i-1,0)]).normalized(); sd=(sd or Vector((.31,.77,.55))); a=sd-g*sd.dot(g); a.normalize(); sd=a; b=g.cross(a); rr=r[i] if isinstance(r,(list,tuple)) else r; ring=[p+(a*math.cos(2*math.pi*k/seg)+b*math.sin(2*math.pi*k/seg))*rr for k in range(seg)]
            if prev: [s.poly(n,[prev[k],prev[(k+1)%seg],ring[(k+1)%seg],ring[k]]) for k in range(seg)]
            else: s.poly(n,ring[::-1])
            prev=ring
        s.poly(n,prev)
    def obj(s,name,smooth=False,bevel=0,col=None):
        me=bpy.data.meshes.new(name); me.from_pydata(s.v,[],s.f); u=me.uv_layers.new(name='UVMap'); u.data.foreach_set('uv',[c for p in s.uv for c in p]); [me.materials.append(mat(n)) for n in s.mats]; me.polygons.foreach_set('material_index',s.m); me.update(); o=bpy.data.objects.new(name,me); (col or bpy.context.scene.collection).objects.link(o)
        if smooth or bevel:
            w=o.modifiers.new('w','WELD'); w.merge_threshold=.0002
        if bevel: b=o.modifiers.new('b','BEVEL'); b.width=bevel; b.segments=2; b.limit_method='ANGLE'; b.angle_limit=.6; b.harden_normals=False
        if smooth or bevel: me.polygons.foreach_set('use_smooth',[True]*len(me.polygons)); e=o.modifiers.new('e','EDGE_SPLIT') if smooth and not bevel else None; 
        if smooth and not bevel: e.split_angle=.62
        if bevel: o.modifiers.new('n','WEIGHTED_NORMAL')
        return o
def bezier(p,n=16):   # a smooth line through these points (Catmull-Rom)
    p=[Vector(q) for q in p]; p=[p[0]*2-p[1]]+p+[p[-1]*2-p[-2]]; o=[]
    for i in range(1,len(p)-2):
        for k in range(n):
            t=k/n; o.append(.5*((2*p[i])+(-p[i-1]+p[i+1])*t+(2*p[i-1]-5*p[i]+4*p[i+1]-p[i+2])*t*t+(-p[i-1]+3*p[i]-3*p[i+1]+p[i+2])*t**3))
    return o+[p[-2]]
def model(name,at,rot=0,scale=1,col=None):
    d=MDL+name; f=[x for x in os.listdir(d) if x.endswith(('.gltf','.glb'))][0]; before=set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=d+'/'+f); new=[o for o in bpy.data.objects if o not in before]; e=bpy.data.objects.new(name,None); (col or bpy.context.scene.collection).objects.link(e)
    for o in new:
        if o.parent is None: o.parent=e
    e.location=at; e.rotation_euler=(0,0,rot); e.scale=(scale,)*3; return e
