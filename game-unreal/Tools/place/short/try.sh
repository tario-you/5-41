#!/bin/zsh
# try.sh : four moments of the night, drawn without Unreal -> try.png
cd "${0:A:h}"; O=/tmp/541/541u/place/short; clang++ -std=c++17 -O3 -ffast-math night.cpp -o $O/night 2>&1 | grep "error" | head -8; cd $O; V=(${=VIEW:-.02 -.035 34}); ./night a.ppm 1280 720 3 1 -1 $V; ./night b.ppm 640 360 3 1 ${B1:-.12} $V; ./night c.ppm 640 360 3 1 ${B2:-.8} $V; ./night d.ppm 640 360 3 1 ${B3:-3} $V
uv run --offline --no-project --with pillow python -c "
from PIL import Image
o=Image.new('RGB',(1920,1080)); o.paste(Image.open('a.ppm'),(0,0)); [o.paste(Image.open(f),p) for f,p in (('b.ppm',(1280,0)),('c.ppm',(1280,360)),('d.ppm',(1280,720)))]; o.paste(Image.open('a.ppm').crop((560,250,1200,610)),(0,720)); o.save('try.png')"
