import sys,numpy as np; T=sys.argv[1]+'/'; m=sys.argv[2]; F=sys.argv[3:]
o=np.fromfile(T+m+'.out',np.float32).reshape(-1,2); P=[np.fromfile(T+f+'.pcm',np.int16).reshape(-1,2).astype(float) for f in F]; 
if m=='skip':   # what follows a key: the second one from its own first sample, and nothing of the first
    w=P[1]; k=next(i for i in range(int(13*48000),len(o)-48000) if np.abs(o[i+500:i+3000]-w[500:3000]).max()<2); d=np.abs(o[k+384:k+len(w)-9600]-w[384:-9600]).max(); print(f'  after the key the second begins with its first sample; largest difference from the movie {d:.0f} of 32768'); sys.exit()
w=np.concatenate(P); a=int(np.nonzero(np.abs(o).max(1))[0][0]); b=int(np.nonzero(np.abs(w).max(1))[0][0]); best=min(range(a-b-600,a-b+600),key=lambda k:np.abs(o[k+2000:k+4000]-w[2000:4000]).sum() if k+2000>=0 else 1e18)
j=len(P[0]); 
if m=='full':   # .6 s in which the engine got nothing: a hole there, then on without anything lost
    k=next(k for k in range(best,best+48000) if np.abs(o[k+j-3000:k+j+3000]-w[j-3000:j+3000]).max()<2); print(f'  after the {(k-best)/48000:.2f} s that failed it goes on where it stopped, over the cut without a difference'); sys.exit()
e=len(w)-4800; d=np.abs(o[best+384:best+e]-w[384:e]); print(f'  against the movie: largest difference {d.max():.0f} of 32768 from the first to the last tenth of a second, at the cut {np.abs(o[best+j-2000:best+j+2000]-w[j-2000:j+2000]).max():.0f}; loudness there {20*np.log10(np.sqrt((w[j-2000:j+2000]**2).mean())/32768):.0f} dB')
