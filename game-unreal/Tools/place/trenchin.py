# trenchin.py [mats] [in] [on] : trench.py's things into map Set, the new trench timber (camp.py) with them; the bridge's planks and beams out for good, the parapet closed where it was. May be run again: it takes away what it laid before
import unreal, sys, os, glob, json
src = open(os.path.join(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()), 'Tools/place/campin.py')).read(); do_ = sys.argv[1:] or ['mats', 'in', 'on']; sys.argv = ['campin.py', 'none']; exec(src[:src.index("if 'mats' in do:")]); do = do_; CP = LK + 'Camp/'
if 'mats' in do:
    th = E.load_asset(LK + 'M_SetThing'); wd = {'Colour': E.load_asset(LK + 'Tent/wood_c'), 'Normal': E.load_asset(LK + 'Tent/wood_n'), 'Parts': E.load_asset(TX + 'worn_planks_arm_jpg')}; w3 = 'poly_wool_herringbone'; wl = {'Colour': E.load_asset(TX + w3 + '_diff_jpg'), 'Normal': E.load_asset(TX + w3 + '_nor_jpg'), 'Parts': E.load_asset(TX + w3 + '_arm_jpg')}
    inst('MI_trenchbox', th, wd, {'Tint': (.86, .70, .48), 'Tint2': (1.0, .86, .62)}, dict(Tile=1.0, Shift=0.0, WetK=.35, Muddy=.02, Sat=.85, RoughK=1.05, Shine=.3, Deep=1.0)); inst('MI_trenchblanket', th, wl, {'Tint': (.30, .275, .225), 'Tint2': (.36, .32, .25)}, dict(Tile=2.6, Shift=0.0, WetK=.5, Muddy=.10, Sat=.4, RoughK=1.4, Shine=.10, Deep=2.0))
    q = CP + 'T_signs'; t = unreal.AssetImportTask(); put(t, filename=W + 'trench/signs.png', destination_path=CP[:-1], destination_name='T_signs', automated=True, save=False, replace_existing=True); T.import_asset_tasks([t]); E.save_asset(q, False)
    m = make(CP + 'M_Signs', unreal.Material, unreal.MaterialFactoryNew()); n = Net(m); c = n.tex('Board', S.SAMPLERTYPE_COLOR, E.load_asset(q), n.a('TextureCoordinate')); n.end(n.hlsl('return C*.62;', {'C': (c, 'RGB')}), P.MP_BASE_COLOR); n.end(n.num('Rough', .82), P.MP_ROUGHNESS); n.end(n.num('Shine', .25), P.MP_SPECULAR); MEL.set_material_usage(m, unreal.MaterialUsage.MATUSAGE_NANITE); E.save_asset(m.get_path_name(), False)
    for nm, col, ro in (('M_TrenchDark', (.0012, .0011, .001), 1.0), ('M_Candle', (.42, .36, .24), .45)): m = make(CP + nm, unreal.Material, unreal.MaterialFactoryNew()); n = Net(m); n.end(n.col('Colour', col), P.MP_BASE_COLOR); n.end(n.num('Rough', ro), P.MP_ROUGHNESS); n.end(n.num('Shine', .1), P.MP_SPECULAR); MEL.set_material_usage(m, unreal.MaterialUsage.MATUSAGE_NANITE); E.save_asset(m.get_path_name(), False)
    log('surfaces of the trench')
if 'in' in do:
    ms = [LK + 'MI_timber', LK + 'MI_guyrope', LK + 'MI_trenchblanket', CP + 'M_TrenchDark', LK + 'MI_trenchbox', LK + 'MI_iron', LK + 'MI_brass', CP + 'M_Signs', CP + 'M_Candle', LK + 'MI_bag']
    for f, k, mm in ((W + 'trench/trenchlife.glb', 'trenchlife', ms), (W + 'camp/trenchwood.glb', 'trenchwood', [LK + 'MI_timber', LK + 'MI_guyrope', LK + 'MI_earth'])):
        dst = CP + k; t = unreal.AssetImportTask(); put(t, filename=f, destination_path=dst, destination_name=k, automated=True, save=False, replace_existing=True); T.import_asset_tasks([t])
        for q in E.list_assets(dst, True):
            s = E.load_asset(q)
            if not isinstance(s, unreal.StaticMesh): continue
            N = s.get_editor_property('nanite_settings'); put(N, enabled=True, fallback_target=unreal.NaniteFallbackTarget.PERCENT_TRIANGLES, fallback_percent_triangles=.06); s.set_editor_property('nanite_settings', N); names = [str(x.material_slot_name) for x in s.static_materials]
            for i, nm in enumerate(names): d_ = ''.join(ch for ch in nm.split('.')[0].split('_')[0] if ch.isdigit()); g = E.load_asset(mm[min(int(d_) if d_ else i, len(mm) - 1)]); g or unreal.log_error(f'541| no surface for {nm}'); s.set_material(i, g)
            E.save_asset(q, False); b = s.get_bounding_box(); log(k, q, names, s.get_num_triangles(0), 'x %.0f %.0f y %.0f %.0f z %.0f %.0f' % (b.min.x, b.max.x, b.min.y, b.max.y, b.min.z, b.max.z))
if 'on' in do:
    levels = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem); actors = unreal.get_editor_subsystem(unreal.EditorActorSubsystem); levels.load_level('/Game/Maps/Set'); A = actors.get_all_level_actors()
    mesh = lambda k: next((s for s in (E.load_asset(q) for q in E.list_assets(CP + k, True)) if isinstance(s, unreal.StaticMesh)), None)
    for k in ('trenchwood', 'trenchlife'):
        [actors.destroy_actor(a) for a in A if a.actor_has_tag(k)]; a = actors.spawn_actor_from_class(unreal.StaticMeshActor, unreal.Vector(0, 0, -210)); a.set_actor_label(k); a.tags = [unreal.Name('541'), unreal.Name(k)]; a.static_mesh_component.set_static_mesh(mesh(k)); a.static_mesh_component.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION)
    J = json.load(open(W + 'trench/trench.json')); H = {a.get_actor_label()[6:]: a.get_component_by_class(unreal.InstancedStaticMeshComponent) for a in actors.get_all_level_actors() if a.get_actor_label().startswith('lying_')}; log('heaps', sorted(H))
    def out_(k, box):   # a heap's own pieces whose middle lies in a box (metres: x0, x1, z0, z1, y0, y1)
        c = H.get(k)
        if not c: return 0
        L = []
        for i in range(c.get_instance_count()):
            t = c.get_instance_transform(i, True); t = t[1] if isinstance(t, tuple) else t; p = t.translation
            if box[0] * 100 < p.x < box[1] * 100 and box[2] * 100 < p.y < box[3] * 100 and box[4] * 100 < p.z < box[5] * 100: L.append(i)
        for i in reversed(L): c.remove_instance(i)
        return len(L)
    log('the bridge goes: planks', out_('plank5', (-2.6, 2.6, -.7, 3.3, .02, .6)), 'beams', out_('beam2', (-2.6, 2.6, -.7, 3.3, .02, .6)))
    log('bags beside it', sum(out_(k, (-2.72, 2.72, -1.0, .24, .05, .95)) for k in ('bag0', 'bag1', 'bag2', 'bag3')), 'and what lay in the trench', {k: out_(k, (-15, 15, .02, 2.56, -2.2, -.15)) for k in ('bag0', 'bag1', 'bag2', 'bag3', 'tin0', 'tin1', 'hat0', 'spade', 'case')})
    for k in ('corr0', 'corr1', 'corr2'):   # the iron that stood across the dugout's door: its waves came through the dark behind the blanket
        c = H.get(k); L = []
        if not c: continue
        bb = c.static_mesh.get_bounding_box(); cs = [unreal.Vector(x, y, z) for x in (bb.min.x, bb.max.x) for y in (bb.min.y, bb.max.y) for z in (bb.min.z, bb.max.z)]
        for i in range(c.get_instance_count()):
            t = c.get_instance_transform(i, True); t = t[1] if isinstance(t, tuple) else t; q = [t.transform_location(v) for v in cs]; lo = [min(getattr(v, d) for v in q) for d in 'xyz']; hi = [max(getattr(v, d) for v in q) for d in 'xyz']
            if lo[0] < 658 and hi[0] > 570 and lo[1] < 262 and hi[1] > 225 and lo[2] < -45 and hi[2] > -200: L.append((i, [round(v) for v in lo + hi]))
        log('iron across the door', k, L)
        if len(L) < 6: [c.remove_instance(i) for i, _ in reversed(L)]
    for k, L in J.items():
        c = H.get(k); c or log('no heap for', k)
        if c: [c.add_instance(unreal.Transform(unreal.Vector(*v[:3]), unreal.Quat(*v[3:7]).rotator(), unreal.Vector(*v[7:10])), True) for v in L]; log(k, 'has now', c.get_instance_count(), 'of them', len(L), 'new')
    levels.save_current_level(); log('trench laid')
