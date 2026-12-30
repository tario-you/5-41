# bring.py FEETFOLDER LANTERNFOLDER [-fresh] : the orderly with his feet and the lantern, in one start of the editor. SLOT=in4 Tools/ue.sh NAME walk/bring.py ...
import sys, os, runpy, unreal, traceback
here = os.path.join(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()), 'Tools/walk'); A = [a for a in sys.argv[1:] if not a.startswith('-')]; F = [a for a in sys.argv[1:] if a == '-fresh']; bad = 0
LAMP = os.path.join(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_content_dir()), 'Props/lantern/lantern.uasset'); R = A[0] + '/READY'; lit = os.path.exists(LAMP) and os.path.exists(R) and os.path.getmtime(LAMP) > os.path.getmtime(R)   # in already, since this gathering
if lit: unreal.log('541| lantern is in already')
for n, a in (() if lit else (('lantern_in.py', [A[1] + '/lantern.fbx', A[1] + '/textures']),)) + (('orderly_in.py', [A[0]] + F),):
    sys.argv = [n] + a
    try: runpy.run_path(os.path.join(here, n), run_name='__main__')
    except Exception: bad += 1; unreal.log_error('541| ' + n + ' ' + traceback.format_exc().replace('\n', ' / ')[-900:])
unreal.log(f'541| brought, {bad} of them failed')
