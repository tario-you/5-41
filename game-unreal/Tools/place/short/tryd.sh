#!/bin/zsh
# tryd.sh : the dawn, five moments, drawn without Unreal -> tryd.png
cd "${0:A:h}"; O=/tmp/541/541u/place/short; clang++ -std=c++17 -O3 -ffast-math dawn.cpp -o $O/dawn 2>&1 | grep "error" | head -8; cd $O; V=(${=VIEW:--.02 .075 30}); ./dawn da.ppm 1280 720 2 -1 $V; i=0; for b in .12 .55 1.6 3.2 4.9; do ./dawn d$i.ppm 640 360 $((3.6 + b)) $b $V; i=$((i+1)); done
uv run --offline --no-project --with pillow python -c "
from PIL import Image
o=Image.new('RGB',(1920,1080)); o.paste(Image.open('da.ppm'),(0,0)); [o.paste(Image.open(f'd{i}.ppm'),p) for i,p in enumerate(((1280,0),(1280,360),(1280,720),(640,720),(0,720)))]; o.save('tryd.png')"
