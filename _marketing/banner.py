# YouTube channel banner, 2560x1440. Everything important sits in the centre 1546x423 "safe area",
# which is all a phone shows; TVs show the whole image.
import os, sys
from PIL import Image, ImageDraw
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, 'video'))
from make import font, CREAM, INK, SOFT, RUST, RUSTT, SKY, SCENE, LOGO
W, H = 2560, 1440; SX, SY, SW, SH = (W - 1546) // 2, (H - 423) // 2, 1546, 423
img = Image.new('RGBA', (W, H), CREAM + (255,))
# soft sky wash behind the strip, fading out above and below
wash = Image.new('RGBA', (W, H), (0, 0, 0, 0)); dw = ImageDraw.Draw(wash)
for y in range(H):
    t = max(0, 1 - abs(y - H / 2) / 520); dw.line((0, y, W, y), fill=SKY + (int(110 * t),))
img.alpha_composite(wash)
# cabin scene on the right of the safe area, bottom on the strip's bottom edge
sh = 470; sc = SCENE.resize((int(SCENE.width * sh / SCENE.height), sh), Image.LANCZOS)
fade = Image.new('L', sc.size, 255); df = ImageDraw.Draw(fade)
w, h = sc.size                                  # soften every edge so it melts into the cream
for x in range(w):
    for e, n in ((x, 200), (w - 1 - x, 90)):
        if e < n: df.line((x, 0, x, h), fill=min(fade.getpixel((x, 0)), int(255 * e / n)))
edge = Image.new('L', sc.size, 255); de = ImageDraw.Draw(edge)
for y in range(h):
    for e, n in ((y, 110), (h - 1 - y, 70)):
        if e < n: de.line((0, y, w, y), fill=min(edge.getpixel((0, y)), int(255 * e / n)))
from PIL import ImageChops
sc.putalpha(ImageChops.multiply(fade, edge))
img.alpha_composite(sc, (SX + SW - sc.width + 130, SY + SH - sh + 24))
d = ImageDraw.Draw(img)
x = SX + 20
img.alpha_composite(LOGO.resize((120, 120), Image.LANCZOS), (x, SY + 48))
d.text((x + 150, SY + 52), 'ClaimTrail', font=font('ExtraBold', 104), fill=RUSTT)
d.text((x, SY + 200), 'Your whole insurance claim, in one app.', font=font('Bold', 58), fill=INK)
d.text((x, SY + 288), 'Photos, receipts & payments  ·  claimtrail.app', font=font('Medium', 40), fill=SOFT)
out = sys.argv[1] if len(sys.argv) > 1 else 'banner.png'
img.convert('RGB').save(out, optimize=True); print(out)
