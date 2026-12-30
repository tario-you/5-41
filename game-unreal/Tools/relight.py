# relight.py pitch office ... : the lamps a room was given beside its own ("more", "fill"), once more, out of Tools/look/NAME.json. look.py makes a whole room and needs its pack for that; this needs the room alone
import unreal, sys, json, math
D = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()) + 'Tools/look/'; log = lambda *a: unreal.log('541| ' + ' '.join(map(str, a)))
levels = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem); actors = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
V = lambda p: unreal.Vector(p[0] * 100, p[2] * 100, p[1] * 100); RGB = lambda c: unreal.Color(**dict(zip('rgb', (int(255 * min(1, v) ** (1 / 2.2)) for v in c))), a=255)
def put(o, **kw):
    for n, v in kw.items(): o.set_editor_property(n, v)
for M in sys.argv[1:]:
    K = json.load(open(f'{D}{M}.json')); levels.load_level(f'/Game/Maps/{M.capitalize()}'); A = actors.get_all_level_actors()
    old = [a for a in A if a.get_actor_label().startswith('541_fill')]; [actors.destroy_actor(a) for a in old]
    for j, l in enumerate(K.get('fill', [])):
        a = actors.spawn_actor_from_class(unreal.PointLight, V(l['pos']), unreal.Rotator()); a.set_actor_label(f'541_fill{j}'); a.tags = [unreal.Name('541'), unreal.Name(l.get('tag', 'fill'))]
        put(a.light_component, mobility=unreal.ComponentMobility.MOVABLE, intensity_units=unreal.LightUnits.CANDELAS, intensity=l['int'], attenuation_radius=l['dist'] * 100, light_color=RGB(l['color']), source_radius=l.get('size', 60.0), cast_shadows=False, specular_scale=l.get('shine', .15), volumetric_scattering_intensity=0.0, indirect_lighting_intensity=0.0)
    n = 0
    for l in K.get('more', []):
        for a in A:
            if not isinstance(a, unreal.SpotLight) or not a.actor_has_tag(l['tag']): continue
            w = math.degrees(l['angle']); a.set_actor_location(V(l['pos']), False, False); n += 1
            put(a.light_component, intensity=l['int'] * K.get('gain', {}).get(l['tag'], K.get('spot', .5)), attenuation_radius=l['dist'] * 130, light_color=RGB(l['color']), outer_cone_angle=min(80, w), inner_cone_angle=min(80, w) * K.get('edge', .55))
    log(M, 'relit:', len(old), 'fills out,', len(K.get('fill', [])), 'in,', n, 'lamps set,', 'kept' if levels.save_current_level() else 'NOT KEPT')
