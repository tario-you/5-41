# dump.py MAP OUT.json : everything that stands in a map, and what it is made of
import unreal, sys, json
M, OUT = sys.argv[1], sys.argv[2]; unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).load_level(f'/Game/Maps/{M}'); MEL = unreal.MaterialEditingLibrary; SM = unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem); out = []; mats = {}
def r(v, n=1): return [round(x, n) for x in v]
for a in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors():
    d = dict(l=a.get_actor_label(), c=a.get_class().get_name(), t=[str(x) for x in a.tags], parts=[]); p, q, s = a.get_actor_location(), a.get_actor_rotation(), a.get_actor_scale3d(); d['p'] = r((p.x, p.y, p.z)); d['q'] = r((q.roll, q.pitch, q.yaw)); d['s'] = r((s.x, s.y, s.z), 3)
    for k in a.get_components_by_class(unreal.StaticMeshComponent):
        m = k.static_mesh; o, x, _ = unreal.SystemLibrary.get_component_bounds(k); e = dict(k=k.get_class().get_name(), m=m.get_path_name() if m else None, o=r((o.x, o.y, o.z)), x=r((x.x, x.y, x.z)), mob=str(k.mobility), sh=k.get_editor_property('cast_shadow'), hid=not k.is_visible())
        if m: e['tri'] = m.get_num_triangles(0); e['nan'] = m.get_editor_property('nanite_settings').enabled; e['mats'] = [];
        for i in range(k.get_num_materials()):
            z = k.get_material(i); n = z.get_path_name() if z else None; e['mats'].append(n)
            if z and n not in mats:
                try: mats[n] = dict(parent=z.get_editor_property('parent').get_path_name() if isinstance(z, unreal.MaterialInstanceConstant) and z.get_editor_property('parent') else None, tex={str(x): (lambda v: v.get_path_name() if v else None)(MEL.get_material_instance_texture_parameter_value(z, x)) for x in MEL.get_texture_parameter_names(z)} if isinstance(z, unreal.MaterialInstanceConstant) else None, sc={str(x): round(MEL.get_material_instance_scalar_parameter_value(z, x), 3) for x in MEL.get_scalar_parameter_names(z)} if isinstance(z, unreal.MaterialInstanceConstant) else None, vec={str(x): (lambda v: r((v.r, v.g, v.b, v.a), 3))(MEL.get_material_instance_vector_parameter_value(z, x)) for x in MEL.get_vector_parameter_names(z)} if isinstance(z, unreal.MaterialInstanceConstant) else None)
                except Exception as ex: mats[n] = dict(err=str(ex)[:200])
        if isinstance(k, unreal.InstancedStaticMeshComponent): e['n'] = k.get_instance_count()
        d['parts'].append(e)
    if isinstance(a, unreal.Light): L = a.light_component; d['light'] = {n: str(L.get_editor_property(n)) for n in ('intensity', 'light_color', 'mobility', 'cast_shadows')}
    if isinstance(a, unreal.ExponentialHeightFog): L = a.component; d['fog'] = {n: str(L.get_editor_property(n)) for n in ('fog_density', 'fog_height_falloff', 'fog_max_opacity', 'start_distance', 'fog_cutoff_distance', 'fog_inscattering_luminance', 'enable_volumetric_fog', 'volumetric_fog_scattering_distribution', 'volumetric_fog_extinction_scale', 'volumetric_fog_distance', 'volumetric_fog_albedo')}
    if isinstance(a, unreal.PostProcessVolume): q = a.get_editor_property('settings'); d['pp'] = {n[9:]: str(q.get_editor_property(n[9:])) for n in dir(q) if n.startswith('override_') and q.get_editor_property(n)}
    if isinstance(a, unreal.SkyLight): L = a.light_component; d['sky'] = {n: str(L.get_editor_property(n)) for n in ('intensity', 'source_type', 'cubemap', 'source_cubemap_angle', 'light_color', 'real_time_capture')}
    out.append(d)
json.dump(dict(actors=out, mats=mats), open(OUT, 'w')); unreal.log(f'541| {len(out)} things, {len(mats)} surfaces in {M}')
