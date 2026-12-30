# stream.py : what fills most of the picture is there whole from the first frame. Its textures used to come in bit by bit: the mud was blurred for the first six to twelve seconds of a run
import unreal, sys
E = unreal.EditorAssetLibrary; log = lambda *a: unreal.log('541| ' + ' '.join(map(str, a))); mb = 0; k = 0; LK = '/Game/Look/Set/'
L = [LK + n for n in ('mud_c', 'mud_n', 'mud_p', 'canvas_c', 'canvas_n', 'tick_c')]
L += [f'/Game/Moments/{r}/scene/Textures/tex-{t}_{p}_jpg' for r, ts in (('Works', ('concrete_floor_worn_001', 'factory_brick', 'plaster_grey_04', 'worn_planks', 'corrugated_iron_02')), ('Ward', ('dirty_tiles', 'plaster_grey_04', 'dark_wooden_planks'))) for t in ts for p in ('diff', 'nor', 'arm')]
for q in L:
    t = E.load_asset(q)
    if not isinstance(t, unreal.Texture2D): log('NO texture', q); continue
    ok = True   # what is set already is not written again: the rooms' textures lie in the project's own Content, and a packing may be reading them
    if not t.get_editor_property('never_stream'): t.set_editor_property('never_stream', True); ok = E.save_asset(q, False)
    x, y = t.blueprint_get_size_x(), t.blueprint_get_size_y(); mb += x * y * 4 / 3 / 1e6; k += ok; ok or log('NO save', q)
log('there from the first frame:', k, 'of', len(L), 'textures, about', round(mb), 'MB at a byte a point')
import os; H__ = os.path.join(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()), 'Tools/place/')
if os.path.exists('/tmp/541/541u/place/wash/ready'): sys.argv = ['wash.py']; exec(compile(open(H__ + 'wash.py').read(), 'wash.py', 'exec'))   # the washing goes in the same sitting once its pictures have been looked at
