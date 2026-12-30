# place.py [things] [mats] [lay] : the made things into the private copy, their surfaces, and every one of them laid where scatter.py says, one heap of copies for each kind
import unreal, sys, os, glob, json
[unreal.SystemLibrary.execute_console_command(None, c) for c in ('Editor.AsyncTextureCompilation 0', 'Editor.AsyncStaticMeshCompilation 0')]
E = unreal.EditorAssetLibrary; MEL = unreal.MaterialEditingLibrary; T = unreal.AssetToolsHelpers.get_asset_tools(); P = unreal.MaterialProperty; S = unreal.MaterialSamplerType; W = '/tmp/541/541u/place/'; LK = '/Game/Look/Set/'; TX = '/Game/Moments/Set/scene/Textures/tex-'; log = lambda *a: unreal.log('541| ' + ' '.join(map(str, a))); do = sys.argv[1:] or ['things', 'mats', 'lay']; F1, F2, F3 = (getattr(unreal.CustomMaterialOutputType, 'CMOT_FLOAT%d' % i) for i in (1, 2, 3))
def put(o, **kw):
    for n, v in kw.items():
        try: o.set_editor_property(n, v)
        except Exception as e: log('NO', type(o).__name__, n, str(e).splitlines()[0][:140])
class Net:
    def __init__(s, m): s.m = m; s.y = 0; MEL.delete_all_material_expressions(m)
    def a(s, cls, **kw): s.y += 130; e = MEL.create_material_expression(s.m, getattr(unreal, 'MaterialExpression' + cls), -500 - s.y % 1100, s.y); put(e, **kw); return e
    def l(s, f, t, i='', o=''): assert MEL.connect_material_expressions(f, o, t, i), (type(f).__name__, o, type(t).__name__, i, MEL.get_material_expression_input_names(t))
    def tex(s, n, kind, t, uv=None): e = s.a('TextureSampleParameter2D', parameter_name=n, sampler_type=kind, sampler_source=unreal.SamplerSourceMode.SSM_WRAP_WORLD_GROUP_SETTINGS); e.set_editor_property('texture', t); uv and s.l(uv, e, 'UVs'); return e
    def num(s, n, v): return s.a('ScalarParameter', parameter_name=n, default_value=v)
    def col(s, n, v): return s.a('VectorParameter', parameter_name=n, default_value=unreal.LinearColor(*v, 1))
    def end(s, e, prop, o=''): assert MEL.connect_material_property(e, o, prop), prop
    def hlsl(s, code, ins, kind=F3):
        e = s.a('Custom', code=code, output_type=kind); q = []
        for n in ins: c = unreal.CustomInput(); c.set_editor_property('input_name', n); q.append(c)
        put(e, inputs=q)
        for n, (x, o) in ins.items(): s.l(x, e, n, o)
        return e
def make(path, cls, fac): return E.load_asset(path) if E.does_asset_exist(path) else T.create_asset(path.rsplit('/', 1)[1], path.rsplit('/', 1)[0], cls, fac)
def bring(n):   # one more of the first game's surfaces
    q = LK + 'tex_' + n; f = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()) + 'Tools/../'; f = os.path.realpath(f + 'Tools').rsplit('/', 2)[0] + '/sleep-of-nations/public/assets/tex/' + n + '.jpg'
    if not E.does_asset_exist(q): t = unreal.AssetImportTask(); put(t, filename=f, destination_path=LK[:-1], destination_name='tex_' + n, automated=True, save=False, replace_existing=True); T.import_asset_tasks([t]); g = E.load_asset(q); n.endswith('diff') or put(g, srgb=False, compression_settings=unreal.TextureCompressionSettings.TC_NORMALMAP if n.endswith('nor') else unreal.TextureCompressionSettings.TC_MASKS, flip_green_channel=n.endswith('nor')); E.save_asset(q, False)
    return E.load_asset(q)
if 'mats' in do:
    # everything here has been out in the rain for weeks: its own surface, mud on whatever faces up and most of all near the ground, wet where water runs, no two alike
    m = make(LK + 'M_SetThing', unreal.Material, unreal.MaterialFactoryNew()); put(m, two_sided=False); n = Net(m); uv = n.a('TextureCoordinate'); ts = n.num('Tile', 1.0); uw = n.hlsl('return (UV*OS.zw+OS.xy)*Tile+Shift*floor(Rnd*13.)*float2(.37,.61);', {'OS': (n.a('VectorParameter', parameter_name='OS', default_value=unreal.LinearColor(0, 0, 1, 1)), 'RGBA'), 'Shift': (n.num('Shift', 1.0), ''), 'UV': (uv, ''), 'Tile': (ts, ''), 'Rnd': (n.a('PerInstanceRandom'), '')}, F2)
    pd = n.a('PixelDepth'); calm = {'PD': (pd, ''), 'Calm': (n.num('Calm', 0.0), '')}; CAL = 'float cal=Calm*smoothstep(180.,650.,PD);'   # Calm 1: past a few metres only its large, soft forms are left, and no two bags differ much (ground.py says why)
    c = n.tex('Colour', S.SAMPLERTYPE_COLOR, E.load_asset(TX + 'worn_planks_diff_jpg'), uw); nn = n.tex('Normal', S.SAMPLERTYPE_NORMAL, E.load_asset(TX + 'worn_planks_nor_jpg'), uw); a = n.tex('Parts', S.SAMPLERTYPE_LINEAR_COLOR, E.load_asset(TX + 'worn_planks_arm_jpg'), uw); w = n.a('WorldPosition'); gx = n.hlsl('float3 a=abs(Parameters.TangentToWorld[2]); return (a.z>.62?P.xy+P.z*float2(.13,.21):a.x>a.y?P.yz+P.x*float2(.13,.21):P.xz+P.y*float2(.13,.21))/800.;', {'P': (w, '')}, F2); mc = n.tex('Mud', S.SAMPLERTYPE_COLOR, E.load_asset(LK + 'mud_c'), gx); mp = n.tex('MudParts', S.SAMPLERTYPE_LINEAR_COLOR, E.load_asset(LK + 'mud_p'), gx); v = n.a('VertexColor'); vn = n.a('VertexNormalWS'); r = n.a('PerInstanceRandom'); soft = n.hlsl(CAL + 'return cal*2.8;', calm, F1)
    for t_ in (c, nn, a, mc, mp): put(t_, mip_value_mode=unreal.TextureMipValueMode.TMVM_MIP_BIAS); n.l(soft, t_, next(str(i_) for i_ in MEL.get_material_expression_input_names(t_) if any(w_ in str(i_).lower() for w_ in ('mip', 'bias', 'level', 'lod'))))
    com = {**calm, 'W': (w, ''), 'VertexK': (n.num('VertexK', 1.0), ''), 'N': (vn, ''), 'V': (v, ''), 'Q': (mp, 'RGB'), 'Muddy': (n.num('Muddy', .5), ''), 'Rnd': (r, ''), 'WetK': (n.num('WetK', 1.0), '')}
    PRE = CAL + 'float up=saturate(N.z*.75+.25); float low=V.r*VertexK; float mud=saturate((Muddy*(.55+.7*Rnd)+low*.75+up*.25-.35)+(Q.r-.45)*2.2+(1.-Q.g)*.6); mud=smoothstep(.35,.62,mud); float wet=saturate(up*.55+low*.35)*WetK;'
    n.end(n.hlsl(PRE + 'float3 c=C*lerp(Tint,Tint2,saturate(V.g*VertexK))*lerp(lerp(.72,1.22,frac(Rnd*7.7)),lerp(.72,.82,frac(Rnd*7.7)),cal); c*=lerp(1.,.42,Calm*(W.y<-9560. && W.y>-9790.?1.:0.)); float g=dot(c,float3(.3,.59,.11)); c=lerp(g.xxx,c,Sat); c*=lerp(1.,.62,wet*.8); return lerp(c,M*lerp(float3(.98,.96,.95),float3(.62,.72,.84),Calm)*lerp(1.,.8,cal)*lerp(1.,.45,Calm*(W.y<-9560. && W.y>-9790.?1.:0.)),mud*.92);', dict(com, C=(c, 'RGB'), M=(mc, 'RGB'), Tint=(n.col('Tint', (1, 1, 1)), ''), Tint2=(n.col('Tint2', (1, 1, 1)), ''), Sat=(n.num('Sat', .8), ''))), P.MP_BASE_COLOR)
    n.end(n.hlsl(PRE + 'float r=saturate(A.g*RoughK); r=lerp(r,r*.62,wet); return lerp(r,lerp(.62,.36,wet),mud);', dict(com, A=(a, 'RGB'), RoughK=(n.num('RoughK', 1.0), '')), F1), P.MP_ROUGHNESS); n.end(n.hlsl(PRE + 'return MetalK*(1.-mud)*lerp(1.,A.b,ByMap);', dict(com, A=(a, 'RGB'), MetalK=(n.num('MetalK', 0.0), ''), ByMap=(n.num('MetalByMap', 0.0), '')), F1), P.MP_METALLIC); n.end(n.hlsl('return A.r*lerp(1.,Q.g,.4);', {'A': (a, 'RGB'), 'Q': (mp, 'RGB')}, F1), P.MP_AMBIENT_OCCLUSION); n.end(n.num('Shine', .35), P.MP_SPECULAR); n.end(n.hlsl(CAL+'return normalize(float3(M.xy*Deep*(1.-.75*cal),M.z));', {**calm, 'M': (nn, 'RGB'), 'Deep': (n.num('Deep', 1.0), '')}), P.MP_NORMAL)
    for u in ('NANITE', 'INSTANCED_STATIC_MESHES'): MEL.set_material_usage(m, getattr(unreal.MaterialUsage, 'MATUSAGE_' + u))
    E.save_asset(m.get_path_name(), False)
    # NAME: surface, tint, tint of what is worn bare, numbers
    K = dict(brick=('factory_brick', (.62, .52, .46), (.75, .62, .52), dict(Tile=1.0, Muddy=.22, Sat=.6)), corr=('rusty_metal_02', (.50, .42, .37), (.42, .30, .22), dict(Tile=1.0, Muddy=.10, MetalK=.45, RoughK=.85, Sat=.7)), ruin=('factory_brick', (.52, .47, .44), (.6, .55, .5), dict(Tile=1.0, Muddy=.12, Sat=.55, Shift=0)), bag=('poly_wool_herringbone', (.62, .52, .36), (.5, .42, .3), dict(Tile=2.2, Muddy=.52, Deep=1.4, Sat=.75, RoughK=1.0, Shine=.2)), board=('worn_planks', (.62, .58, .54), (.9, .84, .74), dict(Tile=1.0, Muddy=.40, Sat=.45, Deep=1.1)), beam=('dark_wooden_planks', (.60, .55, .50), (1.1, .95, .75), dict(Tile=1.0, Muddy=.34, Sat=.45)), tree=('dark_wooden_planks', (.16, .145, .13), (.85, .72, .55), dict(Tile=1.6, Muddy=.16, Sat=.5, Deep=1.3)), wire=('rusty_metal_02', (.42, .30, .23), (.4, .3, .2), dict(Tile=6, Muddy=.05, MetalK=.55, RoughK=.9, Sat=.8)), iron=('rusty_metal_02', (.55, .46, .40), (.5, .4, .3), dict(Tile=5, Muddy=.30, MetalK=.6, RoughK=.8, Sat=.75)), brass=('rusty_metal_02', (.95, .62, .24), (.9, .6, .2), dict(Tile=4, Muddy=.30, MetalK=.95, RoughK=.48, Sat=.9)), hat=('metal_plate', (.16, .17, .12), (.2, .2, .15), dict(Tile=4, Muddy=.34, MetalK=0, RoughK=.75, Sat=.6)), earth=('brown_mud_03', (.62, .60, .58), (.6, .6, .6), dict(Tile=1.0, Muddy=.95, Sat=.7, Deep=1.2)), stone=('concrete_wall_008', (.42, .40, .37), (.4, .4, .4), dict(Tile=1.2, Muddy=.30, Sat=.5)), grass=('withered_grass', (.42, .37, .27), (.4, .4, .3), dict(Tile=.4, Muddy=.06, Sat=.7, Deep=.4, RoughK=.9)))
    for k, (t, a1, a2, num) in K.items():
        q = LK + 'MI_' + k; mi = make(q, unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew()); MEL.set_material_instance_parent(mi, m)
        for s_, p in (('Colour', '_diff_jpg'), ('Normal', '_nor_jpg'), ('Parts', '_arm_jpg')):
            x = TX + t + p; g = E.load_asset(x) if E.does_asset_exist(x) else bring(t + p[:-4]); g and MEL.set_material_instance_texture_parameter_value(mi, s_, g); g or log('no surface', x)
        MEL.set_material_instance_vector_parameter_value(mi, 'Tint', unreal.LinearColor(*a1, 1)); MEL.set_material_instance_vector_parameter_value(mi, 'Tint2', unreal.LinearColor(*a2, 1)); [MEL.set_material_instance_scalar_parameter_value(mi, n_, v_) for n_, v_ in num.items()]; MEL.update_material_instance(mi); E.save_asset(q, False)
    log('surfaces', len(K))
WEAR = dict(ruin='ruin', brick='brick', corr='corr', bag='bag', duck='board', plank='board', beam='beam', trunk='tree', wire='wire', picket='iron', lump='earth', stone='stone', tin='iron', case='brass', brass='brass', hat='hat', spade='beam', tuft='grass'); wear = lambda n: next((v for k, v in WEAR.items() if n.startswith(k)), 'board')
if 'things' in do:
    for f in sorted(glob.glob(W + 'things/*.glb')):
        k = os.path.basename(f)[:-4]
        if 'new' in do and E.list_assets(LK + 'Things/' + k, True): continue
        t = unreal.AssetImportTask(); put(t, filename=f, destination_path=LK + 'Things/' + k, destination_name=k, automated=True, save=False, replace_existing=True); T.import_asset_tasks([t])
        for q in E.list_assets(LK + 'Things/' + k, True):
            s = E.load_asset(q)
            if not isinstance(s, unreal.StaticMesh): continue
            N = s.get_editor_property('nanite_settings'); put(N, enabled=True, fallback_target=unreal.NaniteFallbackTarget.PERCENT_TRIANGLES, fallback_percent_triangles=.12, preserve_area=k.startswith(('tuft', 'wire', 'picket'))); s.set_editor_property('nanite_settings', N); [s.set_material(i, E.load_asset(LK + 'MI_' + ('iron' if k == 'spade' and i else wear(k)))) for i in range(len(s.static_materials))]; E.save_asset(q, False); log(k, q, s.get_num_triangles(0))
if 'lay' in do:
    levels = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem); actors = unreal.get_editor_subsystem(unreal.EditorActorSubsystem); levels.load_level('/Game/Maps/Set'); J = json.load(open(W + 'scatter.json')); sub = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem); lib = unreal.SubobjectDataBlueprintFunctionLibrary; gone = 0
    OLD = ('set_61', 'set_62', 'set_63', 'set_64', 'set_65', 'set_6', 'set_7', 'set_10', 'set_118', 'set_3', 'set_4', 'set_5', 'set_27', 'set_28', 'set_29')   # the old bags, wire, trees, boards and trench floors
    for a in actors.get_all_level_actors():
        n = [str(m.get_name()) for c in a.get_components_by_class(unreal.StaticMeshComponent) for m in c.get_materials() if m]
        if a.actor_has_tag('lying') or (a.get_actor_label().startswith('std') and any(x in OLD for x in n)): actors.destroy_actor(a); gone += 1
    M = {}
    for q in E.list_assets(LK + 'Things', True): s = E.load_asset(q); isinstance(s, unreal.StaticMesh) and M.__setitem__(q.split('/')[5], s)
    tot = 0
    for k, L in J.items():
        if k not in M: log('nothing called', k); continue
        a = actors.spawn_actor_from_class(unreal.Actor, unreal.Vector()); a.set_actor_label('lying_' + k); a.tags = [unreal.Name('541'), unreal.Name('lying')]; root = sub.k2_gather_subobject_data_for_instance(a)[0]; h, why = sub.add_new_subobject(unreal.AddNewSubobjectParams(parent_handle=root, new_class=unreal.InstancedStaticMeshComponent, blueprint_context=None)); c = lib.get_object(lib.get_data(h)) if hasattr(lib, 'get_data') else lib.get_object(sub.k2_find_subobject_data_from_handle(h)); c.set_static_mesh(M[k]); put(c, mobility=unreal.ComponentMobility.STATIC, cast_shadow=k[:4] not in ('tuft', 'lump', 'bras')); c.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION); c.add_instances([unreal.Transform(location=unreal.Vector(*v[:3]), rotation=unreal.Quat(*v[3:7]).rotator(), scale=unreal.Vector(*v[7:10])) for v in L], False, True); tot += c.get_instance_count()
    levels.save_current_level(); log('laid', tot, 'of', len(J), 'kinds; old things out', gone)
