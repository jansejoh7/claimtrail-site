import sys, subprocess, os, math
from PIL import Image, ImageDraw, ImageFont

# Shared drawing helpers for ClaimTrail videos (also the original 'photograph every room' tip video).
W, H, FPS = 1080, 1920, 30
F = '/usr/share/fonts/opentype/inter/Inter-'
def font(w, s): return ImageFont.truetype(F + w + '.otf', s)

CREAM = (247, 241, 230); SKY = (243, 212, 174); INK = (42, 38, 32); SOFT = (74, 63, 53)
MUTED = (107, 93, 78); RUST = (181, 83, 46); RUSTT = (143, 63, 34); CARD = (239, 229, 211)
DUSK = (59, 51, 48); GLOW = (246, 195, 106); GREEN = (79, 107, 74); AMBER = (246, 227, 196)

HERE = os.path.dirname(os.path.abspath(__file__))
SCENE = Image.open(os.path.join(HERE, 'scene.png')).convert('RGBA')
LOGO = Image.open(os.path.join(HERE, 'logo.png')).convert('RGBA')

def clamp(x): return max(0.0, min(1.0, x))
def ease(x):  # easeOutCubic
    x = clamp(x); return 1 - (1 - x) ** 3
def prog(t, start, dur): return ease((t - start) / dur)

def wrap(d, text, fnt, maxw):
    words, lines, cur = text.split(), [], ''
    for w in words:
        test = (cur + ' ' + w).strip()
        if d.textlength(test, font=fnt) <= maxw: cur = test
        else: lines.append(cur); cur = w
    if cur: lines.append(cur)
    return lines

def text_block(img, text, fnt, y, color, a=1.0, dy=0, maxw=900, lh=1.15, center=True, x=90):
    """Draw wrapped text with fade (a) and rise (dy). Returns bottom y."""
    layer = Image.new('RGBA', img.size, (0, 0, 0, 0)); d = ImageDraw.Draw(layer)
    lines = wrap(d, text, fnt, maxw); size = fnt.size
    for i, ln in enumerate(lines):
        tw = d.textlength(ln, font=fnt)
        xx = (W - tw) / 2 if center else x
        d.text((xx, y + dy + i * size * lh), ln, font=fnt, fill=color + (int(255 * a),))
    img.alpha_composite(layer)
    return y + len(lines) * size * lh

def brand_tag(img, a=1.0):
    """Small ClaimTrail mark at the top of every scene."""
    if a <= 0: return
    layer = Image.new('RGBA', img.size, (0, 0, 0, 0)); d = ImageDraw.Draw(layer)
    lg = LOGO.resize((64, 64));
    f = font('Bold', 40); label = 'ClaimTrail'
    tw = d.textlength(label, font=f); total = 64 + 16 + tw; x0 = (W - total) / 2
    layer.alpha_composite(lg, (int(x0), 150))
    d.text((x0 + 80, 158), label, font=f, fill=RUSTT + (255,))
    if a < 1: layer.putalpha(layer.getchannel('A').point(lambda v: int(v * a)))
    img.alpha_composite(layer)

def rrect(d, box, r, fill): d.rounded_rectangle(box, r, fill=fill)

def chip(img, text, cx, y, a, bg=CARD, fg=INK, size=40):
    layer = Image.new('RGBA', img.size, (0, 0, 0, 0)); d = ImageDraw.Draw(layer)
    f = font('SemiBold', size); tw = d.textlength(text, font=f)
    pad = 34; h = size + 40
    box = (cx - tw / 2 - pad, y, cx + tw / 2 + pad, y + h)
    rrect(d, box, h / 2, bg + (int(255 * a),))
    d.text((cx - tw / 2, y + (h - size) / 2 - 4), text, font=f, fill=fg + (int(255 * a),))
    img.alpha_composite(layer)

# ---------------- scenes: each returns a frame for local time t ----------------
def s1(t):  # Hook (0-3.2s)
    img = Image.new('RGBA', (W, H), CREAM + (255,))
    brand_tag(img, prog(t, 0, .4))
    a = prog(t, .1, .5)
    y = text_block(img, 'If your home just flooded…', font('Bold', 96), 640, INK, a, (1 - a) * 40)
    b = prog(t, 1.2, .5)
    # rust highlight line
    layer = Image.new('RGBA', img.size, (0, 0, 0, 0)); d = ImageDraw.Draw(layer)
    text_block(img, 'don’t grab the mop yet.', font('ExtraBold', 104), y + 50, RUST, b, (1 - b) * 40)
    c = prog(t, 2.2, .4)
    text_block(img, 'Do this first ↓', font('SemiBold', 52), 1380, MUTED, c)
    return img

TILES = [((216, 194, 162), (138, 82, 51), 'Under sink'), ((205, 186, 154), (111, 63, 38), 'Cabinet base'),
         ((227, 210, 174), (156, 154, 114), 'Floor'), ((231, 213, 184), (180, 154, 124), 'Wall stain'),
         ((184, 165, 138), (59, 51, 48), 'Water line'), ((216, 194, 162), (138, 82, 51), 'Rug')]

def photo_tile(img, x, y, s, c, a, label):
    layer = Image.new('RGBA', img.size, (0, 0, 0, 0)); d = ImageDraw.Draw(layer)
    bg, fg = c
    rrect(d, (x, y, x + s, y + s), 28, bg + (int(255 * a),))
    d.rectangle((x, y + s * .58, x + s, y + s - 28), fill=fg + (int(255 * a),))
    d.rounded_rectangle((x, y + s * .58, x + s, y + s), 28, fill=fg + (int(255 * a),))
    d.rectangle((x, y + s * .58, x + s, y + s * .7), fill=fg + (int(255 * a),))
    d.ellipse((x + s * .5, y + s * .52, x + s * .74, y + s * .76), fill=(127, 150, 154, int(140 * a)))
    f = font('SemiBold', 30)
    d.rounded_rectangle((x, y + s - 62, x + s, y + s), 28, fill=(42, 38, 32, int(190 * a)))
    d.rectangle((x, y + s - 62, x + s, y + s - 40), fill=(42, 38, 32, int(190 * a)))
    tw = d.textlength(label, font=f)
    d.text((x + 18, y + s - 52), label, font=f, fill=(247, 241, 230, int(255 * a)))
    img.alpha_composite(layer)

def s2(t):  # Step 1: photograph every room (0-5.2s)
    img = Image.new('RGBA', (W, H), CREAM + (255,))
    brand_tag(img)
    a = prog(t, 0, .4)
    chip(img, 'Step 1', W / 2, 330, a, bg=RUST, fg=(255, 248, 238))
    text_block(img, 'Photograph every room first', font('Bold', 88), 460, INK, a, (1 - a) * 30)
    s, gap = 290, 30; x0 = (W - (3 * s + 2 * gap)) / 2; y0 = 780
    for i, (bgc, fgc, lab) in enumerate(TILES):
        p = prog(t, .6 + i * .22, .35)
        r, c = divmod(i, 3)
        photo_tile(img, x0 + c * (s + gap), y0 + r * (s + gap) + (1 - p) * 60, s, (bgc, fgc), p, lab)
    b = prog(t, 2.6, .5)
    text_block(img, 'Wide shots, then close-ups of the damage and anything ruined.', font('Medium', 50), 1460, SOFT, b, (1 - b) * 20, maxw=880, lh=1.3)
    return img

def s3(t):  # Why (0-3.6s)
    img = Image.new('RGBA', (W, H), DUSK + (255,))
    layer = Image.new('RGBA', img.size, (0, 0, 0, 0)); d = ImageDraw.Draw(layer)
    # dusk hills at the bottom
    d.polygon([(0, 1600), (300, 1520), (620, 1580), (1080, 1500), (1080, 1920), (0, 1920)], fill=(74, 64, 58, 255))
    d.polygon([(0, 1720), (400, 1650), (760, 1700), (1080, 1660), (1080, 1920), (0, 1920)], fill=(84, 72, 64, 255))
    img.alpha_composite(layer)
    a = prog(t, 0, .5)
    text_block(img, 'Why?', font('SemiBold', 60), 560, (217, 203, 180), a)
    b = prog(t, .4, .6)
    text_block(img, 'Those photos are your proof when your adjuster asks what happened.', font('Bold', 84), 680, (247, 241, 230), b, (1 - b) * 40, maxw=900, lh=1.2)
    c = prog(t, 2.0, .5)
    text_block(img, 'Once it’s cleaned up, it’s gone.', font('SemiBold', 56), 1240, GLOW, c, (1 - c) * 20)
    return img

def receipt(img, x, y, w, h, a, title, amt, rot=0):
    layer = Image.new('RGBA', (w + 40, h + 40), (0, 0, 0, 0)); d = ImageDraw.Draw(layer)
    d.rounded_rectangle((20, 20, 20 + w, 20 + h), 16, fill=(255, 253, 248, 255))
    f1, f2, f3 = font('Bold', 40), font('Regular', 30), font('Bold', 44)
    d.text((50, 50), title, font=f1, fill=INK)
    for i in range(2): d.rounded_rectangle((50, 115 + i * 38, 50 + w - 140 - i * 80, 131 + i * 38), 8, fill=(224, 210, 187))
    d.line((50, h - 70, w - 10, h - 70), fill=(201, 183, 158), width=3)
    d.text((50, h - 50), 'Total', font=f2, fill=MUTED)
    tw = d.textlength(amt, font=f3); d.text((w - 10 - tw, h - 56), amt, font=f3, fill=INK)
    layer = layer.rotate(rot, resample=Image.BICUBIC, expand=True)
    if a < 1: layer.putalpha(layer.getchannel('A').point(lambda v: int(v * a)))
    img.alpha_composite(layer, (int(x), int(y)))

def s4(t):  # Step 2: keep every receipt (0-4.6s)
    img = Image.new('RGBA', (W, H), CREAM + (255,))
    brand_tag(img)
    a = prog(t, 0, .4)
    chip(img, 'Step 2', W / 2, 330, a, bg=RUST, fg=(255, 248, 238))
    text_block(img, 'Keep every receipt', font('Bold', 92), 460, INK, a, (1 - a) * 30)
    items = [('Hotel · 3 nights', '$612', -4, 110), ('Emergency plumber', '$385', 3, 430), ('Laundry', '$48', -2, 170)]
    for i, (title, amt, rot, xo) in enumerate(items):
        p = prog(t, .5 + i * .35, .45)
        receipt(img, xo, 640 + i * 250 + (1 - p) * 120, 540, 270, p, title, amt, rot)
    b = prog(t, 2.0, .5)
    text_block(img, 'Hotels, meals, laundry: extra costs while you’re out of your home may be covered. Check your policy.', font('Medium', 48), 1500, SOFT, b, (1 - b) * 20, maxw=900, lh=1.3)
    return img

def s5(t):  # End card (0-4.4s)
    img = Image.new('RGBA', (W, H), SKY + (255,))
    a = prog(t, 0, .6)
    sc = SCENE.copy()
    if a < 1: sc.putalpha(sc.getchannel('A').point(lambda v: int(v * a)))
    img.alpha_composite(sc, (0, 1117 + int((1 - a) * 60)))
    b = prog(t, .3, .5)
    layer = Image.new('RGBA', img.size, (0, 0, 0, 0)); d = ImageDraw.Draw(layer)
    lg = LOGO.resize((150, 150)); f = font('Bold', 96); label = 'ClaimTrail'
    tw = d.textlength(label, font=f); total = 150 + 28 + tw; x0 = (W - total) / 2
    layer.alpha_composite(lg, (int(x0), 330)); d.text((x0 + 178, 352), label, font=f, fill=INK + (255,))
    if b < 1: layer.putalpha(layer.getchannel('A').point(lambda v: int(v * b)))
    img.alpha_composite(layer)
    c = prog(t, .7, .5)
    text_block(img, 'Let’s get you back home.', font('Bold', 70), 560, (91, 74, 58), c, (1 - c) * 20)
    e = prog(t, 1.2, .5)
    text_block(img, 'Your whole insurance claim, organized on your iPhone.', font('Medium', 48), 690, SOFT, e, maxw=860, lh=1.3)
    g = prog(t, 1.8, .5)
    chip(img, 'Join the launch list · claimtrail.app', W / 2, 880, g, bg=RUST, fg=(255, 248, 238), size=44)
    return img

SCENES = [('s1', s1, 3.2), ('s2', s2, 5.2), ('s3', s3, 3.6), ('s4', s4, 4.6), ('s5', s5, 4.4)]

def fade_mix(fa, fb, x): return Image.blend(fa, fb, x)

def render(name, fn, dur, nxt=None, xfade=.35):
    tmp = f'{name}.tmp.mp4'
    p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}',
                          '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18',
                          '-pix_fmt', 'yuv420p', tmp], stdin=subprocess.PIPE)
    n = int(round(dur * FPS))
    for i in range(n):
        t = i / FPS
        fr = fn(t)
        # crossfade into the next scene inside this file
        if nxt and t > dur - xfade:
            x = (t - (dur - xfade)) / xfade
            fr = fade_mix(fr, nxt(0), x)
        p.stdin.write(fr.convert('RGB').tobytes())
    p.stdin.close()
    if p.wait() == 0: os.replace(tmp, f'{name}.mp4')

if __name__ == '__main__':
    if sys.argv[1] == 'stills':
        for name, fn, dur, t in [('s1', s1, 3.2, 3.0), ('s2', s2, 5.2, 5.0), ('s3', s3, 3.6, 3.4), ('s4', s4, 4.6, 4.4), ('s5', s5, 4.4, 4.2)]:
            fn(t).convert('RGB').save(f'still_{name}.jpg', quality=90)
    else:
        for i, (name, fn, dur) in enumerate(SCENES):
            nxt = SCENES[i + 1][1] if i + 1 < len(SCENES) else None
            render(name, fn, dur, nxt)
        with open('list.txt', 'w') as f:
            for name, _, _ in SCENES: f.write(f"file '{name}.mp4'\n")
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', 'list.txt', '-c', 'copy', 'ClaimTrail-tip-photos.mp4'], check=True)
