# notes.py : two bank notes of no country, printed ornament only, no letter and no figure: a for his side (blue, 160 x 95), b for hers (brown, 140 x 90)
import numpy as np, sys
from PIL import Image, ImageFilter
def note(w,h,ink,ink2,paper,seed,out):
    s=2; W,H=w*s,h*s; y,x=np.mgrid[0:H,0:W].astype(np.float32); u=x/W; v=y/H; a=W/H; R=np.random.default_rng(seed); px=1.0/H
    line=lambda d,t:np.clip(1-np.abs(d)/t+.5,0,1); D=np.zeros((H,W),np.float32); E=D.copy()
    def rose(cx,cy,r,n,k,t=.0022):   # a guilloche rosette
        o=np.zeros_like(D); dx=(u-cx)*a; dy=v-cy; q=np.hypot(dx,dy); th=np.arctan2(dy,dx)
        for i in range(k): o=np.maximum(o,line(q-r*(.55+.10*i/k*2+.24*np.sin(n*th+i*2*np.pi/k)),t))
        return np.where(q<r*1.05,o,0)
    m=np.minimum(np.minimum(u*a,(1-u)*a),np.minimum(v,1-v))   # how far from the edge
    for q,t in ((.035,.004),(.047,.0016),(.150,.0016),(.160,.004)): D=np.maximum(D,line(m-q,t))
    band=(m>.050)&(m<.148); along=np.where(np.minimum(v,1-v)<np.minimum(u*a,(1-u)*a),u*a,v)
    for i in range(6): D=np.maximum(D,np.where(band,line((m-.099)-.040*np.sin(along*46+i*np.pi/3),.0024),0))
    ins=m>.162
    for i in range(46): E=np.maximum(E,np.where(ins,line(((v*46+.9*np.sin(u*a*9+v*3)+.5*np.sin(u*a*23))%1-.5)/46,.0011),0)); break
    for cx in (.225,.775): D=np.maximum(D,np.where(ins,rose(cx,.5,.27,12,7),0)); D=np.maximum(D,np.where(ins,rose(cx,.5,.15,8,5),0))
    cx,cy=.5,.5; dx=(u-cx)*a; dy=v-cy; ov=np.hypot(dx/.23,dy/.31); D=np.maximum(D,line((ov-1)*.25,.006)); D=np.maximum(D,line((ov-1.07)*.25,.002)); inside=ov<1
    # in the oval: a sower's field, a sun, hatched as an engraver would
    hat=line(((v*120)%1-.5)/120,.0016); sun=np.hypot(dx,dy+.09)<.075; ray=line(np.sin(np.arctan2(dy+.09,dx)*24)*.02,.006)*(np.hypot(dx,dy+.09)>.09)*(np.hypot(dx,dy+.09)<.19); hill=dy>.045+.03*np.sin(dx*13); fur=line(((dx/(dy+.02)*3.2)%1-.5)/9,.022)
    pic=np.where(hill,np.maximum(fur*.9,hat*.5),np.where(sun,0,np.maximum(ray,hat*.45))); D=np.where(inside,pic,D); E=np.where(inside,0,E)
    P=np.array(paper,np.float32)[None,None]; I=np.array(ink,np.float32)[None,None]; J=np.array(ink2,np.float32)[None,None]; c=P*(1-.30*E[...,None])+J*.30*E[...,None]; tint=np.where(ins,.16,.08)[...,None]; c=c*(1-tint)+J*tint; c=c*(1-.88*D[...,None])+I*.88*D[...,None]; soil=np.asarray(Image.fromarray((R.random((24,40))*255).astype(np.uint8)).resize((W,H),Image.BICUBIC),np.float32)/255; c*=(.90+.14*soil)[...,None]; Image.fromarray(np.clip(c,0,255).astype(np.uint8)).resize((w,h),Image.LANCZOS).save(out,quality=93)
o=sys.argv[1]; note(1024,608,(28,52,104),(96,128,176),(222,220,206),1,o+'/note_a_diff.jpg'); note(1024,658,(92,44,22),(178,128,84),(226,214,188),2,o+'/note_b_diff.jpg')
