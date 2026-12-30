# small grey pictures of every finished take, one file each, so that measuring can be repeated quickly. python thumbs.py OUTDIR FILE...
import sys, subprocess, pathlib
O=pathlib.Path(sys.argv[1]); O.mkdir(exist_ok=True)
for f in sys.argv[2:]:
    p=pathlib.Path(f); o=O/(p.parent.name+'_'+p.stem+'.gray')
    if o.exists() and o.stat().st_mtime>p.stat().st_mtime: continue
    t=o.with_suffix('.part'); subprocess.run(['nice','-n','15','ffmpeg','-nostdin','-v','error','-y','-threads','3','-i',f,'-vf','scale=64:36:flags=area,format=gray','-f','rawvideo',str(t)],check=True); t.rename(o); print(o.name,o.stat().st_size//2304,flush=True)
