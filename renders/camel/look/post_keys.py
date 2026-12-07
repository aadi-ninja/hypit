# 2D pass for the key-frame stills: bru3D captions (1-2 words, white with a thin dark outline, centre at 68% of the height,
# problem words red), yellow labels on the object (no box) with a small pointer, yellow scale bars, a red cross for "can't",
# a red thermometer with a number, a red struck-out word, sun rays, a litre counter. Then a contact sheet (camel, 2026-12-08).
#   python3 post_keys.py IN_DIR OUT_DIR
import sys, os, json, math, glob
from PIL import Image, ImageDraw, ImageFont
IN, OUT = sys.argv[1], sys.argv[2]; os.makedirs(OUT, exist_ok=True)
FONT = next(p for p in ('/usr/share/fonts/opentype/inter/InterDisplay-Black.otf', '/usr/share/fonts/opentype/inter/InterDisplay-ExtraBold.otf',
                        '/usr/share/fonts/opentype/inter/InterDisplay-Bold.otf', '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf') if os.path.exists(p))
INK = (30, 22, 16); YEL = (255, 205, 40); RED = (255, 82, 64); WHITE = (255, 255, 255); BLUE = (80, 170, 255)
def text(d, xy, s, f, fill, stroke, sw, anchor='mm'):
    d.text(xy, s, font=f, fill=fill, stroke_width=sw, stroke_fill=stroke, anchor=anchor)
def arrow(d, a, b, col, w):
    d.line([a, b], fill=INK, width=w + 6); d.line([a, b], fill=col, width=w)
    ang = math.atan2(b[1] - a[1], b[0] - a[0]); L = w * 3.2
    p1 = (b[0] - L * math.cos(ang - 0.5), b[1] - L * math.sin(ang - 0.5)); p2 = (b[0] - L * math.cos(ang + 0.5), b[1] - L * math.sin(ang + 0.5))
    d.polygon([b, p1, p2], fill=col, outline=INK)
sheet = []
for jf in sorted(glob.glob(os.path.join(IN, 'K*.json'))):
    J = json.load(open(jf)); key = J['key']
    if not os.path.exists(os.path.join(IN, key + '.png')): continue
    im = Image.open(os.path.join(IN, key + '.png')).convert('RGB')
    if im.width < 1080: im = im.resize((1080, 1920), Image.LANCZOS)
    W, H = im.size; d = ImageDraw.Draw(im); P = {k: (v[0] * W, v[1] * H) for k, v in J['pts'].items()}
    fl = ImageFont.truetype(FONT, int(H * 0.034)); fc = ImageFont.truetype(FONT, int(H * 0.042))
    for lb in J['labels']:
        kind, a, b, txt = lb
        if kind == 'word' and a in P:                           # yellow word above the thing, pointer down to it
            x, y = P[a]; tw = d.textlength(txt, font=fl); x = min(max(x, tw / 2 + 30 + W * 0.04), W - tw / 2 - 30 - W * 0.04); ty = max(H * 0.07, y - H * 0.11)
            arrow(d, (x, ty + H * 0.022), (P[a][0], y - H * 0.02), YEL, 9); text(d, (x, ty), txt, fl, YEL, INK, 5)
        elif kind == 'arrowdown' and a in P:                    # drop shaft: label + a long arrow straight down the shaft
            x, y = P[a]; ax = x + W * 0.3; arrow(d, (ax, y - H * 0.12), (ax, y + H * 0.06), YEL, 12)
            text(d, (min(ax, W * 0.76), y - H * 0.15), txt, fl, YEL, INK, 5)
        elif kind == 'bar' and a in P and b in P:               # scale bar between two points, number in the middle
            (x0, y0), (x1, y1) = P[a], P[b]; ang = math.atan2(y1 - y0, x1 - x0); nx, ny = -math.sin(ang), math.cos(ang)
            off = H * 0.03
            if abs(math.sin(ang)) < 0.45: ny, nx = 1.0, 0.0; off = H * 0.045; yb = max(y0, y1); y0 = y1 = yb   # level bar: under her feet
            A = (x0 + nx * off, y0 + ny * off); B = (x1 + nx * off, y1 + ny * off)
            d.line([A, B], fill=INK, width=12); d.line([A, B], fill=WHITE, width=6)
            for p in (A, B): d.line([(p[0] - nx * 18, p[1] - ny * 18), (p[0] + nx * 18, p[1] + ny * 18)], fill=WHITE, width=6)
            m = ((A[0] + B[0]) / 2 + nx * H * 0.03, (A[1] + B[1]) / 2 + ny * H * 0.03); text(d, m, txt, fl, YEL, INK, 5)
        elif kind == 'cross' and a in P:                        # red 3D-ish cross on the snout: can't get through
            x, y = P[a]; r = W * 0.07
            for s in (1, -1): d.line([(x - r, y - r * s), (x + r, y + r * s)], fill=INK, width=34); d.line([(x - r, y - r * s), (x + r, y + r * s)], fill=RED, width=22)
        elif kind == 'tag':                                     # time jump tag in the corner
            text(d, (W * 0.05, H * 0.06), '⏩ ' + txt if False else '>> ' + txt, fl, WHITE, INK, 5, anchor='lm')
        elif kind in ('thermo', 'thermo_at') and a in P:        # red thermometer with its number, beside the subject (thermo_at: bulb exactly at the anchor)
            x, y = P[a]; h = H * 0.11; w = W * 0.032
            if kind == 'thermo': x = x + W * 0.22 if x < W * 0.6 else x - W * 0.25; y = max(H * 0.2, y - H * 0.08)
            else: m = max(w * 2.5, d.textlength(txt, font=fl) / 2 + 30) + W * 0.04; x = min(max(x, m), W - m); y = max(H * 0.2, y)
            d.rounded_rectangle([x - w / 2, y - h, x + w / 2, y], radius=w / 2, fill=WHITE, outline=INK, width=6)
            d.ellipse([x - w, y - w * 0.4, x + w, y + w * 1.6], fill=RED, outline=INK, width=6)
            d.rectangle([x - w * 0.22, y - h * 0.75, x + w * 0.22, y + 2], fill=RED)
            text(d, (x, y - h - H * 0.03), txt, fl, YEL, INK, 5)
        elif kind == 'strike' and a in P:                       # the myth word, struck through in red (hump: WATER)
            x, y = P[a]; tw = d.textlength(txt, font=fl); x = min(max(x - W * 0.25, tw / 2 + 30 + W * 0.04), W - tw / 2 - 30 - W * 0.04); ty = max(H * 0.06, y - H * 0.11)
            text(d, (x, ty), txt, fl, WHITE, INK, 5); bb = d.textbbox((x, ty), txt, font=fl, anchor='mm')
            d.line([(bb[0] - 10, bb[3] + 4), (bb[2] + 10, bb[1] - 4)], fill=INK, width=16); d.line([(bb[0] - 10, bb[3] + 4), (bb[2] + 10, bb[1] - 4)], fill=RED, width=9)
        elif kind == 'rays' and a in P and b in P:              # sun rays beating down on the back
            (x0, y0), (x1, y1) = P[a], P[b]; x0 = min(max(x0, 0), W); y0 = max(y0, 0)
            for k in range(-1, 2):
                A = (x0 + (x1 - x0) * 0.25 + k * W * 0.05, y0 + (y1 - y0) * 0.25); B = (x1 + k * W * 0.06, y1 - H * 0.035)
                arrow(d, A, B, (255, 170, 40), 8)
        elif kind == 'vbar' and a in P and b in P:              # height bar: belly above the hot layer
            (x0, y0), (x1, y1) = P[a], P[b]; x = min(x0, x1) - W * 0.06
            d.line([(x, y0), (x, y1)], fill=INK, width=12); d.line([(x, y0), (x, y1)], fill=WHITE, width=6)
            for yy in (y0, y1): d.line([(x - 18, yy), (x + 18, yy)], fill=WHITE, width=6)
        elif kind == 'counter' and a in P:                      # bru3D yellow 3D number with its unit, mid-frame, no box
            x = W * 0.5; y = H * 0.16; fb = ImageFont.truetype(FONT, int(H * 0.075))
            for k in range(9, 0, -1): text(d, (x + k * 1.2, y + k * 1.6), txt, fb, (150, 95, 10), (150, 95, 10), 2)    # extruded depth
            text(d, (x, y), txt, fb, YEL, INK, 7)
    words = J['caps']
    if words:                                                   # caption: one or two words, centre at 68% height
        txt, col = words[0]; c = RED if col == 'red' else WHITE
        text(d, (W / 2 + 4, H * 0.68 + 5), txt, fc, INK, INK, 6); text(d, (W / 2, H * 0.68), txt, fc, c, INK, 5)
    im.save(os.path.join(OUT, key + '.jpg'), quality=92); sheet.append((key, im))
# contact sheet: 7 x 2
w, h = 300, 533; S = Image.new('RGB', (w * 7 + 80, h * 2 + 90), 'white'); d = ImageDraw.Draw(S); f = ImageFont.truetype(FONT, 22)
for i, (key, im) in enumerate(sheet):
    x = 10 + (i % 7) * (w + 10); y = 40 + (i // 7) * (h + 40); S.paste(im.resize((w, h), Image.LANCZOS), (x, y)); d.text((x, y - 30), key.replace('_', ' '), font=f, fill=INK)
S.save(os.path.join(OUT, 'keyframes_sheet.jpg'), quality=90); print('POST DONE', len(sheet))
