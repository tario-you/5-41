import sys; from PIL import Image, ImageDraw
F=[int(x) for x in sys.argv[2].split(',')] if ',' in sys.argv[2] else list(range(int(sys.argv[2].split('-')[0]),int(sys.argv[2].split('-')[1])+1)); n=int(sys.argv[3]); w,h=[int(x) for x in sys.argv[4].split('x')]; c=tuple(int(x) for x in sys.argv[5].split(',')); o=Image.new('RGB',(n*w,((len(F)+n-1)//n)*h))
for k,f in enumerate(F): i=Image.open(f'outB/{f:03d}.png').convert('RGB').crop(c).resize((w,h),Image.LANCZOS); ImageDraw.Draw(i).text((6,4),str(f),fill=(255,220,120)); o.paste(i,(w*(k%n),h*(k//n)))
o.save(sys.argv[1],quality=92)
