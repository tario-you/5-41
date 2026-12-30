# why.py NAME APP.app : the places where the mixing thread stood when the engine had nothing to give, named, the most frequent first
import sys,subprocess,collections
X='/tmp/541/541u/sound/game/'; n,app=sys.argv[1:3]; L=[l.split() for l in open(X+n+'.f32.why')]; at=sorted({w[1:] for l in L for w in l[2:] if w[0]=='@'}); N={}
if at:
    o=subprocess.run(['xcrun','atos','-o',app+'/Contents/MacOS/FiveFortyOne','-arch','arm64','-l','0x100000000']+[hex(0x100000000+int(a,16)) for a in at],capture_output=True,text=True).stdout.splitlines(); N={a:s.split(' (in ')[0][:110] for a,s in zip(at,o)}
c=collections.Counter()
for l in L: c[(l[1],tuple(N.get(w[1:],w) if w[0]=='@' else w for w in l[2:]))]+=1
print(n,len(L),'times')
for (s,k),m in c.most_common(int(sys.argv[3]) if len(sys.argv)>3 else 6): print(f'== {m} times, state {s} (1 runs, 2 stopped, 3 waits, 4 waits hard)'); print('\n'.join('     '+f for f in k[:16]))
