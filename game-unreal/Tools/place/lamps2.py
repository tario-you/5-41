# lamps2.py MAP... : every lamp of a map as it stands, with reach, shadow and share of shine; nothing is drawn or saved
import unreal, sys
for M in sys.argv[1:]:
  unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).load_level('/Game/Maps/' + M); unreal.log('541| == ' + M)
  for a in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors():
      for c in a.get_components_by_class(unreal.LightComponent):
          p, f = c.get_world_location(), c.get_forward_vector(); g = lambda n: c.get_editor_property(n); k = g('light_color'); r = g('attenuation_radius') if isinstance(c, unreal.LocalLightComponent) else 0; o = g('outer_cone_angle') if isinstance(c, unreal.SpotLightComponent) else 0
          unreal.log('541| %s %s at %.2f %.2f h %.2f looks %.2f %.2f %.2f int %.2f reach %.1f cone %.0f shadow %s spec %.2f vis %s col %d %d %d' % (a.get_actor_label(), [str(t) for t in a.tags][1:], p.x / 100, p.y / 100, p.z / 100, f.x, f.y, f.z, g('intensity'), r / 100, o, g('cast_shadows'), g('specular_scale'), g('visible'), k.r, k.g, k.b))
