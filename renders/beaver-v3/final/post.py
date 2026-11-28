# 2D post pass (bru3D captions like sb_overlay, labels + arrows, waterline) over the rendered frames, then mux with the VO.
#   python post.py [--still 1,200] -> stills/check_####.jpg     python post.py -> beaver_v3_final.mp4
import json, sys, os, subprocess, math
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); SRC = os.path.join(HERE, '..', 'src')
W, H = 1080, 1920; FPS = 60; CAP_Y = int(H * 0.80); BAND = (CAP_Y - 90, CAP_Y + 90)
FB = r'C:\Windows\Fonts\ariblk.ttf'
cap_f = ImageFont.truetype(FB, 74); lab_f = ImageFont.truetype(FB, 50); md = ImageFont.truetype(FB, 26)
shots = json.load(open(os.path.join(HERE, 'shots.json')))
words = json.load(open(os.path.join(SRC, 'words_raw.json')))
for w in words: w['s'] /= 0.91; w['e'] /= 0.91
SMALL = {'a', 'an', 'the', 'to', 'of', 'and', 'in', 'on', 'his', 'he', 'it', 'is', 'up', 'so', 'but', 'for', 'with', 'by', 'at', 'from'}
CH = []; cur = []
for w in words:
    cur.append(w)
    bare = w['w'].strip('.,!?').lower()
    if bare in SMALL and len(cur) < 3 and not w['w'][-1] in '.,!?': continue
    CH.append(cur); cur = []
if cur: CH.append(cur)
def caption(t):
    """chunk being spoken at t (held until the next chunk starts); active word highlighted"""
    cur = None
    for i, c in enumerate(CH):
        if c[0]['s'] - 0.05 <= t: cur = i
    if cur is None: return None, None
    c = CH[cur]; nxt = CH[cur + 1][0]['s'] if cur + 1 < len(CH) else 1e9
    if t > c[-1]['e'] + 0.6 and t < nxt - 0.05: return None, None
    act = max([k for k, w in enumerate(c) if w['s'] - 0.03 <= t] or [0])
    return [w['w'].strip('.,!?').upper() for w in c], act
def text(d, xy, s, f, fill, stroke, sw, anchor='mm'):
    d.text(xy, s, font=f, fill=fill, stroke_width=sw, stroke_fill=stroke, anchor=anchor)
def arrow(d, a, b, col=(255, 255, 255), outline=(30, 22, 16)):
    for wdt, c in ((14, outline), (7, col)): d.line([a, b], fill=c, width=wdt)
    ang = math.atan2(b[1] - a[1], b[0] - a[0]); L = 34
    d.polygon([b, (b[0] - L * math.cos(ang - 0.45), b[1] - L * math.sin(ang - 0.45)), (b[0] - L * math.cos(ang + 0.45), b[1] - L * math.sin(ang + 0.45))], fill=outline)
    d.polygon([b, (b[0] - (L - 9) * math.cos(ang - 0.38), b[1] - (L - 9) * math.sin(ang - 0.38)), (b[0] - (L - 9) * math.cos(ang + 0.38), b[1] - (L - 9) * math.sin(ang + 0.38))], fill=col)
def shot_of(f):
    for s in shots:
        if s['f0'] <= f <= s['f1']: return s
    return shots[-1]
def overlay(im, f):
    t = (f - 1) / FPS; s = shot_of(f); d = ImageDraw.Draw(im); lt = (f - s['f0']) / FPS
    if s.get('waterline_xy') and lt > 0.6:
        (x0, y0), (x1, y1) = s['waterline_xy']; steps = 24; k = min(1.0, (lt - 0.6) / 0.4)
        for i in range(0, int(steps * k), 2):
            p = (x0 + (x1 - x0) * i / steps, y0 + (y1 - y0) * i / steps); q = (x0 + (x1 - x0) * (i + 1) / steps, y0 + (y1 - y0) * (i + 1) / steps)
            d.line([p, q], fill=(255, 255, 255), width=8)
        text(d, ((x0 + x1) / 2, min(y0, y1) - 40), 'WATERLINE', md, (255, 255, 255), (30, 22, 16), 4)
    if s.get('label') and s.get('label_xy') and lt > 0.15:
        pop = min(1.0, (lt - 0.15) / 0.18); sc_ = 0.6 + 0.4 * pop + 0.12 * math.sin(pop * math.pi)
        ax, ay = s['label_xy']
        ly = ay - 330 if ay > 700 else ay + 330
        ly = max(160, min(ly, BAND[0] - 120)); lx = max(270, min(W - 270, ax + (120 if ax < W / 2 else -120)))
        f_ = ImageFont.truetype(FB, max(10, int(50 * sc_))); tw = d.textlength(s['label'], font=f_); hh = 46 * sc_
        d.rounded_rectangle([lx - tw / 2 - 26 * sc_, ly - hh, lx + tw / 2 + 26 * sc_, ly + hh], radius=int(24 * sc_), fill=(255, 205, 60), outline=(30, 22, 16), width=6)
        text(d, (lx, ly), s['label'], f_, (30, 22, 16), (30, 22, 16), 0)
        if pop >= 1.0: arrow(d, (lx, ly + (52 if ay > ly else -52)), (ax, ay - (20 if ay > ly else -20)))
    ws, act = caption(t)
    if ws:
        full = ' '.join(ws); f_ = cap_f
        while d.textlength(full, font=f_) > W - 80: f_ = ImageFont.truetype(FB, f_.size - 4)
        x = W / 2 - d.textlength(full, font=f_) / 2
        for k, wd in enumerate(ws):
            wl = d.textlength(wd, font=f_)
            col = (255, 214, 60) if k == act else (255, 255, 255)
            text(d, (x + wl / 2 + 4, CAP_Y + 6), wd, f_, (30, 22, 16), (30, 22, 16), 7)
            text(d, (x + wl / 2, CAP_Y), wd, f_, col, (30, 22, 16), 6)
            x += wl + d.textlength(' ', font=f_)
    return im
argv = sys.argv[1:]
FR = os.path.join(HERE, 'frames')
if '--still' in argv:
    os.makedirs(os.path.join(HERE, 'stills'), exist_ok=True)
    for f in [int(x) for x in argv[argv.index('--still') + 1].split(',')]:
        src = os.path.join(argv[argv.index('--dir') + 1] if '--dir' in argv else FR, 'f_%05d.jpg' % f)
        overlay(Image.open(src).convert('RGB').resize((W, H)), f).save(os.path.join(HERE, 'stills', 'check_%05d.jpg' % f), quality=90)
    sys.exit()
NF = int(argv[argv.index('--limit') + 1]) if '--limit' in argv else shots[-1]['f1']; out = os.path.join(HERE, 'test_post.mp4' if '--limit' in argv else 'beaver_v3_final.mp4')
ff = subprocess.Popen(['ffmpeg', '-loglevel', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '%dx%d' % (W, H), '-r', str(FPS), '-i', '-',
                       '-i', os.path.join(SRC, 'beaver_vo.wav'), '-c:v', 'libx264', '-preset', 'medium', '-crf', '18', '-pix_fmt', 'yuv420p',
                       '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', '-shortest', out], stdin=subprocess.PIPE)
last = None
for f in range(1, NF + 1):
    p = os.path.join(FR, 'f_%05d.jpg' % f)
    im = Image.open(p).convert('RGB') if os.path.exists(p) else last.copy()
    last = im.copy(); ff.stdin.write(overlay(im, f).tobytes())
    if f % 600 == 0: print('post', f, '/', NF, flush=True)
ff.stdin.close(); ff.wait(); print('WROTE', out)
