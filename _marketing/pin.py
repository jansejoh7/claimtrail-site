# Makes a Pinterest Pin image (1000x1500) for a published guide: pins/<slug>.png
#   python3 _marketing/pin.py <slug>
import sys, os, json
from PIL import Image, ImageDraw
HERE = os.path.dirname(os.path.abspath(__file__)); SITE = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(HERE, 'video'))
from make import font, CREAM, INK, SOFT, RUST, RUSTT, CARD, SCENE, LOGO, wrap

def pin(slug):
    g = next(x for x in json.load(open(os.path.join(SITE, '_tools/guides.json')))['guides'] if x['slug'] == slug)
    W, H = 1000, 1500
    img = Image.new('RGBA', (W, H), CREAM + (255,)); d = ImageDraw.Draw(img)
    img.alpha_composite(LOGO.resize((60, 60)), (70, 80)); d.text((146, 88), 'ClaimTrail', font=font('Bold', 40), fill=RUSTT)
    f = font('SemiBold', 30); lab = 'FREE GUIDE'; tw = d.textlength(lab, font=f)
    d.rounded_rectangle((70, 210, 70 + tw + 48, 270), 30, fill=RUST); d.text((94, 222), lab, font=f, fill=(255, 248, 238))
    SCENE_H = 430                      # the cabin scene fills the bottom; text must end above it
    sub = g.get('description', '')
    for ft in (88, 80, 72, 64, 58):
        lines = wrap(d, g['title'], font('ExtraBold', ft), W - 140)
        sublines = wrap(d, sub, font('Medium', 36), W - 140)[:4]
        if 320 + len(lines) * int(ft * 1.15) + 30 + len(sublines) * 50 <= H - SCENE_H - 30: break
    y = 320
    for line in lines:
        d.text((70, y), line, font=font('ExtraBold', ft), fill=INK); y += int(ft * 1.15)
    y += 30
    for line in sublines:
        d.text((70, y), line, font=font('Medium', 36), fill=SOFT); y += 50
    sc = SCENE.resize((W, int(SCENE.height * W / SCENE.width)))
    sc = sc.crop((0, sc.height - SCENE_H, W, sc.height))
    img.alpha_composite(sc, (0, H - SCENE_H))
    f = font('Bold', 40); url = 'claimtrail.app/guides'; tw = d.textlength(url, font=f)
    d2 = ImageDraw.Draw(img)
    d2.rounded_rectangle(((W - tw) / 2 - 36, H - 150, (W + tw) / 2 + 36, H - 76), 37, fill=(247, 241, 230, 235))
    d2.text(((W - tw) / 2, H - 138), url, font=f, fill=RUSTT)
    out = os.path.join(SITE, 'pins', f'{slug}.png')
    img.convert('RGB').save(out, optimize=True)
    return out

if __name__ == '__main__':
    print('wrote', pin(sys.argv[1]))
