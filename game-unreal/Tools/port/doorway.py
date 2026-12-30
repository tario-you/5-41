# (in the editor, draws nothing) doorway.py : the censor's wall rail and the panel under it ran straight across his open door, and two men carried a crate through them (12-28, 12:09 PM). A hole the size of the door, cut out of whatever crosses it
import unreal
E = unreal.EditorAssetLibrary; log = lambda *a: unreal.log('541| ' + ' '.join(map(str, a))); A = unreal.GeometryScript_AssetUtils; X0, X1, Y0, Y1, Z1 = 136., 234., -296., -286., 218.
def fresh(): return unreal.new_object(unreal.DynamicMesh)
for p in sorted(E.list_assets('/Game/Moments/Room/scene/StaticMeshes', False)):
    m = E.load_asset(p); b = m.get_bounding_box(); lo, hi = b.min, b.max
    if not (lo.x < X0 - 40 and hi.x > X1 + 5 and lo.y < Y1 and hi.y > Y0 and hi.z < 320 and lo.z < 60 and hi.x - lo.x < 640): continue
    d = fresh(); r = A.copy_mesh_from_static_mesh(m, d, unreal.GeometryScriptCopyMeshFromAssetOptions(), unreal.GeometryScriptMeshReadLOD()); n0 = d.get_triangle_count()
    pts = unreal.GeometryScript_MeshQueries.get_all_vertex_positions(d, False); pts = next(q for q in pts if isinstance(q, unreal.GeometryScriptVectorList)) if isinstance(pts, tuple) else pts; v = unreal.GeometryScript_List.convert_vector_list_to_array(pts); v = next(q for q in v if not isinstance(q, unreal.GeometryScriptVectorList)) if isinstance(v, tuple) else v
    rail = [q for q in v if abs(q.x) > 270 and Y0 - 3 < q.y < Y1 + 3 and q.z < 110]; log(p.split('.')[-1], [round(t) for t in (lo.x, lo.y, lo.z, hi.x, hi.y, hi.z)], 'triangles', n0, 'ends of a rail', len(rail), [str(s.material_slot_name) for s in m.static_materials])
    if len(rail) < 8: continue
    t = fresh(); unreal.GeometryScript_Primitives.append_box(t, unreal.GeometryScriptPrimitiveOptions(), unreal.Transform(unreal.Vector((X0 + X1) / 2, (Y0 + Y1) / 2, -5)), X1 - X0, Y1 - Y0, Z1 + 5)
    unreal.GeometryScript_MeshBooleans.apply_mesh_boolean(d, unreal.Transform(), t, unreal.Transform(), unreal.GeometryScriptBooleanOperation.SUBTRACT, unreal.GeometryScriptMeshBooleanOptions())
    o = unreal.GeometryScriptCopyMeshToAssetOptions(); o.set_editor_property('enable_recompute_normals', False); o.set_editor_property('enable_recompute_tangents', False); A.copy_mesh_to_static_mesh(d, m, o, unreal.GeometryScriptMeshWriteLOD()); E.save_asset(p.split('.')[0], False); log('cut', p.split('.')[-1], n0, '->', d.get_triangle_count())
