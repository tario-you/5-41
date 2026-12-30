# blender -b --python grade.py -- IN.npy OUT.png REF.png [k=v] : the browser game's own final grade, so only the light differs
import sys, bpy, numpy as np
a=sys.argv[sys.argv.index('--')+1:]; IN,OUT,REF=a[:3]; A=dict(x.split('=') for x in a[3:]); g=lambda k,d:float(A.get(k,d)); a=np.load(IN).astype(np.float32); H,W=a.shape[:2]; a=np.nan_to_num(np.clip(a,0,400))
import os
if os.path.exists(IN.replace('.npy','_d.npy')) and g('fogd',.019)>0:
    z=np.load(IN.replace('.npy','_d.npy'))[...,None]; k=np.where(z>.01,1-np.exp(-(z*g('fogd',.019))**2),0); a=a*(1-k)+k*np.array([.159,.122,.093],np.float32)*g('fogk',1.18)
def box(x,r,ax):
    n=x.shape[ax]; c=np.cumsum(np.concatenate([np.zeros_like(np.take(x,[0],ax)),x],ax),ax,dtype=np.float64); i=np.arange(n); hi=np.minimum(i+r+1,n); lo=np.maximum(i-r,0); d=(hi-lo).astype(np.float64); sh=[1,1,1]; sh[ax]=n; return ((np.take(c,hi,ax)-np.take(c,lo,ax))/d.reshape(sh)).astype(np.float32)
def blur(x,s):
    r=max(1,int(s))
    for _ in range(3): x=box(box(x,r,0),r,1)
    return x
s=W/1512; pre=g('pre',1); br=np.clip(a*pre-1.3,0,16); a=a*pre+g('bloom',.35)*sum(blur(br,q*s)*w for q,w in((6,.30),(14,.26),(32,.22),(72,.16)))
y,x=np.mgrid[0:H,0:W]; cx=(x+.5)/W-.5; cy=(y+.5)/H-.5; r2=cx*cx+cy*cy; t=np.clip((r2*1.35*2-.12)/.6,0,1); vig=(1-g('vig',.55)*(t*t*(3-2*t)))[...,None].astype(np.float32)
def fin(ex,a=a,vig=vig):
    c=a*ex*np.array([1,.879,.753],np.float32)**g('tint',1.)*vig; L=(c*np.array([.2126,.7152,.0722],np.float32)).sum(-1,keepdims=True); c=np.maximum(L+(c-L)*g('sat',.8),0)*1.25; c=np.clip(c*(2.51*c+.03)/(c*(2.43*c+.59)+.14),0,1); c=np.minimum(.18*(np.maximum(c,1e-5)/.18)**g('con',1.16),1); return c**(1/2.2)
ex=g('ex',0)
if not ex:
    r=bpy.data.images.load(REF); r.colorspace_settings.name='Non-Color'; q=np.empty(r.size[0]*r.size[1]*4,np.float32); r.pixels.foreach_get(q); q=q.reshape(r.size[1],r.size[0],4)[::4,::4,:3]; want=float(np.mean(q)); lo,hi=.02,60.
    for _ in range(16): ex=(lo*hi)**.5; m=float(np.mean(fin(ex,a[::4,::4],vig[::4,::4]))); lo,hi=(ex,hi) if m<want else (lo,ex)
    ex*=g('gain',1)
o=fin(ex); o=np.clip(o+(np.random.default_rng(1).random((H,W,1))-.5)*.06*g('grain',1),0,1); m=bpy.data.images.new('o',W,H); m.colorspace_settings.name='sRGB'; q=np.ones((H,W,4),np.float32); q[...,:3]=o[::-1]; m.pixels.foreach_set(q.ravel()); m.filepath_raw=OUT; m.file_format='PNG'; m.save(); print('GRADED exposure %.3f'%ex)
