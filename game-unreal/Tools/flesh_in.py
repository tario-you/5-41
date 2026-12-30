# flesh_in.py : what flesh_things.py made, into the game at /Game/Props (the old names, so all that throws it about goes on as before), and the surface it wears: /Game/Look/M_Flesh. Needs graphics (surfaces cannot be made without)
import unreal, os, sys; here = os.path.dirname(os.path.abspath(__file__)); ALL = ['meat0', 'meat1', 'meat2', 'meat3', 'bone', 'stump', 'clod0', 'clod1', 'clod2', 'clod3']; ARGS = sys.argv[1:]; sys.argv = ['stuff.py', 'nothing']; exec(open(here + '/stuff.py').read().split("if not only or 'mats' in only")[0]); W = [a for a in ARGS if a in ALL] or ([] if 'look' in ARGS else ALL); SRC = '/tmp/541/541u/pack/props/'
KIT = '/Game/Look/Kit'; TC = unreal.TextureCompressionSettings
c, = bring([SRC + 'flesh_c.png'], KIT, srgb=True, compression_settings=TC.TC_BC7); nm, = bring([SRC + 'flesh_n.png'], KIT, srgb=False, compression_settings=TC.TC_NORMALMAP); pk, = bring([SRC + 'flesh_m.png'], KIT, srgb=False, compression_settings=TC.TC_BC7); [E.save_asset(t.get_path_name(), False) for t in (c, nm, pk)]
# the grain comes out of a picture, what is fat, skin and clot out of the corners' colours (G, B, A), and blood runs over all of it
m = make(LK + 'M_Flesh', unreal.Material, unreal.MaterialFactoryNew()); n = Net(m); uv0 = n.a('TextureCoordinate'); uv = n.op('Multiply', uv0, n.num('Tile', 8.333)); V = n.a('VertexColor'); C = n.tex('Colour', S.SAMPLERTYPE_COLOR, c, uv); N = n.tex('Normal', S.SAMPLERTYPE_NORMAL, nm, uv); K = n.tex('Parts', S.SAMPLERTYPE_LINEAR_COLOR, pk, uv)
e = n.hlsl('''float h=K.r, clot=K.b; float f=smoothstep(.35,.65,V.g+(h-.5)*.6), s=smoothstep(.4,.6,V.b+(h-.5)*.35);
float3 c=lerp(C.rgb,float3(.25,.150,.062)*(.6+.8*h),f); c=lerp(c,float3(.205,.108,.072)*(.8+.4*h),s); c=lerp(c,lerp(float3(.40,.31,.20),float3(.20,.105,.052),saturate(clot*1.3-.3))*(.75+.4*h),Bone);
float w=smoothstep(.34,.80,clot*.62+A*.62+Bone*.10+f*.05); c=lerp(c,float3(.026,.0014,.0011),w*lerp(.93,.86,Bone));
float r=lerp(lerp(K.g+.06,.42,max(s,Bone*.6)),.16,w); float dirt=saturate(Dirt*(.35+1.3*clot)); c=lerp(c,float3(.050,.036,.025)*(.7+.6*h),dirt*.8); r=lerp(r,.75,dirt*.7); return float4(c*Dark,r);''',
    {'C': (C, 'RGB'), 'K': (K, 'RGB'), 'V': (V, ''), 'A': (V, 'A'), 'Bone': (n.num('Bone', 0.0), ''), 'Dark': (n.num('Dark', .72), ''), 'Dirt': (n.num('Dirt', 0.0), '')})
rgb = n.a('ComponentMask', r=True, g=True, b=True, a=False); n.l(e, rgb); a = n.a('ComponentMask', r=False, g=False, b=False, a=True); n.l(e, a); n.end(rgb, P.MP_BASE_COLOR); n.end(a, P.MP_ROUGHNESS); n.end(N, P.MP_NORMAL, 'RGB'); n.end(n.num('Shine', .55), P.MP_SPECULAR); done(m, 'INSTANCED_STATIC_MESHES', 'NANITE')
def kind(k, parent, **num):
    q = f'{KIT}/MI_{k}'; mi = E.load_asset(q) if E.does_asset_exist(q) else T.create_asset('MI_' + k, KIT, unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew()); MEL.set_material_instance_parent(mi, parent); [MEL.set_material_instance_scalar_parameter_value(mi, s, v) for s, v in num.items()]; MEL.update_material_instance(mi); E.save_asset(q, False); return mi
flesh, bone = kind('flesh', m), kind('bone', m, Bone=1.0)
# earth: the mud of the battlefield, in lumps. Wet and darker on the side that lay down
mud = [E.load_asset(f'/Game/Moments/Set/scene/Textures/tex-brown_mud_03_{q}_jpg') for q in ('diff', 'nor', 'arm')]; g = make(LK + 'M_Clod', unreal.Material, unreal.MaterialFactoryNew()); n = Net(g); uv = n.op('Multiply', n.a('TextureCoordinate'), n.num('Tile', 1.0)); C, N, K = n.tex('Colour', mud[0].get_editor_property('srgb') and S.SAMPLERTYPE_COLOR or S.SAMPLERTYPE_LINEAR_COLOR, mud[0], uv), n.tex('Normal', S.SAMPLERTYPE_NORMAL, mud[1], uv), n.tex('Parts', mud[2].get_editor_property('srgb') and S.SAMPLERTYPE_COLOR or S.SAMPLERTYPE_LINEAR_COLOR, mud[2], uv)
n.end(n.hlsl('return C*float3(.62,.55,.47)*lerp(.55,1.,K.r);', {'C': (C, 'RGB'), 'K': (K, 'RGB')}, F3), P.MP_BASE_COLOR); n.end(n.hlsl('return saturate(K.g*.92);', {'K': (K, 'RGB')}, F1), P.MP_ROUGHNESS); n.end(N, P.MP_NORMAL, 'RGB'); done(g, 'INSTANCED_STATIC_MESHES', 'NANITE')
if W:
    sys.argv = ['props.py', *W, '-fresh']; exec(open(here + '/props.py').read())
    for k in W:
        s = E.load_asset(f'/Game/Props/{k}/{k}')
        for i, sl in enumerate(s.static_materials): j = int(str(sl.material_slot_name)[-1]) if str(sl.material_slot_name)[-1].isdigit() else i; s.set_material(i, g if k.startswith('clod') else bone if k == 'bone' and j == 0 or k == 'stump' and j == 1 else flesh)
        E.save_asset(f'/Game/Props/{k}/{k}', False); log(k, 'wears', [str(q.material_slot_name) + ':' + (q.material_interface.get_name() if q.material_interface else '-') for q in s.static_materials])
log('flesh is in')
