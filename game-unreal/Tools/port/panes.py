# panes.py [-dry] [LIFE ...] : a street is one window pane hung many times, and every one showed the whole sheet of eight rooms at once. M_Rooms picks one room by where the pane hangs, and leaves most of them dark
import unreal, sys
dry = '-dry' in sys.argv; want = [a for a in sys.argv[1:] if not a.startswith('-')]; E = unreal.EditorAssetLibrary; MEL = unreal.MaterialEditingLibrary; T = unreal.AssetToolsHelpers.get_asset_tools(); MP = unreal.MaterialProperty; log = lambda *a: unreal.log('541| ' + ' '.join(map(str, a)))
reg = unreal.AssetRegistryHelpers.get_asset_registry(); reg.scan_paths_synchronous(['/Game/Moments', '/Game/Look'], True)
lives = want or sorted({str(a.package_path).split('/')[3] for a in reg.get_assets_by_path('/Game/Moments', True) if str(a.package_path).count('/') > 3})
def pair(m):   # a material with a day picture and a glow picture, both a sheet of 1024
    if not isinstance(m, unreal.MaterialInstanceConstant): return None
    t = {str(p.parameter_info.name): p.parameter_value for p in m.get_editor_property('texture_parameter_values') if p.parameter_value}; b = [v for k, v in t.items() if 'basecolor' in k.lower().replace('_', '').replace(' ', '')]; e = [v for k, v in t.items() if 'emissi' in k.lower()]
    return (b[0], e[0]) if b and e and b[0] != e[0] and all(x.blueprint_get_size_x() == 1024 and x.blueprint_get_size_y() == 1024 for x in (b[0], e[0])) else None
def rooms(day, glow):
    p = '/Game/Look/M_Rooms'; m = E.load_asset(p) if E.does_asset_exist(p) else T.create_asset('M_Rooms', '/Game/Look', unreal.Material, unreal.MaterialFactoryNew()); MEL.delete_all_material_expressions(m); y = [0]
    def a(cls, **kw):
        y[0] += 160; e = MEL.create_material_expression(m, getattr(unreal, 'MaterialExpression' + cls), -1200 + y[0] % 900, y[0]); [e.set_editor_property(k, v) for k, v in kw.items()]; return e
    def l(f, t, i='', o=''): assert MEL.connect_material_expressions(f, o, t, i), (type(f).__name__, o, type(t).__name__, i)
    zero = a('Constant3Vector', constant=unreal.LinearColor(0, 0, 0, 0)); at = a('TransformPosition', transform_source_type=unreal.MaterialPositionTransformSource.TRANSFORMPOSSOURCE_INSTANCE, transform_type=unreal.MaterialPositionTransformSource.TRANSFORMPOSSOURCE_WORLD); l(zero, at)
    by = a('Constant3Vector', constant=unreal.LinearColor(1237.3, 911.7, 653.1, 1)); dv = a('Divide'); l(at, dv, 'A'); l(by, dv, 'B'); fr = a('Frac'); l(dv, fr); uv = a('TextureCoordinate'); lit = a('ScalarParameter', parameter_name='Lit', default_value=.24)
    pick = a('Custom', output_type=unreal.CustomMaterialOutputType.CMOT_FLOAT3, code='float3 q=floor(F*512.); float h=frac(sin(dot(q,float3(12.9898,78.233,37.719)))*43758.5453), k=frac(h*91.17), g=frac(h*417.31); float on=h<Lit?1.:0.; return float3((UV.x*.98+.01+floor(k*3.999))*.25,(UV.y*.98+.01+on)*.5,on*(.45+1.1*g));')
    ins = []
    for n in ('F', 'UV', 'Lit'): i = unreal.CustomInput(); i.set_editor_property('input_name', n); ins.append(i)
    pick.set_editor_property('inputs', ins); l(fr, pick, 'F'); l(uv, pick, 'UV'); l(lit, pick, 'Lit'); xy = a('ComponentMask', r=True, g=True, b=False, a=False); z = a('ComponentMask', r=False, g=False, b=True, a=False); l(pick, xy); l(pick, z)
    d = a('TextureSampleParameter2D', parameter_name='Day', texture=day); g = a('TextureSampleParameter2D', parameter_name='Glow', texture=glow); [l(xy, q, 'UVs') for q in (d, g)]; s = a('ScalarParameter', parameter_name='Bright', default_value=1.); m1 = a('Multiply'); l(g, m1, 'A', 'RGB'); l(z, m1, 'B'); m2 = a('Multiply'); l(m1, m2, 'A'); l(s, m2, 'B')
    r = a('ScalarParameter', parameter_name='Rough', default_value=.14); MEL.connect_material_property(d, 'RGB', MP.MP_BASE_COLOR); MEL.connect_material_property(m2, '', MP.MP_EMISSIVE_COLOR); MEL.connect_material_property(r, '', MP.MP_ROUGHNESS); m.set_editor_property('used_with_instanced_static_meshes', True); m.set_editor_property('used_with_nanite', True); E.save_loaded_asset(m); log('M_Rooms made'); return m
base = None
for life in lives:
    have = {}
    for a in reg.get_assets_by_path(f'/Game/Moments/{life}/scene/Materials', True):
        q = pair(a.get_asset())
        if q: have[a.get_asset().get_path_name()] = q
    for a in (reg.get_assets_by_path(f'/Game/Moments/{life}/scene/StaticMeshes', True) if have else []):
        s = a.get_asset()
        if not isinstance(s, unreal.StaticMesh) or len(s.static_materials) != 1 or s.get_num_triangles(0) != 2: continue
        i = s.static_materials[0].material_interface; q = have.get(i.get_path_name()) if i else None
        if not q: continue
        n = f'MI_Rooms_{life}'; p = f'/Game/Look/{n}'; log(life, s.get_name(), 'one pane', i.get_name(), q[0].get_name(), q[1].get_name())
        if dry: continue
        base = base or (E.load_asset('/Game/Look/M_Rooms') if E.does_asset_exist('/Game/Look/M_Rooms') and '-fresh' not in sys.argv else rooms(*q)); mi = E.load_asset(p) if E.does_asset_exist(p) else T.create_asset(n, '/Game/Look', unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
        MEL.set_material_instance_parent(mi, base); MEL.set_material_instance_texture_parameter_value(mi, 'Day', q[0]); MEL.set_material_instance_texture_parameter_value(mi, 'Glow', q[1]); MEL.update_material_instance(mi); E.save_loaded_asset(mi); s.set_material(0, mi); E.save_loaded_asset(s); log(life, s.get_name(), 'done')
log('panes over')
