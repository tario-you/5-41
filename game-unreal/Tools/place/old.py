# old.py [mats] [far] : the things that stay from the first game get the same weather as the new ones (one surface for all, in place of the general one that costs more), and smoke stands far off
import unreal, sys, os, json
src = open(os.path.join(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()), 'Tools/place/place.py')).read(); keep, sys.argv = sys.argv, ['x', 'none']; exec(src[:src.index("if 'mats' in do")]); sys.argv = keep; do = sys.argv[1:] or ['mats', 'far']; levels = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem); actors = unreal.get_editor_subsystem(unreal.EditorActorSubsystem); levels.load_level('/Game/Maps/Set'); A = actors.get_all_level_actors()
# by number: how muddy, how much of its colour is left, how dark, how rough
HOW = {8: (.30, .5, 3.2), 9: (.1, .55, 6.0), 20: None, 21: None, 24: (.42, .5, .7), 25: (.30, .62, .85), 26: (.34, .45, .62), 27: (.38, .55, .62), 28: (.38, .55, .62), 29: (.38, .55, .62), 43: (.03, .75, 1.05), 44: (.0, .6, .95), 45: (.05, .6, .9), 46: (.02, .55, .85), 50: (.36, .5, .7), 51: (.36, .5, .7), 52: (.34, .4, .6), 53: (.4, .5, .6), 54: (.4, .5, .7), 119: (.05, .45, .8), 86: (.10, .45, .7), 87: (.0, .4, .7)}
if 'mats' in do:
    th = E.load_asset(LK + 'M_SetThing'); D = {}; k = 0
    def new(m):
        n = m.get_name()
        if n.startswith('MI_set_') and '/Old/' in m.get_path_name(): m = E.load_asset('/Game/Moments/Set/scene/Materials/' + n[3:]); n = n[3:]   # mine already: from the first one again
        if not m: return None
        if n in D: return D[n]
        D[n] = None
        if not n.startswith('set_') or not isinstance(m, unreal.MaterialInstanceConstant): return None
        g = lambda t: MEL.get_material_instance_texture_parameter_value(m, t); b = g('BaseColorTexture'); num = int(n[4:]) if n[4:].isdigit() else 0; how = HOW.get(num, (.22, .6, .75))
        if not b or 'T_White' in b.get_name() or how is None or 'M_GLTF' not in m.get_editor_property('parent').get_name(): return None
        q = LK + 'Old/MI_' + n; mi = make(q, unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew()); MEL.set_material_instance_parent(mi, th); MEL.set_material_instance_texture_parameter_value(mi, 'Colour', b); nn, rr = g('NormalTexture'), g('MetallicRoughnessTexture'); nn and MEL.set_material_instance_texture_parameter_value(mi, 'Normal', nn if 'Generic' not in nn.get_name() else E.load_asset('/Engine/EngineMaterials/DefaultNormal')); rr and 'T_White' not in rr.get_name() and MEL.set_material_instance_texture_parameter_value(mi, 'Parts', rr)
        f = MEL.get_material_instance_vector_parameter_value(m, 'BaseColorFactor'); o = MEL.get_material_instance_vector_parameter_value(m, 'BaseColorTexture_OffsetScale'); MEL.set_material_instance_vector_parameter_value(mi, 'OS', o); [MEL.set_material_instance_vector_parameter_value(mi, t, unreal.LinearColor(f.r * how[2], f.g * how[2], f.b * how[2], 1)) for t in ('Tint', 'Tint2')]
        for a, v in dict(Shift=0, VertexK=0, Muddy=how[0], Sat=how[1], MetalK=MEL.get_material_instance_scalar_parameter_value(m, 'MetallicFactor'), MetalByMap=1.0, Tile=1.0, Shine=.35).items(): MEL.set_material_instance_scalar_parameter_value(mi, a, v)
        MEL.update_material_instance(mi); E.save_asset(q, False); D[n] = mi; return mi
    for a in A:
        if not a.get_actor_label().startswith('std'): continue
        for c in a.get_components_by_class(unreal.StaticMeshComponent):
            for i, m in enumerate(c.get_materials()):
                x = m and new(m)
                if x: c.set_material(i, x); k += 1
    log('old surfaces', sum(v is not None for v in D.values()), 'of', len(D), 'on', k, 'things; left as they were:', ' '.join(n for n, v in D.items() if v is None))
if 'far' in do:
    n0 = 'smoke_n'; t = unreal.AssetImportTask(); put(t, filename=W + 'canvas/smoke_n.png', destination_path=LK[:-1], destination_name=n0, automated=True, save=False, replace_existing=True); T.import_asset_tasks([t]); g = E.load_asset(LK + n0); put(g, srgb=False, compression_settings=unreal.TextureCompressionSettings.TC_MASKS); E.save_asset(LK + n0, False)
    m = make(LK + 'M_SetSmoke', unreal.Material, unreal.MaterialFactoryNew()); put(m, two_sided=True, blend_mode=unreal.BlendMode.BLEND_TRANSLUCENT, shading_model=unreal.MaterialShadingModel.MSM_UNLIT); n = Net(m); uv = n.a('TextureCoordinate'); tm = n.a('Time'); sd = n.num('Seed', 0); a_ = n.hlsl('return float2(UV.x*.55+Seed*.37+T*.0016, UV.y*1.1+Seed*.61+T*.0060);', {'UV': (uv, ''), 'T': (tm, ''), 'Seed': (sd, '')}, F2); b_ = n.hlsl('return float2(UV.x*1.7-Seed*.23+T*.0030, UV.y*3.1+Seed*.17+T*.0150);', {'UV': (uv, ''), 'T': (tm, ''), 'Seed': (sd, '')}, F2); q1 = n.tex('Big', S.SAMPLERTYPE_MASKS, g, a_); q2 = n.tex('Small', S.SAMPLERTYPE_MASKS, g, b_)
    # it rises, leans with the wind, spreads, and tears at its edges
    PRE = 'float h=1.-UV.y; float x=UV.x-.18-Lean*pow(h,1.35); float w=.022+.17*pow(h,.8); float n=A.b*.55+A.g*.30+B.g*.15; float body=1.-abs(x+(A.b-.5)*.10*h)/w; float d=saturate((body+n*1.1-.62)*1.9); d*=saturate(h*30.)*saturate((1.-h)*2.4)*lerp(1.,.45,h); '
    com = {'UV': (uv, ''), 'A': (q1, 'RGB'), 'B': (q2, 'RGB'), 'Lean': (n.num('Lean', .55), '')}; n.end(n.hlsl(PRE + 'return Col*lerp(.55,1.35,saturate(A.g*.6+B.g*.5-.2+x/w*.25))*lerp(.8,1.6,h);', dict(com, Col=(n.col('Col', (.17, .175, .19)), ''))), P.MP_EMISSIVE_COLOR); n.end(n.hlsl(PRE + 'return d*Much;', dict(com, Much=(n.num('Much', .8), '')), F1), P.MP_OPACITY); E.save_asset(m.get_path_name(), False)
    for a in A:
        if a.actor_has_tag('farsmoke'): actors.destroy_actor(a)
    for i, (x, z, w, h, much, col) in enumerate(((-150, -330, 190, 120, .80, (.13, .135, .15)), (120, -380, 230, 150, .7, (.16, .165, .18)), (8.2, -124, 26, 24, .55, (.12, .12, .13)), (-34, -260, 120, 70, .6, (.18, .185, .2)))):
        q = LK + f'MI_smoke{i}'; mi = make(q, unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew()); MEL.set_material_instance_parent(mi, m); [MEL.set_material_instance_scalar_parameter_value(mi, a, v) for a, v in (('Seed', i * 1.7), ('Much', much), ('Lean', .5 + .1 * (i % 2)))]; MEL.set_material_instance_vector_parameter_value(mi, 'Col', unreal.LinearColor(*col, 1)); MEL.update_material_instance(mi); E.save_asset(q, False)
        y0 = 12.5 if i == 2 else -1; a = actors.spawn_actor_from_class(unreal.StaticMeshActor, unreal.Vector((x + w * .32) * 100, z * 100, (y0 + h / 2) * 100)); a.set_actor_label(f'farsmoke{i}'); a.tags = [unreal.Name('541'), unreal.Name('farsmoke')]; a.set_actor_rotation(unreal.Rotator(roll=90, pitch=0, yaw=180), False); a.set_actor_scale3d(unreal.Vector(w, h, 1)); c = a.static_mesh_component; put(c, mobility=unreal.ComponentMobility.MOVABLE, static_mesh=E.load_asset('/Engine/BasicShapes/Plane'), cast_shadow=False, affect_dynamic_indirect_lighting=False, visible_in_ray_tracing=False); c.set_material(0, mi); c.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION)
        up, rt = a.get_actor_forward_vector(), a.get_actor_right_vector(); log('smoke', i, 'width runs', [round(v, 2) for v in up.to_tuple()], 'v runs', [round(v, 2) for v in rt.to_tuple()], 'faces', [round(v, 2) for v in a.get_actor_up_vector().to_tuple()])
levels.save_current_level()
