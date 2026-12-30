# takes the flick out of a filmed take without filming: holds the last still picture over it (3 or 4 frames), re-encodes only the blocks of 12 frames it sits in, copies all the rest
# python still.py THUMBSDIR OUTDIR TAKE.mp4...   writes OUTDIR/NAME.mp4 and says what it did; the take itself is only read
import sys, subprocess, pathlib, numpy as np
sys.path.insert(0,str(pathlib.Path(__file__).parent)); import slide
FPS,GOP,X,Y=30,12,1920,1080; SZ=X*Y*3//2
def shots(txt):                                                     # a rifle kicks the view up and that is right
    out=[]
    for l in open(txt,encoding='utf8'):
        q=l.rstrip('\n').split('\t')
        if len(q)>2 and q[1]=='sfx' and q[2].startswith(('shot','boom')) and 'far' not in q[2]:
            try: out.append(float(q[0]))
            except ValueError: pass
    return np.array(out)
def plan(gray,txt):
    found,n=slide.run(gray); px=np.fromfile(gray,np.uint8).reshape(-1,slide.H,slide.Wd).astype(np.float32); sh=shots(txt); hold={}; said=[]
    for size,i,s0,S in sorted(found,key=lambda q:q[1]):
        t=i/FPS
        if len(sh) and np.abs(sh-t).min()<.12: said.append(f'{t:.2f} left (a bang)'); continue
        k0=1 if size>=20 and abs(S[1])>=4 else next(j for j in range(5) if S[j]==s0); g=S[k0]; A,B=px[i-1],px[i+k0]; u,v=(A[:slide.H-g],B[g:]) if g>0 else (A[-g:],B[:slide.H+g])
        if max(u.mean(),v.mean())>1.3*min(u.mean(),v.mean())+2: said.append(f'{t:.2f} left (light)'); continue      # the same wall must be as bright as before: a lamp that flares is no flick
        # the head runs for the end's height for one frame, 1-1/e of the way at 30 pictures a second, and then back: every frame about a third of the one before. A knock on the desk is not like that
        a,b,c=(abs(S[j]) for j in (0,1,2))
        gone=np.abs(px[i]-px[i-1]).mean(); back=np.abs(px[i+4]-px[i-1]).mean()          # before a plain wall no slide can be measured, but the picture is there and gone again
        if size<3 or (k0==0 and not (.2*a-1<=b<=.6*a+1 and c<=b) and not (size>=8 and back<.3*gone)): said.append(f'{t:.2f} left {S}'); continue
        k=min(range(1,6),key=lambda k:np.abs(px[i+k]-px[i-1]).mean())   # held until the picture comes nearest to where it was
        for j in range(k): hold[i+j]=i-1
        said.append(f'{t:.2f}+{k}'+(str(S).replace(' ','') if '-v' in sys.argv else ''))
    return hold,n,said
def frames(f,a,b):
    p=subprocess.run(['nice','-n','10','ffmpeg','-nostdin','-v','error','-ss',f'{max(0,a-.5)/FPS:.5f}','-i',f,'-frames:v',str(b-a),'-pix_fmt','yuv420p','-f','rawvideo','-'],capture_output=True,check=True).stdout
    assert len(p)==(b-a)*SZ,(f,a,b,len(p)/SZ); return [p[k*SZ:(k+1)*SZ] for k in range(b-a)]
def count(f): return int(subprocess.run(['ffprobe','-v','error','-count_packets','-select_streams','v','-show_entries','stream=nb_read_packets','-of','csv=p=0',f],capture_output=True,text=True).stdout.strip().strip(','))
def ext(f): return subprocess.run(['ffprobe','-v','error','-show_data','-show_entries','stream=extradata','-of','default=nw=1',f],capture_output=True,text=True).stdout
def packs(f): return [l.split(',')[-1].strip() for l in subprocess.run(['ffmpeg','-nostdin','-v','error','-i',f,'-map','0:v','-c','copy','-f','framemd5','-'],capture_output=True,text=True).stdout.splitlines() if not l.startswith('#')]
def one(f,thumbs,outdir):
    p=pathlib.Path(f); hold,n,said=plan(pathlib.Path(thumbs)/f'{p.parent.name}_{p.stem}.gray',p.with_suffix('.txt')); name=f'{p.parent.name}/{p.stem}'
    if not hold: print(name,'nothing to hold',said); return
    N=count(f); assert N==n,(name,N,n); blocks=sorted({k//GOP for k in hold}); O=pathlib.Path(outdir).resolve()/p.parent.name; O.mkdir(parents=True,exist_ok=True); parts=[]; lst=''; at=0
    for b in blocks:
        a,e=b*GOP,min(N,(b+1)*GOP); lo=min([a]+[hold[k] for k in range(a,e) if k in hold]); fr=frames(f,lo,e); part=O/f'{p.stem}.{b}.mp4'; parts.append(part)
        subprocess.run(['ffmpeg','-nostdin','-v','error','-y','-f','rawvideo','-pix_fmt','yuv420p','-s',f'{X}x{Y}','-r',str(FPS),'-i','-','-c:v','hevc_videotoolbox','-b:v','9M','-tag:v','hvc1','-pix_fmt','yuv420p','-video_track_timescale','15360',str(part)],input=b''.join(fr[hold.get(k,k)-lo] for k in range(a,e)),check=True)
        assert ext(str(part))==ext(f),(name,'other parameter sets')
        if a>at: lst+=f"file '{f}'\ninpoint {at/FPS:.6f}\noutpoint {a/FPS-.0002:.6f}\n"
        lst+=f"file '{part}'\n"; at=e
    if at<N: lst+=f"file '{f}'\ninpoint {at/FPS:.6f}\n"
    L=O/f'{p.stem}.cut'; L.write_text(lst); o=O/f'{p.stem}.mp4'
    subprocess.run(['ffmpeg','-nostdin','-v','error','-y','-f','concat','-safe','0','-i',str(L),'-map','0:v','-c','copy','-video_track_timescale','15360','-movflags','+faststart',str(o)],check=True)
    A,B=packs(f),packs(str(o)); same=sum(x==y for x,y in zip(A,B)); ok=len(A)==len(B) and all(x==y for k,(x,y) in enumerate(zip(A,B)) if k//GOP not in blocks)
    for q in parts+[L]: q.unlink()
    if not ok: o.unlink()
    print(name,'OK' if ok else 'BROKEN, not kept',f'{len(B)} of {len(A)} frames, {same} untouched, {len(hold)} held:',', '.join(said),flush=True)
if __name__=='__main__':
    for f in sys.argv[3:]:
        try: one(f,sys.argv[1],sys.argv[2])
        except Exception as e: print(f,'FAILED',repr(e)[:200],flush=True)
