# mudside.py : the mud on upright things (bags, boards, bricks) laid on from the side they look to. From above and slanted, as it was, it was drawn out into grey streaks (12-28, 1:42 PM)
import unreal
log = lambda *a: unreal.log('541| ' + ' '.join(map(str, a))); E = unreal.EditorAssetLibrary; MEL = unreal.MaterialEditingLibrary
NEW = "float3 a=abs(Parameters.TangentToWorld[2]); return (a.z>.62?P.xy+P.z*float2(.13,.21):a.x>a.y?P.yz+P.x*float2(.13,.21):P.xz+P.y*float2(.13,.21))/800.;"
for path in ('/Game/Look/Set/M_SetThing',):
    m = E.load_asset(path); n = 0
    for x in unreal.ObjectIterator(unreal.MaterialExpressionCustom):
        if x.get_path_name().startswith(m.get_path_name()) and 'float2(.71,.37)' in str(x.get_editor_property('code')): x.set_editor_property('code', NEW); n += 1
    log('mud from the side in', path, n, 'places'); assert n, 'nothing to change'
    MEL.recompile_material(m); E.save_asset(path, False)
