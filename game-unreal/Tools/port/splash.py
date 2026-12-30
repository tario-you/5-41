# /// script
# requires-python = ">=3.12"
# dependencies = ["pillow"]
# ///
import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont
G, STILL = Path(sys.argv[1]), sys.argv[2]; W, H = 960, 540
im = Image.open(STILL).convert('RGB'); w, h = im.size; im = im.crop((int(w*.05), int(h*.02), int(w*.95), int(h*.92))).resize((W, H)).filter(ImageFilter.GaussianBlur(7)); im = ImageEnhance.Brightness(im).enhance(.30); d = ImageDraw.Draw(im)
F = lambda n, s: ImageFont.truetype(str(G / 'Content/Fonts' / n), s); t = '5:41'; f = F('Besley-Medium.ttf', 128); x = d.textlength(t, font=f); d.text(((W - x) / 2, 160), t, font=f, fill=(242, 236, 222))
for s, y, c in (('Somebody is still putting the tent up.', 342, (214, 206, 190)), ('About a minute.', 374, (150, 143, 130))): f = F('CourierPrime-Regular.ttf', 20); d.text(((W - d.textlength(s, font=f)) / 2, y), s, font=f, fill=c)
im.save(G / 'Content/Splash/Splash.png'); im.save(G / 'Content/Splash/EdSplash.png'); im.save('/tmp/541/fish/splash.png'); print(im.size)
