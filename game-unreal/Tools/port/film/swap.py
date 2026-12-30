# swap.py NAME... : puts the newest film of a shot into the finished track where its old piece lies, as long as it was (the sound is being mixed to that length)
import glob,os,re,subprocess,sys
S='/tmp/541/541u/film/short/'; P=S+'run/pieces/'; A=S+'run/all.h264'; b=open(A,'rb').read()
for n in sys.argv[1:]:
    q=os.stat(S+n+'.mp4'); olds=[p for p in glob.glob(P+n+'-*.h264') if f'-{q.st_mtime_ns}-' not in p]; hit=None
    for p in olds:
        o=open(p,'rb').read()
        if b.count(o)==1: hit=(p,o)
    if not hit: print(n,'old piece not found'); continue
    _,a,N=re.match(r'.*-(\d+)-([\d.]+)-(\d+)\.h264$',hit[0]).group(1,2,3); new=P+f'{n}-{q.st_mtime_ns}-{q.st_size}-{a}-{N}.h264'
    if not os.path.exists(new):
        subprocess.run(['ffmpeg','-v','error','-nostdin','-y','-threads','1','-ss',a,'-i',S+n+'.mp4','-an','-vf','fps=30,scale=1280:720,setsar=1,format=yuv420p,tpad=stop_mode=clone:stop_duration=1','-frames:v',N,'-c:v','libx264','-preset','veryfast','-crf','17','-bf','0','-g','60','-threads','2','-f','h264',new],check=True)
    b=b.replace(hit[1],open(new,'rb').read()); print(n,'in, from',a,N,'pictures')
open(A+'.new','wb').write(b); os.replace(A+'.new',A)
out=S+f"run/{os.environ.get('CUT','solved-1')}-full-silent.mp4"; subprocess.run(['ffmpeg','-v','error','-nostdin','-y','-r','30','-f','h264','-i',A,'-c:v','copy','-movflags','+faststart','-f','mp4',out+'.new'],check=True)
print('frames',subprocess.run(['ffprobe','-v','error','-count_packets','-show_entries','stream=nb_read_packets,duration','-of','csv=p=0',out+'.new'],capture_output=True,text=True).stdout.strip()); os.replace(out+'.new',out)
