# paint.py : soldier 05 was made to wear a helmet: where hair should be his skin is painted black. Short brown hair and a hairline instead, painted where every point of the head lies
from body import *
from PIL import Image
G="./Art/people/soldier_Military_Male_05_"
im=np.array(Image.open(G+'colour2.png').convert('RGB')).astype(np.float32)/255; S=im.shape[0]; UV=D['uv'].astype(float); hd=np.isin(JJ[:,0],[i for i,n in enumerate(NAMES) if 'Head' in n or 'Neck' in n or n.startswith('Bip01 R') and not n.startswith('Bip01 R ') or n.startswith('Bip01 L') and not n.startswith('Bip01 L ') or n.startswith('Bip01 M')]); tri=np.nonzero(hd[T].all(1))[0]; pos=np.full((S,S,3),np.nan,np.float32)
flip=True
for t in tri:
    uv=UV[t]; p=V0[T[t]]; q=np.stack([uv[:,0]*S,(1-uv[:,1])*S],1); lo=np.floor(q.min(0)-1).astype(int).clip(0,S-1); hi=np.ceil(q.max(0)+1).astype(int).clip(0,S-1); xs,ys=np.meshgrid(np.arange(lo[0],hi[0]+1),np.arange(lo[1],hi[1]+1)); a,b,c=q; d=(b[0]-a[0])*(c[1]-a[1])-(c[0]-a[0])*(b[1]-a[1])
    if abs(d)<1e-6: continue
    u=((xs+.5-a[0])*(c[1]-a[1])-(c[0]-a[0])*(ys+.5-a[1]))/d; v=((b[0]-a[0])*(ys+.5-a[1])-(xs+.5-a[0])*(b[1]-a[1]))/d; m=(u>=-.03)&(v>=-.03)&(u+v<=1.03); pos[ys[m],xs[m]]=p[0]+u[m][:,None]*(p[1]-p[0])+v[m][:,None]*(p[2]-p[0])
ok=~np.isnan(pos[...,0]); P=np.nan_to_num(pos); H=IX['Bip01 Head']; eye=(D['head'][IX['Bip01 REye']]+D['head'][IX['Bip01 LEye']])/2; top=V0[hd][:,2].max(); print('eyes',eye.round(1),'top',round(float(top),1),'painted points',int(ok.sum()))
np.save(B+'headpos.npy',P.astype(np.float32)); np.save(B+'headok.npy',ok)
dark=(im.max(-1)<.16)&ok; print('black on the head',int(dark.sum()),'z',P[dark][:,2].min().round(1),P[dark][:,2].max().round(1),'front lowest',P[dark&(P[...,1]>eye[1]-1)][:,2].min().round(1))
from scipy.ndimage import gaussian_filter, map_coordinates
rng=np.random.default_rng(3); x,y,z=P[...,0],P[...,1],P[...,2]; yc=eye[1]-9; az=np.degrees(np.arctan2(np.abs(x),y-yc)); side=np.sign(x)
def noise1(u,k,seed): r=np.random.default_rng(seed).random(4096); f=u*k; i=np.floor(f).astype(int); w=f-i; w=w*w*(3-2*w); return r[i%4096]*(1-w)+r[(i+1)%4096]*w
def noise2(u,v,seed): r=np.random.default_rng(seed).random((1024,1024)); i,j=np.floor(u).astype(int),np.floor(v).astype(int); a,b=u-i,v-j; a=a*a*(3-2*a); b=b*b*(3-2*b); g=lambda p,q:r[p%1024,q%1024]; return (g(i,j)*(1-a)+g(i+1,j)*a)*(1-b)+(g(i,j+1)*(1-a)+g(i+1,j+1)*a)*b
line=np.where(az<95, eye[2]+5.7+.9*np.exp(-((az-38)/12)**2)-.25*np.exp(-(az/9)**2), 0); line=line+.55; line=np.where(az>=44, np.minimum(line, eye[2]+7.0-(az-44)*.62), line); s=az*side
j=(noise2(s*3.2+500,z*.35+90,1)-.5)*1.5+(noise2(s*9+500,z*.6+30,2)-.5)*1.0; h=np.clip((z-line+j*.75)/1.0+.35,0,1); h=h*h*(3-2*h)
low=ok&~dark&(az<35)&(z>eye[2]+2.6); skin_=np.median(im[low],0) if low.any() else np.array([.72,.52,.42]); sd=ok&(im.max(-1)<.38)&~dark&(az>75)&(z>eye[2]-3); side_=np.median(im[sd],0); print('forehead',skin_.round(2),int(low.sum()),'side hair',side_.round(2),int(sd.sum()))
w=np.hypot(x,y-(yc-1)); ph=np.degrees(np.arctan2(x,y-(yc-1))); dz=np.sqrt(w*w+(z-top)**2); st=.55*noise2(ph*2.6+900+2*noise2(ph*.3+9,dz*.6+4,7),dz*.7+50,4)+.45*noise2(ph*6.5+900,dz*1.4+80,5); hair=(np.array([.150,.108,.075])*.55+side_*.45)[None,None]*(.45+1.15*st)[...,None]
m1=noise2(x*9+400,z*9+100,8)-.5; m2=noise2(x*2+400,z*2+70,9)-.5; sk=skin_[None,None]*(1+.05*m1+.07*m2)[...,None]*np.array([1,.985,.97]); sk=sk*(1-.10*np.clip((z-line+2.2)/2.2,0,1))[...,None]
new=sk*(1-h[...,None])+hair*h[...,None]; k=gaussian_filter(dark.astype(np.float32),7); k=np.clip(k*7,0,1); out=im*(1-k[...,None])+new*k[...,None]
# out to the edge of every piece, so that no black runs in at the seams
from scipy.ndimage import distance_transform_edt
hq=np.zeros((S,S),bool); hq[S//2:,S//2:]=True; d,(iy,ix)=distance_transform_edt(~ok,return_indices=True); rim=hq&~ok&(d<14); out[rim]=out[iy[rim],ix[rim]]
# cuffs, collar and pockets carried the old spotted cloth in the head's half of the picture: plain cloth there too
khaki=np.median(im[S//2+200:S//2+1200,300:1700].reshape(-1,3),0); rest_=hq&~ok&(d>=14); g_=im[S//2+100:S-900,100:S//2-100]; til=np.tile(g_,(2,2,1))[:S//2,:S//2]; full_=np.zeros_like(out); full_[S//2:,S//2:]=til; out[rest_]=full_[rest_]
Image.fromarray((out.clip(0,1)*255).astype(np.uint8)).save(G+'colour3.png'); Image.fromarray((out[S//2:,S//2:].clip(0,1)*255).astype(np.uint8)).resize((900,900)).save(B+'look/head3.jpg')
