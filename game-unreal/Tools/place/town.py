# town.py [shapes] [looks] : the small town of 1917 on both banks of a river, its two rooms and the cellar (made in Blender: Tools/place/town/*.py). shapes: every piece to /Game/Town/NAME; looks: its surfaces, and which piece wears which
import unreal, sys, os, re, json, time
WHAT = sys.argv[1:]; ROOT = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()); src = open(ROOT + 'Tools/stuff.py', encoding='utf8').read().split("if not only or 'mats' in only")[0]; sys.argv[1:] = ['-']; exec(src); sys.argv[1:] = WHAT
PACK = '/tmp/541/541u/pack/props/'; D = '/Game/Town/'; J = json.load(open(PACK + '../town.json')); names = [a[1:] for a in WHAT if a.startswith('+')] or list(J['put']); names += [n for n in (open(PACK + '../town-more.txt').read().split() if len(names) < len(J['put']) and os.path.exists(PACK + '../town-more.txt') else []) if n not in names]   # pieces made again while another run was on its way
TEX = os.path.abspath(ROOT + '../sleep-of-nations/public/assets/tex') + '/'; TC = unreal.TextureCompressionSettings
CLEAR = {'his_lamp_glass', 'her_lamp_glass', 'lantern_glass', 'his_lamp_flame', 'her_lamp_flame', 'lantern_flame', 'his_room', 'her_room', 'his_window_glass', 'her_window_glass', 'field_glasses', 'opera_glasses', 'bakery_walls', 'bakery_wood', 'water'}   # what one can look through is not built the big way
if 'shapes' in WHAT:
    stack = []
    for name in ('DefaultGLTFAssetsPipeline', 'DefaultGLTFPipeline'):
        p = f'/Interchange/Pipelines/{name}'
        if not E.does_asset_exist(p): log('no', p); continue
        m = f'/Game/Import/Town{name}'; q = E.load_asset(m) if E.does_asset_exist(m) else E.duplicate_asset(p, m)
        if hasattr(q, 'mesh_pipeline'):
            for k, v in dict(build_nanite=True, distance_field_resolution_scale=.5, generate_lightmap_u_vs=False, collision=False, force_all_mesh_as_type=unreal.InterchangeForceMeshType.IFMT_STATIC_MESH, combine_static_meshes=True).items():
                for o in (q.mesh_pipeline, q.common_meshes_properties):
                    try: o.set_editor_property(k, v); break
                    except Exception: pass
                else: log('no', k)
        if hasattr(q, 'material_pipeline'): put(q.material_pipeline, import_materials=False); [put(q.material_pipeline.texture_pipeline, import_textures=False)] if hasattr(q.material_pipeline, 'texture_pipeline') else None
        if hasattr(q, 'use_source_name_for_asset'): q.set_editor_property('use_source_name_for_asset', True)
        E.save_asset(m, False); stack.append(unreal.SoftObjectPath(m + '.' + m.rsplit('/', 1)[1]))
    for n in names:
        t0 = time.time(); d = f'/Game/Town/In/{n}'; q = unreal.ImportAssetParameters(); q.is_automated = True; q.replace_existing = True; q.override_pipelines = stack
        if E.does_directory_exist(d): E.delete_directory(d)
        ok = unreal.InterchangeManager.get_interchange_manager_scripted().import_asset(d, unreal.InterchangeManager.create_source_data(f'{PACK}tw_{n}/tw_{n}.glb'), q); ms = [p for p in E.list_assets(d, True) if str(E.find_asset_data(p).asset_class_path.asset_name) == 'StaticMesh']
        if len(ms) != 1: log('NOT ONE PIECE', n, ms); continue
        if E.does_asset_exist(D + n): E.delete_asset(D + n)
        E.rename_asset(ms[0].split('.')[0], D + n); a = E.load_asset(D + n); b = a.get_bounds()
        if n in CLEAR: s = a.get_editor_property('nanite_settings'); s.enabled = False; a.set_editor_property('nanite_settings', s)
        E.save_asset(D + n, False); E.delete_directory(d); log('in', n, 'centre', [round(v) for v in (b.origin.x, b.origin.y, b.origin.z)], 'half', [round(v) for v in (b.box_extent.x, b.box_extent.y, b.box_extent.z)], [str(x.material_slot_name) for x in a.static_materials], f'{time.time()-t0:.0f}s')
if 'looks' in WHAT or 'wear' in WHAT:   # wear: which piece wears which, and any surface not made yet; without graphics
    K = {}; exec(open(ROOT + 'Tools/place/town/kit.py').read().split('# --- shapes')[0].split('from mathutils')[0].replace('import bpy,math', 'import math') + open(ROOT + 'Tools/place/town/kit.py').read().split('from mathutils import Vector,Matrix')[1].split('def mat(n)')[0], K); KS, KP = K['S'], K['P']
    def pic(n):
        out = []
        for k, kw in (('diff', dict(srgb=True, compression_settings=TC.TC_BC7)), ('nor', dict(srgb=False, compression_settings=TC.TC_NORMALMAP, flip_green_channel=True)), ('arm', dict(srgb=False, compression_settings=TC.TC_MASKS))):
            p = f'/Game/Land/Tex/{n}_{k}'
            if n.startswith('mdl:'):
                q = n[4:]; p = f'/Game/Town/Tex/{q}_{dict(diff="diff_1k", nor="nor_gl_1k", arm="arm_1k")[k]}'
                if not E.does_asset_exist(p): bring([f'{os.path.dirname(os.path.dirname(TEX))}/mdl/{q}/textures/{p.rsplit("/", 1)[1]}.jpg'], '/Game/Town/Tex', **kw); E.save_asset(p, False)
                out.append(E.load_asset(p)); continue
            if n.startswith(('note', 'her_')):
                if k == 'diff': a = bring([f'{ROOT}Tools/place/town/tex/{n}_diff.jpg'], '/Game/Town/Tex', **kw)[0]; E.save_asset(a.get_path_name(), False); out.append(a)
                continue
            if E.does_asset_exist(p): out.append(E.load_asset(p))
            else: a = bring([f'{TEX}{n}_{k}.jpg'], '/Game/Land/Tex', **kw)[0]; E.save_asset(p, False); out.append(a)
        return out
    if 'looks' in WHAT and ('keep' not in WHAT or not E.does_asset_exist(D + 'M_Wall')):
        any_ = pic('plaster_grey_04'); F2 = unreal.CustomMaterialOutputType.CMOT_FLOAT2
        # a picture, tinted; damp and soot in large soft spots, so that no wall repeats itself
        m = make(D + 'M_Wall', unreal.Material, unreal.MaterialFactoryNew()); n = Net(m); d = n.tex('Diff', S.SAMPLERTYPE_COLOR, any_[0]); r = n.tex('Nor', S.SAMPLERTYPE_NORMAL, any_[1]); a = n.tex('Arm', S.SAMPLERTYPE_MASKS, any_[2]); wp = n.a('WorldPosition')
        n.end(n.hlsl('struct Q{ float h(float3 p){ return frac(sin(dot(p,float3(12.99,78.23,37.72)))*43758.5453);} float n(float3 p){ float3 i=floor(p),f=frac(p); f=f*f*(3.-2.*f); return lerp(lerp(lerp(h(i),h(i+float3(1,0,0)),f.x),lerp(h(i+float3(0,1,0)),h(i+float3(1,1,0)),f.x),f.y),lerp(lerp(h(i+float3(0,0,1)),h(i+float3(1,0,1)),f.x),lerp(h(i+float3(0,1,1)),h(i+float3(1,1,1)),f.x),f.y),f.z);} } q; float s=q.n(WP/float3(190.,190.,260.))*.6+q.n(WP/67.)*.3+q.n(WP/23.)*.1; return min(D*C*lerp(1.,lerp(.55,1.18,s),Spots),.85);', {'D': (d, 'RGB'), 'C': (n.col('Colour', (1, 1, 1)), ''), 'WP': (wp, ''), 'Spots': (n.num('Spots', 1), '')}, F3), P.MP_BASE_COLOR)
        n.end(n.hlsl('return saturate(A*R);', {'A': (a, 'G'), 'R': (n.num('Rough', 1), '')}, F1), P.MP_ROUGHNESS); n.end(a, P.MP_AMBIENT_OCCLUSION, 'R'); n.end(n.hlsl('return normalize(float3(N.xy*B,N.z));', {'N': (r, 'RGB'), 'B': (n.num('Bump', 1), '')}, F3), P.MP_NORMAL); done(m, 'NANITE')
        m = make(D + 'M_Plain', unreal.Material, unreal.MaterialFactoryNew()); n = Net(m); n.end(n.col('Colour', (1, 1, 1)), P.MP_BASE_COLOR); n.end(n.num('Rough', .5), P.MP_ROUGHNESS); n.end(n.num('Metal', 0), P.MP_METALLIC); n.end(n.op('Multiply', n.col('Colour', (1, 1, 1)), n.num('Bright', 0)), P.MP_EMISSIVE_COLOR); done(m, 'NANITE')
        m = make(D + 'M_Clear', unreal.Material, unreal.MaterialFactoryNew()); put(m, blend_mode=unreal.BlendMode.BLEND_TRANSLUCENT, shading_model=unreal.MaterialShadingModel.MSM_DEFAULT_LIT, two_sided=False, translucency_lighting_mode=unreal.TranslucencyLightingMode.TLM_SURFACE_PER_PIXEL_LIGHTING); n = Net(m); n.end(n.col('Colour', (.02, .02, .02)), P.MP_BASE_COLOR); n.end(n.num('Rough', .04), P.MP_ROUGHNESS); n.end(n.hlsl('float f=pow(1.-saturate(abs(dot(normalize(V),normalize(N)))),4.); return lerp(.035,.60,f);', {'V': (n.a('CameraVectorWS'), ''), 'N': (n.a('VertexNormalWS'), '')}, F1), P.MP_OPACITY); done(m)
        m = make(D + 'M_River', unreal.Material, unreal.MaterialFactoryNew()); put(m, tangent_space_normal=False); n = Net(m); n.end(n.hlsl('float2 p=WP.xy/100.; p.x+=T*.35; float2 g=0.; float a=.030, f=1.1; float2 d=float2(.35,.94); for(int i=0;i<8;i++){ float ph=dot(p,d)*f+T*sqrt(f*9.8)*.32+i*1.7+.6*sin(dot(p,d.yx)*f*.31); g+=d*cos(ph)*a; f*=1.58; a*=.78; d=float2(d.x*.36-d.y*.933,d.x*.933+d.y*.36); } float far=saturate(length(WP-Cam)/16000.); return normalize(float3(-g*(1.-far*.7),1.));', {'WP': (n.a('WorldPosition'), ''), 'Cam': (n.a('CameraPositionWS'), ''), 'T': (n.a('Time'), '')}, F3), P.MP_NORMAL); n.end(n.col('Colour', (.006, .010, .011)), P.MP_BASE_COLOR); n.end(n.num('Rough', .06), P.MP_ROUGHNESS); done(m)
    if 'looks' in WHAT and ('keep' not in WHAT or not E.does_asset_exist(D + 'M_Heaven')):   # the night over it: paler over the land, thin cloud, a few stars. Dawn: nought to one
        m = make(D + 'M_Heaven', unreal.Material, unreal.MaterialFactoryNew()); put(m, shading_model=unreal.MaterialShadingModel.MSM_UNLIT, two_sided=True); n = Net(m)
        n.end(n.hlsl('struct Q{ float h(float2 p){ return frac(sin(dot(p,float2(12.99,78.23)))*43758.5453);} float n(float2 p){ float2 i=floor(p),f=frac(p); f=f*f*(3.-2.*f); return lerp(lerp(h(i),h(i+float2(1,0)),f.x),lerp(h(i+float2(0,1)),h(i+float2(1,1)),f.x),f.y);} float f(float2 p){ float a=0.,k=.5; for(int i=0;i<5;i++){ a+=k*n(p); p=p*2.03+17.; k*=.5; } return a; } } q; float3 d=normalize(WP-Cam); float u=saturate(d.z); float3 c=lerp(float3(.0105,.0165,.0265),float3(.0016,.0032,.0078),pow(u,.42)); float2 w=d.xy/max(.09,d.z+.12); float cl=smoothstep(.46,.80,q.f(w*.9+3.)); c=lerp(c,float3(.0125,.0165,.0235),cl*.55); float2 g=d.xy/(1.+max(d.z,0.))*170.; float2 id=floor(g); float r=q.h(id); float2 o=frac(g)-.5-(float2(q.h(id+3.),q.h(id+7.))-.5)*.6; c+=step(.965,r)*exp(-dot(o,o)*90.)*(1.-cl)*smoothstep(.05,.3,d.z)*.10*q.h(id+11.); float3 m=lerp(float3(.62,.36,.24),float3(.20,.27,.40),pow(u,.36)); return lerp(c,m*.6,Dawn)*Bright;', {'WP': (n.a('WorldPosition'), ''), 'Cam': (n.a('CameraPositionWS'), ''), 'Dawn': (n.num('Dawn', 0), ''), 'Bright': (n.num('Bright', 1), '')}, F3), P.MP_EMISSIVE_COLOR); done(m, 'NANITE')
    fac = unreal.MaterialInstanceConstantFactoryNew(); V_ = MEL.set_material_instance_vector_parameter_value; N_ = MEL.set_material_instance_scalar_parameter_value; X_ = MEL.set_material_instance_texture_parameter_value; MI = {}
    use = sorted({k for v in J['used'].values() for k in v} | {'pane'})
    for k in use:
        if 'wear' in WHAT and E.does_asset_exist(D + 'MI_' + k) and k not in ('note_a', 'note_b', 'boxwood', 'ebony', 'bent'): MI[k] = E.load_asset(D + 'MI_' + k); continue
        q = MI[k] = make(D + 'MI_' + k, unreal.MaterialInstanceConstant, fac)
        if k in KS:
            pc, tint, _, ro, _ = KS[k]; a, b = (pc, pc) if isinstance(pc, str) else pc; A, B = pic(a), pic(b); MEL.set_material_instance_parent(q, E.load_asset(D + 'M_Wall')); [X_(q, x, y) for x, y in (('Diff', A[0]), ('Nor', B[1]), ('Arm', B[2]))]; V_(q, 'Colour', unreal.LinearColor(*tint, 1)); N_(q, 'Rough', ro); N_(q, 'Bump', .5 if 'plaster' in b else .9); N_(q, 'Spots', .35 if k.startswith(('wood', 'linen', 'wool', 'note', 'her_', 'sq_', 'lamp', 'table')) else .8)
        elif k == 'pane': MEL.set_material_instance_parent(q, E.load_asset(D + 'M_Plain')); V_(q, 'Colour', unreal.LinearColor(.006, .007, .008, 1)); N_(q, 'Rough', .06)
        elif k in ('glass', 'glass_oil'): MEL.set_material_instance_parent(q, E.load_asset(D + 'M_Clear'))
        elif k == 'water': MEL.set_material_instance_parent(q, E.load_asset(D + 'M_River'))
        else: c, ro, me, gl, _ = KP[k]; MEL.set_material_instance_parent(q, E.load_asset(D + 'M_Plain')); V_(q, 'Colour', unreal.LinearColor(*c, 1)); N_(q, 'Rough', ro); N_(q, 'Metal', me); N_(q, 'Bright', gl)
        MEL.update_material_instance(q); E.save_asset(q.get_path_name(), False)
    for n in (list(J['put']) if 'wear' in WHAT else names):
        a = E.load_asset(D + n)
        if not a: log('NOT THERE', n); continue
        for i, s in enumerate(a.static_materials):
            k = str(s.material_slot_name); k = k if k in MI else str(s.imported_material_slot_name)
            if k not in MI: log('WHAT IS', k, 'on', n); continue
            a.set_material(i, MI['pane' if k == 'glass' and n.startswith(('row_', 'house_')) else k])
        E.save_asset(D + n, False)
    log('looks', len(MI), 'on', len(names))
