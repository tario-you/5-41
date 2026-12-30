# chain.py SCRIPT.py:arg,arg SCRIPT.py:arg ... : several of these one after another in one opening of the editor, which is most of what each of them costs
import unreal, sys, runpy, time, traceback
D = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()) + 'Tools/'
for j in sys.argv[1:]:
    n, _, a = j.partition(':'); t = time.time(); sys.argv = [n] + [x for x in a.split(',') if x]; unreal.log(f'541| ---- {n} {a}')
    try: runpy.run_path(D + n, run_name='__main__')
    except SystemExit: pass
    except Exception: unreal.log('541| BROKE ' + traceback.format_exc().replace('\n', ' / ')[-900:])
    unreal.log(f'541| ---- {n} took {time.time() - t:.0f} s'); unreal.SystemLibrary.collect_garbage()
