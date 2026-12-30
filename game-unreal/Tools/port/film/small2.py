#!/usr/bin/env python3
# small2.py NAME [CRF] : one small enough to send (under 30 MiB). Every piece of the cut is made small once and kept (run/small), so a new version costs its new shots alone (12-29, 9:28 PM: the whole of it at every version stood still for minutes on a full Mac)
import json,os,subprocess,sys
from pathlib import Path
D='/tmp/541/541u/film/short/run/'; M=os.path.expanduser('~/Library/Application Support/Claude/scratch-workspaces/b5e2765b-741e-4e00-81d2-a47b6c9fffaf/e69b11d7-99c3-495e-9757-68e3a27b9976/scratch-2026-12-27-6a261f/movie/short/'); N=sys.argv[1]; Q=sys.argv[2] if len(sys.argv)>2 else '32'
O=D+'small/'; os.makedirs(O,exist_ok=True); L=json.load(open(D+'pieces.json')); small=lambda p: O+Path(p).stem+f'-q{Q}.h264'; run=lambda *a: subprocess.run(['ffmpeg','-v','error','-nostdin','-y',*a],check=True)
for p in dict.fromkeys(L):
    if not os.path.exists(small(p)): run('-threads','1','-r','30','-f','h264','-i',p,'-c:v','libx264','-preset','faster','-crf',Q,'-maxrate','2500k','-bufsize','4000k','-pix_fmt','yuv420p','-bf','0','-g','90','-threads','2','-f','h264',small(p)+'.new'); os.replace(small(p)+'.new',small(p))
with open(D+'small.h264','wb') as o:
    for p in L: o.write(open(small(p),'rb').read())
print('picture', os.path.getsize(D+'small.h264')>>10, 'KiB', flush=True)
if '--dry' not in sys.argv: run('-r','30','-f','h264','-i',D+'small.h264','-i',M+'sound.wav','-map','0:v','-map','1:a','-c:v','copy','-c:a','aac','-b:a','96k','-movflags','+faststart',M+N+'.new.mp4'); os.replace(M+N+'.new.mp4',M+N+'.mp4'); print(os.path.getsize(M+N+'.mp4'),'bytes')
