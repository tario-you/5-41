# look.py tent : lights, canvas, fog, sky, lens and the player's eyes for one moment. Numbers come from look/NAME.json so a second try needs no edit
import unreal, sys, json, math, os
[unreal.SystemLibrary.execute_console_command(None, c) for c in ('Editor.AsyncTextureCompilation 0', 'Editor.AsyncSkinnedAssetCompilation 0', 'Editor.AsyncStaticMeshCompilation 0')]   # saving something still being built on another thread crashed the editor once
M = sys.argv[1]; N = M.capitalize(); MAP = f'/Game/Maps/{N}'; W = '/tmp/541/541u'
L = json.load(open(f'{W}/pack/{M}/look.json')); K = json.load(open(f'{W}/look/{M}.json')) if os.path.exists(f'{W}/look/{M}.json') else {}
E = unreal.EditorAssetLibrary; MEL = unreal.MaterialEditingLibrary; T = unreal.AssetToolsHelpers.get_asset_tools(); P = unreal.MaterialProperty
levels = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem); actors = unreal.get_editor_subsystem(unreal.EditorActorSubsystem); log = lambda *a: unreal.log('541| ' + ' '.join(map(str, a)))
k = lambda n, d: K.get(n, d); V = lambda p: unreal.Vector(p[0] * 100, p[2] * 100, p[1] * 100); D = lambda p: unreal.Vector(p[0], p[2], p[1]); C = lambda c, a=1: unreal.LinearColor(c[0], c[1], c[2], a); RGB = lambda c: unreal.Color(**dict(zip('rgb', (int(255 * min(1, v) ** (1 / 2.2)) for v in c))), a=255)
def put(o, **kw):
    for n, v in kw.items():
        try: o.set_editor_property(n, v)
        except Exception as e: log('NO', type(o).__name__, n, str(e).splitlines()[0][:120])
def new(cls, tag, at=None, rot=None):
    a = actors.spawn_actor_from_class(cls, at or unreal.Vector(), rot or unreal.Rotator()); a.set_actor_label('541_' + tag); a.tags = [unreal.Name('541'), unreal.Name(tag)]; return a
levels.load_level(MAP)
g = json.load(open(f'{W}/pack/{M}/scene.gltf')); mask = set()   # shells the browser draws with colour off; here they would be white walls
for x in g['nodes']:
    if 'mesh' in x and any('KHR_materials_unlit' in q.get('extensions', {}) and 'baseColorTexture' not in q.get('pbrMetallicRoughness', {}) and min(q.get('pbrMetallicRoughness', {}).get('baseColorFactor', [1, 1, 1])[:3]) > .99 for q in (g['materials'][r['material']] for r in g['meshes'][x['mesh']]['primitives'])): mask.add(x['name'])
gone = [a.get_actor_label() for a in actors.get_all_level_actors() if a.get_actor_label() in mask]; [actors.destroy_actor(a) for a in actors.get_all_level_actors() if a.get_actor_label() in mask]; log('masks removed', gone, 'of', len(mask))
for a in actors.get_all_level_actors():
    if a.actor_has_tag('541') or isinstance(a, (unreal.Light, unreal.CameraActor)): actors.destroy_actor(a)

# ---- cloth that light comes through, with whoever is outside drawn on it
def fresh(name, **kw):
    p = f'/Game/Look/{name}'
    m = E.load_asset(p) if E.does_asset_exist(p) else T.create_asset(name, '/Game/Look', unreal.Material, unreal.MaterialFactoryNew()); MEL.delete_all_material_expressions(m); put(m, **kw); return m
class Net:   # a small way to write a material down
    def __init__(s, m): s.m = m; s.y = 0
    def a(s, cls, **kw): s.y += 120; e = MEL.create_material_expression(s.m, getattr(unreal, 'MaterialExpression' + cls), -400 - s.y % 900, s.y); put(e, **kw); return e
    def l(s, f, t, i='', o=''): assert MEL.connect_material_expressions(f, o, t, i), (type(f).__name__, o, type(t).__name__, i)
    def tex(s, n, kind, uv): t = s.a('TextureSampleParameter2D', parameter_name=n, sampler_type=kind); t.set_editor_property('texture', E.load_asset('/Engine/EngineMaterials/DefaultNormal' if kind == unreal.MaterialSamplerType.SAMPLERTYPE_NORMAL else '/Engine/EngineResources/WhiteSquareTexture')); s.l(uv, t, 'UVs'); return t
    def num(s, n, v): return s.a('ScalarParameter', parameter_name=n, default_value=v)
    def col(s, n, v): return s.a('VectorParameter', parameter_name=n, default_value=C(v))
    def mul(s, a, b, ao='', bo=''): e = s.a('Multiply'); s.l(a, e, 'A', ao); s.l(b, e, 'B', bo); return e
    def end(s, e, prop, o=''): assert MEL.connect_material_property(e, o, prop), prop
def canvas():
    m = fresh('M_Canvas', two_sided=True, shading_model=unreal.MaterialShadingModel.MSM_TWO_SIDED_FOLIAGE); n = Net(m); uv = n.a('TextureCoordinate'); ts = n.col('Tile', (1, 1, 0)); xy = n.a('ComponentMask', r=True, g=True, b=False, a=False); n.l(ts, xy); u = n.mul(uv, xy)
    c = n.tex('Colour', unreal.MaterialSamplerType.SAMPLERTYPE_COLOR, u); nn = n.tex('Normal', unreal.MaterialSamplerType.SAMPLERTYPE_NORMAL, u); base = n.mul(c, n.col('Tint', (1, 1, 1)), 'RGB'); n.end(base, P.MP_BASE_COLOR)
    n.end(n.mul(n.mul(base, n.col('Through', (1, .8, .6))), n.num('Thin', 1)), P.MP_SUBSURFACE_COLOR); n.end(nn, P.MP_NORMAL, 'RGB'); n.end(n.num('Rough', .92), P.MP_ROUGHNESS); n.end(n.num('Shine', .2), P.MP_SPECULAR)
    MEL.set_material_usage(m, unreal.MaterialUsage.MATUSAGE_NANITE); MEL.recompile_material(m); E.save_asset(m.get_path_name(), False); return m
LK = '/Game/Look/M_Canvas'; cv = unreal.EditorAssetLibrary.load_asset(LK) if unreal.EditorAssetLibrary.does_asset_exist(LK) and 'fresh' not in sys.argv else canvas(); seen = {}; swapped = 0   # made once: with no graphics open it cannot be made at all
for a in actors.get_all_level_actors():
    if not a.get_actor_label().startswith('canvas'): continue
    for c in a.get_components_by_class(unreal.StaticMeshComponent):
        for i in range(c.get_num_materials()):
            m = c.get_material(i)
            if not m or '/Look/' in m.get_path_name(): continue
            if m.get_name() not in seen:
                tn = [str(x) for x in MEL.get_texture_parameter_names(m)]; vn = [str(x) for x in MEL.get_vector_parameter_names(m)]
                if not seen: log('gltf surface has', tn, vn, [str(x) for x in MEL.get_scalar_parameter_names(m)][:30])
                q = f'/Game/Look/{N}/MI_{m.get_name()}'; mi = E.load_asset(q) if E.does_asset_exist(q) else T.create_asset(q.rsplit('/', 1)[1], q.rsplit('/', 1)[0], unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew()); MEL.set_material_instance_parent(mi, cv)
                g = lambda want: next((MEL.get_material_instance_texture_parameter_value(m, x) for x in tn if want(x.lower())), None); bc = g(lambda x: 'basecolor' in x and 'tex' in x); no = g(lambda x: x.startswith('normal'))
                if bc: MEL.set_material_instance_texture_parameter_value(mi, 'Colour', bc)
                if no: MEL.set_material_instance_texture_parameter_value(mi, 'Normal', no)
                f = next((MEL.get_material_instance_vector_parameter_value(m, x) for x in vn if 'basecolorfactor' in x.lower()), None)
                if f: MEL.set_material_instance_vector_parameter_value(mi, 'Tint', f)
                MEL.set_material_instance_vector_parameter_value(mi, 'Through', C(k('through', [1.0, .74, .48]))); MEL.set_material_instance_scalar_parameter_value(mi, 'Thin', k('thin', 1.0)); MEL.update_material_instance(mi); E.save_asset(q, False); seen[m.get_name()] = mi
            c.set_material(i, seen[m.get_name()]); swapped += 1
log('canvas', len(seen), 'surfaces on', swapped, 'pieces')

# ---- the sun, the sky, the air
s = next((l for l in L['lights'] if l['type'] == 'DirectionalLight'), None)   # indoors there may not be one
if s: d = [b - a for a, b in zip(s['pos'], s['to'])]; sun = new(unreal.DirectionalLight, 'sun', rot=unreal.MathLibrary.make_rot_from_x(D(d))); sc = sun.light_component
if s: put(sc, mobility=unreal.ComponentMobility.MOVABLE, intensity=k('sun', 14.0), light_color=RGB(k('sun_colour', s['color'])), light_source_angle=k('soft', .9), volumetric_scattering_intensity=k('shafts', 2.5), cast_volumetric_shadow=True, atmosphere_sun_light=False)
hdr = f"/Game/Look/Sky_{k('hdr', '')}"; hdr = hdr if K.get('hdr') and E.does_asset_exist(hdr) else '/Game/Look/Sky'; f = '/tmp/541/541u/sky.hdr'
if not E.does_asset_exist(hdr) and os.path.exists(f):
    t = unreal.AssetImportTask(); put(t, filename=f, destination_path='/Game/Look', destination_name='Sky', automated=True, save=True, replace_existing=True); T.import_asset_tasks([t])
sky = new(unreal.SkyLight, 'sky'); sl = sky.light_component; cube = E.load_asset(hdr) if E.does_asset_exist(hdr) else None; log('sky', cube.get_class().get_name() if cube else None)
put(sl, mobility=unreal.ComponentMobility.MOVABLE, intensity=k('sky', .6), source_cubemap_angle=k('sky_turn', 0.0)); 
if cube: put(sl, source_type=unreal.SkyLightSourceType.SLS_SPECIFIED_CUBEMAP, cubemap=cube)
if K.get('dome') and cube and E.does_asset_exist('/Game/Look/M_Dome'):   # a sky there is to see: its own picture on a ball three kilometres off, past where the fog stops
    q = f'/Game/Look/{N}/MI_Dome'; mi = E.load_asset(q) if E.does_asset_exist(q) else T.create_asset('MI_Dome', f'/Game/Look/{N}', unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew()); MEL.set_material_instance_parent(mi, E.load_asset('/Game/Look/M_Dome')); MEL.set_material_instance_texture_parameter_value(mi, 'Sky', cube); MEL.set_material_instance_scalar_parameter_value(mi, 'Bright', k('dome', .4)); MEL.set_material_instance_scalar_parameter_value(mi, 'Turn', math.radians(k('sky_turn', 0.0))); MEL.update_material_instance(mi); E.save_asset(q, False)
    b = new(unreal.StaticMeshActor, 'dome'); put(b.static_mesh_component, mobility=unreal.ComponentMobility.MOVABLE, static_mesh=E.load_asset('/Engine/BasicShapes/Sphere'), cast_shadow=False, affect_distance_field_lighting=False, affect_dynamic_indirect_lighting=False, visible_in_ray_tracing=False); b.static_mesh_component.set_material(0, mi); b.set_actor_scale3d(unreal.Vector(6000, 6000, 6000)); log('a sky to see', q)
fog = new(unreal.ExponentialHeightFog, 'air', V([0, 0, 60])); put(fog.component, fog_density=k('fog', .03), fog_height_falloff=k('fog_fall', .08), enable_volumetric_fog=True, volumetric_fog_scattering_distribution=k('fog_forward', .55), volumetric_fog_extinction_scale=k('fog_thick', 1.0), volumetric_fog_distance=k('fog_far', 9000.0), fog_cutoff_distance=250000.0 if K.get('dome') else 0.0, fog_inscattering_luminance=C([v * k('fog_glow', 1) for v in (L.get('fog') or {'c': [.10, .09, .08]})['c']]))
for j, l in enumerate(l for l in L['lights'] if l['type'] == 'PointLight' and l['int'] > 0):
    a = new(unreal.PointLight, f'lamp{j}', V(l['pos'])); q = l['color']; put(a.light_component, mobility=unreal.ComponentMobility.MOVABLE, intensity_units=unreal.LightUnits.CANDELAS, intensity=l['int'] * k('lamp', .5), attenuation_radius=max(300, l['dist'] * 100), light_color=RGB(q), source_radius=2.0)

# lamps that point somewhere. A name lets the script dim them; more of them can be asked for in look/NAME.json
for j, l in enumerate([l for l in L['lights'] if l['type'] == 'SpotLight' and l['int'] > 0] + K.get('more', [])):
    a = new(unreal.SpotLight, f'spot{j}', V(l['pos']), unreal.MathLibrary.make_rot_from_x(D([q - p for p, q in zip(l['pos'], l['to'])]))); w = math.degrees(l['angle']); tag = l.get('tag') or next((n for n, i in K.get('names', {}).items() if abs(l['int'] - i) < .01), ''); gain = K.get('gain', {}).get(tag, k('spot', .5)); a.tags = [unreal.Name('541'), unreal.Name(tag or f'spot{j}')]
    put(a.light_component, mobility=unreal.ComponentMobility.MOVABLE, intensity_units=unreal.LightUnits.CANDELAS, intensity=l['int'] * gain, attenuation_radius=l['dist'] * 130, light_color=RGB(l['color']), outer_cone_angle=min(80, w), inner_cone_angle=min(80, w) * k('edge', .55), source_radius=l.get('size', 6.0), volumetric_scattering_intensity=k('spot_shafts', 1.6), cast_volumetric_shadow=True); log('spot', tag, l['int'] * gain)
# a lamp does not stand in its own light: the shade, the bulb and the cage around it throw no shadow. (Every lamp in the works was dark because of its own shade.)
bulbs = [V(l['pos']) for l in L['lights'] + K.get('more', []) if l['type' if 'type' in l else 'tag'] in ('SpotLight', 'PointLight', 'day') and l['int'] > 0]
for a in actors.get_all_level_actors():
    if a.get_actor_label().startswith('person'): continue
    for q in a.get_components_by_class(unreal.StaticMeshComponent):
        o, x, _ = unreal.SystemLibrary.get_component_bounds(q)
        if max(x.x, x.y, x.z) < 70 and any(abs(b.x - o.x) < x.x + 12 and abs(b.y - o.y) < x.y + 12 and -70 < o.z + x.z - b.z and o.z - x.z - b.z < 12 for b in bulbs): q.set_editor_property('cast_shadow', False); log('no shadow from', a.get_actor_label(), q.static_mesh.get_name() if q.static_mesh else '', [round(v) for v in (o.x, o.y, o.z)], [round(v) for v in (x.x, x.y, x.z)])
# the light a room gives back to itself: wide, weak, no shadow and no shine. (Lumen alone leaves a room with one lamp black beyond it.)
for j, l in enumerate(K.get('fill', [])):
    a = new(unreal.PointLight, f'fill{j}', V(l['pos'])); a.tags = [unreal.Name('541'), unreal.Name(l.get('tag', 'fill'))]
    put(a.light_component, mobility=unreal.ComponentMobility.MOVABLE, intensity_units=unreal.LightUnits.CANDELAS, intensity=l['int'], attenuation_radius=l['dist'] * 100, light_color=RGB(l['color']), source_radius=l.get('size', 60.0), cast_shadows=False, specular_scale=l.get('shine', .15), volumetric_scattering_intensity=0.0, indirect_lighting_intensity=0.0)
for a in actors.get_all_level_actors():
    if a.actor_has_tag('lamp0'): a.tags = [unreal.Name('541'), unreal.Name('lamp0'), unreal.Name('passage')]

# ---- what moves in it, by name. Whatever the first game gave a name to, moves; the rest of a room is 'std'
if K.get('named', M not in ('tent', 'run', 'field', 'set')):
    named = {}
    for a in actors.get_all_level_actors():
        stem = a.get_actor_label().split('_')[0]; parts = a.get_components_by_class(unreal.StaticMeshComponent)
        if stem in ('std', '541', 'person', 'his', 'PointLight', 'SpotLight', 'DirectionalLight') or not parts: continue
        a.tags = [unreal.Name(stem)]; named[stem] = named.get(stem, 0) + 1; [q.set_mobility(unreal.ComponentMobility.MOVABLE) for q in parts]
    log('named', named)
# ---- his eyes and the film in them
c = L['cam']; ey = V(c[12:15])
for a in actors.get_all_level_actors():   # his own body: you do not see your own face from the inside
    n = a.get_actor_label()
    if not n.startswith('person') and not n.startswith('std_'): continue
    o, x = a.get_actor_bounds(False); near = all(abs(p - q) < r + 6 for p, q, r in ((ey.x, o.x, x.x), (ey.y, o.y, x.y), (ey.z, o.z, x.z)))
    if near and max(x.x, x.y, x.z) < 160 and n.startswith('person'): a.set_actor_hidden_in_game(True); a.set_is_temporarily_hidden_in_editor(True); [q.set_editor_property('cast_shadow', False) for q in a.get_components_by_class(unreal.StaticMeshComponent)]; log('his own body:', n, 'centre', [round(v) for v in (o.x, o.y, o.z)], 'half size', [round(v) for v in (x.x, x.y, x.z)])
eye = new(unreal.CameraActor, 'eyes', V(c[12:15]), unreal.MathLibrary.make_rot_from_xz(D([-v for v in c[8:11]]), D(c[4:7]))); asp = 1512 / 860; put(eye.camera_component, field_of_view=math.degrees(2 * math.atan(math.tan(math.radians(L['fov'] / 2)) * asp)), constrain_aspect_ratio=False); put(eye, auto_activate_for_player=unreal.AutoReceiveInput.PLAYER0)
vol = new(unreal.PostProcessVolume, 'film'); put(vol, unbound=True); pp = vol.get_editor_property('settings'); V4 = lambda v: unreal.Vector4(v, v, v, 1) if not isinstance(v, list) else unreal.Vector4(*v)
for n, v in dict(auto_exposure_method=unreal.AutoExposureMethod.AEM_MANUAL, auto_exposure_bias=k('exposure', 0.0), auto_exposure_apply_physical_camera_exposure=False, bloom_intensity=k('bloom', .55), vignette_intensity=k('vignette', .5), film_grain_intensity=k('grain', .25), scene_fringe_intensity=k('fringe', .35), color_saturation=V4(k('sat', .95)), color_contrast=V4(k('contrast', 1.06)), film_toe=k('toe', .55), motion_blur_amount=k('blur', .35), lumen_scene_lighting_quality=2.0, lumen_final_gather_quality=2.0, lumen_scene_detail=2.0, local_exposure_shadow_contrast_scale=k('lift', .85), local_exposure_highlight_contrast_scale=.9, white_temp=k('white', 6500.0), dynamic_global_illumination_method=unreal.DynamicGlobalIlluminationMethod.LUMEN, reflection_method=unreal.ReflectionMethod.LUMEN).items(): put(pp, **{'override_' + n: True, n: v})
put(vol, settings=pp); levels.save_current_level(); E.save_directory('/Game/Look', True, True); log('look saved', M)
