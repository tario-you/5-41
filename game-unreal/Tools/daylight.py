# daylight.py : the houses and the people of the country by day. Their colours were darkened twice (pow 2.2 on a corner's colour the engine had already made linear), so by day the town stood nearly black (12-28, 2:25 PM). Changes that one sum in the surfaces that are there; Tools/land.py makes them right from new
import unreal
M = unreal.MaterialEditingLibrary; E = unreal.EditorAssetLibrary
for n in ('M_Town', 'M_Walk'):
    m = E.load_asset('/Game/Land/' + n); q = M.get_material_property_input_node(m, unreal.MaterialProperty.MP_BASE_COLOR); c = str(q.get_editor_property('code'))
    if 'pow(V,2.2)' in c: q.set_editor_property('code', c.replace('pow(V,2.2)', 'V')); M.recompile_material(m); unreal.log('541| ' + n + ' daylight ' + str(E.save_asset('/Game/Land/' + n, False)))
    else: unreal.log('541| ' + n + ' was right already: ' + c[:80])
