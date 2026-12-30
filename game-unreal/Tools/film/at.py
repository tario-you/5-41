# at.py LOG… : how long every place took, and where it is now
import re,sys
for f in sys.argv[1:]:
    cur=None; last=0; out=[]
    try: L=open(f,errors='replace')
    except Exception as e: print('not there yet:',f.split('/')[-1]); continue
    say=''
    for l in L:
        m=re.search(r'LoadMap: /Game/Maps/(\w+)',l)
        if m:
            if cur: out.append((cur,round(last)))
            cur=m.group(1); last=0; continue
        m=re.search(r'541\| (?:([\d.]+) s, z|hands at ([\d.]+) s)',l)
        if m: last=float(m.group(1) or m.group(2))
        if '541| ' in l and 'hands at' not in l and 'frames a second' not in l: say=l.split('541| ')[1].strip()[:110]
    out.append((cur,round(last))); print(len(out),' '.join('%s %d'%o for o in out),'|',say)
