# plan3.py : where everything stands in the round picture, in dots, without a render
import numpy as np, sys, math
sys.path.insert(0,'/tmp/541/541u/faces/rig'); import body as b; from PIL import Image, ImageDraw
Z=np.load('/tmp/541/541u/faces/rig/three.npz'); r=b.ref(); V=Z['V']; mats=Z['mats']; FM=Z['FM']; F=Z['F']; ph,ep,see,cx,cz=(float(x) for x in sys.argv[1].split(',')); wy0,wy1,wz0,wz1=(float(x) for x in sys.argv[2].split(',')); lx,ly=(float(x) for x in sys.argv[3].split(',')); fr=[int(x) for x in sys.argv[4].split(',')]; phi,eps=math.radians(ph),math.radians(ep)
def pr(p): p=np.asarray(p,float); d=93-p[...,0]; return np.stack([p[...,1]+d*math.tan(phi), p[...,2]+d*math.tan(eps)],-1)
S=360; sc=S/see; px=lambda q: ((-(q[...,0]-cx))*sc+S/2, (-(q[...,1]-cz))*sc+S/2); col={'body':(230,170,130),'hair':(60,40,30),'coat':(60,70,90),'fur':(90,60,40),'handsfine':(230,170,130)}; im=Image.new('RGB',(S*4,S*2))
for n,k in enumerate(fr):
    I=Image.new('RGB',(S,S),(40,42,48)); d=ImageDraw.Draw(I); x0,t=px(np.array([wy1,wz1])); x1,u_=px(np.array([wy0,wz0])); d.rectangle((x0,t,x1,u_),fill=(120,105,80)); o=[]
    for i,m in enumerate(mats):
        u=np.unique(F[FM==i]); o+=[(V[k][j],col.get(str(m),(100,100,100)),2) for j in u[::(12 if m=='fur' else 3)]]
    o+=[(p,(150,140,90),2) for p in b.skin(Z['P'][k],Z['R'][k],r)[::3]]; o+=[(np.array([-17.5+5*i,38.5+5*j,77+h]),(230,225,200) if j<4 else (30,22,18),3) for i in range(8) for j in range(8) for h in (0,3) if (i*7+j*3)%5==0]; o.sort(key=lambda t:t[0][0])
    for p,c,w in o: a,e=px(pr(p)); d.ellipse((a-w,e-w,a+w,e+w),fill=c)
    for p,c,h in ((Z['LP'][k],(255,190,60),24),((lx,ly,75.5),(255,230,120),40)): a,e=px(pr(p)); a2,e2=px(pr(np.add(p,(0,0,h)))); d.rectangle((a-7*sc,e2,a+7*sc,e),outline=c,width=2)
    for bz in (wz0+37,wz0+74): a,e=px(np.array([wy1,bz+1.2])); c_,_=px(np.array([wy0,bz])); d.rectangle((a,e-3,c_,e+3),fill=(200,200,190))
    a,_=px(np.array([(wy0+wy1)/2,0])); d.rectangle((a-6,t,a+6,u_),fill=(200,200,190)); d.ellipse((2,2,S-2,S-2),outline=(255,0,0)); d.text((8,8),str(k)); im.paste(I,(S*(n%4),S*(n//4)))
im.save('/tmp/541/541u/faces/rig/look3-plan.png')
