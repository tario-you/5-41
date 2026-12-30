# theirs.py : everything on the grey side in one colour nobody of ours wears: dull navy wool, and helmet, mask and pack to match, scratched and caked with dried mud
# (his words, 12-28, 4:05 PM: "nothing makes sense graphics wise". Theirs were nearly black, ours nearly black brown, and both had the same olive paint on their helmets.) The wool is the one FFFight.cpp dyes them with, so a man is the same with and without its Dye. Pale blue (.29, .345, .42) came first and was gone in the haze at sixty metres; of six blues this one stands out there as much as our brown and keeps the most colour (12-28, 5:22 PM). Pure (.06, .11, .24) it looked like painted plastic once the haze was thinner; this has half its colour and is still told from our brown at sixty metres (blue over red 1.0 to 1.1 against .6 to .7; 6:24 PM)
import unreal
[unreal.SystemLibrary.execute_console_command(None, c) for c in ('Editor.AsyncTextureCompilation 0', 'Editor.AsyncSkinnedAssetCompilation 0', 'Editor.AsyncStaticMeshCompilation 0')]
E, MEL = unreal.EditorAssetLibrary, unreal.MaterialEditingLibrary; T = unreal.AssetToolsHelpers.get_asset_tools(); OUT = '/Game/People'; log = lambda *a: unreal.log('541| ' + ' '.join(map(str, a))); C = lambda *v: unreal.LinearColor(*v, 1)
def paint(name, parent, **kw):
    p = f'{OUT}/Mat/{name}'; mi = E.load_asset(p) if E.does_asset_exist(p) else T.create_asset(name, OUT + '/Mat', unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew()); MEL.set_material_instance_parent(mi, E.load_asset(f'{OUT}/Mat/{parent}'))
    for k, v in kw.items(): (MEL.set_material_instance_vector_parameter_value if isinstance(v, tuple) else MEL.set_material_instance_scalar_parameter_value)(mi, k, C(*v) if isinstance(v, tuple) else v)
    MEL.update_material_instance(mi); E.save_asset(p, False); return mi
WOOL = (.084, .109, .174); STEEL = tuple(v * .55 for v in WOOL)   # the same paint on steel shines, so it takes about half to look no lighter than the wool
KIT = {'metal': paint('MI_KitMetal_theirs', 'M_KitMetal', Colour=STEEL, Cover=0.0, Worn=.22, Caked=.60), 'iron': paint('MI_KitIron_theirs', 'M_KitIron', Colour=(.07, .085, .11)), 'cloth': paint('MI_KitCloth_theirs', 'M_KitCloth', Colour=(.048, .058, .080))}
for d in sorted({a.split('/')[3] for a in E.list_assets(OUT, True) if a.split('/')[3].startswith('enemy_')}):
    sk = E.load_asset(f'{OUT}/{d}/{d}'); mats = list(sk.get_editor_property('materials')); done = []
    for s in mats:
        k = str(s.get_editor_property('material_slot_name')).lower().split('kit_')[-1].split('.')[0]
        if k in KIT: s.set_editor_property('material_interface', KIT[k]); done.append(k)
    sk.set_editor_property('materials', mats); E.save_asset(f'{OUT}/{d}/{d}', False)
    mi = E.load_asset(f'{OUT}/Mat/MI_{d}_body'); MEL.set_material_instance_vector_parameter_value(mi, 'Wool', C(*WOOL)); [MEL.set_material_instance_scalar_parameter_value(mi, a, v) for a, v in (('Weave', 1.05), ('Fold', .82), ('Wet', .30), ('MudTop', 118.0), ('Grime', .9), ('Dirt', .28))]; MEL.set_material_instance_vector_parameter_value(mi, 'MudTint', C(1.25, 1.05, .80)); MEL.update_material_instance(mi); E.save_asset(mi.get_path_name().split('.')[0], False)
    h = f'{OUT}/{d}/{d}_helmet'
    if E.does_asset_exist(h): m = E.load_asset(h); m.set_material(0, KIT['metal']); E.save_asset(h, False); done.append('its own helmet')
    log('theirs', d, done)
log('theirs done')
