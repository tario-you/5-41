# tone.py : the colour of a thing taken down to where it is used. The rifles came with orange varnish and a yellow rag round the stock: beside four hundred muddy men those read as mistakes in the picture (12-28, 7:36 AM, seen at the full size of his screen).
# The picture stays as it is, only what it is multiplied with changes: oiled walnut and blued steel, and a rag that has lain in the mud. -as=1,1,1: back as they came
import unreal, sys
E = unreal.EditorAssetLibrary; MEL = unreal.MaterialEditingLibrary; log = lambda *a: unreal.log('541| ' + ' '.join(map(str, a)))
# (.40, .50, .62 until 12-28, 4:17 PM: at the size his screen draws, the steel before his eye was the brightest thing in the field)
WOOD, RAG = (.21, .25, .29), (.42, .46, .74); given = next((tuple(float(x) for x in a[4:].split(',')) for a in sys.argv if a.startswith('-as=')), None)
for d in ('rifle/rifle', 'riflefar/riflefar', 'riflefar_sk/riflefar', 'riflebolt/riflebolt', 'bolt_action_rifle_7_62/bolt_action_rifle_7_62'):
    for n, c in (('bolt_action_rifle_7_62', WOOD), ('bolt_action_rifle_7_62_accesories', RAG)):
        p = f'/Game/Props/{d}/Materials/{n}'
        if not E.does_asset_exist(p): continue
        m = E.load_asset(p); c = given or c; k = type(m).__name__
        if isinstance(m, unreal.MaterialInstanceConstant):
            names = [str(x) for x in MEL.get_vector_parameter_names(m)]; q = next((x for x in names if 'BaseColor' in x.replace(' ', '')), None)
            if not q: log('no colour to set in', p, names); continue
            was = MEL.get_material_instance_vector_parameter_value(m, q); MEL.set_material_instance_vector_parameter_value(m, q, unreal.LinearColor(*c, 1)); MEL.update_material_instance(m); [MEL.set_material_instance_scalar_parameter_value(m, str(x), .55) for x in MEL.get_scalar_parameter_names(m) if 'metallicfactor' in str(x).replace(' ', '').lower() and n == 'bolt_action_rifle_7_62' and not given]; log('numbers', [str(x) for x in MEL.get_scalar_parameter_names(m)]); MEL.update_material_instance(m); log(k, p, q, 'was', [round(x, 2) for x in (was.r, was.g, was.b)], 'is', c, 'saved', E.save_asset(p, False))
        else: log('it is a', k, p)
log('tone done')
