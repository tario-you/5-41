# night.py [looks] [pieces] [maps] : the table at midnight and the place under all the deaths: what they are covered in, everything that stands there (Tools/port/night.mjs), and two empty places to put it in
import unreal, sys, os, time
ROOT = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()); src = open(ROOT + 'Tools/stuff.py', encoding='utf8').read().split("if not only or 'mats' in only")[0]; ARG = sys.argv[1:]; sys.argv[1:] = ['-']; exec(src); only = ARG   # the same tools as every other surface
TEX = os.path.abspath(ROOT + '../sleep-of-nations/public/assets/tex') + '/'; HDR = os.path.abspath(ROOT + '../sleep-of-nations/public/assets/hdr') + '/'; L = '/Game/Night/'; A = ROOT + 'Art/night/'; F2 = unreal.CustomMaterialOutputType.CMOT_FLOAT2; F4 = unreal.CustomMaterialOutputType.CMOT_FLOAT4; TC = unreal.TextureCompressionSettings; SM = unreal.MaterialShadingModel
def pics(n):
    q = [bring([f'{TEX}{n}_{k}.jpg'], L + 'Tex', **kw)[0] for k, kw in (('diff', dict(srgb=True, compression_settings=TC.TC_BC7)), ('nor', dict(srgb=False, compression_settings=TC.TC_NORMALMAP, flip_green_channel=True)), ('arm', dict(srgb=False, compression_settings=TC.TC_MASKS)))]; [E.save_asset(t.get_path_name(), False) for t in q]; return q
def fresh(n, **kw): m = make(L + n, unreal.Material, unreal.MaterialFactoryNew()); put(m, **kw); return m, Net(m)
NOISE = '''struct Q { float h(float3 p){ p=frac(p*float3(.1031,.1030,.0973)); p+=dot(p,p.yxz+33.33); return frac((p.x+p.y)*p.z); }
 float n(float3 p){ float3 i=floor(p),f=frac(p); f=f*f*(3.-2.*f); return lerp(lerp(lerp(h(i),h(i+float3(1,0,0)),f.x),lerp(h(i+float3(0,1,0)),h(i+float3(1,1,0)),f.x),f.y),lerp(lerp(h(i+float3(0,0,1)),h(i+float3(1,0,1)),f.x),lerp(h(i+float3(0,1,1)),h(i+float3(1,1,1)),f.x),f.y),f.z); }
 float fr(float3 p){ float s=0.,a=.5; for(int i=0;i<4;i++){ s+=a*n(p); p=p*2.07+11.3; a*=.5; } return s; } } q;'''
def skies():
    for f, n in (('unfinished_office_night', 'Office'), ('qwantani_night_puresky', 'Deep')): t = unreal.AssetImportTask(); put(t, filename=HDR + f + '.hdr', destination_path='/Game/Night', destination_name=n, automated=True, save=True, replace_existing=True); T.import_asset_tasks([t]); log('sky', n, E.does_asset_exist(L + n))
def looks():
    lp = lambda n: (n.a('LocalPosition'), '')
    # his case: red enamel over iron, chipped down to it wherever he has been put down too hard
    m, n = fresh('M_Enamel', shading_model=SM.MSM_CLEAR_COAT); CH = NOISE + 'float3 p=P/100.; float r=length(p.xz); float worn=smoothstep(.80,1.02,r)*.10+smoothstep(-.2,-.6,p.y)*.06; float c=q.fr(p*7.)*.7+q.fr(p*23.+4.)*.3; float chip=smoothstep(.655-worn,.675-worn,c); float edge=smoothstep(.625-worn,.655-worn,c)*(1.-chip); '
    n.end(n.hlsl(CH + 'float3 red=float3(.215,.017,.011)*(.72+.6*q.fr(p*3.+9.)); float3 iron=lerp(float3(.055,.030,.018),float3(.17,.066,.024),q.fr(p*31.)); return lerp(lerp(red,float3(.45,.36,.28),edge*.55),iron,chip);', {'P': lp(n)}, F3), P.MP_BASE_COLOR); n.end(n.hlsl(CH + 'return lerp(.26+.30*q.fr(p*11.),.86,chip);', {'P': lp(n)}, F1), P.MP_ROUGHNESS); n.end(n.hlsl(CH + 'return .85*(1.-chip);', {'P': lp(n)}, F1), P.MP_CUSTOM_DATA0); n.end(n.num('Coat', .10), P.MP_CUSTOM_DATA1); done(m, 'NANITE')
    # brass nobody has polished for a hundred years, except where he is held
    m, n = fresh('M_OldBrass'); BR = NOISE + 'float3 p=P/100.; float t=q.fr(p*6.5+3.), f=q.fr(p*34.); float dull=smoothstep(.36,.68,t*.75+f*.25); '
    n.end(n.hlsl(BR + 'return lerp(float3(.78,.50,.17),float3(.20,.125,.050),dull)*lerp(1.,.75,f);', {'P': lp(n)}, F3), P.MP_BASE_COLOR); n.end(n.hlsl(BR + 'return lerp(.20,.62,dull)+.12*(f-.5);', {'P': lp(n)}, F1), P.MP_ROUGHNESS); n.end(n.hlsl(BR + 'return lerp(1.,.72,dull);', {'P': lp(n)}, F1), P.MP_METALLIC); done(m, 'NANITE', 'INSTANCED_STATIC_MESHES')
    for k, c, r, me in (('M_Dark', (.010, .008, .007), .46, .3), ('M_Rim', (.024, .015, .010), .55, 0.), ('M_Screw', (.24, .23, .21), .34, 1.), ('M_Black', (.0006, .0005, .0005), 1., 0.), ('M_Leather', (.062, .013, .009), .62, 0.), ('M_Paper', (.62, .54, .39), .92, 0.)): m, n = fresh(k); n.end(n.col('Colour', c), P.MP_BASE_COLOR); n.end(n.num('Rough', r), P.MP_ROUGHNESS); n.end(n.num('Metal', me), P.MP_METALLIC); done(m, 'NANITE', 'INSTANCED_STATIC_MESHES')
    fc, ey, ck = bring([A + 't_face.png', A + 't_eye.png', A + 't_cracks.png'], L + 'Tex', compression_settings=TC.TC_BC7); put(ck, srgb=False); [E.save_asset(t.get_path_name(), False) for t in (fc, ey, ck)]
    m, n = fresh('M_Face'); uv = n.a('TextureCoordinate'); t = n.tex('Face', S.SAMPLERTYPE_COLOR, fc, n.hlsl('return float2(UV.x,1.-UV.y);', {'UV': (uv, '')}, F2)); n.end(t, P.MP_BASE_COLOR, 'RGB'); n.end(n.num('Rough', .50), P.MP_ROUGHNESS); done(m, 'NANITE')
    # wet, bloodshot, and awake: the iris sits in the ball, so the light goes across it as he turns
    m, n = fresh('M_TockEye', shading_model=SM.MSM_CLEAR_COAT); uv = n.a('TextureCoordinate'); at = n.hlsl('float2 c=float2(.25,.5); float2 d=(UV-c)*float2(2.,1.); float r=length(d); float w=1.-.10*smoothstep(.17,.0,r)*Wide; return c+(UV-c)*w;', {'UV': (uv, ''), 'Wide': (n.num('Wide', 0), '')}, F2); t = n.tex('Eye', S.SAMPLERTYPE_COLOR, ey, at); n.end(t, P.MP_BASE_COLOR, 'RGB'); n.end(n.num('Rough', .32), P.MP_ROUGHNESS); n.end(n.num('Wet', 1.), P.MP_CUSTOM_DATA0); n.end(n.num('Film', .035), P.MP_CUSTOM_DATA1); done(m, 'NANITE')
    # his lids are the colour of his face, and creased like anybody's
    m, n = fresh('M_TockLid', two_sided=True); LD = NOISE + 'float3 p=P/20.; float e=acos(clamp(normalize(p).z,-1.,1.))/1.6; float cr=.5+.5*sin(e*64.+q.n(p*4.)*5.); float dirt=q.fr(p*5.+2.); '; n.end(n.hlsl(LD + 'float3 c=float3(.58,.47,.30)*(.62+.55*dirt); c*=lerp(.72,1.,smoothstep(.0,.5,cr)*smoothstep(1.02,.90,e)+.35); return lerp(c,float3(.34,.10,.07),smoothstep(.86,1.,e)*.55);', {'P': lp(n)}, F3), P.MP_BASE_COLOR); n.end(n.num('Rough', .58), P.MP_ROUGHNESS); done(m, 'NANITE')
    # sheets, over people. What has dried on them is where you would expect. The ones from the nights before are hardly there
    wo = pics('poly_wool_herringbone')
    for k, kw in (('M_Shroud', {}), ('M_ShroudPast', dict(blend_mode=unreal.BlendMode.BLEND_MASKED))):
        m, n = fresh(k, shading_model=SM.MSM_CLOTH, two_sided=True, **kw); vc = n.a('VertexColor'); uv = n.hlsl('return UV*5.;', {'UV': (n.a('TextureCoordinate'), '')}, F2); d = n.tex('Diff', S.SAMPLERTYPE_COLOR, wo[0], uv); r = n.tex('Nor', S.SAMPLERTYPE_NORMAL, wo[1], uv); col = n.col('Colour', (.70, .64, .54)); sd = n.a('PerInstanceRandom')
        c = n.hlsl(NOISE + '''float3 p=P/100.; float w=dot(D,.3333)/.42; float a=.62+.62*q.fr(p*2.3+Seed*17.); float3 c=C*lerp(1.,w,.35)*a*lerp(.45,1.,O); float hem=smoothstep(.55,.0,p.z)*q.fr(p*float3(5.,5.,2.)+4.); c=lerp(c,float3(.060,.045,.030),hem*.75); float3 at=p-float3(.10*sin(Seed*31.),.24,lerp(1.05,1.62,frac(Seed*7.7))); float s=length(at*float3(1.,1.,.62))+.22*(q.fr(p*8.+Seed*9.)-.5); float run=smoothstep(.055,.0,abs(at.x+.03*sin(p.z*9.)))*smoothstep(0.,-.1,at.z)*smoothstep(-.75,-.1,at.z)*step(0.,p.y)*q.fr(p*float3(30.,30.,3.)); float b=saturate(smoothstep(.19,.11,s)+run*1.2)*Stain; float ring=smoothstep(.10,.13,s)*smoothstep(.20,.14,s)*Stain; return lerp(lerp(c,float3(.075,.010,.006)*(.6+.8*w),b*.92),float3(.050,.012,.006),ring*.45);''', {'P': lp(n), 'D': (d, 'RGB'), 'C': (col, ''), 'O': (vc, 'R'), 'Seed': (sd, ''), 'Stain': (n.num('Stain', .8), '')}, F3); n.end(c, P.MP_BASE_COLOR); n.end(n.num('Rough', .9), P.MP_ROUGHNESS); n.end(n.op('Multiply', c, n.num('Fuzz', .55)), P.MP_SUBSURFACE_COLOR); n.end(n.num('Cloth', .7), P.MP_CUSTOM_DATA0); n.end(n.hlsl('return normalize(float3(N.xy*.45,N.z));', {'N': (r, 'RGB')}, F3), P.MP_NORMAL)
        if kw: e = n.a('MaterialFunctionCall'); e.set_editor_property('material_function', E.load_asset('/Engine/Functions/Engine_MaterialFunctions02/Utility/DitherTemporalAA')); n.l(n.num('There', .34), e, 'Alpha Threshold'); n.end(e, P.MP_OPACITY_MASK, 'Result')
        done(m, 'INSTANCED_STATIC_MESHES', 'NANITE')
    # the board: old stone, cold, and worn in the middle of every square, where they stand
    ma = pics('marble_01'); m, n = fresh('M_Cell'); uv = n.hlsl('float3 a=abs(N); float2 u=a.z>.5?WP.xy:a.x>.5?WP.yz:WP.xz; return u/210.+float2(Seed*7.3,Seed*3.1);', {'WP': (n.a('WorldPosition'), ''), 'N': (n.a('VertexNormalWS'), ''), 'Seed': (n.a('PerInstanceRandom'), '')}, F2); d = n.tex('Diff', S.SAMPLERTYPE_COLOR, ma[0], uv); a = n.tex('Arm', S.SAMPLERTYPE_MASKS, ma[2], uv)
    CL = NOISE + 'float2 e=abs(P.xy)/50.; float rim=smoothstep(.93,1.,max(e.x,e.y)); float wear=smoothstep(.75,.15,length(e))*q.fr(float3(P.xy*.07,Seed*20.)); float g=q.fr(float3(P.xy*.16,Seed*40.)); '; ins = lambda: {'P': lp(n), 'Seed': (n.a('PerInstanceRandom'), '')}
    n.end(n.hlsl(CL + 'float k=dot(D,.3333); float3 c=lerp(float3(.55,.49,.36)*lerp(.55,1.25,k),float3(.052,.021,.015)*lerp(.4,2.2,k),Dark); c*=.80+.34*Seed; c=lerp(c,c*float3(.52,.43,.33),smoothstep(.45,.75,g)*.6+rim*.5); return c*(1.+.18*wear);', {**ins(), 'D': (d, 'RGB'), 'Dark': (n.inst(0), '')}, F3), P.MP_BASE_COLOR); n.end(n.hlsl(CL + 'return lerp(.30+.38*g,.75,rim)+.16*wear+.12*(A-.5);', {**ins(), 'A': (a, 'G')}, F1), P.MP_ROUGHNESS); done(m, 'INSTANCED_STATIC_MESHES', 'NANITE')
    # black water, hardly moving
    m, n = fresh('M_Still', tangent_space_normal=False); n.end(n.hlsl('float2 p=WP.xy/100.; float2 g=0.; float a=.020, f=.55; float2 d=float2(.8,.6); for(int i=0;i<9;i++){ float ph=dot(p,d)*f+T*sqrt(f)*.62+i*1.7; g+=d*cos(ph)*a; f*=1.58; a*=.83; d=float2(d.x*.36-d.y*.933,d.x*.933+d.y*.36); } return normalize(float3(-g*Much,1.));', {'WP': (n.a('WorldPosition'), ''), 'T': (n.a('Time'), ''), 'Much': (n.num('Much', 1), '')}, F3), P.MP_NORMAL); n.end(n.col('Colour', (.0016, .0021, .0027)), P.MP_BASE_COLOR); n.end(n.num('Rough', .11), P.MP_ROUGHNESS); done(m)
    # where somebody could go: gold is quiet, red is somebody already there, violet has happened
    m, n = fresh('M_Ring', blend_mode=unreal.BlendMode.BLEND_ADDITIVE, shading_model=SM.MSM_UNLIT, two_sided=True); n.end(n.hlsl('float2 p=(UV-.5)*2.; float r=length(p); float an=atan2(p.y,p.x); float b=.5+.5*sin(T*3.4+S*6.28); float o=smoothstep(.62,.66,r)*smoothstep(.86,.80,r); float g=exp(-pow((r-.73)*7.5,2.))*.30; float tick=smoothstep(.30,.22,abs(frac(an/6.28318*12.+T*.05)-.5))*smoothstep(.90,.92,r)*smoothstep(1.,.98,r); return float3(R,G,B)*(o*(.75+.45*b)+g+tick*.7);', {'UV': (n.a('TextureCoordinate'), ''), 'T': (n.a('Time'), ''), 'R': (n.inst(0, 1), ''), 'G': (n.inst(1, .7), ''), 'B': (n.inst(2, .3), ''), 'S': (n.a('PerInstanceRandom'), '')}, F3), P.MP_EMISSIVE_COLOR); done(m, 'INSTANCED_STATIC_MESHES')
    # glass to lie on, glass to stand on, and what happens to it
    m, n = fresh('M_Pane', blend_mode=unreal.BlendMode.BLEND_TRANSLUCENT, shading_model=SM.MSM_DEFAULT_LIT, two_sided=True, translucency_lighting_mode=unreal.TranslucencyLightingMode.TLM_SURFACE_PER_PIXEL_LIGHTING); fw = n.a('Fresnel', exponent=4., base_reflect_fraction=.05); n.end(n.col('Colour', (.10, .17, .18)), P.MP_BASE_COLOR); n.end(n.num('Rough', .16), P.MP_ROUGHNESS); n.end(n.hlsl(NOISE + 'float3 p=WP/100.; float s=q.fr(p*1.7)*q.fr(p*float3(9.,2.,9.)+4.); return saturate(Much*(.55+.9*F)+Smear*smoothstep(.16,.42,s));', {'WP': (n.a('WorldPosition'), ''), 'F': (fw, ''), 'Much': (n.num('Much', .16), ''), 'Smear': (n.num('Smear', .10), '')}, F1), P.MP_OPACITY); done(m, 'INSTANCED_STATIC_MESHES')
    m, n = fresh('M_Crack', blend_mode=unreal.BlendMode.BLEND_ADDITIVE, shading_model=SM.MSM_UNLIT, two_sided=True); t = n.tex('Cracks', S.SAMPLERTYPE_LINEAR_COLOR, ck); n.end(n.hlsl('float r=length(UV-.5)*2.; float on=smoothstep(Grow+.04,Grow-.04,r); return C*Col*Much*on;', {'UV': (n.a('TextureCoordinate'), ''), 'C': (t, 'R'), 'Col': (n.col('Colour', (.62, .80, 1.)), ''), 'Much': (n.num('Much', 0), ''), 'Grow': (n.num('Grow', 1.2), '')}, F3), P.MP_EMISSIVE_COLOR); done(m)
    # M_Pool, what has run out of somebody, is blood_in.py's
    for k, tx, c, rep in (('M_Iron', 'rusty_metal_02', (.42, .37, .33), 160.), ('M_Dirt', 'brown_mud_03', (.50, .42, .34), 60.), ('M_Wood', 'worn_planks', (.55, .45, .34), 50.)):
        q = pics(tx); m, n = fresh(k); uv = n.hlsl('float3 a=abs(N); return (a.z>.6?P.xy:a.x>.6?P.yz:P.xz)/Rep;', {'P': (n.a('WorldPosition'), ''), 'N': (n.a('VertexNormalWS'), ''), 'Rep': (n.num('Rep', rep), '')}, F2); d = n.tex('Diff', S.SAMPLERTYPE_COLOR, q[0], uv); a = n.tex('Arm', S.SAMPLERTYPE_MASKS, q[2], uv); n.end(n.op('Multiply', d, n.col('Colour', c), 'RGB'), P.MP_BASE_COLOR); n.end(a, P.MP_ROUGHNESS, 'G'); n.end(a, P.MP_METALLIC, 'B'); done(m, 'INSTANCED_STATIC_MESHES', 'NANITE')
OF = dict(enamel='M_Enamel', brass='M_OldBrass', dark='M_Dark', rim='M_Rim', steel='M_Screw', face='M_Face', eye='M_TockEye', lid='M_TockLid', cloth='M_Shroud', black='M_Black', dirt='M_Dirt', wood='M_Wood', iron='M_Iron', leather='M_Leather', paper='M_Paper', page='M_Paper', pane='M_Pane')
def pieces():
    stack = []
    for name in ('DefaultGLTFAssetsPipeline', 'DefaultGLTFPipeline'):
        p = f'/Interchange/Pipelines/{name}'; m = f'/Game/Import/Night{name}'
        if not E.does_asset_exist(p): continue
        q = E.load_asset(m) if E.does_asset_exist(m) else E.duplicate_asset(p, m)
        if hasattr(q, 'mesh_pipeline'):
            for k, v in dict(build_nanite=True, generate_lightmap_u_vs=False, collision=False, force_all_mesh_as_type=unreal.InterchangeForceMeshType.IFMT_STATIC_MESH).items():
                for o in (q.mesh_pipeline, q.common_meshes_properties):
                    try: o.set_editor_property(k, v); break
                    except Exception: pass
        if hasattr(q, 'material_pipeline'):
            try: q.material_pipeline.set_editor_property('import_materials', False)
            except Exception as e: log('no', str(e)[:80])
        E.save_asset(m, False); stack.append(unreal.SoftObjectPath(m + '.' + m.rsplit('/', 1)[1]))
    tmp = L + 'In'; bad = []; t0 = time.time(); fs = [f[:-4] for f in sorted(os.listdir(A)) if f.endswith('.glb')]; got = 0
    for n in fs:
        if E.does_directory_exist(tmp): E.delete_directory(tmp)
        q = unreal.ImportAssetParameters(); q.is_automated = True; q.replace_existing = True; q.override_pipelines = stack; unreal.InterchangeManager.get_interchange_manager_scripted().import_asset(tmp, unreal.InterchangeManager.create_source_data(A + n + '.glb'), q); ms = [p for p in E.list_assets(tmp, True) if str(E.find_asset_data(p).asset_class_path.asset_name) == 'StaticMesh']
        if len(ms) != 1: bad.append((n, len(ms))); continue
        if E.does_asset_exist(L + n): E.delete_asset(L + n)
        E.rename_asset(ms[0].split('.')[0], L + n); a = E.load_asset(L + n); names = []
        for i, s in enumerate(a.get_editor_property('static_materials')):
            k = str(s.get_editor_property('imported_material_slot_name')); k = k if k != 'None' else str(s.get_editor_property('material_slot_name')); path = L + OF.get(k, 'nothing'); names.append(k)
            if E.does_asset_exist(path): a.set_material(i, E.load_asset(path))
            else: bad.append((n, k))
        if n.startswith('shard'): s = a.get_editor_property('nanite_settings'); s.set_editor_property('enabled', False); a.set_editor_property('nanite_settings', s)   # you can see through it
        E.save_asset(L + n, False); got += 1; b = a.get_bounds(); log(n, names, 'half', [round(v, 1) for v in (b.box_extent.x, b.box_extent.y, b.box_extent.z)], 'centre', [round(v, 1) for v in (b.origin.x, b.origin.y, b.origin.z)])
    if E.does_directory_exist(tmp): E.delete_directory(tmp)
    log('pieces', got, 'of', len(fs), f'{time.time() - t0:.0f}s', 'trouble', bad[:12])
def maps():
    V = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
    for k in ('Night', 'Limbo', 'Count', 'Up', 'End'):
        if E.does_asset_exist('/Game/Maps/' + k): log(k, 'is there already'); continue
        V.new_level('/Game/Maps/' + k); V.save_current_level(); log('an empty place', k)
for k, f in (('sky', skies), ('looks', looks), ('pieces', pieces), ('maps', maps)):
    if not only or k in only: f()
log('night done')
