# tent.py [mats] [in] [on] : army canvas that lets the light through and moves, a finer tent for him, the rest of the camp's, his groundsheet and his blanket
import unreal, sys, os, glob, json, random
src = open(os.path.join(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()), 'Tools/place/place.py')).read(); keep, sys.argv = sys.argv, ['x', 'none']; exec(src[:src.index("if 'mats' in do")]); sys.argv = keep; do = sys.argv[1:] or ['mats', 'in', 'on']; TC = unreal.TextureCompressionSettings; GLOW = 4.0
def png(n, **kw): t = unreal.AssetImportTask(); put(t, filename=W + f'canvas/{n}.png', destination_path=LK[:-1], destination_name=n, automated=True, save=False, replace_existing=True); T.import_asset_tasks([t]); g = E.load_asset(LK + n); put(g, **kw); E.save_asset(LK + n, False); return g
if 'mats' in do or 'cloth' in do:   # cloth: the canvas alone, its pictures as they are
    if 'mats' in do: cc = png('canvas_c', srgb=True, compression_settings=TC.TC_DEFAULT); cn = png('canvas_n', srgb=False, compression_settings=TC.TC_NORMALMAP); tk = png('tick_c', srgb=True, compression_settings=TC.TC_DEFAULT)
    else: cc, cn = E.load_asset(LK + 'canvas_c'), E.load_asset(LK + 'canvas_n')
    m = make(LK + 'M_SetCanvas', unreal.Material, unreal.MaterialFactoryNew()); put(m, two_sided=True, shading_model=unreal.MaterialShadingModel.MSM_TWO_SIDED_FOLIAGE); n = Net(m); uv = n.a('TextureCoordinate'); c = n.tex('Colour', S.SAMPLERTYPE_COLOR, cc, uv); nn = n.tex('Normal', S.SAMPLERTYPE_NORMAL, cn, uv); w = n.a('WorldPosition'); v = n.a('VertexColor'); vn = n.a('VertexNormalWS'); o = n.a('ObjectPositionWS'); gx = n.hlsl('float3 a=abs(N); float2 q=a.z>.80?P.xy:(a.x>a.y?P.yz:P.xz+float2(310.,90.)); return q/800.;', {'P': (w, ''), 'N': (vn, '')}, F2); mc = n.tex('Mud', S.SAMPLERTYPE_COLOR, E.load_asset(LK + 'mud_c'), gx); mp = n.tex('MudParts', S.SAMPLERTYPE_LINEAR_COLOR, E.load_asset(LK + 'mud_p'), gx)
    com = {'P': (w, ''), 'V': (v, ''), 'Q': (mp, 'RGB'), 'C': (c, 'RGBA'), 'O': (o, ''), 'ByVertex': (n.num('ByVertex', 0), ''), 'Tint': (n.col('Tint', (1, 1, 1)), ''), 'Cam': (n.a('CameraPositionWS'), ''), 'FarDark': (n.num('FarDark', .42), ''), 'Damp': (n.num('Damp', 0.0), '')}
    PRE = 'float low=lerp(exp(-max(P.z-25.,0.)/16.),V.r,ByVertex); float rnd=frac(sin(dot(floor(O.xy*.1),float2(12.99,78.23)))*43758.5); float d=smoothstep(.30,.85,low*1.15+(Q.r-.5)*.9*low+low*(1.-Q.g)*.4); float3 b=C.rgb*Tint*lerp(.78,1.12,rnd)*lerp(float3(1,1,1),lerp(float3(.94,1.,.97),float3(1.05,1.,.92),saturate(Damp)),frac(rnd*7.)); float wc=saturate(V.g*Damp*(.75+(Q.r-.45)*1.4)); b*=lerp(float3(1,1,1),float3(.44,.43,.42),wc); b*=lerp(1.,FarDark,smoothstep(3500.,8500.,length(Cam-P))); '
    base = n.hlsl(PRE + 'return lerp(b,MD*float3(1.15,1.1,1.05),d*.85);', dict(com, MD=(mc, 'RGB'))); n.end(base, P.MP_BASE_COLOR); n.end(n.hlsl(PRE + 'return b*C.a*Through*float3(1.06,1.02,.94)*(1.-d*.92);', dict(com, Through=(n.num('Through', 1.25), ''))), P.MP_SUBSURFACE_COLOR); n.end(n.hlsl(PRE + 'return lerp(lerp(.80,.55,wc),.52,d);', com, F1), P.MP_ROUGHNESS); n.end(n.num('Shine', .22), P.MP_SPECULAR); n.end(n.hlsl('return normalize(float3(M.xy*Deep,M.z));', {'M': (nn, 'RGB'), 'Deep': (n.num('Deep', 1.0), '')}), P.MP_NORMAL)
    n.end(n.hlsl('float t=T*.9; float g=.55+.45*sin(t*.37+1.3*sin(t*.21)); float a=sin(t*1.7+P.x*.018+P.y*.011)*.55+sin(t*3.1-P.y*.031+P.z*.02)*.28+sin(t*5.3+P.x*.06-P.z*.05)*.10; return N*a*g*Blow*VA;', {'VA': (v, 'A'), 'T': (n.a('Time'), ''), 'P': (n.a('WorldPosition', world_position_shader_offset=unreal.WorldPositionIncludedOffsets.WPT_EXCLUDE_ALL_SHADER_OFFSETS), ''), 'N': (vn, ''), 'Blow': (n.num('Blow', 0.0), '')}), P.MP_WORLD_POSITION_OFFSET)
    for u in ('NANITE', 'INSTANCED_STATIC_MESHES'): MEL.set_material_usage(m, getattr(unreal.MaterialUsage, 'MATUSAGE_' + u))
    E.save_asset(m.get_path_name(), False)
    for k, num in dict(canvas=dict(Through=1.7), canvas_wind=dict(Blow=2.4, Through=1.7), tent=dict(ByVertex=1, Through=.30, Damp=1.0, Deep=1.25)).items(): q = LK + 'MI_' + k; mi = make(q, unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew()); MEL.set_material_instance_parent(mi, m); [MEL.set_material_instance_scalar_parameter_value(mi, a, b) for a, b in num.items()]; MEL.set_material_instance_vector_parameter_value(mi, 'Tint', unreal.LinearColor(*((.64, .67, .79) if k == 'tent' else (.90, 1.0, 1.16)), 1)); [MEL.set_material_instance_texture_parameter_value(mi, s_, E.load_asset(LK + 'Tent/canvas2_' + c_)) for s_, c_ in (('Colour', 'c'), ('Normal', 'n')) if k == 'tent' and E.does_asset_exist(LK + 'Tent/canvas2_' + c_)]; MEL.update_material_instance(mi); E.save_asset(q, False)
    th = E.load_asset(LK + 'M_SetThing')
    for k, tx, a1, num in () if 'mats' not in do else (('tick', None, (1, 1, 1), dict(Tile=1.0, Muddy=-.25, Sat=.9, RoughK=1.0, Shine=.12, WetK=0)), ('sheet', None, (.42, .44, .40), dict(Tile=1.0, Muddy=.36, Sat=.6, RoughK=.75, Shine=.35)), ('blanket', 'poly_wool_herringbone', (.52, .46, .37), dict(Tile=2.6, Muddy=-.35, Sat=.5, Deep=1.6, Shine=.05, WetK=0, RoughK=1.25))):
        q = LK + 'MI_' + k; mi = make(q, unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew()); MEL.set_material_instance_parent(mi, th); w3 = 'poly_wool_herringbone'
        for s_, a in (('Colour', E.load_asset(TX + tx + '_diff_jpg') if tx else tk if k == 'tick' else cc), ('Normal', E.load_asset(TX + tx + '_nor_jpg') if tx else cn), ('Parts', E.load_asset(TX + w3 + '_arm_jpg'))): a and MEL.set_material_instance_texture_parameter_value(mi, s_, a)
        [MEL.set_material_instance_vector_parameter_value(mi, t_, unreal.LinearColor(*a1, 1)) for t_ in ('Tint', 'Tint2')]; [MEL.set_material_instance_scalar_parameter_value(mi, a, b) for a, b in num.items()]; MEL.update_material_instance(mi); E.save_asset(q, False)
WHAT = dict(tent=('tent', 'beam'), owntent=('canvas', 'canvas_wind'), ownfloor=('sheet',), ownblanket=('blanket',), ownpillow=('tick',), ownbed=('tick',))
if 'in' in do:
    for f in sorted(glob.glob(W + 'tents/*.glb')) + sorted(glob.glob(W + 'own/*.glb')):
        k = os.path.basename(f)[:-4]
        if 'new' in do and E.list_assets(LK + 'Tents/' + k, True): continue
        t = unreal.AssetImportTask(); put(t, filename=f, destination_path=LK + 'Tents/' + k, destination_name=k, automated=True, save=False, replace_existing=True); T.import_asset_tasks([t])
        for q in E.list_assets(LK + 'Tents/' + k, True):
            s = E.load_asset(q)
            if not isinstance(s, unreal.StaticMesh): continue
            N = s.get_editor_property('nanite_settings'); put(N, enabled=True, fallback_target=unreal.NaniteFallbackTarget.PERCENT_TRIANGLES, fallback_percent_triangles=.10); s.set_editor_property('nanite_settings', N); names = [str(x.material_slot_name) for x in s.static_materials]; ms = WHAT[k.rstrip('0123456789')]
            for i, nm in enumerate(names): j = int(nm[-1]) if nm[-1].isdigit() and len(names) > 1 else i; s.set_material(i, E.load_asset(LK + 'MI_' + ms[min(j, len(ms) - 1)]))
            E.save_asset(q, False); log(k, names, s.get_num_triangles(0), [round(x) for x in (s.get_bounding_box().min.y, s.get_bounding_box().max.y, s.get_bounding_box().max.z)])
if 'on' in do:
    levels = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem); actors = unreal.get_editor_subsystem(unreal.EditorActorSubsystem); levels.load_level('/Game/Maps/Set'); M = {}; R = random.Random(41)
    for q in E.list_assets(LK + 'Tents', True): s = E.load_asset(q); isinstance(s, unreal.StaticMesh) and M.__setitem__(q.split('/')[5], s)
    def swap(a, s, wpo=False): c = a.static_mesh_component; c.set_static_mesh(s); put(c, override_materials=[], evaluate_world_position_offset=wpo, shadow_cache_invalidation_behavior=unreal.ShadowCacheInvalidationBehavior.STATIC)
    FROM = {a['l']: (a['p'], a['q']) for a in json.load(open(W + 'Set.json'))['actors'] if isinstance(a, dict) and a['l'].startswith('canvas_')}; k = 0
    for a in actors.get_all_level_actors():
        L = a.get_actor_label()
        if L == 'canvas_1035': swap(a, M['owntent'], True)
        elif L in ('canvas_1037', 'std_1363', 'std_1364') or a.actor_has_tag('ownfloor'): actors.destroy_actor(a)
        elif L == 'std_1369': swap(a, M['ownpillow']); a.set_actor_transform(unreal.Transform(location=unreal.Vector(88, 6506, 66.5)), False, False)
        elif L == 'std_1368': swap(a, M['ownbed']); a.set_actor_transform(unreal.Transform(location=unreal.Vector(88, 6420, 61.5)), False, False)
        elif L == 'std_1371': a.static_mesh_component.set_material(0, E.load_asset(LK + 'MI_beam'))
        elif L == 'blanket_1370': swap(a, M['ownblanket']); a.set_actor_transform(unreal.Transform(location=unreal.Vector(88, 6375, 0)), False, False)
        elif L.startswith('canvas_') and L != 'canvas_1377' and isinstance(a, unreal.StaticMeshActor) and L in FROM:   # from where it stood at first, so this can run twice
            (x0, y0, z0), (r0, p0, w0) = FROM[L]; R.seed(L); swap(a, M['tent3'] if 'tent3' in M and abs(x0) > 900 and R.random() < .09 else M['tent%d' % R.randrange(3)]); out_ = 1 if x0 > 0 else -1; a.set_actor_location_and_rotation(unreal.Vector(x0 + out_ * R.uniform(0, 22), y0 + R.uniform(-26, 26), z0 - R.uniform(0, 4)), unreal.Rotator(roll=R.uniform(-1.2, 1.2), pitch=R.uniform(-.8, .8), yaw=w0 + 180 * R.randrange(2) + R.gauss(0, 2.6)), False, False); a.set_actor_scale3d(unreal.Vector(R.uniform(.97, 1.03), R.uniform(.96, 1.04), R.uniform(.88, 1.05))); k += 1
    cv = E.load_asset(LK + 'M_SetCanvas'); D = {}   # the washing: the same thin cloth, in its own colours, washed too often
    for a in actors.get_all_level_actors():
        if not (a.actor_has_tag('wash') or a.actor_has_tag('sheet')) or not isinstance(a, unreal.StaticMeshActor): continue
        c = a.static_mesh_component; m = c.get_material(0)
        if not m or c.static_mesh.get_num_triangles(0) < 100 or not isinstance(m, unreal.MaterialInstanceConstant) or m.get_name().startswith('MI_'): continue
        if m.get_name() not in D:
            q = LK + 'Old/MI_' + m.get_name(); mi = make(q, unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew()); MEL.set_material_instance_parent(mi, cv); b = MEL.get_material_instance_texture_parameter_value(m, 'BaseColorTexture'); f = MEL.get_material_instance_vector_parameter_value(m, 'BaseColorFactor'); g_ = (f.r + f.g + f.b) / 3; MEL.set_material_instance_texture_parameter_value(mi, 'Colour', b if b and 'T_White' not in b.get_name() else E.load_asset(LK + 'canvas_c')); w_ = 1 if b and 'T_White' not in b.get_name() else 2.6
            MEL.set_material_instance_vector_parameter_value(mi, 'Tint', unreal.LinearColor(*[w_ * .8 * (g_ + (x - g_) * .55) for x in (f.r, f.g, f.b)], 1)); MEL.set_material_instance_scalar_parameter_value(mi, 'Through', .7); MEL.update_material_instance(mi); E.save_asset(q, False); D[m.get_name()] = mi
        c.set_material(0, D[m.get_name()])
    log('washing', len(D))
    a = actors.spawn_actor_from_class(unreal.StaticMeshActor, unreal.Vector(0, 6400, 25.4)); a.set_actor_label('ownfloor'); a.tags = [unreal.Name('541'), unreal.Name('ownfloor')]; a.static_mesh_component.set_static_mesh(M['ownfloor']); a.static_mesh_component.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION); 
    # the morning that comes through the cloth on every side: one soft cold light with no shadow and no shine, no further than the tent
    for b in actors.get_all_level_actors():
        if b.actor_has_tag('tentglow'): actors.destroy_actor(b)
    b = actors.spawn_actor_from_class(unreal.PointLight, unreal.Vector(0, 6400, 150)); b.set_actor_label('tentglow'); b.tags = [unreal.Name('541'), unreal.Name('tentglow')]; put(b.point_light_component, mobility=unreal.ComponentMobility.MOVABLE, use_inverse_squared_falloff=False, light_falloff_exponent=1.4, intensity=GLOW, attenuation_radius=235.0, light_color=unreal.Color(r=214, g=228, b=255, a=255), cast_shadows=False, specular_scale=0.0, indirect_lighting_intensity=0.0, volumetric_scattering_intensity=0.0)
    levels.save_current_level(); log('tents', k)
