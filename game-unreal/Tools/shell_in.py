# shell_in.py : what shell_things.py made, into the game at /Game/Props under the old names, and what it wears: /Game/Look/M_Shell, one instance for each stage of the chalk. Needs graphics (surfaces cannot be made without)
import unreal, os, sys; here = os.path.dirname(os.path.abspath(__file__)); W = ['shellbody', 'shelldrawn1', 'shelldrawn2', 'shelldrawn3', 'shelldrawn4', 'shelldrawn5', 'shelldrawn6', 'fuse', 'dud', 'dudclean']; sys.argv = ['stuff.py', 'nothing']; exec(open(here + '/stuff.py').read().split("if not only or 'mats' in only")[0]); SRC = '/tmp/541/541u/pack/props/'
KIT = '/Game/Look/Kit'; TC = unreal.TextureCompressionSettings
c, = bring([SRC + 'shell_c.png'], KIT, srgb=True, compression_settings=TC.TC_BC7); nm, = bring([SRC + 'shell_n.png'], KIT, srgb=False, compression_settings=TC.TC_NORMALMAP); pk, = bring([SRC + 'shell_m.png'], KIT, srgb=False, compression_settings=TC.TC_BC7); ck = bring([f'{SRC}chalk{i}.png' for i in range(1, 7)], KIT, srgb=False, compression_settings=TC.TC_ALPHA); [E.save_asset(t.get_path_name(), False) for t in (c, nm, pk, *ck)]
m = make(LK + 'M_Shell', unreal.Material, unreal.MaterialFactoryNew()); n = Net(m); uv = n.a('TextureCoordinate'); C = n.tex('Colour', S.SAMPLERTYPE_COLOR, c, uv); N = n.tex('Normal', S.SAMPLERTYPE_NORMAL, nm, uv); K = n.tex('Pack', S.SAMPLERTYPE_LINEAR_COLOR, pk, uv); D = n.tex('Chalk', S.SAMPLERTYPE_ALPHA, ck[5], uv)
q = {'C': (C, 'RGB'), 'K': (K, 'RGB'), 'D': (D, 'R'), 'Much': (n.num('Much', 0.0), ''), 'Dirt': (n.num('Dirt', 0.0), '')}
n.end(n.hlsl('return lerp(lerp(C,float3(.60,.58,.53),saturate(D*Much)),float3(.050,.036,.025),Dirt*(1-.6*D*Much));', q, F3), P.MP_BASE_COLOR); n.end(n.hlsl('return lerp(lerp(K.g,.95,saturate(D*Much)),.8,Dirt);', q, F1), P.MP_ROUGHNESS); n.end(n.hlsl('return K.b*(1-saturate(D*Much))*(1-Dirt);', q, F1), P.MP_METALLIC); n.end(n.hlsl('return K.r;', q, F1), P.MP_AMBIENT_OCCLUSION); n.end(N, P.MP_NORMAL, 'RGB'); done(m, 'INSTANCED_STATIC_MESHES', 'NANITE')
def kind(k, chalk=None, **num):
    a = f'{KIT}/MI_{k}'; mi = E.load_asset(a) if E.does_asset_exist(a) else T.create_asset('MI_' + k, KIT, unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew()); MEL.set_material_instance_parent(mi, m)
    if chalk: MEL.set_material_instance_texture_parameter_value(mi, 'Chalk', chalk)
    [MEL.set_material_instance_scalar_parameter_value(mi, x, float(y)) for x, y in num.items()]; MEL.update_material_instance(mi); E.save_asset(a, False); return mi
wear = {'shellbody': kind('shell'), 'dudclean': kind('shell'), 'dud': kind('shell6', ck[5], Much=1), **{f'shelldrawn{i}': kind(f'shell{i}', ck[i - 1], Much=1) for i in range(1, 7)}}; brass = E.load_asset('/Game/Look/Set/MI_brass')
sys.argv = ['props.py', *W, '-fresh']; exec(open(here + '/props.py').read())
for k in W:
    s = E.load_asset(f'/Game/Props/{k}/{k}')
    for i, sl in enumerate(s.static_materials): j = int(str(sl.material_slot_name)[-1]) if str(sl.material_slot_name)[-1].isdigit() else i; s.set_material(i, brass if k == 'fuse' or j == 1 else wear[k])
    E.save_asset(f'/Game/Props/{k}/{k}', False); log(k, 'wears', [str(q.material_slot_name) + ':' + (q.material_interface.get_name() if q.material_interface else '-') for q in s.static_materials])
log('the shells are in')
