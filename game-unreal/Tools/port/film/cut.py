#!/usr/bin/env python3
# cut.py OUT.mp4 [SOUND.wav] : joins the shots that are there, in the order of shots.md, each cut to what the table gives it; writes cut.json (which shot stands where) for whoever makes the sound
import json,os,subprocess,sys
D='/tmp/541/541u/film/short/'; R=os.path.expanduser('~/Library/Application Support/Claude/scratch-workspaces/b5e2765b-741e-4e00-81d2-a47b6c9fffaf/e69b11d7-99c3-495e-9757-68e3a27b9976/scratch-2026-12-27-6a261f/movie/short/')
# name, from second, at most so many seconds (None: all of it), black before it
ORDER=json.load(open(D+'order.json')) if os.path.exists(D+'order.json') else [[n,0,None,0] for n in 's01 s02 s03 s04 s05 s06 s07 s08 s09 s10 s11 s12 s13 s14 s15 s16 s17a s17b s18 s19 s20 s21 s22 s23 s24 s25'.split()]
def long(f): return float(subprocess.run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',f],capture_output=True,text=True).stdout or 0)
import re
KNOWN=D+'run/edges.json'; EDGE=json.load(open(KNOWN)) if os.path.exists(KNOWN) else {}   # what a film was found to have, by its name, time and size: looked through once, not at every cut (12-29, 8:35 PM)
def edges(f):
    q=os.stat(f); key=f'{f} {q.st_mtime_ns} {q.st_size}'
    if key not in EDGE: EDGE[key]=edges0(f)
    return tuple(EDGE[key])
def edges0(f): # how much of it is black at the start and at the end
    L=long(f); e=subprocess.run(['ffmpeg','-hide_banner','-i',f,'-vf','blackdetect=d=0.03:pix_th=0.02:pic_th=0.995','-an','-f','null','-'],capture_output=True,text=True).stderr
    B=[(float(x),float(y)) for x,y in re.findall(r'black_start:([0-9.]+) black_end:([0-9.]+)',e)]
    return (B[0][1] if B and B[0][0]<.1 else 0),(L-B[-1][0] if B and B[-1][1]>L-.15 and B[-1][0]>.1 else 0)
from concurrent.futures import ThreadPoolExecutor
with ThreadPoolExecutor(2) as X_: list(X_.map(edges,sorted({D+o[0]+'.mp4' for o in ORDER if os.path.exists(D+o[0]+'.mp4')})))
json.dump(EDGE,open(KNOWN+'.new','w')); os.replace(KNOWN+'.new',KNOWN)
t=0; cut=[]; missing=[]
# an entry: [file, from second, at most so many seconds, black before it, {"as": the shot it stands for, "after": black after it, "dark": 1 its first black is meant and stays, "marks": {what is heard: second}}]. Black counts as part of its shot, so the sound stays on the picture
# every piece is made once (run/pieces, by its film, time, size, from and length) and then only laid one behind the other: a new cut costs its new shots alone, on two cores (12-29, 8:39 PM: the whole of it at every cut wanted five and stood still)
PC=D+'run/pieces/'; os.makedirs(PC,exist_ok=True); pieces=[]
def dark(d): pieces.append((None,0,round(d*30),PC+f'black-{round(d*30)}.h264'))
def film(f,a,L): q=os.stat(f); pieces.append((f,a,round(L*30),PC+f"{f[len(D):-4].replace('/','_')}-{q.st_mtime_ns}-{q.st_size}-{a}-{round(L*30)}.h264"))
def make(p):
    f,a,N,o=p
    if os.path.exists(o): return ''
    i=['-threads','1','-ss',f'{a}','-i',f] if f else ['-f','lavfi','-i','color=black:s=1280x720:r=30']
    r=subprocess.run(['ffmpeg','-v','error','-nostdin','-y']+i+['-an','-vf','fps=30,scale=1280:720,setsar=1,format=yuv420p,tpad=stop_mode=clone:stop_duration=1','-frames:v',str(N),'-c:v','libx264','-preset','veryfast','-crf','17','-bf','0','-g','60','-threads','2','-f','h264',o+'.new'],capture_output=True,text=True)
    if r.returncode==0: os.replace(o+'.new',o)
    return r.stderr
for name,a,most,black,*x in ORDER:
    x=dict(x[0]) if x else {}; as_=x.get('as',name); W_=x.pop('new',None)   # a film still to come that takes this one's place, with moments of its own
    if W_ and os.path.exists(D+W_['file']+'.mp4') and os.stat(D+W_['file']+'.mp4').st_mtime>=W_['since']: name=W_['file']; x={**x,**{k:v for k,v in W_.items() if k in ('marks','after')}}; a=0; most=None
    f=D+name+'.mp4'
    if not os.path.exists(f): missing.append(as_); continue
    b0,b1=edges(f); b0=0 if x.get('dark') else b0; a=round(max(a,b0),3); L=long(f)-a-b1; L=min(L,most) if most else L
    if L<=0.2: missing.append(as_); continue
    L=round(L*30)/30; af=x.get('after',0)
    if black: dark(black)
    film(f,a,L)
    if af: dark(af)
    q={'shot':as_,'file':name,'from':a,'at':round(t,3),'secs':round(black+L+af,3)}
    if x.get('marks') and os.stat(f).st_mtime>=x.get('since',0): q['marks']={m:(None if v is None else round(v+black,3)) for m,v in x['marks'].items()}
    t+=black+L+af
    if x.get('tail'): dark(x['tail']); t+=x['tail']   # black that belongs to nobody: the end
    cut.append(q)
json.dump({'length':round(t,3),'shots':cut,'missing':missing},open(R+'cut.json','w'),indent=1)
out=sys.argv[1]; snd=sys.argv[2] if len(sys.argv)>2 else None
with ThreadPoolExecutor(1) as X_: bad=[e for e in X_.map(make,list({p[3]:p for p in pieces}.values())) if e]
print(''.join(bad)[-600:]); assert all(os.path.exists(p[3]) for p in pieces)
json.dump([p[3] for p in pieces],open(D+'run/pieces.json','w'))   # what lies behind what, for small2.py
with open(D+'run/all.h264','wb') as o:
    for p in pieces: o.write(open(p[3],'rb').read())
r=subprocess.run(['ffmpeg','-v','error','-nostdin','-y','-r','30','-f','h264','-i',D+'run/all.h264']+(['-i',snd] if snd else [])+['-map','0:v']+(['-map','1:a','-c:a','aac','-b:a','192k','-shortest'] if snd else [])+['-c:v','copy','-movflags','+faststart',out],capture_output=True,text=True)
print(r.stderr[-600:]); print('%.1f s, %d shots, missing: %s'%(t,len(cut),' '.join(missing)))
