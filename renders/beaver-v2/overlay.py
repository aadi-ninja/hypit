import json, math, sys, os
BASE = os.path.dirname(os.path.abspath(__file__))
FRAMES = os.environ.get('FRAMES', os.path.join(BASE, 'frames'))
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
W, H = 1080, 1920; FPS = 30
FB = os.path.join(BASE, 'fonts', 'Poppins-Bold.ttf'); FX = os.path.join(BASE, 'fonts', 'Poppins-ExtraBold.ttf')
words = json.load(open(os.path.join(BASE, 'words.json')))
fix = {'pile': 'piles'}
for w in words: w['w'] = fix.get(w['w'], w['w'])
A = json.load(open(os.path.join(BASE, 'anchors.json')))['anchors']

# caption chunks: 1-2 words, small words glue to the next word
SMALL = {'a', 'the', 'to', 'in', 'it', 'is', 'its', 'and', 'so', 'can\'t', 'A', 'So', 'But', 'If', 'Now', 'That\'s', 'The', 'And', 'a', 'she', 'are', 'can\'t'}
chunks = []; i = 0
while i < len(words):
    w = words[i]; txt = w['w']; s = w['s']; e = w['e']
    n = 1
    while txt.split()[-1] in SMALL and not txt.endswith(('.', ',')) and i + 1 < len(words) and n < 3:
        txt += ' ' + words[i + 1]['w']; e = words[i + 1]['e']; i += 1; n += 1
    chunks.append([txt.strip(',.:'), s, e]); i += 1
for k in range(len(chunks) - 1):
    chunks[k][2] = min(chunks[k + 1][1], chunks[k][2] + 0.5)
chunks[-1][2] += 0.6

def P(f, name):
    x, y = A[str(f)][name]; return x * W, (1 - y) * H

def text(d, xy, s, font, fill, stroke, sw, anchor='mm'):
    d.text(xy, s, font=font, fill=fill, stroke_width=sw, stroke_fill=stroke, anchor=anchor)

def popscale(t, t0, dur=0.25):
    u = (t - t0) / dur
    if u <= 0: return 0
    if u >= 1: return 1
    return 1 + 0.25 * math.sin(math.pi * u) * (1 - u) * 2 if u > 0.4 else u / 0.4 * 1.2

def label(img, t, t0, t1, s, xy, color, size=92):
    if not (t0 <= t <= t1): return
    k = popscale(t, t0)
    if k <= 0.02: return
    f = ImageFont.truetype(FX, max(8, int(size * k)))
    d = ImageDraw.Draw(img)
    x, y = xy
    text(d, (x + 4, y + 6), s, f, (40, 30, 20, 110), (40, 30, 20, 110), 9)
    text(d, (x, y), s, f, color, (35, 25, 18), 8)

def arrow(img, t, t0, t1, top, bot, color, s):
    if not (t0 <= t <= t1): return
    k = min(1, (t - t0) / 0.3)
    d = ImageDraw.Draw(img)
    (x, yb), (_, yt) = bot, top
    yt2 = yb - (yb - yt) * k
    for (wd, c) in [(14, (35, 25, 18)), (7, color)]:
        d.line([(x, yb), (x, yt2)], fill=c, width=wd)
        d.line([(x - 26, yb), (x + 26, yb)], fill=c, width=wd)
        d.line([(x - 26, yt2), (x + 26, yt2)], fill=c, width=wd)
    if k >= 1:
        f = ImageFont.truetype(FX, 54)
        text(d, (x + 42, (yb + yt) / 2), s, f, color, (35, 25, 18), 6, anchor='lm')

def mark(img, t, t0, t1, xy, kind):
    if not (t0 <= t <= t1): return
    k = popscale(t, t0)
    if k <= 0.02: return
    d = ImageDraw.Draw(img); x, y = xy; r = 46 * k
    if kind == 'x':
        # pulse ring
        u = ((t - t0) * 1.6) % 1
        rr = 60 + 90 * u
        d.ellipse([x - rr, y - rr, x + rr, y + rr], outline=(230, 72, 72, int(200 * (1 - u))), width=8)
        for (wd, c) in [(30, (35, 25, 18)), (18, (230, 72, 72))]:
            d.line([(x - r, y - r), (x + r, y + r)], fill=c, width=wd); d.line([(x - r, y + r), (x + r, y - r)], fill=c, width=wd)
    elif kind == 'ring':
        u = ((t - t0) * 1.4) % 1
        for j in range(2):
            uu = (u + j * 0.5) % 1; rr = 55 + 70 * uu
            d.ellipse([x - rr, y - rr, x + rr, y + rr], outline=(255, 209, 59, int(255 * (1 - uu))), width=9)
    elif kind == 'heart':
        rr = r * 0.9; yy = y - 20 * math.sin((t - t0) * 6)
        for (grow, c) in [(8, (35, 25, 18)), (0, (240, 90, 120))]:
            g = rr + grow
            d.ellipse([x - g, yy - g * 0.9, x + g * 0.1, yy + g * 0.2], fill=c); d.ellipse([x - g * 0.1, yy - g * 0.9, x + g, yy + g * 0.2], fill=c)
            d.polygon([(x - g * 0.97, yy - g * 0.2), (x + g * 0.97, yy - g * 0.2), (x, yy + g * 1.15)], fill=c)
    else:
        d.ellipse([x - r * 1.3, y - r * 1.3, x + r * 1.3, y + r * 1.3], fill=(47, 158, 90), outline=(35, 25, 18), width=6)
        pts = [(x - r * 0.6, y), (x - r * 0.12, y + r * 0.5), (x + r * 0.7, y - r * 0.55)]
        d.line(pts, fill=(255, 255, 255), width=int(14 * k), joint='curve')

# paper grain (static)
rng = np.random.default_rng(1)
g = rng.normal(0, 1, (H // 2, W // 2)).astype(np.float32)
grain = Image.fromarray(np.uint8(np.clip(128 + g * 9, 0, 255))).resize((W, H)).filter(ImageFilter.GaussianBlur(0.6)).convert('L')
grain_rgb = Image.merge('RGB', [grain] * 3)

capfont = ImageFont.truetype(FX, 78)
def render(f):
    t = (f - 1) / FPS
    src = os.path.join(FRAMES, f'f_{f:04d}.png')
    img = Image.open(src).convert('RGB')
    img = Image.blend(img, Image.composite(img, grain_rgb, Image.new('L', (W, H), 235)), 0.5)
    ov = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    arrow(ov, t, 6.5, 8.9, P(f, 'w_low_front'), P(f, 'bed_front'), (230, 72, 72), 'shallow')
    mark(ov, t, 8.1, 9.3, P(f, 'door_old'), 'ring')
    mark(ov, t, 10.6, 11.4, P(f, 'door_old'), 'x')
    dx, dy = P(f, 'dam_top'); label(ov, t, 16.08, 17.2, 'the dam', (dx, dy - 90), (255, 209, 59))
    arrow(ov, t, 17.45, 18.9, P(f, 'w_high_front'), P(f, 'bed_front'), (47, 158, 90), 'deep')
    mark(ov, t, 22.6, 23.25, P(f, 'door_new'), 'check')
    kx, ky = P(f, 'kits'); mark(ov, t, 23.55, 24.6, (kx, ky - 170), 'heart')
    nx, ny = P(f, 'door_new'); label(ov, t, 25.02, 26.35, 'underwater', (W / 2, ny - 380), (90, 190, 240), 88)
    label(ov, t, 25.5, 26.35, 'entrance', (W / 2, ny - 285), (90, 190, 240), 88)
    # caption
    d = ImageDraw.Draw(ov)
    for (s, a, b) in chunks:
        if a <= t < b:
            text(d, (W / 2 + 3, H * 0.80 + 5), s, capfont, (30, 22, 16, 140), (30, 22, 16, 140), 7)
            text(d, (W / 2, H * 0.80), s, capfont, (255, 255, 255), (30, 22, 16), 6)
            break
    img = img.convert('RGBA'); img.alpha_composite(ov)
    img.convert('RGB').save(os.path.join(FRAMES, '..', 'comp', f'c_{f:04d}.jpg'), quality=93)

if __name__ == '__main__':
    os.makedirs(os.path.join(FRAMES, '..', 'comp'), exist_ok=True)
    a, b = int(sys.argv[1]), int(sys.argv[2])
    for f in range(a, b + 1): render(f)
    print('done', a, b)
