# campin.py [mats] [in] [on] [mirror] : camp.py's timber and tents into map Set. The old trench's uprights, boards and ladders near the bridge are cut out of the two merged shapes they were part of (copies: the first ones stay as they are)
import unreal, sys, os, glob
src = open(os.path.join(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()), 'Tools/place/place.py')).read(); keep, sys.argv = sys.argv, ['x', 'none']; exec(src[:src.index("if 'mats' in do")]); sys.argv = keep; do = sys.argv[1:] or ['mats', 'in', 'on']
def inst(name, parent, tex={}, vec={}, num={}):
    q = LK + name; mi = make(q, unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew()); MEL.set_material_instance_parent(mi, parent); [MEL.set_material_instance_texture_parameter_value(mi, k, v) for k, v in tex.items()]; [MEL.set_material_instance_vector_parameter_value(mi, k, unreal.LinearColor(*v, 1)) for k, v in vec.items()]; [MEL.set_material_instance_scalar_parameter_value(mi, k, v) for k, v in num.items()]; MEL.update_material_instance(mi); E.save_asset(q, False); return mi
if 'mats' in do:
    th = E.load_asset(LK + 'M_SetThing'); wd = {'Colour': E.load_asset(LK + 'Tent/wood_c'), 'Normal': E.load_asset(LK + 'Tent/wood_n'), 'Parts': E.load_asset(TX + 'worn_planks_arm_jpg')}
    inst('MI_timber', th, wd, {'Tint': (.62, .565, .49), 'Tint2': (.88, .81, .70)}, dict(Tile=1.0, Shift=0.0, WetK=.5, Muddy=.06, Sat=.62, RoughK=1.15, Shine=.28, Deep=1.2))   # wood that has stood in the rain for a winter: grey, not black
    inst('MI_tentwood', th, wd, {'Tint': (.62, .54, .43), 'Tint2': (.80, .70, .56)}, dict(Tile=1.0, Shift=0.0, WetK=.7, Muddy=-.10, Sat=.7, RoughK=1.1, Shine=.28))
    w3 = 'poly_wool_herringbone'; inst('MI_guyrope', th, {'Colour': E.load_asset(TX + w3 + '_diff_jpg'), 'Normal': E.load_asset(TX + w3 + '_nor_jpg'), 'Parts': E.load_asset(TX + w3 + '_arm_jpg')}, {'Tint': (.66, .56, .40), 'Tint2': (.74, .62, .44)}, dict(Tile=1.0, Shift=0.0, WetK=.8, Muddy=-.10, Sat=.7, RoughK=1.4, Shine=.1, Deep=2.0))
    for n, a, sat in (('set_9', (1.05, .95, .84), .55), ('set_8', (.62, .56, .49), .5)):   # the same timber further off, down to their trench: it had been darkened to black (old.py, 12-28, 3 AM)
        q = LK + 'Old/MI_' + n; mi = E.load_asset(q); [MEL.set_material_instance_vector_parameter_value(mi, t, unreal.LinearColor(*a, 1)) for t in ('Tint', 'Tint2')]; MEL.set_material_instance_scalar_parameter_value(mi, 'Sat', sat); MEL.update_material_instance(mi); E.save_asset(q, False)
    for n, a, b, sat in (('MI_strap', (.34, .255, .18), (.60, .47, .34), .45), ('MI_bootleather', (.27, .20, .145), (.52, .41, .30), .45)):   # leather, not a red ribbon
        mi = E.load_asset(LK + n); MEL.set_material_instance_vector_parameter_value(mi, 'Tint', unreal.LinearColor(*a, 1)); MEL.set_material_instance_vector_parameter_value(mi, 'Tint2', unreal.LinearColor(*b, 1)); MEL.set_material_instance_scalar_parameter_value(mi, 'Sat', sat); MEL.update_material_instance(mi); E.save_asset(LK + n, False)
    log('surfaces of the camp')
if 'in' in do:
    for f in sorted(glob.glob(W + 'camp/*.glb')):
        k = os.path.basename(f)[:-4]; dst = LK + 'Camp/' + k; ms = ('timber', 'guyrope', 'earth') if k == 'trenchwood' else ('tent', 'guyrope', 'tentwood')
        if [d for d in do if d.startswith('only=')] and 'only=' + k not in do: continue
        t = unreal.AssetImportTask(); put(t, filename=f, destination_path=dst, destination_name=k, automated=True, save=False, replace_existing=True); T.import_asset_tasks([t])
        for q in E.list_assets(dst, True):
            s = E.load_asset(q)
            if not isinstance(s, unreal.StaticMesh): continue
            N = s.get_editor_property('nanite_settings'); put(N, enabled=True, fallback_target=unreal.NaniteFallbackTarget.PERCENT_TRIANGLES, fallback_percent_triangles=.06); s.set_editor_property('nanite_settings', N); names = [str(x.material_slot_name) for x in s.static_materials]
            for i, nm in enumerate(names): j = int(nm[-1]) if nm[-1].isdigit() and len(names) > 1 else i; s.set_material(i, E.load_asset(LK + 'MI_' + ms[min(j, len(ms) - 1)]))
            E.save_asset(q, False); b = s.get_bounding_box(); log(k, names, s.get_num_triangles(0), 'x %.0f %.0f y %.0f %.0f z %.0f %.0f' % (b.min.x, b.max.x, b.min.y, b.max.y, b.min.z, b.max.z))
if 'on' in do:
    levels = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem); actors = unreal.get_editor_subsystem(unreal.EditorActorSubsystem); levels.load_level('/Game/Maps/Set'); A = actors.get_all_level_actors(); M = {}
    for q in E.list_assets(LK + 'Camp', True): s = E.load_asset(q); isinstance(s, unreal.StaticMesh) and M.__setitem__(q.split('/')[5], s)
    BOX = unreal.Box(unreal.Vector(-1570, 3, -203), unreal.Vector(1570, 277, 200)); GA, GS, GE = unreal.GeometryScript_AssetUtils, unreal.GeometryScript_MeshSelection, unreal.GeometryScript_MeshEdits
    for a in A:
        L = a.get_actor_label()
        if L not in ('std_458', 'std_459'): continue
        c = a.static_mesh_component; s = c.static_mesh; tf = a.get_actor_transform(); at, sc = tf.translation, tf.scale3d
        if s.get_name().endswith('_cut'): log(L, 'is cut already'); continue
        assert abs(at.x) + abs(at.y) + abs(at.z) < .5 and abs(sc.x - 1) < 1e-3 and abs(a.get_actor_rotation().yaw) < .01, (L, str(tf)); mats = c.get_materials(); d = unreal.DynamicMesh(); r = GA.copy_mesh_from_static_mesh_v2(s, d, unreal.GeometryScriptCopyMeshFromAssetOptions(), unreal.GeometryScriptMeshReadLOD()); n0 = d.get_triangle_count()
        _, sel = GS.select_mesh_elements_in_box(d, BOX, unreal.GeometryScriptMeshSelectionType.TRIANGLES, False, 1); _, gone = GE.delete_selected_triangles_from_mesh(d, sel); q = LK + 'Camp/' + s.get_name() + '_cut'; E.does_asset_exist(q) and E.delete_asset(q); new = E.duplicate_asset(s.get_path_name().split('.')[0], q); o = unreal.GeometryScriptCopyMeshToAssetOptions(); put(o, enable_recompute_normals=False, enable_recompute_tangents=False, emit_transaction=False); r = GA.copy_mesh_to_static_mesh(d, new, o, unreal.GeometryScriptMeshWriteLOD()); E.save_asset(q, False)
        c.set_static_mesh(new); [c.set_material(i, m) for i, m in enumerate(mats) if m]; b = new.get_bounding_box(); log(L, 'cut', gone, 'of', n0, 'left', d.get_triangle_count(), new.get_num_triangles(0), 'y %.0f %.0f' % (b.min.y, b.max.y), [str(m.get_name()) for m in c.get_materials() if m])
    n = [0] * 6
    for a in A:
        if a.actor_has_tag('trenchwood'): actors.destroy_actor(a); continue
        if not isinstance(a, unreal.StaticMeshActor) or not a.get_actor_label().startswith('canvas_'): continue
        c = a.static_mesh_component; s = c.static_mesh; k = s.get_name() if s else ''
        if not (k.startswith('tent') and k[4:].isdigit()) and not (k.startswith('camp') and k[4:].isdigit()): continue
        p = a.get_actor_location(); row, col = round(p.y / 600), round(p.x / 550); v = 3 if k in ('tent3', 'camp3') else (0, 1, 2, 4, 5)[(row * 2 + col) % 5]; c.set_static_mesh(M[f'camp{v}']); put(c, override_materials=[], evaluate_world_position_offset=False); n[v] += 1   # (two that stand side by side are never the same one)
    a = actors.spawn_actor_from_class(unreal.StaticMeshActor, unreal.Vector(0, 0, -210)); a.set_actor_label('trenchwood'); a.tags = [unreal.Name('541'), unreal.Name('trenchwood')]; a.static_mesh_component.set_static_mesh(M['trenchwood']); a.static_mesh_component.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION); levels.save_current_level(); log('camp laid, tents', n)
if 'mirror' in do:   # its upper corner stood out through the canvas. The glass in it is the game's own (GlassAt, FFOpening.cpp: 1.58 m from the same app on)
    levels = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem); actors = unreal.get_editor_subsystem(unreal.EditorActorSubsystem); 'on' in do or levels.load_level('/Game/Maps/Set')
    for a in actors.get_all_level_actors():
        if a.get_actor_label() == 'std_1604': p = a.get_actor_location(); a.set_actor_location(unreal.Vector(p.x, p.y, 158.0), False, False); log('mirror from', round(p.z, 1), 'to', round(a.get_actor_location().z, 1), 'at', round(p.x, 1), round(p.y, 1))
    levels.save_current_level()
