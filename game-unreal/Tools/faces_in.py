# faces_in.py [--dry] : the new men of the charge take their places in FFOpening.cpp and FFFight.cpp, in one stroke, once they are in Content with their moves
import os,sys,re
G=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); S=G+'/Source/FiveFortyOne/'; dry='--dry' in sys.argv
T7=['enemy_Military_Male_%s'%n for n in ('02','12','05','14','13','06','11')]; OURS=['masked_Military_Male_02','muffled_Military_Male_04']+['soldier_Military_Male_%d'%n for n in (11,12,13,14,15,16,17,18,20,21,22,23)]
gone=[]
for b in dict.fromkeys(T7+OURS+['soldier_Military_Male_24']):
    d='%s/Content/People/%s'%(G,b)
    for f in ('%s.uasset'%b,'Moves/MF_Rifle_Jog_Fwd.uasset','Moves/MM_Run_01.uasset','Moves/MM_Kneel.uasset'):
        if not os.path.exists(d+'/'+f): gone.append(b+'/'+f)
if gone: print(len(gone),'still missing, for instance',gone[:4]); (dry or sys.exit(2))
t=lambda n:'TEXT("%s")'%n
def once(s,a,b,n=1): assert s.count(a)==n,(s.count(a),a[:80]); return s.replace(a,b)
o=open(S+'FFOpening.cpp').read(); f=open(S+'FFFight.cpp').read()
teo='{TEXT("soldier_Military_Male_06"), TEXT("Teodor")'; new=teo.replace('Male_06','Male_24'); o=once(o,teo,new); f=once(f,teo,new)
o=once(o,'Theirs3[] = {TEXT("enemy_Military_Male_02"), TEXT("enemy_Military_Male_05"), TEXT("enemy_Military_Male_06")};','Theirs7[] = {'+', '.join(map(t,T7))+'};   // three in masks, four with faces (Tools/port/heads.txt)')
o=once(o,'Theirs3[0], Theirs3[1], Theirs3[2]}','TEXT("soldier_Military_Male_24"), '+', '.join('Theirs7[%d]'%i for i in range(7))+'}')
o=once(o,'TEXT("masked_Military_Male_02"), TEXT("muffled_Military_Male_04"), TEXT("soldier_Military_Male_01"), TEXT("masked_Military_Male_05"), TEXT("muffled_Military_Male_06"), TEXT("soldier_Military_Female_01")}',', '.join(map(t,OURS))+'}')
o=o.replace('Theirs3[i % 3]','Theirs7[i % 7]').replace('Theirs3','Theirs7'); left=re.findall(r'Theirs7\[[^\]]*\]',o); print('used as',sorted(set(left)))
if dry: print('would change both files'); sys.exit()
for n,s in (('FFOpening.cpp',o),('FFFight.cpp',f)):
    p=S+n; m=os.stat(p).st_mode; q=p+'.tmp'; open(q,'w').write(s); os.chmod(q,m); os.replace(q,p)
print('in')
