# knit.py : the stitches of the shawl as a picture that repeats (8 x 8 stitches), and the threads of its fringe -> knit_normal.png, knit_colour.png, fringe.png
import numpy as np; from PIL import Image; B='/tmp/541/541u/faces/her/'; n=8; S=1024; c=S//n; y,x=np.mgrid[0:S,0:S]/c; r=np.random.default_rng(4); H=np.zeros((S,S)); Cc=np.zeros((S,S)); jit=r.normal(0,.05,(n,n,2))
for i in range(-1,n+1):
    for j in range(n):
        for s in (-1,1):
            jx,jy=jit[i%n,j]; cx,cy=j+.5+s*.22+jx,i+.5+jy; a=s*.42; dx,dy=x-cx,y-cy; dx=(dx+n/2)%n-n/2; u=dx*np.cos(a)+dy*np.sin(a); v=-dx*np.sin(a)+dy*np.cos(a); d=np.sqrt((u/.235)**2+(v/.66)**2); h=np.sqrt(np.clip(1-d**2,0,1)); tw=.10*np.sin((v*5.2+u*7)*3.14); h=h*(1+tw*(h>0)); H=np.maximum(H,h*(1-.12*v)); Cc=np.maximum(Cc,h)
fz=r.normal(0,1,(S,S)); F=np.fft.fft2(fz); fx=np.hypot(*np.meshgrid(np.fft.fftfreq(S),np.fft.fftfreq(S))); fz=np.real(np.fft.ifft2(F*np.exp(-(fx/.10)**2))); fz/=fz.std(); H2=H+.035*fz; k=11.; gy,gx=np.gradient(H2,1/c); gx,gy=gx*.26,gy*.26; L=np.sqrt(gx*gx+gy*gy+1); N=np.stack([-gx/L,gy/L,1/L],-1); Image.fromarray(((N+1)*127.5).clip(0,255).astype(np.uint8)).save(B+'knit_normal.png')
col=(.30+.70*Cc**.7)*(1+.10*fz); Image.fromarray((col*200).clip(0,255).astype(np.uint8)).convert('RGB').save(B+'knit_colour.png')
W,Hh=1024,256; m=np.zeros((Hh,W)); yy=np.linspace(0,1,Hh)
for t in range(26):
    x0=(t+.5)/26*W; wob=np.cumsum(r.normal(0,.5,Hh)); wob=np.convolve(np.r_[[wob[0]]*20,wob,[wob[-1]]*20],np.ones(41)/41,'valid')*1.2; ln=r.uniform(.84,1.)
    for q in range(Hh):
        if yy[q]>ln: continue
        w=(9 if yy[q]>.16 else 12)*(1.35 if .10<yy[q]<.17 else 1); cx=x0+wob[q]+3*np.sin(yy[q]*60+t); d=np.abs((np.arange(W)-cx+W/2)%W-W/2); m[q]=np.maximum(m[q],np.clip((w-d)/2,0,1))
rgb=np.repeat((150+60*m)[...,None],3,-1); Image.fromarray(np.dstack([rgb,m*255]).clip(0,255).astype(np.uint8),'RGBA').save(B+'fringe.png'); o=Image.new('RGB',(1400,600)); o.paste(Image.open(B+'knit_colour.png').resize((512,512)),(0,0)); o.paste(Image.open(B+'knit_normal.png').resize((512,512)),(520,0)); f=Image.open(B+'fringe.png'); o.paste(f.resize((340,85)),(1045,0),f.resize((340,85)).split()[3]); o.save(B+'look/knit.jpg')
