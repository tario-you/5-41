# wardlook.py MAP x0,x1,z0,z1,y0,y1 ... : which of a map's merged shapes have something in these boxes (metres, the game's axes), and what they are made of
import unreal, sys
E = unreal.EditorAssetLibrary; actors = unreal.get_editor_subsystem(unreal.EditorActorSubsystem); unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).load_level('/Game/Maps/' + sys.argv[1]); GA, GS = unreal.GeometryScript_AssetUtils, unreal.GeometryScript_MeshSelection
B = [[float(v) for v in b.split('_')] for b in sys.argv[2:]]
for a in actors.get_all_level_actors():
    if not a.get_actor_label().startswith('std_') or not isinstance(a, unreal.StaticMeshActor): continue
    c = a.static_mesh_component; s = c.static_mesh
    if not s: continue
    o, e = a.get_actor_bounds(False); hit = [b for b in B if o.x - e.x < b[1] * 100 and o.x + e.x > b[0] * 100 and o.y - e.y < b[3] * 100 and o.y + e.y > b[2] * 100 and o.z - e.z < b[5] * 100 and o.z + e.z > b[4] * 100]
    if not hit: continue
    d = unreal.DynamicMesh(); GA.copy_mesh_from_static_mesh_v2(s, d, unreal.GeometryScriptCopyMeshFromAssetOptions(), unreal.GeometryScriptMeshReadLOD()); t = a.get_actor_transform(); n = []
    for b in hit: _, sel = GS.select_mesh_elements_in_box(d, unreal.Box(unreal.Vector(b[0] * 100, b[2] * 100, b[4] * 100), unreal.Vector(b[1] * 100, b[3] * 100, b[5] * 100)), unreal.GeometryScriptMeshSelectionType.TRIANGLES, False, 3); n.append((b[:4], sel.get_num_selected() if hasattr(sel, 'get_num_selected') else GS.get_mesh_selection_info(sel)[-1]))
    unreal.log(f"541| look {a.get_actor_label()} of {d.get_triangle_count()} at {[round(v) for v in (t.translation.x, t.translation.y, t.translation.z)]} in the boxes {n} made of {[m.get_name() if m else None for m in c.get_materials()]}")
