"""Beaver-style captions + labels drawn in post (aadi v1 notes: Blender text captions/arrows looked glitchy and cheap).
usage: python overlay.py RENDER_DIR OUT_DIR FONT.ttf [start end]
  RENDER_DIR has frames/f_%05d.jpg + overlay.json (written by animatic.py). Output: OUT_DIR/f_%05d.jpg at 1080x1920.
Captions: UPPERCASE Arial Black, white with a dark stroke + soft shadow, spoken word yellow #fed43a, problem words red,
centred at 72% of the height, 2-3 words, hard swaps (no pop). Labels: yellow rounded box, dark text, dark arrow with white edge.
"""
import sys, os, json, math
from PIL import Image, ImageDraw, ImageFont, ImageFilter

RD, OD, FONTP = sys.argv[1], sys.argv[2], sys.argv[3]
S0 = int(sys.argv[4]) if len(sys.argv) > 4 else 0
OV = json.load(open(os.path.join(RD, 'overlay.json')))
FPS, NF = OV['fps'], OV['nf']
S1 = int(sys.argv[5]) if len(sys.argv) > 5 else NF
W, H = 1080, 1920
YEL, RED, WHT, INK = (254, 212, 58), (240, 52, 40), (255, 255, 255), (22, 16, 12)
FC = ImageFont.truetype(FONTP, 84); FL = ImageFont.truetype(FONTP, 50)
os.makedirs(OD, exist_ok=True)
CAPY = int(H * 0.72)

def cap_at(t):
    for c in OV['captions']:
        if c['t0'] <= t < c['t1']: return c
    return None

def draw_caption(im, c, t):
    words = c['words']; act = 0
    for i, (w, st, red) in enumerate(words):
        if t >= st - 0.02: act = i
    sp = FC.getlength(' '); ws = [FC.getlength(w) for w, _, _ in words]; tot = sum(ws) + sp * (len(words) - 1)
    sc = min(1.0, (W - 90) / tot)
    f = FC if sc >= 1.0 else ImageFont.truetype(FONTP, int(84 * sc))
    if sc < 1.0: sp = f.getlength(' '); ws = [f.getlength(w) for w, _, _ in words]; tot = sum(ws) + sp * (len(words) - 1)
    x = (W - tot) / 2
    sh = Image.new('L', (W, H), 0); sd = ImageDraw.Draw(sh)
    xx = x
    for (w, _, _), wl in zip(words, ws):
        sd.text((xx + 5, CAPY + 7), w, font=f, anchor='lm', fill=150, stroke_width=8); xx += wl + sp
    sh = sh.filter(ImageFilter.GaussianBlur(7)); im.paste((0, 0, 0), (0, 0), sh)
    d = ImageDraw.Draw(im); xx = x
    for i, ((w, _, red), wl) in enumerate(zip(words, ws)):
        col = YEL if i == act else (RED if red else WHT)
        d.text((xx, CAPY), w, font=f, anchor='lm', fill=col, stroke_width=8, stroke_fill=INK); xx += wl + sp

def draw_label(im, L):
    k = L['k']
    if k < 0.02: return
    d = ImageDraw.Draw(im); txt = L['text']
    tw = FL.getlength(txt); bw, bh = tw + 44, 78
    has = 'pu' in L
    if has:
        px, py = L['pu'] * W, L['pv'] * H
        cy = py - 300 if py - 300 > 170 else py + 300
        cy = max(170, min(H * 0.62, cy))
        cx = max(bw / 2 + 30, min(W - bw / 2 - 30, px))
    else:
        cx, cy = W / 2, H * 0.2
    s = 0.6 + 0.4 * k
    bw2, bh2 = bw * s, bh * s
    if has and k > 0.3:
        sx, sy = cx, cy + (bh2 / 2 if py > cy else -bh2 / 2)
        dx, dy = px - sx, py - sy; ln = math.hypot(dx, dy)
        if ln > 60:
            ux, uy = dx / ln, dy / ln; ex, ey = px - ux * 22, py - uy * 22   # stop just short of the target
            hx, hy = ex - ux * 34, ey - uy * 34; nx, ny = -uy, ux
            tri = [(ex, ey), (hx + nx * 22, hy + ny * 22), (hx - nx * 22, hy - ny * 22)]
            d.line([(sx, sy), (hx, hy)], fill=WHT, width=16); d.polygon(tri, fill=WHT, outline=WHT, width=6)
            d.line([(sx, sy), (hx, hy)], fill=INK, width=9); d.polygon(tri, fill=INK)
    box = [cx - bw2 / 2, cy - bh2 / 2, cx + bw2 / 2, cy + bh2 / 2]
    sh = Image.new('L', (W, H), 0); ImageDraw.Draw(sh).rounded_rectangle([box[0] + 6, box[1] + 9, box[2] + 6, box[3] + 9], 18, fill=140)
    im.paste((0, 0, 0), (0, 0), sh.filter(ImageFilter.GaussianBlur(6)))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle(box, 18, fill=YEL, outline=INK, width=5)
    f = FL if s > 0.97 else ImageFont.truetype(FONTP, max(8, int(50 * s)))
    d.text((cx, cy + 2), txt, font=f, anchor='mm', fill=INK)

for fr in range(S0, min(S1, NF)):
    src = os.path.join(RD, 'frames', 'f_%05d.jpg' % fr); dst = os.path.join(OD, 'f_%05d.jpg' % fr)
    if not os.path.exists(src) or (os.path.exists(dst) and os.path.getsize(dst) > 1000): continue
    t = fr / FPS
    im = Image.open(src).convert('RGB').resize((W, H), Image.LANCZOS)
    L = OV['labels'].get(str(fr))
    if L: draw_label(im, L)
    c = cap_at(t)
    if c: draw_caption(im, c, t)
    im.save(dst, quality=90)
    if fr % 300 == 0: print('OVL', fr, flush=True)
print('OVL DONE', flush=True)
