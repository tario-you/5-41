# soldiers.py [kind_or_name ...] : brings Art/people into the engine: body, face shapes, skin, cloth, leather, steel, and the engine's running, flinching and falling moved onto their bones
import unreal, sys, os, glob, random
[unreal.SystemLibrary.execute_console_command(None, c) for c in ('Editor.AsyncTextureCompilation 0', 'Editor.AsyncSkinnedAssetCompilation 0', 'Editor.AsyncStaticMeshCompilation 0')]   # saving something still being built on another thread crashed the editor once
ROOT = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()); ART = ROOT + 'Art/people/'; OUT = '/Game/People'; MAN = '/Game/Characters/Mannequins'
E = unreal.EditorAssetLibrary; MEL = unreal.MaterialEditingLibrary; T = unreal.AssetToolsHelpers.get_asset_tools(); P = unreal.MaterialProperty; S = unreal.MaterialSamplerType; log = lambda *a: unreal.log('541| ' + ' '.join(map(str, a)))
def put(o, **kw):
    for n, v in kw.items():
        try: o.set_editor_property(n, v)
        except Exception as e: log('NO', type(o).__name__, n, str(e).splitlines()[0][:140])
def make(path, cls, fac):
    if E.does_asset_exist(path): return E.load_asset(path)
    return T.create_asset(path.rsplit('/', 1)[1], path.rsplit('/', 1)[0], cls, fac)
want = [a for a in sys.argv[1:] if not a.startswith('-')]
names = sorted(os.path.basename(f)[:-4] for f in glob.glob(ART + '*.fbx')); names = [n for n in names if not want or any(w in n for w in want)]; log('people', len(names), names)

# ---- pictures: colour is colour, the other two are numbers
def picture(n, which):
    if which == 'colour' and os.path.exists(f'{ART}{n}_colour2.png'): which = 'colour2'   # with the camouflage, the flag and the name tape off (port/plain.py)
    p = f'{OUT}/Tex/T_{n}_{which}'
    src = f'{ART}{n}_mask2.png' if which == 'mask' and os.path.exists(f'{ART}{n}_mask2.png') else f'{ART}{n}_strands.png' if which == 'colour' and os.path.exists(f'{ART}{n}_strands.png') else f'{ART}{n}_{which}.png'   # strands: loose hair in the colour of the head (port/strands.py). mask2: with the folds in its fourth channel (port/wear.py)
    if not E.does_asset_exist(p) or ('-wear' in sys.argv and which == 'mask'):
        t = unreal.AssetImportTask(); put(t, filename=src, destination_path=f'{OUT}/Tex', destination_name=f'T_{n}_{which}', automated=True, save=False, replace_existing=True); T.import_asset_tasks([t]); x = E.load_asset(p)
        if n in HEADS and n not in CLOSE: put(x, max_texture_size=2048)   # one of hundreds: half the size, a quarter of the memory
        if which == 'mask': put(x, srgb=False, compression_settings=unreal.TextureCompressionSettings.TC_MASKS)
        if which == 'normal': put(x, srgb=False, compression_settings=unreal.TextureCompressionSettings.TC_NORMALMAP)
        E.save_asset(p, False)
    return E.load_asset(p)

def swatch(n):   # weave and dents, one small tile each, shared by everybody
    p = f'{OUT}/Tex/{n}'
    if not E.does_asset_exist(p) or '-wear' in sys.argv: t = unreal.AssetImportTask(); put(t, filename=f'{ROOT}Art/look/{n}.png', destination_path=OUT + '/Tex', destination_name=n, automated=True, save=False, replace_existing=True); T.import_asset_tasks([t]); put(E.load_asset(p), srgb=False, compression_settings=unreal.TextureCompressionSettings.TC_MASKS); E.save_asset(p, False)
    return E.load_asset(p)
def hlsl(n, code, inputs, width):
    e = n.a('Custom', code=code, output_type=getattr(unreal.CustomMaterialOutputType, 'CMOT_FLOAT%d' % width)); L = []
    for k in inputs: c = unreal.CustomInput(); c.set_editor_property('input_name', k); L.append(c)
    e.set_editor_property('inputs', L); [n.l(f, e, k, o) for k, (f, o) in inputs.items()]; return e
def near_tile(n, name, tex, u):   # Epic's own pores, out of the engine's MetaHuman folder: about a centimetre a tile, on the hands and on the face, which lie in the picture at different sizes
    t = E.load_asset(f'{OUT}/Skin/{tex}'); C = unreal.TextureCompressionSettings; cs, rgb = t.get_editor_property('compression_settings'), t.get_editor_property('srgb')
    if t.get_editor_property('virtual_texture_streaming'): put(t, virtual_texture_streaming=False); E.save_asset(f'{OUT}/Skin/{tex}', False)
    kind = S.SAMPLERTYPE_NORMAL if cs == C.TC_NORMALMAP else S.SAMPLERTYPE_MASKS if cs == C.TC_MASKS else (S.SAMPLERTYPE_GRAYSCALE if rgb else S.SAMPLERTYPE_LINEAR_GRAYSCALE) if cs == C.TC_GRAYSCALE else S.SAMPLERTYPE_ALPHA if cs == C.TC_ALPHA else S.SAMPLERTYPE_COLOR if rgb else S.SAMPLERTYPE_LINEAR_COLOR
    log('tile', tex, cs, 'srgb', rgb, 'as', kind, t.blueprint_get_size_x()); return n.tex(name, kind, t, hlsl(n, 'return U*(U.x<.5?165:100);', {'U': (u, '')}, 2))
FAR = ('enemy', 'masked', 'muffled'); CLOSE = ('soldier_Military_Male_24', 'enemy_Emil', 'worker_Emil', 'woman_Maud')   # Teodor, and the man you kill, who wakes one life later: other heads on soldiers' bodies, and seen from as near as anybody
def nears():   # says which bodies are seen from close by
    c = 0
    for q in E.list_assets(f'{OUT}/Mat', False):
        a = q.split('.')[0]; f = a.rsplit('/', 1)[1]
        if f.startswith('MI_') and f.endswith('_body') and (f[3:-5] in CLOSE or f[3:].split('_')[0] not in FAR and f[3:-5] not in HEADS): mi = E.load_asset(a); MEL.set_material_instance_static_switch_parameter_value(mi, 'Near', True); MEL.update_material_instance(mi); c += E.save_asset(a, False)
    log('near', c, 'bodies')
def man(n):   # a number of his own for every man: the crowd's come from the engine, a figure's from FFFigure (its first custom number)
    a = n.a('ScalarParameter', parameter_name='Man', default_value=0.0); put(a, use_custom_primitive_data=True, primitive_data_index=0); return hlsl(n, 'return frac(A+B);', {'A': (n.a('PerInstanceRandom'), ''), 'B': (a, '')}, 1)

class Net:
    def __init__(s, m): s.m = m; s.y = 0; MEL.delete_all_material_expressions(m)
    def a(s, cls, **kw): s.y += 130; e = MEL.create_material_expression(s.m, getattr(unreal, 'MaterialExpression' + cls), -500 - s.y % 1100, s.y); put(e, **kw); return e
    def l(s, f, t, i='', o=''): assert MEL.connect_material_expressions(f, o, t, i), (type(f).__name__, o, type(t).__name__, i)
    def tex(s, n, kind, t, uv=None): e = s.a('TextureSampleParameter2D', parameter_name=n, sampler_type=kind); e.set_editor_property('texture', t); uv and s.l(uv, e, 'UVs'); return e
    def num(s, n, v): return s.a('ScalarParameter', parameter_name=n, default_value=v)
    def col(s, n, v): return s.a('VectorParameter', parameter_name=n, default_value=unreal.LinearColor(*v, 1))
    def op(s, k, a, b, ao='', bo=''): e = s.a(k); s.l(a, e, 'A', ao); s.l(b, e, 'B', bo); return e
    def lerp(s, a, b, t, ao='', bo='', to=''): e = s.a('LinearInterpolate'); s.l(a, e, 'A', ao); s.l(b, e, 'B', bo); s.l(t, e, 'Alpha', to); return e
    def end(s, e, prop, o=''): assert MEL.connect_material_property(e, o, prop), prop

def mud(n, base, rough):   # the same mud on everybody, thickest at the boots, broken up by the ground's own pattern
    dirt = E.load_asset('/Game/People/Tex/T_mud'); wp = n.a('LocalPosition') if hasattr(unreal, 'MaterialExpressionLocalPosition') else n.a('WorldPosition'); z = n.a('ComponentMask', r=False, g=False, b=True, a=False); n.l(wp, z)
    up = n.a('SmoothStep') if hasattr(unreal, 'MaterialExpressionSmoothStep') else None; hi = n.num('MudTop', 95.0); lo = n.num('MudFull', 12.0); uv = n.a('TextureCoordinate', u_tiling=3.0, v_tiling=3.0); d = n.tex('Mud', S.SAMPLERTYPE_COLOR, dirt, uv)
    n.l(hi, up, 'Min'); n.l(lo, up, 'Max'); n.l(z, up, 'Value'); r = n.a('ComponentMask', r=True, g=False, b=False, a=False); n.l(d, r, '', 'RGB'); k = n.op('Multiply', up, n.op('Add', n.op('Multiply', r, n.num('Break', 2.2)), n.num('Dirt', .15))); amt = n.a('Saturate'); n.l(k, amt)
    mc = n.op('Multiply', d, n.col('MudTint', (.55, .47, .38)), 'RGB'); return n.lerp(base, mc, amt), n.lerp(rough, n.num('MudRough', .62), amt), amt

def surfaces():
    if not E.does_asset_exist('/Game/People/Tex/T_mud'):
        t = unreal.AssetImportTask(); put(t, filename=ROOT + '../sleep-of-nations/public/assets/tex/brown_mud_03_diff.jpg', destination_path=OUT + '/Tex', destination_name='T_mud', automated=True, save=True, replace_existing=True); T.import_asset_tasks([t])
    black = E.load_asset('/Engine/EngineResources/Black'); white = E.load_asset('/Engine/EngineResources/WhiteSquareTexture'); flat = E.load_asset('/Engine/EngineMaterials/DefaultNormal'); one = names[0]
    prof = make(f'{OUT}/Mat/SSP_Skin', unreal.SubsurfaceProfile, unreal.SubsurfaceProfileFactory())
    # left as the engine makes it, light went over a centimetre under the skin and straight through fingers: under the lamp in the works people looked like wax with a lamp inside (12-28, 4:36 AM)
    # (5.9 works the scatter radius out from the mean free path, 2.7 cm as it comes, and does not read scatter_radius: SubsurfaceProfile.cpp, 'Data.ScatterRadius =')
    sp = prof.get_editor_property('settings'); L4 = lambda *c: unreal.LinearColor(*c, 1); put(sp, mean_free_path_distance=.32, mean_free_path_color=L4(1, .42, .32), surface_albedo=L4(.60, .42, .34), extinction_scale=9.0, transmission_tint_color=L4(0, 0, 0)); put(prof, settings=sp); E.save_asset(f'{OUT}/Mat/SSP_Skin', False); q = prof.get_editor_property('settings'); log('skin: light goes', round(q.get_editor_property('mean_free_path_distance'), 2), 'cm under it, tint through it', q.get_editor_property('transmission_tint_color').r)
    # body: one picture holds skin and uniform; the mask says which is which, how rough, and where the folds are (.5 is flat)
    m = make(f'{OUT}/Mat/M_Body', unreal.Material, unreal.MaterialFactoryNew()); put(m, shading_model=unreal.MaterialShadingModel.MSM_SUBSURFACE_PROFILE, subsurface_profile=prof); n = Net(m); c = n.tex('Colour', S.SAMPLERTYPE_COLOR, picture(one, 'colour')); k = n.tex('Mask', S.SAMPLERTYPE_MASKS, picture(one, 'mask')); nn = n.tex('Normal', S.SAMPLERTYPE_NORMAL, picture(one, 'normal'))
    w = n.tex('Wool', S.SAMPLERTYPE_MASKS, swatch('T_wool'), n.a('TextureCoordinate', u_tiling=30.0, v_tiling=30.0)); d = n.tex('Mud', S.SAMPLERTYPE_COLOR, E.load_asset('/Game/People/Tex/T_mud'), n.a('TextureCoordinate', u_tiling=3.0, v_tiling=3.0)); z = n.a('ComponentMask', r=False, g=False, b=True, a=False); n.l(n.a('LocalPosition'), z); r = man(n); P_ = lambda q, v: (n.num(q, v), '')
    base = {'K': (k, 'RGBA'), 'D': (d, 'RGB'), 'Z': (z, ''), 'R': (r, '')}
    # how much mud is on this spot: up the legs to a height of his own, in splashes above that, and most where a fold catches it
    amt = hlsl(n, 'float top=Top*lerp(.65,1.5,frac(R*7.7)); float up=smoothstep(top,Full,Z)*(D.r*Break+Dirt); float m=saturate((D.r-.03)/.15); float sp=smoothstep(.45,1.10,m+(.5-K.a)*.40+(frac(R*3.1)-.5)*.34)*Grime*lerp(1,.35,saturate(K.b*2))*lerp(1,.22,smoothstep(55,120,Z)); return saturate(max(up,sp*.85));', {**base, 'Top': P_('MudTop', 95.0), 'Full': P_('MudFull', 12.0), 'Break': P_('Break', 2.2), 'Dirt': P_('Dirt', .15), 'Grime': P_('Grime', 0.0)}, 1)
    # wet: rain on the shoulders, and what the ground gave him
    wet = hlsl(n, 'return saturate(Wet*(smoothstep(.15,1.10,saturate((D.g-.023)/.12)*.8+frac(R*5.3)*.35)*lerp(.85,.25,smoothstep(55,120,Z))+smoothstep(118,160,Z)*.6+A*.5));', {**base, 'A': (amt, ''), 'Wet': P_('Wet', 0.0)}, 1)
    col = hlsl(n, """float cl=K.r, sk=saturate(K.b*1.2)*(1-cl), f=K.a; float l=dot(C,float3(.3,.6,.1));
float3 own=C*Cloth; float3 wool=Wool*clamp(l/.062,.45,1.7)*lerp(.52,1.25,frac(R*3.7))*lerp(float3(1.12,.98,.80),float3(.97,.98,.96),frac(R*11.3));
float3 a=lerp(own,wool,Drab); a*=lerp(1,.62+.76*W.b,Weave)*lerp(1,f<.5?.22+1.56*f:1+(f-.5)*.55,Fold); a=lerp(a,a*1.45+.003,Drab*smoothstep(.62,.9,f)*.6); a*=1-.38*H;
float3 s=lerp(l*float3(1.08,1,.94),C,.70)*Skin; float g=saturate(saturate((D.g-.023)/.12)*1.25-.10+(.5-f)*2.4); s*=lerp(1,.45+1.1*f,.55); s=lerp(s,lerp(s*float3(.62,.54,.47),float3(.092,.068,.047),.42),SkinDirt*(.30+.50*smoothstep(0,1,g)));
float3 o=lerp(lerp(C*lerp(1,.5+f,.6),s,sk),a,cl); return lerp(o,D*Tint*lerp(1,.55,H),A);""", {**base, 'C': (c, 'RGB'), 'W': (w, 'RGB'), 'A': (amt, ''), 'H': (wet, ''), 'Cloth': (n.col('Cloth', (1, 1, 1)), ''), 'Wool': (n.col('Wool', (.088, .064, .035)), ''), 'Skin': (n.col('Skin', (.86, .84, .84)), ''), 'Tint': (n.col('MudTint', (.55, .47, .38)), ''), 'Drab': P_('Drab', 0.0), 'Weave': P_('Weave', .35), 'Fold': P_('Fold', .7), 'SkinDirt': P_('SkinDirt', .10)}, 3)
    rough = hlsl(n, 'float cl=K.r, sk=saturate(K.b*1.2)*(1-cl); float o=lerp(K.g*Ro,max(K.g*Ro,.90),cl); o=lerp(o,saturate(o+.16*SkinDirt-.10*(K.a-.5)),sk); o=lerp(o,MudR,A); return lerp(o,lerp(.40,.70,cl*(1-A)),H*lerp(.55,1,A));', {**base, 'A': (amt, ''), 'H': (wet, ''), 'Ro': P_('Rough', 1.0), 'MudR': P_('MudRough', .74), 'SkinDirt': P_('SkinDirt', .10)}, 1)
    bump = hlsl(n, 'float2 w=(W.rg*2-1)*Weave*K.r*(1-A*.8); float2 g=(D.rg-float2(.05,.04))*A*1.6; return normalize(float3(N.xy*lerp(1,Deep,K.r)+w+g,max(N.z,.25)));', {'N': (nn, 'RGB'), 'W': (w, 'RGB'), 'K': (k, 'RGBA'), 'D': (d, 'RGB'), 'A': (amt, ''), 'Weave': P_('Weave', .35), 'Deep': P_('Deep', 1.3)}, 3)
    shine = hlsl(n, 'return Shine*lerp(1,.45,K.r*(1-H));', {'K': (k, 'RGBA'), 'H': (wet, ''), 'Shine': P_('Shine', .35)}, 1); flesh = hlsl(n, 'return K.b*Flesh*(1-A);', {'K': (k, 'RGBA'), 'A': (amt, ''), 'Flesh': P_('Flesh', 1.0)}, 1)
    # Near: whoever is looked at from close by. Pores, creased and wetter hands, and eyes that are wet. Off for the masked crowd and the enemy, who never pay for it
    u = n.a('TextureCoordinate'); micro = near_tile(n, 'Pores', 'T_SkinMicroNormal', u); cav = near_tile(n, 'Cavity', 'T_SkinMicroNormal_cavity', u)
    # every scan has its eye at the same spot of its picture, with two white windows painted into the iris: the clean lower half is folded up over them, and the light in the eye is the room's own
    ce = n.tex('Colour', S.SAMPLERTYPE_COLOR, picture(one, 'colour'), hlsl(n, 'float2 q=(U-float2(.6317,.9662))/.00845; float r=length(q); if(r>1.02) return U; float a=atan2(q.x,q.y), b=abs(a), t=b>1.222?sign(a)*(2.443-b):a; return float2(.6317,.9662)+.00845*r*float2(sin(t),cos(t));', {'U': (u, '')}, 2))
    IN = 'float2 q=(U-float2(.6317,.9662))/.00845; float r=length(q); float eye=step(r,4.2)*step(K.r,.2)*step(K.b,.2), iris=eye*(1-smoothstep(.97,1.05,r)); float sk=saturate(K.b*1.2)*(1-K.r)*(1-A), hand=sk*step(U.x,.5); '
    sm = n.tex('Mud', S.SAMPLERTYPE_COLOR, E.load_asset('/Game/People/Tex/T_mud'), hlsl(n, 'return U*(U.x<.5?14:7)+R*7.3;', {'U': (u, ''), 'R': (r, '')}, 2))   # what they wiped on themselves: hand-sized smears, deepest in the creases, each man his own
    near = {'U': (u, ''), 'K': (k, 'RGBA'), 'A': (amt, ''), 'V': (cav, 'R'), 'G': (sm, 'RGB'), 'SkinDirt': P_('SkinDirt', .10)}; IN += 'float dirt=sk*SkinDirt*lerp(.30,.80,step(U.x,.5))*smoothstep(.34,.80,saturate((G.g-.023)/.12)+(.5-K.a)*1.1+(.55-V)*.25); '
    ncol = hlsl(n, IN + 'float3 o=X*lerp(1,.70+.50*V,sk*.7); float ol=dot(o,float3(.3,.6,.1)); o=lerp(o,lerp(ol.xxx*float3(1.18,.98,.80),o,saturate(ol*2.2))*.80*lerp(1,.66,smoothstep(.16,.50,ol)),hand); o*=lerp(1,lerp(float3(.36,.38,.40),1,smoothstep(.10,.50,K.a)),hand*SkinDirt); o=lerp(o,float3(.088,.066,.046)*(.65+G.g*5),dirt); float l=dot(E,float3(.3,.6,.1)); float3 white=lerp(E,l*float3(1.03,.97,.92),.5)*.66; float3 ir=E*.9*lerp(1,.30,smoothstep(.74,1.0,r))*smoothstep(.27,.40,r); return lerp(lerp(o,white,eye),ir,iris);', {**near, 'X': (col, ''), 'E': (ce, 'RGB')}, 3)
    nrough = hlsl(n, IN + 'float o=lerp(X+sk*(.62-V)*.30-hand*Wet*.22*smoothstep(.50,.74,K.a),.82-.30*Wet,dirt); o=max(o,.44*sk*(1-hand)); o=lerp(o,.17,eye); return clamp(lerp(o,.045,1-smoothstep(1.0,1.35,r)+(1-eye)*0),.04,1)*eye+saturate(o)*(1-eye);', {**near, 'X': (rough, ''), 'Wet': P_('Wet', 0.0)}, 1)
    nbump = hlsl(n, IN + 'float3 o=normalize(X+float3(T.xy*Pore*sk*(1-dirt*.6)+N.xy*hand*.55+(G.rg-float2(.05,.04))*dirt*1.4,0)); float2 c=r<1.35?q*.20:0; return lerp(o,normalize(float3(c,1)),eye);', {**near, 'X': (bump, ''), 'T': (micro, 'RGB'), 'N': (nn, 'RGB'), 'Pore': P_('Pore', .55)}, 3)
    nshine = hlsl(n, IN + 'return lerp(X*lerp(1,.45+.75*V,sk),.42,eye);', {**near, 'X': (shine, '')}, 1); nflesh = hlsl(n, IN + 'return lerp(X*lerp(.50,.30,hand),.12*(1-iris),eye);', {**near, 'X': (flesh, '')}, 1)
    def pick(on, off): e = n.a('StaticSwitchParameter', parameter_name='Near', default_value=False); n.l(on, e, 'True'); n.l(off, e, 'False'); return e
    n.end(pick(ncol, col), P.MP_BASE_COLOR); n.end(pick(nrough, rough), P.MP_ROUGHNESS); n.end(pick(nbump, bump), P.MP_NORMAL); n.end(pick(nshine, shine), P.MP_SPECULAR); n.end(pick(nflesh, flesh), P.MP_OPACITY); done(m)
    # hair: cut out of the same picture
    m = make(f'{OUT}/Mat/M_Hair', unreal.Material, unreal.MaterialFactoryNew()); put(m, blend_mode=unreal.BlendMode.BLEND_MASKED, two_sided=True, opacity_mask_clip_value=.34); n = Net(m); c = n.tex('Colour', S.SAMPLERTYPE_COLOR, picture(one, 'colour')); n.end(n.op('Multiply', c, n.col('Tint', (.9, .9, .9)), 'RGB'), P.MP_BASE_COLOR); n.end(c, P.MP_OPACITY_MASK, 'A'); n.end(n.num('Rough', .92), P.MP_ROUGHNESS); n.end(n.num('Shine', .25), P.MP_SPECULAR); done(m)   # .55 made loose hair patent leather under a near lamp (12-28, 10:12 AM: at .95 the bright patches were gone, a darker Tint changed nothing)
    # kit: webbing, leather, painted steel, bare iron
    for name, col, rough, metal, shine in (('Cloth', (.085, .078, .052), .93, 0, .2), ('Leather', (.060, .034, .019), .55, 0, .4), ('Metal', (.045, .050, .036), .52, .35, .5), ('Iron', (.12, .115, .11), .42, 1, .5)):
        if E.does_asset_exist(f'{OUT}/Mat/M_Kit{name}'): continue   # kit.py has made the real ones since: never put the plain ones back over them (12-28, 3:35 AM)
        m = make(f'{OUT}/Mat/M_Kit{name}', unreal.Material, unreal.MaterialFactoryNew()); n = Net(m); dirt = E.load_asset('/Game/People/Tex/T_mud'); uv = n.a('TextureCoordinate', u_tiling=2.0, v_tiling=2.0); d = n.tex('Wear', S.SAMPLERTYPE_COLOR, dirt, uv); g = n.a('ComponentMask', r=True, g=False, b=False, a=False); n.l(d, g, '', 'RGB')
        w = n.op('Add', n.op('Multiply', g, n.num('Worn', 1.8)), n.num('Clean', .55)); base = n.op('Multiply', n.col('Colour', col), w); b, r, amt = mud(n, base, n.op('Multiply', n.num('Rough', rough), w)); n.end(b, P.MP_BASE_COLOR); n.end(r, P.MP_ROUGHNESS); n.end(n.num('Metal', float(metal)), P.MP_METALLIC); n.end(n.num('Shine', shine), P.MP_SPECULAR); done(m)
def done(m):
    for u in ('MATUSAGE_SKELETAL_MESH', 'MATUSAGE_MORPH_TARGETS', 'MATUSAGE_NANITE', 'MATUSAGE_INSTANCED_SKINNED_MESH'):
        if hasattr(unreal.MaterialUsage, u): MEL.set_material_usage(m, getattr(unreal.MaterialUsage, u))
        else: log('no usage', u)
    MEL.recompile_material(m); E.save_asset(m.get_path_name(), False)

# ---- bodies
FRONT = dict(Drab=1.0, Flesh=.6, Weave=.8, Fold=.82, Deep=1.45, Grime=.75, Wet=.55, SkinDirt=.85, MudTop=88.0, MudTint=(.40, .32, .235))
WORN = dict(soldier={**FRONT, 'Wool': (.088, .064, .035)}, enemy={**FRONT, 'Fold': .82, 'Weave': 1.05, 'Wet': .30, 'Wool': (.084, .109, .174)}, undressed=dict(Flesh=.3, Skin=(.72, .68, .65), SkinDirt=1.0, Fold=.9, Weave=.6, Grime=.35, MudTop=60.0, MudTint=(.40, .32, .235)), blue=dict(Drab=.95, Wool=(.105, .125, .150), Fold=1.0, Weave=.85, Deep=1.4, Flesh=.35, Skin=(.80, .78, .79), SkinDirt=.8, Grime=.55, Wet=.35, MudTop=78.0, MudTint=(.40, .32, .235)), worker=dict(SkinDirt=.7, Fold=1.0, Weave=.6, Deep=1.35, Grime=.25), masked={**FRONT, 'Wool': (.080, .062, .038)}, muffled={**FRONT, 'Wool': (.094, .066, .035)}, surgeon=dict(Fold=.85, Weave=.45, SkinDirt=.15))
IM = unreal.InterchangeManager.get_interchange_manager_scripted()
TWIN = ('masked', 'muffled')   # a soldier with his face covered (port/cover.py) has that soldier's bones, so he has his movements too
HEADS = dict((l.split('=')[0], l.split('=')[1].split('+')[0]) for l in open(f'{ROOT}Tools/port/heads.txt').read().split('\n') if l[:1] not in ('', '#'))   # another man's head on a soldier's body (port/heads.py): that soldier's bones and movements
SAME = {'woman_Maud': 'woman_Female_Adult_02'}   # the same woman without her pearls (Tools/port/strip.py): her bones, and so her movements, are the other one's
def twin(n): return SAME.get(n) or HEADS.get(n) or ('soldier_' + n.split('_', 1)[1] if n.split('_')[0] in TWIN else None)
def same(a, b):   # how far apart the two are at rest, bone by bone: centimetres and degrees
    A, B = unreal.SkeletonModifier(), unreal.SkeletonModifier(); A.set_skeletal_mesh(a); B.set_skeletal_mesh(b); d = [0, 0]
    for q in A.get_all_bone_names(): x, y = A.get_bone_transform(q, False), B.get_bone_transform(q, False); d = [max(d[0], (x.translation - y.translation).length()), max(d[1], x.rotation.angular_distance(y.rotation) * 57.3)]
    return [round(v, 3) for v in d]
def worn(n):   # nobody's coat is quite the colour of the next man's, nor as dirty: the men with other heads each have their own dye and their own mud, always the same for the same name
    d = dict(WORN.get(n.split('_')[0], {}))
    if n == 'enemy_Emil': return {**d, 'Wool': (.084, .109, .174), 'Weave': 1.05, 'Fold': .82, 'Wet': .30, 'Flesh': 1.0, 'SkinDirt': .70, 'Grime': .5}   # their coat as FFFight.cpp dyes it (theirs.py), and the skin he has in the works (WORN, worker)
    if n in HEADS and 'Wool' in d: r = random.Random(n); f = r.uniform(.74, 1.30); d['Wool'] = tuple(v * f * r.uniform(1 - h, 1 + h) for v, h in zip(d['Wool'], (.08, .03, .14))); d['MudTop'] = r.uniform(56, 112); d['Grime'] = d['Grime'] * r.uniform(.65, 1.35); d['Fold'] = d['Fold'] * r.uniform(.85, 1.15); d['SkinDirt'] = d['SkinDirt'] * r.uniform(.5, 1.25)
    return d
def helmet(n, sk):   # a helmet that comes off (port/heads.py, bare): a still thing in the measure of his own body, so FFFigure hangs it on the head bone as it lies. Said here how both lie, because the two kinds of mesh do not come in through the same door
    p = f'{OUT}/{n}/{n}_helmet'
    if not E.does_asset_exist(p) or '-fresh' in sys.argv:
        t = unreal.AssetImportTask(); put(t, filename=f'{ART}helmets/{n}.fbx', destination_path=f'{OUT}/{n}/In', destination_name=f'{n}_helmet', automated=True, save=False, replace_existing=True); T.import_asset_tasks([t]); got = [a for a in E.list_assets(f'{OUT}/{n}/In', True) if isinstance(E.load_asset(a), unreal.StaticMesh)]
        if not got: log('NO HELMET', n, E.list_assets(f'{OUT}/{n}/In', True)); return
        E.does_asset_exist(p) and E.delete_asset(p); E.duplicate_asset(got[0], p); E.delete_directory(f'{OUT}/{n}/In')
    m = E.load_asset(p); [m.set_material(i, E.load_asset(f'{OUT}/Mat/M_KitMetal')) for i in range(len(m.get_editor_property('static_materials')))]; s = m.get_editor_property('nanite_settings'); s.set_editor_property('enabled', True); m.set_editor_property('nanite_settings', s); E.save_asset(p, False)
    b = m.get_bounding_box(); k = unreal.SkeletonModifier(); k.set_skeletal_mesh(sk); at = {str(q).split('-')[-1]: k.get_bone_transform(q, True).translation for q in k.get_all_bone_names() if str(q).endswith(('Head', 'LEye', 'REye'))}; r = lambda v: [round(x, 1) for x in (v.x, v.y, v.z)]; log('helmet', n, 'from', r(b.min), 'to', r(b.max), 'head and eyes', {q: r(v) for q, v in at.items()})
def body(n):
    d = f'{OUT}/{n}'; got = [a for a in E.list_assets(d, True) if isinstance(E.load_asset(a), unreal.SkeletalMesh)] if E.does_directory_exist(d) else []
    if not got or '-fresh' in sys.argv:   # -fresh: the same body again, over the old one; its bones and its movements stay
        pipe = unreal.InterchangeGenericAssetsPipeline(); mp = pipe.get_editor_property('mesh_pipeline'); put(mp, import_static_meshes=False, import_skeletal_meshes=True, import_morph_targets=True, create_physics_asset=True, use_high_precision_skin_weights=True); put(pipe.get_editor_property('material_pipeline'), import_materials=False); put(pipe.get_editor_property('material_pipeline').get_editor_property('texture_pipeline'), import_textures=False); put(pipe.get_editor_property('animation_pipeline'), import_animations=False); put(pipe.get_editor_property('common_meshes_properties'), import_lods=False)
        if twin(n): put(pipe.get_editor_property('common_skeletal_meshes_and_animations_properties'), skeleton=E.load_asset(f'{OUT}/{twin(n)}/{twin(n)}').get_editor_property('skeleton'))
        q = unreal.ImportAssetParameters(); put(q, is_automated=True, replace_existing=True, override_pipelines=[unreal.SoftObjectPath(pipe.get_path_name())]); IM.import_asset(d, unreal.InterchangeManager.create_source_data(f'{ART}{n}.fbx'), q); got = [a for a in E.list_assets(d, True) if isinstance(E.load_asset(a), unreal.SkeletalMesh)]
    if not got: log('NO MESH', n, E.list_assets(d, True)); return None
    sk = E.load_asset(got[0]); mats = []
    for slot in sk.get_editor_property('materials'):
        s = str(slot.get_editor_property('material_slot_name')).lower(); kind = 'body' if 'body' in s else 'hair' if 'hair' in s else s.split('kit_')[-1].split('.')[0]; q = f'{OUT}/Mat/MI_{n}_{kind}'
        if kind in ('body', 'hair'):
            mi = make(q, unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew()); MEL.set_material_instance_parent(mi, E.load_asset(f'{OUT}/Mat/M_{kind.capitalize()}')); MEL.set_material_instance_texture_parameter_value(mi, 'Colour', picture(n, 'colour'))
            if kind == 'body': MEL.set_material_instance_texture_parameter_value(mi, 'Mask', picture(n, 'mask')); MEL.set_material_instance_texture_parameter_value(mi, 'Normal', picture(n, 'normal'))
            if kind == 'body': [(MEL.set_material_instance_vector_parameter_value if isinstance(v, tuple) else MEL.set_material_instance_scalar_parameter_value)(mi, k_, unreal.LinearColor(*v, 1) if isinstance(v, tuple) else v) for k_, v in worn(n).items()]
            if kind == 'body' and (n in CLOSE or n.split('_')[0] not in FAR and n not in HEADS): MEL.set_material_instance_static_switch_parameter_value(mi, 'Near', True)
            MEL.update_material_instance(mi); E.save_asset(q, False)
        else: mi = E.load_asset(f'{OUT}/Mat/M_Kit{kind.capitalize()}')
        if not mi: log('no surface for', s)
        slot.set_editor_property('material_interface', mi); mats.append(slot)
    sk.set_editor_property('materials', mats)
    try: ns = sk.get_editor_property('nanite_settings'); ns.set_editor_property('enabled', True); sk.set_editor_property('nanite_settings', ns)
    except Exception as e: log('nanite', str(e)[:160])
    U = unreal.get_editor_subsystem(unreal.SkeletalMeshEditorSubsystem)   # without this a crowd of him stands in its rest pose (crowd.py does the same for bodies already in)
    for i in range(U.get_lod_count(sk)): bs = U.get_lod_build_settings(sk, i); bs.get_editor_property('optimize_for_instancing') or (bs.set_editor_property('optimize_for_instancing', True), U.set_lod_build_settings(sk, i, bs))
    if os.path.exists(f'{ART}helmets/{n}.fbx'): helmet(n, sk)
    if twin(n):
        t = E.load_asset(f'{OUT}/{twin(n)}/{twin(n)}'); log('twin', n, 'same skeleton', sk.get_editor_property('skeleton') == t.get_editor_property('skeleton'), 'furthest apart, cm and degrees', same(t, sk))
        for a in E.list_assets(f'{OUT}/{twin(n)}/Moves', False): b = f'{d}/Moves/' + a.rsplit('/', 1)[1].split('.')[0]; E.does_asset_exist(b) or E.duplicate_asset(a, b)
    E.save_directory(d, False, True); twin(n) and E.save_directory(d + '/Moves', False, True); log('body', n, got[0], 'slots', [str(x.get_editor_property('material_slot_name')) for x in mats], 'faces', len(sk.get_all_morph_target_names()) if hasattr(sk, 'get_all_morph_target_names') else '?'); return sk

# ---- movement: name the same limbs on both skeletons and carry the motion over
LIMBS_MAN = [('Spine', 'spine_01', 'spine_05'), ('Neck', 'neck_01', 'neck_02'), ('Head', 'head', 'head'), ('LShoulder', 'clavicle_l', 'clavicle_l'), ('LArm', 'upperarm_l', 'hand_l'), ('RShoulder', 'clavicle_r', 'clavicle_r'), ('RArm', 'upperarm_r', 'hand_r'), ('LLeg', 'thigh_l', 'ball_l'), ('RLeg', 'thigh_r', 'ball_r')] + [(f'{s}{f}', f'{f.lower()}_01_{s.lower()}', f'{f.lower()}_03_{s.lower()}') for s in 'LR' for f in ('Thumb', 'Index', 'Middle', 'Ring', 'Pinky')]
def rig(path, sk, root, limbs):
    r = make(path, unreal.IKRigDefinition, unreal.IKRigDefinitionFactory()); c = unreal.IKRigController.get_controller(r); c.set_skeletal_mesh(sk); [c.remove_retarget_chain(x.get_editor_property('chain_name')) for x in list(c.get_retarget_chains())]; ok = c.set_retarget_root(root); miss = []
    for n, a, b in limbs:
        c.add_retarget_chain(n, a, b, '')
        if str(c.get_retarget_chain_start_bone(n)) != a or str(c.get_retarget_chain_end_bone(n)) != b: miss.append((n, a, b))
    E.save_asset(path, False); log('rig', path.rsplit('/', 1)[1], 'root', ok, 'chains', len(c.get_retarget_chains()), 'missing', miss); return r
if '-surfaces' in sys.argv or not E.does_asset_exist(f'{OUT}/Mat/M_KitIron'): surfaces(); nears(); log('surfaces made')
made = [(n, body(n)) for n in names]; log('bodies', sum(1 for _, b in made if b), 'of', len(names)); E.save_directory(OUT, True, True)
