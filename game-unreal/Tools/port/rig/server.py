# server.py [minutes] : an Unreal without a window that stays open and does what is laid into the box, one file after another, so that a try takes seconds and not the minutes of a start. NAME.run.py in, NAME.out out; a file called stop ends it
import unreal, os, sys, time, traceback, io, contextlib
BOX = '/tmp/541/541u/faces/rig'; T0 = time.time(); MOST = 60 * float(sys.argv[1] if len(sys.argv) > 1 else 40); ALL = {'unreal': unreal, 'BOX': BOX}
open(BOX + '/up', 'w').write(str(os.getpid())); unreal.log('541| the box is open')
while time.time() - T0 < MOST and not os.path.exists(BOX + '/stop'):
    for f in sorted(x for x in os.listdir(BOX) if x.endswith('.run.py')):
        s = open(f'{BOX}/{f}', encoding='utf8').read(); os.rename(f'{BOX}/{f}', f'{BOX}/{f[:-7]}.done.py'); b = io.StringIO(); t = time.time()
        with contextlib.redirect_stdout(b):
            try: exec(compile(s, f, 'exec'), ALL)
            except BaseException: print(traceback.format_exc())
        open(f'{BOX}/.{f[:-7]}.out', 'w').write(b.getvalue() + f'\n[{time.time() - t:.1f} s]\n'); os.rename(f'{BOX}/.{f[:-7]}.out', f'{BOX}/{f[:-7]}.out')
    time.sleep(.15)
for x in ('up', 'stop'): os.path.exists(f'{BOX}/{x}') and os.remove(f'{BOX}/{x}')
