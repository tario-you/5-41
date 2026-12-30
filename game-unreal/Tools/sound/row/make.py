# takes the very lines out of FFFilm.cpp and puts them into a small program with a make-believe sound engine
import re,sys,json,pathlib,numpy as np,soundfile as sf
S0=pathlib.Path(sys.argv[1]); T=pathlib.Path(sys.argv[2]); s=(S0/'five-forty-one/Source/FiveFortyOne/FFFilm.cpp').read_text().splitlines()
one=lambda k:next(l for l in s if k in l); meth='\n'.join(one(k) for k in ('USoundWaveProcedural* Wave() const','void Joins(const FRoll& R)','double Past() const','void Says(AFFStage* S, const FRoll& R)','void Quiet()')); mem=re.search(r'int64 Fed = 0, Base = 0; const FRoll\* Laid = nullptr;','\n'.join(s))[0]
line=one('co_await S->C.Until([=, &M]'); sync=re.search(r'if \(const double Pa = Sc->Past\(\);.*?Sc->Joins\(\*Then\); \}',line)[0]
(T/'lines.inc').write_text(mem+'\n'+meth+'\n'); (T/'sync.inc').write_text(sync+'\n'); print(len(meth),'and',len(sync),'letters of the real code')
C={q['shot']:q for q in json.loads((S0/'movie/short/cut.json').read_text())['shots']}; x,_=sf.read(S0/'movie/short/sound.wav',dtype='int16'); L=sys.argv[3].split('+'); 
for n in L: q=C[n]; a=int(round(q['at']*48000)); x[a:a+int(round(q['secs']*48000))].tofile(T/f'{n}.pcm')
