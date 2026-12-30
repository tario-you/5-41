# chain.py SCRIPT:ARG,ARG SCRIPT:ARG ... : several of place/'s editor scripts in one sitting of the editor (its start is the slow part). One that fails does not stop the rest
import unreal, sys, os, traceback, time
H = os.path.join(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()), 'Tools/place/'); L = list(sys.argv[1:])
ALSO = '/tmp/541/541u/place/also'
if os.path.exists(ALSO): L += open(ALSO).read().split(); os.remove(ALSO)   # work that turned up while this sitting was still starting
for a in L:
    n, _, r = a.partition(':'); sys.argv = [H + n + '.py'] + [x for x in r.split(',') if x]; t = time.time()
    try: exec(compile(open(H + n + '.py').read(), n + '.py', 'exec'), {'__name__': '__main__', '__file__': H + n + '.py'}); unreal.log(f'541| done {n} {r} in {time.time() - t:.0f} s')
    except BaseException: unreal.log_error('541| FAILED ' + n + ' ' + traceback.format_exc()[-900:].replace('\n', ' / '))
