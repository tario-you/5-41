#!/bin/zsh
cd /tmp/541/s/589849505096/scratchpad/hand; python3 -I -c "
n=1280*720*3; f=open('plate.raw','rb')
for k in range(4):
    f.seek(k*60*n); open('q%d.raw'%k,'wb').write(f.read(60*n))"
for k in 0 1 2 3; do uv run -q --offline --no-project --with numpy python lay.py q$k.raw r$k.raw $((k*60)) . & done; wait; cat r0.raw r1.raw r2.raw r3.raw | ffmpeg -v error -y -f rawvideo -pix_fmt rgb24 -s 1280x720 -r 30 -i - -an -c:v hevc_videotoolbox -b:v 14M -pix_fmt yuv420p -tag:v hvc1 s08.mp4; rm -f q?.raw r?.raw
