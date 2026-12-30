#!/usr/bin/env python3
# cut.py OUT.mp4 [SOUND.wav] : joins the shots that are there, in the order of shots.md, each cut to what the table gives it; writes cut.json (which shot stands where) for whoever makes the sound
import json,os,subprocess,sys
D='/tmp/541/541u/film/short/'; R=os.path.expanduser('~/Library/Application Support/Claude/scratch-workspaces/b5e2765b-741e-4e00-81d2-a47b6c9fffaf/e69b11d7-99c3-495e-9757-68e3a27b9976/scratch-2026-12-27-6a261f/movie/short/')
# name, from second, at most so many seconds (None: all of it), black before it
ORDER=json.load(open(D+'order.json')) if os.path.exists(D+'order.json') else [[n,0,None,0] for n in 's01 s02 s03 s04 s05 s06 s07 s08 s09 s10 s11 s12 s13 s14 s15 s16 s17a s17b s18 s19 s20 s21 s22 s23 s24 s25'.split()]
def long(f): return float(subprocess.run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',f],capture_output=True,text=True).stdout or 0)
import re
def edges(f): # how much of it is black at the start and at the end
    L=long(f); e=subprocess.run(['ffmpeg','-hide_banner','-i',f,'-vf','blackdetect=d=0.03:pix_th=0.02:pic_th=0.995','-an','-f','null','-'],capture_output=True,text=True).stderr
    B=[(float(x),float(y)) for x,y in re.findall(r'black_start:([0-9.]+) black_end:([0-9.]+)',e)]
    return (B[0][1] if B and B[0][0]<.1 else 0),(L-B[-1][0] if B and B[-1][1]>L-.15 and B[-1][0]>.1 else 0)
t=0; cut=[]; ins=[]; flt=[]; n=0; missing=[]; k=-1
# an entry: [file, from second, at most so many seconds, black before it, {"as": the shot it stands for, "after": black after it, "marks": {what is heard: second}}]. Black counts as part of its shot, so the sound stays on the picture
def dark(d): global n; flt.append(f'color=black:s=1280x720:r=30:d={d},format=yuv420p,setsar=1[v{n}]'); n+=1
for name,a,most,black,*x in ORDER:
    x=x[0] if x else {}; f=D+name+'.mp4'; as_=x.get('as',name)
    if not os.path.exists(f): missing.append(as_); continue
    b0,b1=edges(f); a=round(max(a,b0),3); L=long(f)-a-b1; L=min(L,most) if most else L
    if L<=0.2: missing.append(as_); continue
    L=round(L*30)/30; af=x.get('after',0)
    if black: dark(black)
    ins+=['-ss',f'{a}','-t',f'{L}','-i',f]; k+=1
    flt.append(f'[{k}:v]fps=30,scale=1280:720,setsar=1,format=yuv420p,tpad=stop_mode=clone:stop_duration=1,trim=duration={L},setpts=PTS-STARTPTS[v{n}]'); n+=1
    if af: dark(af)
    q={'shot':as_,'file':name,'from':a,'at':round(t,3),'secs':round(black+L+af,3)}
    if x.get('marks'): q['marks']={m:(None if v is None else round(v+black,3)) for m,v in x['marks'].items()}
    t+=black+L+af
    if x.get('tail'): dark(x['tail']); t+=x['tail']   # black that belongs to nobody: the end
    cut.append(q)
flt.append(''.join(f'[v{i}]' for i in range(n))+f'concat=n={n}:v=1[v]')
json.dump({'length':round(t,3),'shots':cut,'missing':missing},open(R+'cut.json','w'),indent=1)
out=sys.argv[1]; snd=sys.argv[2] if len(sys.argv)>2 else None
c=['ffmpeg','-v','error','-y']+ins+(['-i',snd] if snd else [])+['-filter_complex',';'.join(flt),'-map','[v]']+(['-map',f'{k+1}:a','-c:a','aac','-b:a','192k','-shortest'] if snd else [])+['-c:v','h264_videotoolbox','-b:v','5M','-pix_fmt','yuv420p','-movflags','+faststart',out]
r=subprocess.run(c,capture_output=True,text=True); print(r.stderr[-600:]); print('%.1f s, %d shots, missing: %s'%(t,len(cut),' '.join(missing)))
