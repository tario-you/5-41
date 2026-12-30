# tentin.py [mats] [in] [on] : cloth.py's pictures and own.py's shapes into the map: the tent he wakes up in. Same places, same names, so the game finds everything where it was
import unreal, sys, os, glob, json
src = open(os.path.join(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()), 'Tools/place/place.py')).read(); keep, sys.argv = sys.argv, ['x', 'none']; exec(src[:src.index("if 'mats' in do")]); sys.argv = keep; do = sys.argv[1:] or ['mats', 'in', 'on']; TC = unreal.TextureCompressionSettings; TN = LK + 'Tent/'
def png(n, **kw): t = unreal.AssetImportTask(); put(t, filename=W + f'cloth/{n}.png', destination_path=TN[:-1], destination_name=n, automated=True, save=False, replace_existing=True); T.import_asset_tasks([t]); g = E.load_asset(TN + n); put(g, **kw); E.save_asset(TN + n, False); return g
def inst(name, parent, tex={}, vec={}, num={}):
    q = LK + 'MI_' + name; mi = make(q, unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew()); MEL.set_material_instance_parent(mi, parent); [MEL.set_material_instance_texture_parameter_value(mi, k, v) for k, v in tex.items()]; [MEL.set_material_instance_vector_parameter_value(mi, k, unreal.LinearColor(*v, 1)) for k, v in vec.items()]; [MEL.set_material_instance_scalar_parameter_value(mi, k, v) for k, v in num.items()]; MEL.update_material_instance(mi); E.save_asset(q, False); return mi
if 'mats' in do:
    X = {n: (png(n + '_c', srgb=True, compression_settings=TC.TC_DEFAULT), png(n + '_n', srgb=False, compression_settings=TC.TC_NORMALMAP)) for n in ('wool', 'floor', 'straw', 'canvas2', 'wood')}; X['floor'][0].set_editor_property('compression_settings', TC.TC_DEFAULT)
    # wool: dry all through, soft light on every edge of it, two dark bands woven in at head and foot. V.b: the yarn it is sewn over with; V.a: a hair
    m = make(LK + 'M_SetWool', unreal.Material, unreal.MaterialFactoryNew()); put(m, two_sided=True, shading_model=unreal.MaterialShadingModel.MSM_CLOTH); n = Net(m); uv = n.a('TextureCoordinate'); uw = n.hlsl('return UV*4.;', {'UV': (uv, '')}, F2); c = n.tex('Colour', S.SAMPLERTYPE_COLOR, X['wool'][0], uw); nn = n.tex('Normal', S.SAMPLERTYPE_NORMAL, X['wool'][1], uw); uw2 = n.hlsl('return UV.yx*.83+.31;', {'UV': (uv, '')}, F2); c2 = n.tex('Colour2', S.SAMPLERTYPE_COLOR, X['wool'][0], uw2); v = n.a('VertexColor')
    com = {'C': (c, 'RGB'), 'B': (c2, 'RGB'), 'V': (v, ''), 'VA': (v, 'A'), 'UV': (uv, ''), 'Tint': (n.col('Tint', (1.0, .97, .90)), ''), 'Band': (n.col('Band', (.20, .22, .34)), ''), 'Yarn': (n.col('Yarn', (.42, .37, .28)), '')}
    PRE = 'float k=dot(B,float3(.33,.33,.33))/.19; float3 c=C*Tint*lerp(1.,clamp(k,.6,1.5),.8)*lerp(.90,1.12,V.g); float e=min(UV.y,1.96-UV.y); float w=.0016*sin(UV.x*900.)+.004*(k-1.); float b=smoothstep(.150,.153,e+w)*smoothstep(.215,.212,e+w)+smoothstep(.235,.238,e+w)*smoothstep(.252,.249,e+w); c=lerp(c,c*Band,saturate(b)*(1.-V.b)); c=lerp(c,Yarn*lerp(.75,1.2,frac(UV.x*37.+UV.y*41.)),step(.75,V.b)); c*=1.+.5*VA; '
    n.end(n.hlsl(PRE + 'return c;', com), P.MP_BASE_COLOR); n.end(n.hlsl(PRE + 'return c*Fuzz+float3(.012,.012,.011);', dict(com, Fuzz=(n.num('Fuzz', 1.5), ''))), P.MP_SUBSURFACE_COLOR); n.end(n.num('Cloth', .75), P.MP_CUSTOM_DATA0); n.end(n.num('Rough', .94), P.MP_ROUGHNESS); n.end(n.num('Shine', .12), P.MP_SPECULAR); n.end(n.hlsl('return normalize(float3(M.xy*Deep*(1.-.8*max(step(.4,V.b),VA)),M.z));', {'M': (nn, 'RGB'), 'V': (v, ''), 'VA': (v, 'A'), 'Deep': (n.num('Deep', 1.0), '')}), P.MP_NORMAL)
    for u in ('NANITE', 'INSTANCED_STATIC_MESHES'): MEL.set_material_usage(m, getattr(unreal.MaterialUsage, 'MATUSAGE_' + u))
    E.save_asset(m.get_path_name(), False); inst('wool', m)
    # the groundsheet: how rough it is stands in the picture's own fourth channel: dry .9, wet at the flap
    m = make(LK + 'M_SetFloor', unreal.Material, unreal.MaterialFactoryNew()); put(m, two_sided=False); n = Net(m); uv = n.a('TextureCoordinate'); c = n.tex('Colour', S.SAMPLERTYPE_COLOR, X['floor'][0], uv); nn = n.tex('Normal', S.SAMPLERTYPE_NORMAL, X['floor'][1], uv); n.end(n.hlsl('return C*Tint;', {'C': (c, 'RGB'), 'Tint': (n.col('Tint', (1.15, 1.12, 1.05)), '')}), P.MP_BASE_COLOR); n.end(n.hlsl('return clamp(A,.2,1.);', {'A': (c, 'A')}, F1), P.MP_ROUGHNESS); n.end(n.hlsl('return lerp(.45,.14,smoothstep(.45,.8,A));', {'A': (c, 'A')}, F1), P.MP_SPECULAR); n.end(n.hlsl('return normalize(float3(M.xy*Deep,M.z));', {'M': (nn, 'RGB'), 'Deep': (n.num('Deep', 1.2), '')}), P.MP_NORMAL)
    MEL.set_material_usage(m, unreal.MaterialUsage.MATUSAGE_NANITE); E.save_asset(m.get_path_name(), False); inst('groundsheet', m)
    # the dust on the crate, with the clean ring in it where the clock stands: only the grains of it, so the wood shows between them
    m = make(LK + 'M_SetDust', unreal.Material, unreal.MaterialFactoryNew()); put(m, two_sided=False, blend_mode=unreal.BlendMode.BLEND_MASKED, opacity_mask_clip_value=.5); n = Net(m); uv = n.a('TextureCoordinate'); c = n.tex('Colour', S.SAMPLERTYPE_COLOR, E.load_asset('/Game/Moments/Set/scene/Textures/set-109_png'), uv); n.end(n.hlsl('return C*float3(.62,.56,.46);', {'C': (c, 'RGB')}), P.MP_BASE_COLOR); n.end(n.num('Rough', .95), P.MP_ROUGHNESS); n.end(n.num('Shine', .1), P.MP_SPECULAR); n.end(n.hlsl('return A*Much-frac(sin(dot(floor(UV*700.),float2(12.9898,78.233)))*43758.5)*.55+.32;', {'A': (c, 'A'), 'UV': (uv, ''), 'Much': (n.num('Much', 1.15), '')}, F1), P.MP_OPACITY_MASK); MEL.set_material_usage(m, unreal.MaterialUsage.MATUSAGE_NANITE); E.save_asset(m.get_path_name(), False); inst('dust', m)
    cv, th = E.load_asset(LK + 'M_SetCanvas'), E.load_asset(LK + 'M_SetThing'); tx = {'Colour': X['canvas2'][0], 'Normal': X['canvas2'][1]}; tn = {'Tint': (.90, .98, 1.10)}; inst('owncanvas', cv, tx, tn, dict(Through=1.7)); inst('owncanvas_wind', cv, tx, tn, dict(Through=1.7, Blow=1.5))
    arm = E.load_asset(TX + 'worn_planks_arm_jpg'); dry = dict(Tile=1.0, WetK=0.0, Muddy=-.45, Shift=0.0); wd = {'Colour': X['wood'][0], 'Normal': X['wood'][1], 'Parts': arm}
    for k, a1, a2, num in (('deal', (1.05, .97, .86), (1.25, 1.12, .95), dict(Sat=.85, RoughK=1.2, Shine=.22)), ('ash', (1.0, .90, .74), (1.2, 1.05, .85), dict(Sat=.85, RoughK=1.05, Shine=.28)), ('boxwood', (1.9, 1.65, 1.2), (1.9, 1.65, 1.2), dict(Sat=1.0, RoughK=.62, Shine=.45, Muddy=-1.5)), ('ebony', (.13, .095, .07), (.13, .095, .07), dict(Sat=1.0, RoughK=.55, Shine=.5, Muddy=-1.5))): inst(k, th, wd, {'Tint': a1, 'Tint2': a2}, {**dry, **num})
    inst('trodden', th, {'Colour': X['straw'][0], 'Normal': X['straw'][1], 'Parts': bring('withered_grass_arm')}, {'Tint': (.55, .43, .27), 'Tint2': (1.45, 1.18, .74)}, {**dry, 'Sat': 1.0, 'RoughK': 1.0, 'Shine': .30, 'Muddy': -.30})
    w3 = 'poly_wool_herringbone'; inst('rope', th, {'Colour': E.load_asset(TX + w3 + '_diff_jpg'), 'Normal': E.load_asset(TX + w3 + '_nor_jpg'), 'Parts': E.load_asset(TX + w3 + '_arm_jpg')}, {'Tint': (.95, .78, .52), 'Tint2': (1.05, .88, .60)}, {**dry, 'Tile': 1.0, 'Sat': .9, 'RoughK': 1.4, 'Shine': .1, 'Deep': 2.0})
    le = 'fabric_leather_02'; lt = {s_: (E.load_asset(TX + le + p) if E.does_asset_exist(TX + le + p) else bring(le + p[:-4])) for s_, p in (('Colour', '_diff_jpg'), ('Normal', '_nor_jpg'), ('Parts', '_arm_jpg'))}; inst('strap', th, lt, {'Tint': (.34, .255, .18), 'Tint2': (.60, .47, .34)}, {**dry, 'Tile': 5.0, 'Sat': .45, 'RoughK': 1.0, 'Shine': .4}); inst('bootleather', th, lt, {'Tint': (.27, .20, .145), 'Tint2': (.52, .41, .30)}, {**dry, 'Tile': 4.0, 'Sat': .45, 'RoughK': 1.05, 'Shine': .4, 'Muddy': -.05}); inst('bootsole', th, lt, {'Tint': (.16, .115, .08), 'Tint2': (.25, .2, .15)}, {**dry, 'Tile': 3.0, 'Sat': .5, 'RoughK': 1.3, 'Shine': .3, 'Muddy': .25}); log('surfaces of the tent')
WHAT = dict(ownboot=('bootleather', 'bootsole', 'rope', 'iron'), owntent=('owncanvas', 'owncanvas_wind'), ownframe=('ash', 'rope', 'strap', 'iron', 'sheet'), owncrates=('deal', 'iron', 'rope'), ownfloor=('groundsheet',), ownstraw=('trodden',), ownblanket=('wool',), chessboard=('boxwood', 'ebony', 'ash'), man19=('boxwood',), man24=('boxwood',), man26=('boxwood',), man32=('boxwood',))
if 'in' in do:
    for f in sorted(glob.glob(W + 'own3/*.glb')):
        k = os.path.basename(f)[:-4]
        if [d for d in do if d.startswith('only=')] and 'only=' + k not in do: continue
        dst = LK + ('Tents/' if k in ('owntent', 'ownfloor', 'ownblanket') else 'Tent/') + k; t = unreal.AssetImportTask(); put(t, filename=f, destination_path=dst, destination_name=k, automated=True, save=False, replace_existing=True); T.import_asset_tasks([t])
        for q in E.list_assets(dst, True):
            s = E.load_asset(q)
            if not isinstance(s, unreal.StaticMesh): continue
            N = s.get_editor_property('nanite_settings'); put(N, enabled=True, fallback_target=unreal.NaniteFallbackTarget.PERCENT_TRIANGLES, fallback_percent_triangles=.12, shape_preservation=unreal.NaniteShapePreservation.PRESERVE_AREA if k in ('ownstraw', 'ownblanket') else unreal.NaniteShapePreservation.NONE); s.set_editor_property('nanite_settings', N); names = [str(x.material_slot_name) for x in s.static_materials]; ms = WHAT[k]
            for i, nm in enumerate(names): j = int(nm[-1]) if nm[-1].isdigit() and len(names) > 1 else i; s.set_material(i, E.load_asset(LK + 'MI_' + ms[min(j, len(ms) - 1)]))
            E.save_asset(q, False); b = s.get_bounding_box(); log(k, names, s.get_num_triangles(0), 'x %.0f %.0f y %.0f %.0f z %.0f %.0f' % (b.min.x, b.max.x, b.min.y, b.max.y, b.min.z, b.max.z))
    q = [x for x in E.list_assets(LK + 'Tents/ownblanket', True) if isinstance(E.load_asset(x), unreal.StaticMesh)]
    if q and os.path.exists(W + 'own3/ownblanket.glb'):   # the one the game itself puts there when he is up
        old = '/Game/Props/blanketup/blanketup'; b0 = E.load_asset(old).get_bounding_box(); E.delete_asset(old); s = E.duplicate_asset(q[0], old); E.save_asset(old, False); b1 = s.get_bounding_box(); log('blanketup', *['%.0f' % v for b in (b0, b1) for v in (b.min.x, b.max.x, b.min.y, b.max.y, b.min.z, b.max.z)])
if 'on' in do:
    levels = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem); actors = unreal.get_editor_subsystem(unreal.EditorActorSubsystem); levels.load_level('/Game/Maps/Set'); M = {}
    for d in ('Tents', 'Tent'):
        for q in E.list_assets(LK + d, True): s = E.load_asset(q); isinstance(s, unreal.StaticMesh) and M.__setitem__(q.split('/')[5], s)
    HOME = unreal.Vector(0, 6400, 25); FLAT = unreal.Rotator(0, 0, 0)
    def swap(a, s, wpo=False, home=False, mat=None):
        c = a.static_mesh_component; c.set_static_mesh(s); put(c, override_materials=[], evaluate_world_position_offset=wpo); mat and c.set_material(0, mat)
        if home: a.set_actor_location_and_rotation(HOME, FLAT, False, False)
    men = 0; got = []
    for a in actors.get_all_level_actors():
        L = a.get_actor_label()
        if a.actor_has_tag('ownstraw') or L in ('std_1387', 'std_1388', 'std_1389', 'std_1391', 'std_1392') or (L.startswith('boot_') and 1379 <= int(L[5:]) <= 1385): actors.destroy_actor(a); got.append('-' + L); continue
        if L == 'canvas_1035': swap(a, M['owntent'], True); got.append(L)
        elif L == 'std_1365': swap(a, M['ownframe'], home=True); got.append(L)
        elif L == 'std_1367': swap(a, M['owncrates'], home=True); got.append(L)
        elif a.actor_has_tag('ownfloor'): swap(a, M['ownfloor']); got.append('ownfloor')
        elif L == 'blanket_1370' and 'ownblanket' in M: swap(a, M['ownblanket'], home=True); got.append(L)
        elif L == 'boot_1378': swap(a, M['ownboot']); got.append(L)
        elif L == 'std_1371': a.static_mesh_component.set_material(0, E.load_asset(LK + 'MI_dust')); got.append(L)
        elif L == 'std_1390': swap(a, M['chessboard']); a.set_actor_location(unreal.Vector(-98, 6395, 68.55), False, False); got.append(L)
        elif L == 'red_1406' or (L.startswith('std_') and 1393 <= int(L[4:]) <= 1405):
            c = a.static_mesh_component; h = round(a.get_actor_bounds(False)[1].z, 1); mt = c.get_material(0); k = 'man19' if h < 2.1 else 'man24' if h < 2.5 else 'man26' if h < 2.9 else 'man32'
            if c.static_mesh.get_name().startswith('man'): continue
            f = MEL.get_material_instance_vector_parameter_value(mt, 'BaseColorFactor'); swap(a, M[k], mat=mt if L == 'red_1406' else E.load_asset(LK + ('MI_boxwood' if f.r > .3 else 'MI_ebony'))); men += 1
    a = actors.spawn_actor_from_class(unreal.StaticMeshActor, unreal.Vector(0, 6400, 25.5)); a.set_actor_label('ownstraw'); a.tags = [unreal.Name('541'), unreal.Name('ownstraw')]; a.static_mesh_component.set_static_mesh(M['ownstraw']); a.static_mesh_component.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION); levels.save_current_level(); log('tent laid', men, 'men', got)
