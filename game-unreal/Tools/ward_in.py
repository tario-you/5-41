# ward_in.py : what ward_things.py made, into the game at /Game/Props, each with the surface it is of. The saw is clean steel with somebody on it, its handle polished by hands, the stretcher ash and wet canvas
import unreal, os; E, MEL = unreal.EditorAssetLibrary, unreal.MaterialEditingLibrary; here = os.path.dirname(os.path.abspath(__file__)); W = ['bonesaw', 'stretcher', 'ampoule', 'breadslice', 'shard0', 'shard1', 'shard2', 'pen']; import sys; W = [a for a in sys.argv[1:] if a in W] or W; sys.argv = ['props.py', *W, '-fresh']; exec(open(here + '/props.py').read())
T = unreal.AssetToolsHelpers.get_asset_tools()
def find(n):   # one of the first game's surfaces as the battlefield has them, or a picture made for it
    for q in (f'/Game/Moments/Set/scene/Textures/tex-{n}_jpg', '/Game/Look/Set/tex_' + n, '/Game/Look/Set/' + n):
        if E.does_asset_exist(q): return E.load_asset(q)
    log('no picture called', n)
def surface(k, colour, normal, parts, tint, tint2, **num):
    q = '/Game/Look/Kit/MI_' + k; mi = E.load_asset(q) if E.does_asset_exist(q) else T.create_asset('MI_' + k, '/Game/Look/Kit', unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew()); MEL.set_material_instance_parent(mi, E.load_asset('/Game/Look/Set/M_SetThing'))
    for s, n in (('Colour', colour), ('Normal', normal), ('Parts', parts)): g = find(n); g and MEL.set_material_instance_texture_parameter_value(mi, s, g)
    for s, v in (('Tint', tint), ('Tint2', tint2)): MEL.set_material_instance_vector_parameter_value(mi, s, unreal.LinearColor(*v, 1))
    for s, v in dict(Muddy=-3.0, VertexK=0.0, Shift=0.0, **num).items(): MEL.set_material_instance_scalar_parameter_value(mi, s, v)
    MEL.update_material_instance(mi); E.save_asset(q, False); return mi
steel = surface('steel', 'metal_plate_diff', 'metal_plate_nor', 'metal_plate_arm', (.92, .93, .95), (.5, .4, .3), Tile=2.6, Sat=.12, MetalK=.92, RoughK=.62, Deep=.6, Shine=.5); iron = E.load_asset('/Game/Look/Set/MI_iron')
wood = surface('handle', 'dark_wooden_planks_diff', 'dark_wooden_planks_nor', 'dark_wooden_planks_arm', (.62, .40, .27), (.9, .7, .5), Tile=2.2, Sat=.8, RoughK=.62, Deep=.8, Shine=.5); ash = surface('ash', 'worn_planks_diff', 'worn_planks_nor', 'worn_planks_arm', (.78, .66, .50), (.9, .8, .6), Tile=1.4, Sat=.7, RoughK=.85, Deep=.9)
canvas = surface('litter', 'canvas_c', 'canvas_n', 'poly_wool_herringbone_arm', (.62, .56, .42), (.4, .3, .2), Tile=1.3, Sat=.8, RoughK=1.0, Deep=1.1, Shine=.15); brass, blood, loaf = [E.load_asset('/Game/Look/' + n) for n in ('M_Brass', 'M_Meat', 'M_Loaf')]
for n, L in dict(bonesaw=[steel, wood, brass, blood], stretcher=[ash, canvas, iron], shard0=[iron], shard1=[iron], shard2=[iron], breadslice=[None, loaf], pen=[None, brass]).items():
    if n not in W: continue
    s = E.load_asset(f'/Game/Props/{n}/{n}')
    for i, sl in enumerate(s.static_materials): k = int(str(sl.material_slot_name)[-1]) if str(sl.material_slot_name)[-1].isdigit() else i; L[k] and s.set_material(i, L[k])
    E.save_asset(f'/Game/Props/{n}/{n}', False); log(n, 'wears', [str(m.material_slot_name) + ':' + (m.material_interface.get_name() if m.material_interface else '-') for m in s.static_materials])
log('the ward has its things')
