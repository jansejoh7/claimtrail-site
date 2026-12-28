# Makes a ClaimTrail tip video (1080x1920, about 20 seconds, no sound) from a small JSON spec.
#   python3 _marketing/video/tipvideo.py spec.json out.mp4
# spec = {"hook1": "If your insurance check", "hook2": "is less than the estimate…",
#         "steps": [{"title": "Your deductible comes off first", "detail": "…"}, ... 3 steps],
#         "why": "optional one-line reason shown on a dark card",
#         "guide": "Why your insurance check is less than the estimate"}
# Keep hook lines under ~28 characters, step titles under ~40, details under ~110.
import sys, json, os, subprocess, tempfile
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from make import W, H, FPS, font, CREAM, SKY, INK, SOFT, MUTED, RUST, DUSK, GLOW, CARD, SCENE, LOGO, prog, text_block, brand_tag, chip, rrect

def hook(spec):
    def f(t):
        img = Image.new('RGBA', (W, H), CREAM + (255,))
        brand_tag(img, prog(t, 0, .4))
        a = prog(t, .1, .5)
        y = text_block(img, spec['hook1'], font('Bold', 92), 620, INK, a, (1 - a) * 40)
        b = prog(t, .9, .5)
        text_block(img, spec['hook2'], font('ExtraBold', 100), y + 30, RUST, b, (1 - b) * 40)
        c = prog(t, 1.8, .4)
        text_block(img, 'Here’s what to know ↓', font('SemiBold', 52), 1400, MUTED, c)
        return img
    return f, 3.4

def step(i, n, st):
    def f(t):
        img = Image.new('RGBA', (W, H), CREAM + (255,))
        brand_tag(img)
        a = prog(t, 0, .4)
        chip(img, f'{i} of {n}', W / 2, 330, a, bg=RUST, fg=(255, 248, 238))
        layer = Image.new('RGBA', img.size, (0, 0, 0, 0)); d = ImageDraw.Draw(layer)
        p = prog(t, .2, .5)
        r = 120; cx, cy = W / 2, 640 + (1 - p) * 40
        d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=CARD + (int(255 * p),))
        num = str(i); f_ = font('ExtraBold', 140); tw = d.textlength(num, font=f_)
        d.text((cx - tw / 2, cy - 88), num, font=f_, fill=RUST + (int(255 * p),))
        img.alpha_composite(layer)
        b = prog(t, .4, .5)
        y = text_block(img, st['title'], font('Bold', 80), 860, INK, b, (1 - b) * 30, maxw=920)
        c = prog(t, 1.0, .5)
        text_block(img, st['detail'], font('Medium', 50), y + 50, SOFT, c, (1 - c) * 20, maxw=900, lh=1.3)
        return img
    return f, 4.4

def why(text):
    def f(t):
        img = Image.new('RGBA', (W, H), DUSK + (255,))
        d = ImageDraw.Draw(img)
        d.polygon([(0, 1600), (300, 1520), (620, 1580), (1080, 1500), (1080, 1920), (0, 1920)], fill=(74, 64, 58, 255))
        d.polygon([(0, 1720), (400, 1650), (760, 1700), (1080, 1660), (1080, 1920), (0, 1920)], fill=(84, 72, 64, 255))
        a = prog(t, 0, .5)
        text_block(img, 'Good to know', font('SemiBold', 58), 560, (217, 203, 180), a)
        b = prog(t, .4, .6)
        text_block(img, text, font('Bold', 78), 680, (247, 241, 230), b, (1 - b) * 40, maxw=900, lh=1.2)
        return img
    return f, 3.8

def end(spec):
    def f(t):
        img = Image.new('RGBA', (W, H), SKY + (255,))
        a = prog(t, 0, .6)
        sc = SCENE.copy()
        if a < 1: sc.putalpha(sc.getchannel('A').point(lambda v: int(v * a)))
        img.alpha_composite(sc, (0, 1117 + int((1 - a) * 60)))
        b = prog(t, .3, .5)
        layer = Image.new('RGBA', img.size, (0, 0, 0, 0)); d = ImageDraw.Draw(layer)
        lg = LOGO.resize((130, 130)); f_ = font('Bold', 84); label = 'ClaimTrail'
        tw = d.textlength(label, font=f_); total = 130 + 24 + tw; x0 = (W - total) / 2
        layer.alpha_composite(lg, (int(x0), 290)); d.text((x0 + 154, 310), label, font=f_, fill=INK + (255,))
        if b < 1: layer.putalpha(layer.getchannel('A').point(lambda v: int(v * b)))
        img.alpha_composite(layer)
        c = prog(t, .7, .5)
        # the end card sells the app, not the guide; the app is not out yet, so say coming soon and promise nothing
        y = text_block(img, 'Track every photo, receipt', font('Bold', 66), 500, INK, c, (1 - c) * 20, maxw=940, lh=1.2)
        y = text_block(img, '& payment in one app.', font('Bold', 66), y, INK, c, (1 - c) * 20, maxw=940, lh=1.2)
        text_block(img, 'Coming soon to the App Store.', font('SemiBold', 50), y + 24, (91, 74, 58), c, (1 - c) * 20, maxw=940)
        e = prog(t, 1.3, .5)
        chip(img, 'Get launch news \u00b7 claimtrail.app', W / 2, 900, e, bg=RUST, fg=(255, 248, 238), size=46)
        return img
    return f, 4.6

def render(spec, out):
    scenes = [hook(spec)] + [step(i + 1, len(spec['steps']), s) for i, s in enumerate(spec['steps'])]
    if spec.get('why'): scenes.append(why(spec['why']))
    scenes.append(end(spec))
    tmpdir = tempfile.mkdtemp()
    parts = []
    for k, (fn, dur) in enumerate(scenes):
        nxt = scenes[k + 1][0] if k + 1 < len(scenes) else None
        part = os.path.join(tmpdir, f'p{k}.mp4'); tmp = part + '.tmp.mp4'
        p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                              '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18', '-pix_fmt', 'yuv420p', tmp], stdin=subprocess.PIPE)
        n = int(round(dur * FPS))
        for i in range(n):
            t = i / FPS; fr = fn(t)
            if nxt and t > dur - .3: fr = Image.blend(fr, nxt(0.25), (t - (dur - .3)) / .3)
            p.stdin.write(fr.convert('RGB').tobytes())
        p.stdin.close()
        if p.wait() != 0: sys.exit('ffmpeg failed')
        os.replace(tmp, part); parts.append(part)
    lst = os.path.join(tmpdir, 'list.txt')
    open(lst, 'w').write(''.join(f"file '{x}'\n" for x in parts))
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', lst, '-c', 'copy', out], check=True)
    # a still of the hook for checking and for the cover
    hook(spec)[0](3.3).convert('RGB').save(os.path.splitext(out)[0] + '-cover.png')

if __name__ == '__main__':
    render(json.load(open(sys.argv[1])), sys.argv[2])
    print('wrote', sys.argv[2])
