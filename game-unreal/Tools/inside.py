# inside.py MAP ... : tubes you stand in (the mine's tunnel, the silo's steel wall, the haze round the last morning) came across with only their outsides, so from inside there was nothing there (12-28). Both sides count from now on
import unreal, sys
E, L = unreal.EditorAssetLibrary, unreal.MaterialEditingLibrary; lv = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem); ac = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
IS = {'Mine': lambda x, y, z: 120 < x < 330 and 700 < y < 900 and 80 < z < 330, 'Silo': lambda x, y, z: 215 < x < 260 and 430 < y < 490 and 215 < z < 260, 'End': lambda x, y, z: x > 30000 and y > 30000}   # half its size, in centimetres
for m in sys.argv[1:]:
    if not lv.load_level(f'/Game/Maps/{m}'): unreal.log(f'541| no {m}'); continue
    n = 0
    for a in ac.get_all_level_actors():
        if not isinstance(a, unreal.StaticMeshActor): continue
        c = a.static_mesh_component; sm = c.static_mesh; o, x = a.get_actor_bounds(False)
        if not sm or not IS[m](x.x, x.y, x.z): continue
        for i in range(c.get_num_materials()):
            q = c.get_material(i)
            if isinstance(q, unreal.MaterialInstanceConstant):
                ov = q.get_editor_property('base_property_overrides'); ov.set_editor_property('override_two_sided', True); ov.set_editor_property('two_sided', True); q.set_editor_property('base_property_overrides', ov); L.update_material_instance(q)
            elif isinstance(q, unreal.Material): q.set_editor_property('two_sided', True); L.recompile_material(q)
            else: continue
            ok = E.save_loaded_asset(q, False); n += 1; unreal.log(f'541| {m}: {a.get_actor_label()} {sm.get_name()} half {x.x:.0f} {x.y:.0f} {x.z:.0f}: {q.get_name()} seen from inside too, {"kept" if ok else "NOT KEPT"}')
    if not n: unreal.log(f'541| {m}: nothing like that; the biggest: ' + ', '.join(f'{b.get_actor_label()} {v[0]:.0f}x{v[1]:.0f}x{v[2]:.0f}' for b, v in sorted(((b, (lambda e: (e.x, e.y, e.z))(b.get_actor_bounds(False)[1])) for b in ac.get_all_level_actors() if isinstance(b, unreal.StaticMeshActor)), key=lambda t: -max(t[1]))[:8]))
