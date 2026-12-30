# room.py NAME [light] [mats] [film] : a room of the first game in the same film as the field. Its lamps get a colour each and the dark stays dark; one surface that knows wet floor from brick from steel takes the place of the general one. Numbers: rooms.json. Run again as often as you like
import unreal, sys, os, json, math
src = open(os.path.join(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()), 'Tools/place/place.py')).read(); keep, sys.argv = sys.argv, ['x', 'none']; exec(src[:src.index("if 'mats' in do")]); sys.argv = keep
M_ = sys.argv[1]; do = sys.argv[2:] or ['light', 'mats', 'film']; PD = os.path.join(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()), 'Tools/place/'); ALL = json.load(open(PD + 'rooms.json')); J = ALL[M_]; RK = f'/Game/Look/{M_}/'; RGB = lambda c: unreal.Color(r=int(255 * min(1, c[0]) ** (1 / 2.2)), g=int(255 * min(1, c[1]) ** (1 / 2.2)), b=int(255 * min(1, c[2]) ** (1 / 2.2)), a=255)
levels = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem); actors = unreal.get_editor_subsystem(unreal.EditorActorSubsystem); levels.load_level(f'/Game/Maps/{M_}'); A = actors.get_all_level_actors(); one = lambda t: next((a for a in A if a.actor_has_tag('541') and a.actor_has_tag(t)), None); lamp = lambda a: a.get_component_by_class(unreal.LightComponent)
if 'light' in do:
    F0 = PD + f'lamps-{M_}.json'   # how they were when I first came in
    if not os.path.exists(F0): json.dump({a.get_actor_label(): dict(tags=[str(t) for t in a.tags], at=[a.get_actor_location().x, a.get_actor_location().y, a.get_actor_location().z], i=lamp(a).get_editor_property('intensity'), c=[lamp(a).get_editor_property('light_color').r, lamp(a).get_editor_property('light_color').g, lamp(a).get_editor_property('light_color').b]) for a in A if lamp(a)}, open(F0, 'w'), indent=1)
    L0 = json.load(open(F0)); log('lamps as they were', {k: (v['tags'][1:], round(v['i'], 2), v['c']) for k, v in L0.items()})
    for a in A:
        n = a.get_actor_label()
        if n not in L0 or not lamp(a): continue
        q = next((J['lamps'][t] for t in [n] + L0[n]['tags'][::-1] if t in J['lamps']), None)
        if not q: continue
        put(lamp(a), intensity=L0[n]['i'] * q.get('gain', 1), light_color=RGB(q['c']) if 'c' in q else unreal.Color(r=L0[n]['c'][0], g=L0[n]['c'][1], b=L0[n]['c'][2], a=255)); 'air' in q and put(lamp(a), volumetric_scattering_intensity=q['air']); 'size' in q and put(lamp(a), source_radius=q['size']); 'soft' in q and put(lamp(a), soft_source_radius=q['soft'])
    s = one('air')
    if s and 'fog' in J: put(s.component, fog_density=J['fog'], fog_height_falloff=J.get('fog_fall', .02), enable_volumetric_fog=True, volumetric_fog_distance=J.get('fog_far', 2500), volumetric_fog_scattering_distribution=J.get('forward', .4), volumetric_fog_extinction_scale=J.get('thick', 1), fog_inscattering_luminance=unreal.LinearColor(*J.get('fog_colour', [0, 0, 0]), 1))
if 'film' in do or 'light' in do:
    v = one('film'); s = v.get_editor_property('settings'); F0 = PD + f'film-{M_}.json'
    if not os.path.exists(F0): json.dump(dict(bias=s.get_editor_property('auto_exposure_bias')), open(F0, 'w'))
    b0 = json.load(open(F0))['bias']; X = dict(film_toe=.55, film_slope=.88, film_shoulder=.26, film_black_clip=0.0, film_white_clip=.04, bloom_intensity=.45, vignette_intensity=.38, film_grain_intensity=.12, scene_fringe_intensity=.12, motion_blur_amount=0.0, color_grading_intensity=J.get('lut', 1.0), auto_exposure_bias=b0 + J.get('exposure', 0)); X.update(J.get('film', {})); V4 = lambda x: unreal.Vector4(x, x, x, 1)
    for n_, x in dict(X, color_saturation=V4(J.get('sat', 1.0)), color_contrast=V4(J.get('contrast', 1.0)), color_grading_lut=E.load_asset('/Game/Look/Set/T_Film')).items(): put(s, **{'override_' + n_: True, n_: x})
    put(v, settings=s); log('film', M_, 'bias', b0, '->', b0 + J.get('exposure', 0))
if 'mats' in do:
    q = '/Game/Look/Set/M_SetRoom'
    if not E.does_asset_exist(q) or 'fresh' in do:
        m = make(q, unreal.Material, unreal.MaterialFactoryNew()); n = Net(m); uv = n.a('TextureCoordinate'); uw = n.hlsl('return (UV*OS.zw+OS.xy)*Tile;', {'UV': (uv, ''), 'OS': (n.a('VectorParameter', parameter_name='OS', default_value=unreal.LinearColor(0, 0, 1, 1)), 'RGBA'), 'Tile': (n.num('Tile', 1.0), '')}, F2); c = n.tex('Colour', S.SAMPLERTYPE_COLOR, E.load_asset(TX + 'worn_planks_diff_jpg'), uw); nn = n.tex('Normal', S.SAMPLERTYPE_NORMAL, E.load_asset(TX + 'worn_planks_nor_jpg'), uw); a = n.tex('Parts', S.SAMPLERTYPE_LINEAR_COLOR, E.load_asset(TX + 'worn_planks_arm_jpg'), uw); w = n.a('WorldPosition'); vn = n.a('VertexNormalWS')
        big = n.tex('Big', S.SAMPLERTYPE_LINEAR_COLOR, E.load_asset(LK + 'mud_p'), n.hlsl('float3 a=abs(N); float2 q=a.z>.6?P.xy:float2(a.x>a.y?P.y:P.x,P.z*.35); return q/430.+.13;', {'P': (w, ''), 'N': (vn, '')}, F2)); run = n.tex('Run', S.SAMPLERTYPE_LINEAR_COLOR, E.load_asset(LK + 'mud_p'), n.hlsl('float3 a=abs(N); return a.z>.6?P.xy/1180.+.29:float2((a.x>a.y?P.y:P.x)/170.,P.z/1500.+.4);', {'P': (w, ''), 'N': (vn, '')}, F2))
        com = {'P': (w, ''), 'N': (vn, ''), 'Q': (big, 'RGB'), 'QA': (big, 'A'), 'R': (run, 'RGB'), 'Wet': (n.num('Wet', 0.0), ''), 'Grime': (n.num('Grime', .4), ''), 'AO': (a, 'R')}
        # what lies on it: water on what faces up near the floor, dirt climbing from the floor and running from the roof, black in every corner
        PRE = 'float up=saturate((N.z-.8)*5.); float side=1.-saturate(abs(N.z)*1.6); float low=exp(-max(P.z,0.)/38.); float h=saturate(R.r*1.25-.12+(Q.r-.5)*.30); float damp=up*Wet*smoothstep(.74,.34,h); float pool=up*Wet*smoothstep(.36,.29,h); float dirt=saturate(side*(low*1.1+smoothstep(.52,.72,R.r)*.55+(1.-Q.g)*.35)+up*(saturate(1.05-Q.r*1.3)*.35+(1.-Q.g)*.25)*(1.-pool)+(1.-AO)*.55)*Grime; '
        n.end(n.hlsl(PRE + 'float3 b=C*Tint; float g=dot(b,float3(.3,.59,.11)); b=lerp(g.xxx,b,Sat); b=lerp(b,g*float3(.24,.215,.19)+float3(.004,.0035,.003),saturate(dirt)); b*=lerp(1.,.46,damp); return lerp(b,b*.35+float3(.003,.003,.003),pool);', dict(com, C=(c, 'RGB'), Tint=(n.col('Tint', (1, 1, 1)), ''), Sat=(n.num('Sat', .8), ''))), P.MP_BASE_COLOR)
        n.end(n.hlsl(PRE + 'float r=saturate(A.g*RoughK+RoughAdd); r=lerp(r,.86,dirt*.7); r=lerp(r,.30,damp); return lerp(r,.055,pool);', dict(com, A=(a, 'RGB'), RoughK=(n.num('RoughK', 1.0), ''), RoughAdd=(n.num('RoughAdd', 0.0), '')), F1), P.MP_ROUGHNESS); n.end(n.hlsl(PRE + 'return MetalK*lerp(1.,A.b,ByMap)*(1.-dirt*.85)*(1.-pool);', dict(com, A=(a, 'RGB'), MetalK=(n.num('MetalK', 1.0), ''), ByMap=(n.num('MetalByMap', 1.0), '')), F1), P.MP_METALLIC); n.end(n.a('ComponentMask', r=True, g=False, b=False, a=False) if 0 else n.hlsl('return AO;', {'AO': (a, 'R')}, F1), P.MP_AMBIENT_OCCLUSION); n.end(n.num('Shine', .42), P.MP_SPECULAR); n.end(n.hlsl(PRE + 'return normalize(lerp(float3(M.xy*Deep,M.z),float3(0,0,1),pool));', dict(com, M=(nn, 'RGB'), Deep=(n.num('Deep', 1.0), ''))), P.MP_NORMAL)
        for u in ('NANITE', 'INSTANCED_STATIC_MESHES'): MEL.set_material_usage(m, getattr(unreal.MaterialUsage, 'MATUSAGE_' + u))
        E.save_asset(q, False); log('surface', MEL.get_num_material_expressions(m))
    th = E.load_asset(q); D = {}; k = 0; DEF = dict(Wet=0, Grime=.4, Sat=.75, MetalK=1.0, MetalByMap=1.0, Tile=1.0, Shine=.42, Deep=1.0, RoughK=1.0, RoughAdd=0.0)
    def new(m):
        n = m.get_name()
        if n.startswith('MI_') and '/Old/' in m.get_path_name(): m = E.load_asset(f'/Game/Moments/{M_}/scene/Materials/' + n[3:]); n = n[3:]   # mine already: from the first one again
        if not m: return None
        if n in D: return D[n]
        D[n] = None; H = J['mats'].get(n.split('_')[-1], {})
        if H is None or not isinstance(m, unreal.MaterialInstanceConstant) or 'M_GLTF' not in m.get_editor_property('parent').get_name(): return None
        g = lambda t: MEL.get_material_instance_texture_parameter_value(m, t); b = g('BaseColorTexture'); plain = not b or 'T_White' in b.get_name()
        if plain and 'tex' not in H: return None
        q = RK + 'Old/MI_' + n; mi = make(q, unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew()); MEL.set_material_instance_parent(mi, th); T_ = lambda s_, x: x and MEL.set_material_instance_texture_parameter_value(mi, s_, x)
        if 'tex' in H: [T_(s_, E.load_asset(TX + H['tex'] + p_)) for s_, p_ in (('Colour', '_diff_jpg'), ('Normal', '_nor_jpg'), ('Parts', '_arm_jpg'))]
        else: nn_, rr = g('NormalTexture'), g('MetallicRoughnessTexture'); T_('Colour', b); T_('Normal', nn_ if nn_ and 'Generic' not in nn_.get_name() else E.load_asset('/Engine/EngineMaterials/DefaultNormal')); T_('Parts', rr if rr and 'T_White' not in rr.get_name() else E.load_asset(TX + 'plaster_grey_04_arm_jpg'))
        f = MEL.get_material_instance_vector_parameter_value(m, 'BaseColorFactor'); o = MEL.get_material_instance_vector_parameter_value(m, 'BaseColorTexture_OffsetScale'); 'tex' in H or MEL.set_material_instance_vector_parameter_value(mi, 'OS', o); t = H.get('tint', 1.0); t = t if isinstance(t, list) else [t] * 3; MEL.set_material_instance_vector_parameter_value(mi, 'Tint', unreal.LinearColor(*(t if 'tex' in H else (f.r * t[0], f.g * t[1], f.b * t[2])), 1))
        for a_, v_ in dict(DEF, **{'MetalK': MEL.get_material_instance_scalar_parameter_value(m, 'MetallicFactor'), **{x: y for x, y in H.items() if x not in ('tex', 'tint')}}).items(): MEL.set_material_instance_scalar_parameter_value(mi, a_, v_)
        MEL.update_material_instance(mi); E.save_asset(q, False); D[n] = mi; return mi
    for a in A:
        stem = a.get_actor_label().split('_')[0]
        if stem in J.get('leave', ['belt', '541']): continue
        for c in a.get_components_by_class(unreal.StaticMeshComponent):
            for i, m in enumerate(c.get_materials()):
                x = m and new(m)
                if x: c.set_material(i, x); k += 1
    log('surfaces', sum(v is not None for v in D.values()), 'of', len(D), 'on', k, 'pieces; left:', ' '.join(n for n, v in D.items() if v is None))
levels.save_current_level()
