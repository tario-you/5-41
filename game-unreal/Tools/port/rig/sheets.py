# sheets.py CAM first last : large sheets of pictures side by side
import sys; from PIL import Image, ImageDraw
c,a,b=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); n=0; F=list(range(a,b+1))
for s in range(0,len(F),12):
    o=Image.new('RGB',(4*640,3*360))
    for k,f in enumerate(F[s:s+12]): i=Image.open(f'out{c}/{f:03d}.png').convert('RGB').resize((640,360),Image.LANCZOS); ImageDraw.Draw(i).text((6,4),str(f),fill=(255,220,120)); o.paste(i,(640*(k%4),360*(k//4)))
    o.save(f'look/s{c}{n}.jpg',quality=90); print(f'look/s{c}{n}.jpg',F[s:s+12][0],F[s:s+12][-1]); n+=1
