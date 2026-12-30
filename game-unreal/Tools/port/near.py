# (in the editor) near.py MAP[:x,y,z,cm ...] ... : what stands within so many cm of a place in a life's room; and every large surface there that has no picture on it at all, one flat colour
import unreal, sys
E = unreal.EditorAssetLibrary; S = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem); A = unreal.get_editor_subsystem(unreal.EditorActorSubsystem); MEL = unreal.MaterialEditingLibrary
def pics(m):
    n = 0
    while m and isinstance(m, unreal.MaterialInstanceConstant):
        n += sum(1 for p in m.get_editor_property('texture_parameter_values') if p.get_editor_property('parameter_value') and not p.get_editor_property('parameter_value').get_name().lower().startswith(('white', 'black', 'flat', 'default')))
        if n: return n
        m = m.get_editor_property('parent')
    return len(MEL.get_used_textures(m)) if m else 0
def colour(m):
    if isinstance(m, unreal.MaterialInstanceConstant):
        for p in m.get_editor_property('vector_parameter_values'): v = p.get_editor_property('parameter_value'); return '%s %.2f %.2f %.2f' % (p.get_editor_property('parameter_info').get_editor_property('name'), v.r, v.g, v.b)
    return ''
for q in sys.argv[1:]:
    M, *at = q.split(':'); at = [tuple(map(float, a.split(','))) for a in at]; S.load_level('/Game/Maps/' + M); flat = {}
    for a in A.get_all_level_actors():
        for c in a.get_components_by_class(unreal.StaticMeshComponent):
            me = c.get_editor_property('static_mesh')
            if not me: continue
            o, x, r = unreal.SystemLibrary.get_component_bounds(c); ms = [c.get_material(i) for i in range(c.get_num_materials())]; n = c.get_instance_count() if isinstance(c, unreal.InstancedStaticMeshComponent) else 1
            for (X, Y, Z, R) in at:
                w = unreal.Vector(X * 100, Z * 100, Y * 100)
                if (o - w).length() < R: unreal.log('541| near %s %s at %.2f %.2f %.2f half %.0f %.0f %.0f x%d %s' % (M, me.get_name(), o.x / 100, o.z / 100, o.y / 100, x.x, x.y, x.z, n, [m.get_name() if m else None for m in ms]))
            s = sorted((x.x, x.y, x.z))
            if s[1] * s[2] > 60 * 60 and n == 1:
                for m in ms:
                    if m and not pics(m): flat.setdefault((m.get_name(), colour(m)), []).append('%s %.1f,%.1f,%.1f (%.0fx%.0fx%.0f)' % (me.get_name(), o.x / 100, o.z / 100, o.y / 100, x.x * 2, x.z * 2, x.y * 2))
    for k, v in sorted(flat.items(), key=lambda i: -len(i[1])): unreal.log('541| flat %s %s: %d, %s' % (M, k, len(v), '; '.join(v[:3])))
unreal.log('541| near done')
