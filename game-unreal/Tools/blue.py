# blue.py : your double from the other side wears washed wool with mud on it, like you. (He had none of a worn body's settings, and ran across the field in poster blue: 12-28)
import unreal
E, MEL = unreal.EditorAssetLibrary, unreal.MaterialEditingLibrary; P = '/Game/People/Mat/MI_blue_Male_Adult_06_body'; m = E.load_asset(P); you = E.load_asset('/Game/People/Mat/MI_undressed_Male_Adult_06_body')
V = dict(Cloth=(2.1, 1.5, .50), Skin=(.72, .68, .65), MudTint=(.40, .32, .235)); S = dict(Flesh=.3, SkinDirt=1.0, Fold=.9, Weave=.6, Grime=.35, MudTop=60.0)
have_v, have_s = {str(k) for k in MEL.get_vector_parameter_names(m)}, {str(k) for k in MEL.get_scalar_parameter_names(m)}
for k, v in V.items(): k in have_v and MEL.set_material_instance_vector_parameter_value(m, k, unreal.LinearColor(*v, 1))
for k, v in S.items(): k in have_s and MEL.set_material_instance_scalar_parameter_value(m, k, v)
MEL.update_material_instance(m); ok = E.save_asset(P, False)
def say(x): c = MEL.get_material_instance_vector_parameter_value(x, 'Cloth'); return [round(v, 2) for v in (c.r, c.g, c.b)] + [round(MEL.get_material_instance_scalar_parameter_value(x, k), 2) for k in ('Fold', 'Grime', 'MudTop')]
unreal.log(f'541| blue saved {ok}; his {say(m)}, yours {say(you)}, not there: {sorted((set(V) - have_v) | (set(S) - have_s))}')
