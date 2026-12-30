# what light stands where in Works, and what is near the clock
import unreal
A = unreal.get_editor_subsystem(unreal.EditorActorSubsystem); unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).load_level('/Game/Maps/Works')
for a in A.get_all_level_actors():
    for c in a.get_components_by_class(unreal.LightComponent): p = c.get_world_location(); f = c.get_forward_vector(); unreal.log('541| light %s %s tags %s at %.0f %.0f %.0f looks %.2f %.2f %.2f int %.1f rad %s col %s vis %s' % (a.get_actor_label(), c.get_class().get_name(), [str(t) for t in a.tags], p.x, p.y, p.z, f.x, f.y, f.z, c.intensity, getattr(c, 'attenuation_radius', '-'), c.light_color, c.is_visible()))
    if a.actor_has_tag('541') or a.get_actor_label().startswith(('std_', 'kit_', 'hall_')):
        o, e = a.get_actor_bounds(False)
        if -1330 < o.x < -400 and -2000 < o.y < -900 and max(e.x, e.y) < 260: unreal.log('541| near %s at %.0f %.0f %.0f half %.0f %.0f %.0f %s' % (a.get_actor_label(), o.x, o.y, o.z, e.x, e.y, e.z, a.get_component_by_class(unreal.StaticMeshComponent) and a.static_mesh_component.static_mesh.get_name() if isinstance(a, unreal.StaticMeshActor) else ''))
