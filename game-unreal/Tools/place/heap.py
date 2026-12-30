# heap.py [mats] [things] [Set] [Works] [cave] : the fallen wall (rubble.py) into the private copy: its surfaces, its pieces, the heap in the hole of the works in Set and in Works, and the cave-in of the factory. Every solid thing of things.py is brought in again too, now with its skin outside
import unreal, sys, os, glob, json; sys.argv, do = ['place.py', 'none'], sys.argv[1:] or ['mats', 'things', 'Set', 'Works', 'cave']
exec(open(os.path.join(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()), 'Tools/place/place.py')).read().split("if 'mats' in do:")[0].replace("do = sys.argv[1:] or", "_ = sys.argv[1:] or")); J = json.load(open(W + 'heaps.json'))
if 'dry' in do:   # his blanket and his mattress were never out in the rain
    src = open(os.path.join(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()), 'Tools/place/place.py')).read(); a_ = src.index("    m = make(LK + 'M_SetThing'"); b_ = src.index("    # NAME: surface, tint"); import textwrap; exec(textwrap.dedent(src[a_:b_]))
    for k, tint, num in (('blanket', (.52, .46, .37), dict(WetK=0, RoughK=1.25, Shine=.05)), ('tick', None, dict(WetK=0))):
        q = LK + 'MI_' + k; mi = E.load_asset(q); tint and [MEL.set_material_instance_vector_parameter_value(mi, t_, unreal.LinearColor(*tint, 1)) for t_ in ('Tint', 'Tint2')]; [MEL.set_material_instance_scalar_parameter_value(mi, a_, b_) for a_, b_ in num.items()]; MEL.update_material_instance(mi); E.save_asset(q, False)
    log('dry again')
if 'mats' in do:
    m = make(LK + 'M_SetRubble', unreal.Material, unreal.MaterialFactoryNew()); put(m, two_sided=False); n = Net(m); uv = n.a('TextureCoordinate'); t = lambda k, s: n.tex(k, s, E.load_asset(TX + 'factory_brick_' + {'Colour': 'diff', 'Normal': 'nor', 'Parts': 'arm'}[k] + '_jpg'), uv); c = t('Colour', S.SAMPLERTYPE_COLOR); nn = t('Normal', S.SAMPLERTYPE_NORMAL); a = t('Parts', S.SAMPLERTYPE_LINEAR_COLOR); w = n.a('WorldPosition'); gx = n.hlsl('float3 a=abs(Parameters.TangentToWorld[2]); return (a.z>.62?P.xy+P.z*float2(.13,.21):a.x>a.y?P.yz+P.x*float2(.13,.21):P.xz+P.y*float2(.13,.21))/800.;', {'P': (w, '')}, F2); gd = n.hlsl('return (P.xy+P.z*float2(.61,.47))/70.;', {'P': (w, '')}, F2)
    mc = n.tex('Mud', S.SAMPLERTYPE_COLOR, E.load_asset(LK + 'mud_c'), gx); mp = n.tex('MudParts', S.SAMPLERTYPE_LINEAR_COLOR, E.load_asset(LK + 'mud_p'), gx); g2 = n.tex('Grain', S.SAMPLERTYPE_LINEAR_COLOR, E.load_asset(LK + 'mud_p'), gd); v = n.a('VertexColor'); vn = n.a('VertexNormalWS'); r = n.a('PerInstanceRandom')
    com = dict(N=(vn, ''), V=(v, ''), Q=(mp, 'RGB'), Gr=(g2, 'RGB'), Muddy=(n.num('Muddy', .22), ''), Dusty=(n.num('Dusty', .35), ''), Rnd=(r, ''))
    PRE = 'float up=saturate(N.z*.7+.3); float k=frac(Rnd*7.7+V.g); float lime=smoothstep(.25,.75,V.b+(Gr.r-.5)*.6); float dust=saturate(Dusty*up*(.5+Gr.r)); float mud=smoothstep(.35,.62,saturate((Muddy*(.4+.9*frac(Rnd*3.1))+V.r*.45+up*.22-.35)+(Q.r-.45)*2.2));'   # k: every brick was fired a little differently. lime: the mortar still on it
    n.end(n.hlsl(PRE + 'float3 c=C*lerp(TintA,TintB,k)*lerp(.72,1.12,frac(k*5.3)); float g=dot(c,float3(.3,.59,.11)); c=lerp(g.xxx,c,Sat); float3 l=Lime*(.62+.7*Gr.r); c=lerp(c,l,lime); c=lerp(c,Lime*.8,dust); c*=lerp(1.,Wet,up*.8); return lerp(c,M*float3(.98,.96,.95),mud*.85);', dict(com, C=(c, 'RGB'), M=(mc, 'RGB'), TintA=(n.col('TintA', (.62, .47, .40)), ''), TintB=(n.col('TintB', (.86, .62, .48)), ''), Lime=(n.col('Lime', (.205, .190, .165)), ''), Sat=(n.num('Sat', .92), ''), Wet=(n.num('Wet', .72), ''))), P.MP_BASE_COLOR)
    n.end(n.hlsl(PRE + 'float q=lerp(saturate(A.g*1.02),.93,saturate(lime+dust)); q=lerp(q,q*.72,up*(1.-Wet)*2.); return lerp(q,.5,mud);', dict(com, A=(a, 'RGB'), Wet=(n.num('Wet2', .72), '')), F1), P.MP_ROUGHNESS); n.end(n.hlsl('return A.r;', {'A': (a, 'RGB')}, F1), P.MP_AMBIENT_OCCLUSION); n.end(n.num('Shine', .3), P.MP_SPECULAR); n.end(n.hlsl('return normalize(float3(M.xy*1.1,M.z));', {'M': (nn, 'RGB')}), P.MP_NORMAL)
    for u in ('NANITE', 'INSTANCED_STATIC_MESHES'): MEL.set_material_usage(m, getattr(unreal.MaterialUsage, 'MATUSAGE_' + u))
    E.save_asset(m.get_path_name(), False)
    for k, num in dict(rubble=dict(Muddy=.22, Dusty=.30), rubble_in=dict(Muddy=.04, Dusty=.55, Wet=.95, Wet2=.95)).items():
        q = LK + 'MI_' + k; mi = make(q, unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew()); MEL.set_material_instance_parent(mi, m); [MEL.set_material_instance_scalar_parameter_value(mi, a_, b_) for a_, b_ in num.items()]; MEL.update_material_instance(mi); E.save_asset(q, False)
    th = E.load_asset(LK + 'M_SetThing')   # what lies between the bricks: their own dust and grit, trodden wet outside and dry within
    for k, t1, t2, num in (('grit', (.62, .56, .50), (.74, .66, .58), dict(Tile=1.0, Muddy=.30, Sat=.55, Shift=0, Deep=1.5)), ('grit_in', (.98, .90, .80), (1.10, 1.0, .88), dict(Tile=2.2, Muddy=.0, Sat=.35, Shift=0, Deep=.7, WetK=0))):
        q = LK + 'MI_' + k; mi = make(q, unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew()); MEL.set_material_instance_parent(mi, th); [MEL.set_material_instance_texture_parameter_value(mi, s_, E.load_asset(TX + 'brown_mud_03' + p_) if E.does_asset_exist(TX + 'brown_mud_03' + p_) else bring('brown_mud_03' + p_[:-4])) for s_, p_ in (('Colour', '_diff_jpg'), ('Normal', '_nor_jpg'), ('Parts', '_arm_jpg'))]
        MEL.set_material_instance_vector_parameter_value(mi, 'Tint', unreal.LinearColor(*t1, 1)); MEL.set_material_instance_vector_parameter_value(mi, 'Tint2', unreal.LinearColor(*t2, 1)); [MEL.set_material_instance_scalar_parameter_value(mi, a_, b_) for a_, b_ in num.items()]; MEL.update_material_instance(mi); E.save_asset(q, False)
    log('surfaces of the fallen wall')
look = lambda k, inn=False: E.load_asset(LK + 'MI_' + ('rubble' + '_in' * inn if k[:5] in ('brick', 'crumb') else 'grit' + '_in' * (inn or k != 'mound0') if k[:5] == 'mound' else 'iron'))
def bringin(f, mat, dest=None):
    k = os.path.basename(f)[:-4]; d = dest or LK + 'Things/' + k; t = unreal.AssetImportTask(); old = {}
    for q in E.list_assets(d, True):
        s = E.load_asset(q)
        if isinstance(s, unreal.StaticMesh): old[q] = [s.get_material(i) for i in range(len(s.static_materials))]
    put(t, filename=f, destination_path=d, destination_name=k, automated=True, save=False, replace_existing=True); T.import_asset_tasks([t]); got = None
    for q in E.list_assets(d, True):
        s = E.load_asset(q)
        if not isinstance(s, unreal.StaticMesh): continue
        N = s.get_editor_property('nanite_settings'); put(N, enabled=True, fallback_target=unreal.NaniteFallbackTarget.PERCENT_TRIANGLES, fallback_percent_triangles=.12, preserve_area=k.startswith(('tuft', 'wire', 'picket', 'crumb', 'rod', 'frame'))); s.set_editor_property('nanite_settings', N); had = old.get(q); [s.set_material(i, mat if mat else had[min(i, len(had) - 1)]) for i in range(len(s.static_materials))]; E.save_asset(q, False); got = s
    return got
if 'things' in do:
    A = [f for f in sorted(glob.glob(W + 'out1/*.glb')) if not os.path.basename(f).startswith('brick')]; [bringin(f, None) for f in A]; B = sorted(glob.glob(W + 'rubble/*.glb')); [bringin(f, look(os.path.basename(f)[:-4])) for f in B]; A2 = sorted(glob.glob(W + 'out2/*.glb')); [bringin(f, None, LK + 'Tents/' + os.path.basename(f)[:-4]) for f in A2]; log('turned the right way out', len(A), len(A2), 'and new', len(B))
levels = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem); actors = unreal.get_editor_subsystem(unreal.EditorActorSubsystem); sub = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem); lib = unreal.SubobjectDataBlueprintFunctionLibrary
def laid(D, tag, inn=False):
    M = {}; tot = 0
    for q in E.list_assets(LK + 'Things', True): s = E.load_asset(q); isinstance(s, unreal.StaticMesh) and M.__setitem__(q.split('/')[5], s)
    for k, L in D.items():
        if k not in M: log('nothing called', k); continue
        a = actors.spawn_actor_from_class(unreal.Actor, unreal.Vector()); a.set_actor_label('lying_' + k); a.tags = [unreal.Name(x) for x in ('541', 'lying', tag)]; root = sub.k2_gather_subobject_data_for_instance(a)[0]; h, why = sub.add_new_subobject(unreal.AddNewSubobjectParams(parent_handle=root, new_class=unreal.InstancedStaticMeshComponent, blueprint_context=None)); c = lib.get_object(lib.get_data(h)) if hasattr(lib, 'get_data') else lib.get_object(sub.k2_find_subobject_data_from_handle(h)); c.set_static_mesh(M[k]); put(c, mobility=unreal.ComponentMobility.STATIC, cast_shadow=k[:5] != 'crumb'); c.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION)
        if inn: [c.set_material(i, look(k, True)) for i in range(c.get_num_materials())]
        c.add_instances([unreal.Transform(location=unreal.Vector(*v[:3]), rotation=unreal.Quat(*v[3:7]).rotator(), scale=unreal.Vector(*v[7:10])) for v in L], False, True); tot += c.get_instance_count()
    return tot
if 'Set' in do:
    levels.load_level('/Game/Maps/Set'); gone = 0
    for a in actors.get_all_level_actors():
        if a.actor_has_tag('heap') or a.get_actor_label().startswith('lying_brick'): actors.destroy_actor(a); gone += 1
    t = laid(J['Set'], 'heap'); levels.save_current_level(); log('Set: heap laid', t, 'old kinds out', gone)
if 'Works' in do:
    levels.load_level('/Game/Maps/Works'); gone = 0
    for a in actors.get_all_level_actors():
        n = [str(c.static_mesh.get_name()) for c in a.get_components_by_class(unreal.StaticMeshComponent) if c.static_mesh]   # (by their shapes: room.py has given them other surfaces)
        if a.actor_has_tag('heap') or any(x in [f'works_mesh{i}' for i in range(18, 27)] for x in n): actors.destroy_actor(a); gone += 1
    t = laid(J['Works'], 'heap', True); levels.save_current_level(); log('Works: heap laid', t, 'old rocks out', gone)
if 'cave' in do:   # the game puts /Game/Props/cave/cave at nought and lets it fall, so its points are the room's own; slots: bricks, grit, iron, timber
    D = '/Game/Props/cave'; say = lambda s: (s.get_num_triangles(0), [str(m.material_slot_name) for m in s.static_materials], [round(x) for v in (s.get_bounding_box().min, s.get_bounding_box().max) for x in (v.x, v.y, v.z)], str(s.get_editor_property('body_setup').get_editor_property('collision_trace_flag')) if s.get_editor_property('body_setup') else None); s = E.load_asset(D + '/cave'); log('cave before', *say(s))
    t = unreal.AssetImportTask(); put(t, filename=W + 'rubble/cave/cave.glb', destination_path=LK + 'Things/cavein', destination_name='cavein', automated=True, save=False, replace_existing=True); T.import_asset_tasks([t]); s = next(x for x in (E.load_asset(q) for q in E.list_assets(LK + 'Things/cavein', True)) if isinstance(x, unreal.StaticMesh)); N = s.get_editor_property('nanite_settings'); put(N, enabled=True, fallback_target=unreal.NaniteFallbackTarget.PERCENT_TRIANGLES, fallback_percent_triangles=.03, keep_percent_triangles=.6); s.set_editor_property('nanite_settings', N); names = [str(x.material_slot_name) for x in s.static_materials]; ms = ('MI_rubble_in', 'MI_grit_in', 'MI_iron', 'MI_beam')
    for i, nm in enumerate(names): s.set_material(i, E.load_asset(LK + ms[int(nm[-1]) if nm[-1].isdigit() else i]))
    q = s.get_path_name().split('.')[0]; E.save_asset(q, False); log('cave now', *say(s), q)
    E.delete_asset(D + '/cave'); d = E.duplicate_asset(q, D + '/cave'); log('cave in its place', d and d.get_path_name(), E.save_asset(D + '/cave', False), d and [str(m.material_interface.get_name()) for m in d.static_materials])
if 'cavelook' in do:   # only for a picture: the cave-in standing where it falls to, in a copy of the map that goes nowhere
    levels.load_level('/Game/Maps/Works'); a = actors.spawn_actor_from_object(E.load_asset('/Game/Props/cave/cave'), unreal.Vector()); a.set_actor_label('cavelook'); levels.save_current_level(); log('cave stands for a picture')
