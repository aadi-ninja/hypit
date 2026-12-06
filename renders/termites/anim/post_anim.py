# Termite animatic post pass: per-frame grades (night / storm / dawn), 2D rain, signs tracked to their 3D anchors,
# yellow labels, bru3D captions (one word, centred at 68% height, problem words red), then the mux with the audio mix.
#   python post_anim.py FRAMES_DIR anim_overlays.json OUT.mp4 --audio mix.m4a [--font X.ttf] [--ffmpeg ffmpeg] [--jobs 4]
import sys, os, json, glob, math, subprocess, random
from PIL import Image, ImageDraw, ImageFont
from concurrent.futures import ProcessPoolExecutor
argv = sys.argv[1:]; FR, OVJ, OUT = argv[0], argv[1], argv[2]
def arg(k, d=None): return argv[argv.index(k) + 1] if k in argv else d
HERE = os.path.dirname(os.path.abspath(__file__))
FB = arg('--font')
for cand in ([FB] if FB else []) + [r'C:\Windows\Fonts\ariblk.ttf', '/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf', '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf']:
    if cand and os.path.exists(cand): FB = cand; break
FF = arg('--ffmpeg', 'ffmpeg'); AUD = arg('--audio'); JOBS = int(arg('--jobs', '4'))
OV = json.load(open(OVJ)); FPS = OV['fps']
VO = json.load(open(os.path.join(HERE, '..', 'keys', 'vo_words.json')))
RED = set("blind starve can't digest stale see rips claws sticky tongue alarm bakes cold rains storm washes chunk away cracks no water deep anteater walk".split())
INK = (28, 20, 16); WHITE = (255, 255, 255); REDC = (238, 52, 44); YEL = (254, 212, 58); GRN = (110, 205, 70); BLUE = (90, 180, 255)
def font(px): return ImageFont.truetype(FB, max(8, int(px)))
def txt(d, xy, s, f, fill, sw, anchor='mm'):
    d.text((xy[0] + sw * 0.6, xy[1] + sw * 0.9), s, font=f, fill=(0, 0, 0, 110), stroke_width=sw, stroke_fill=(0, 0, 0, 110), anchor=anchor)
    d.text(xy, s, font=f, fill=fill, stroke_width=sw, stroke_fill=INK, anchor=anchor)
def word(t):
    for w in VO:
        if w['start'] - 0.02 <= t < w['end'] + 0.12: return w['word'].strip('.,…').lower()
    return ''
def ease(x): x = max(0.0, min(1.0, x)); return x * x * (3 - 2 * x)
def grade_amt(t):
    out = {}
    for t0, t1, kind, fade in OV['grade']:
        if t0 - fade <= t <= t1 + fade:
            k = min(ease((t - (t0 - fade)) / fade) if fade else 1, ease(((t1 + fade) - t) / fade) if fade else 1)
            out[kind] = max(out.get(kind, 0), k)
    return out
GRADES = dict(night=((0.42, 0.5, 0.85), 0.85), storm=((0.62, 0.66, 0.74), 0.6), dawn=((1.0, 0.82, 0.62), 0.45))
def apply_grade(im, g):
    for kind, k in g.items():
        if k <= 0: continue
        col, strength = GRADES[kind]; a = k * strength
        mul = Image.new('RGB', im.size, tuple(int(255 * c) for c in col))
        from PIL import ImageChops
        im = Image.blend(im, ImageChops.multiply(im, mul), a)
    return im
def flash_amt(t):   # v007 lightning: full peak for 2 frames from t0, then fades out over 'fade' seconds
    a = 0.0
    for e in OV.get('flash', []):
        t0, peak, fade = e[:3]; rise = e[4] if len(e) > 4 else 0.0
        if t0 - 1e-6 <= t <= t0 + 2.0 / FPS: a = max(a, peak)
        elif t0 + 2.0 / FPS < t < t0 + 2.0 / FPS + fade: a = max(a, peak * (1 - (t - t0 - 2.0 / FPS) / fade))
        elif rise > 0 and t0 - rise < t < t0: a = max(a, peak * (1 - (t0 - t) / rise))
    return a
def flash_col(t):   # white lightning by default; (0,0,0) = a dip to black (v007d night swap)
    for e in OV.get('flash', []):
        rise = e[4] if len(e) > 4 else 0.0
        if len(e) > 3 and e[0] - rise - 1e-6 <= t <= e[0] + 2.0 / FPS + e[2]: return tuple(int(255 * c) for c in e[3])
    return (255, 255, 252)
def rain_on(t): return any(a <= t <= b for a, b in OV['rain'])

def draw_frame(f):
    src = os.path.join(FR, 'f_%05d.png' % f); dst = os.path.join(FR + '_post', 'f_%05d.png' % f)
    if not os.path.exists(src): return
    t = (f - 1) / FPS
    im = Image.open(src).convert('RGB'); W, H = im.size; s = W / 1080.0
    im = apply_grade(im, grade_amt(t))
    fl = flash_amt(t)
    if fl > 0.001: im = Image.blend(im, Image.new('RGB', im.size, flash_col(t)), fl)
    im = im.convert('RGBA')
    lay = Image.new('RGBA', im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    capy = H * 0.68; band = (capy - 70 * s, capy + 70 * s)
    def clampy(y): return min(y, band[0] - 90 * s)
    if rain_on(t):
        r = random.Random(f)
        for _ in range(170):
            x, y = r.uniform(-50, W), r.uniform(-50, H); L = r.uniform(40, 90) * s
            d.line([(x, y), (x + L * 0.25, y + L)], fill=(215, 230, 245, 150), width=max(1, int(3 * s)))
    for sg in OV['signs']:
        fr = sg['frames'].get(str(f))
        if fr is None: continue
        k = sg['kind']; age = t - sg['t0']; left = sg['t1'] - t
        pin = ease(age / 0.15) if age < 0.15 else 1.0
        def P(key):
            v = fr.get(key)
            if not v or v[2] <= 0: return None
            return (v[0] * W, v[1] * H)
        if k == 'measure':
            a, b = P('a'), P('b')
            if not a or not b: continue
            if not sg.get('vertical'): a = (a[0], clampy(a[1])); b = (b[0], clampy(b[1]))
            b = (a[0] + (b[0] - a[0]) * pin, a[1] + (b[1] - a[1]) * pin)
            for wdt, c in ((12, INK), (6, WHITE)):
                d.line([a, b], fill=c, width=int(wdt * s))
                for p in (a, b):
                    dx, dy = b[0] - a[0], b[1] - a[1]; L = math.hypot(dx, dy) or 1; nx, ny = -dy / L * 22 * s, dx / L * 22 * s
                    d.line([(p[0] - nx, p[1] - ny), (p[0] + nx, p[1] + ny)], fill=c, width=int(wdt * s))
            m = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
            if sg.get('vertical'):
                off = 30 * s if sg.get('left') else -30 * s
                txt(d, (m[0] + off, m[1]), sg['text'], font(54 * s), YEL, int(6 * s), anchor='lm' if sg.get('left') else 'rm')
            else: txt(d, (m[0], m[1] - 46 * s), sg['text'], font(58 * s), YEL, int(6 * s))
            continue
        p = P('at')
        if p is None: continue
        x, y = p[0], clampy(p[1]); x = max(110 * s, min(W - 110 * s, x))
        if k == 'tag':
            txt(d, (x, y), sg['text'], font(58 * s * pin), YEL, int(6 * s))
        elif k == 'counter':
            (ta, va), (tb, vb) = sg['values']; v = va + (vb - va) * ease((t - ta) / max(0.01, tb - ta))
            v = int(round(v, -int(max(0, math.log10(max(v, 1)) - 1)))) if v > 100 else int(v)
            txt(d, (x, y), '{:,}'.format(v) + (sg.get('suffix', '') if t >= tb - 0.05 else ''), font(84 * s), YEL, int(8 * s))
        elif k == 'cross':
            r = (40 if sg.get('small') else 70) * s * pin
            for (a_, b_) in (((x - r, y - r), (x + r, y + r)), ((x - r, y + r), (x + r, y - r))):
                d.line([a_, b_], fill=INK, width=int(36 * s * (0.6 if sg.get('small') else 1))); d.line([a_, b_], fill=REDC, width=int(24 * s * (0.6 if sg.get('small') else 1)))
        elif k == 'tick':
            r = 70 * s * pin; pts = [(x - r, y), (x - r * 0.3, y + r * 0.7), (x + r, y - r * 0.8)]
            d.line(pts, fill=INK, width=int(38 * s), joint='curve'); d.line(pts, fill=GRN, width=int(24 * s), joint='curve')
        elif k == 'danger':
            pulse = 1.0 + 0.12 * math.sin(age * 12)
            for r, w_, c in ((92, 14, INK), (92, 9, REDC), (62, 10, INK), (62, 6, REDC)):
                rr = r * s * pulse * pin; d.ellipse([x - rr, y - rr, x + rr, y + rr], outline=c, width=int(w_ * s))
            txt(d, (x, y), '!', font(96 * s * pin), REDC, int(7 * s))
        elif k == 'stink':
            for i in range(3):
                pts = [(x + (i - 1) * 90 * s + 22 * s * math.sin(j * 0.9 + age * 6), y - j * 22 * s) for j in range(9)]
                d.line(pts, fill=INK, width=int(18 * s), joint='curve'); d.line(pts, fill=(150, 200, 60), width=int(10 * s), joint='curve')
        elif k == 'hunger':
            for i in range(3):
                rr = (30 + 22 * i + 10 * math.sin(age * 10)) * s
                d.arc([x - rr, y - rr, x + rr, y + rr], 200, 340, fill=INK, width=int(12 * s)); d.arc([x - rr, y - rr, x + rr, y + rr], 200, 340, fill=REDC, width=int(6 * s))
            txt(d, (x, y + 10 * s), 'grrr', font(50 * s), REDC, int(5 * s))
        elif k == 'thermo':
            hot = sg.get('hot', True); h = 190 * s; w_ = 34 * s; c = REDC if hot else BLUE; lvl = 0.85 if hot else 0.25
            if sg['text'].endswith('°'): lvl = 0.55
            x = max(140 * s, min(W - 260 * s, x))
            d.rounded_rectangle([x - w_ / 2, y - h, x + w_ / 2, y], radius=w_ / 2, fill=WHITE, outline=INK, width=int(7 * s))
            d.ellipse([x - w_, y - w_ * 0.4, x + w_, y + w_ * 1.6], fill=c, outline=INK, width=int(7 * s))
            d.rounded_rectangle([x - w_ / 4, y - h * lvl * pin, x + w_ / 4, y + 4 * s], radius=w_ / 4, fill=c)
            txt(d, (x + w_ + 18 * s, y - h * 0.55), sg['text'], font(72 * s), YEL if hot else WHITE, int(7 * s), anchor='lm')
        elif k == 'bang':
            fl = (f // 3) % 2
            for i in range(7):
                a_ = -math.pi / 2 + (i - 3) * 0.42; r0, r1 = (30 + 8 * fl) * s, (62 + 12 * fl) * s
                A, B = (x + r0 * math.cos(a_), y + r0 * math.sin(a_)), (x + r1 * math.cos(a_), y + r1 * math.sin(a_))
                d.line([A, B], fill=INK, width=int(12 * s)); d.line([A, B], fill=YEL, width=int(7 * s))
        elif k == 'sun':
            r = 70 * s * pin
            for i in range(12):
                a_ = i * math.pi / 6 + age * 0.8; A = (x + r * 1.25 * math.cos(a_), y + r * 1.25 * math.sin(a_)); B = (x + r * 1.65 * math.cos(a_), y + r * 1.65 * math.sin(a_))
                d.line([A, B], fill=INK, width=int(16 * s)); d.line([A, B], fill=(255, 200, 40), width=int(9 * s))
            d.ellipse([x - r, y - r, x + r, y + r], fill=(255, 205, 50), outline=INK, width=int(7 * s))
        elif k == 'label':
            f_ = font(92 * s * (0.6 + 0.4 * pin)); tw = d.textlength(sg['text'], font=f_)
            x = max(tw / 2 + 40 * s, min(W - tw / 2 - 40 * s, p[0])); y = max(150 * s, min(band[0] - 120 * s, p[1]))
            txt(d, (x, y), sg['text'], f_, YEL, int(9 * s))
    for sg in OV['signs']:          # screen-space signs (no 3D anchor)
        if not (sg['t0'] <= t <= sg['t1']): continue
        k = sg['kind']; age = t - sg['t0']; pin = ease(age / 0.2)
        if k == 'timetag':
            if 'values' in sg:
                (ta, va), (tb, vb) = sg['values']; v = int(round(va + (vb - va) * ease((t - ta) / max(0.01, tb - ta)))); s_ = '>> %d %s' % (v, sg['text'] if v != 1 else sg['text'].rstrip('s'))
            else: s_ = '>> ' + sg['text']
            txt(d, (60 * s, 170 * s), s_, font(66 * s * (0.7 + 0.3 * pin)), WHITE, int(7 * s), anchor='lm')
        elif k == 'skyline':
            skyline(d, W, H, s, t, sg)
    w = word(t)
    if w: txt(d, (W / 2, capy), w, font(84 * s), REDC if w in RED else WHITE, int(7 * s))
    Image.alpha_composite(im, lay).convert('RGB').save(dst)

def skyline(d, W, H, s, t, sg):
    """'If termites were our size': a termite = a person, then the tower twice as tall as the tallest building"""
    age = t - sg['t0']; gy = H * 0.6           # ground line of the infographic (above the caption band)
    k1 = ease(age / 0.4)
    # left: termite -> person
    cx = W * 0.2
    if age < 1.5:
        d.ellipse([cx - 40 * s, gy - 40 * s, cx + 40 * s, gy], fill=(241, 227, 191), outline=INK, width=int(5 * s))
        d.ellipse([cx + 30 * s, gy - 38 * s, cx + 62 * s, gy - 8 * s], fill=(214, 140, 70), outline=INK, width=int(5 * s))
        txt(d, (cx + 120 * s, gy - 20 * s), '=', font(80 * s), WHITE, int(6 * s))
        px = cx + 210 * s; ph = 150 * s * k1
        d.ellipse([px - 22 * s, gy - ph - 44 * s, px + 22 * s, gy - ph], fill=(250, 220, 180), outline=INK, width=int(5 * s))
        d.rounded_rectangle([px - 30 * s, gy - ph, px + 30 * s, gy], radius=int(16 * s), fill=(80, 140, 220), outline=INK, width=int(5 * s))
        return
    k2 = ease((age - 1.5) / 0.8)
    # right: tallest building vs the termite tower at human scale (2x)
    bx = W * 0.32; bh = H * 0.22; mx = W * 0.68; mh = bh * 2 * k2
    # v005 (aadi): the tallest building is the Burj Khalifa: stepped glass tiers and a long needle spire
    tiers = [(1.0, 0.0, 0.26), (0.82, 0.26, 0.46), (0.64, 0.46, 0.62), (0.46, 0.62, 0.76), (0.3, 0.76, 0.86)]
    for wmul, z0, z1 in tiers:
        hw = 46 * s * wmul
        d.polygon([(bx - hw, gy - bh * z0), (bx - hw * 0.9, gy - bh * z1), (bx + hw * 0.9, gy - bh * z1), (bx + hw, gy - bh * z0)], fill=(176, 204, 228), outline=INK, width=int(5 * s))
        d.line([(bx, gy - bh * z0), (bx, gy - bh * z1)], fill=(120, 150, 180), width=int(3 * s))
    d.polygon([(bx - 7 * s, gy - bh * 0.86), (bx, gy - bh * 1.0), (bx + 7 * s, gy - bh * 0.86)], fill=(176, 204, 228), outline=INK, width=int(5 * s))
    txt(d, (bx, gy + 40 * s), 'Burj Khalifa', font(40 * s), WHITE, int(5 * s))
    mp = [(mx - 120 * s, gy), (mx - 70 * s, gy - mh * 0.55), (mx - 30 * s, gy - mh * 0.92), (mx, gy - mh), (mx + 25 * s, gy - mh * 0.85), (mx + 60 * s, gy - mh * 0.5), (mx + 120 * s, gy)]
    if mh > 4: d.polygon(mp, fill=(184, 85, 44), outline=INK, width=int(6 * s))
    txt(d, (mx, gy + 40 * s), 'termite tower', font(40 * s), WHITE, int(5 * s))
    if k2 > 0.9: txt(d, (mx + 150 * s, gy - mh * 0.6), 'x2', font(90 * s), YEL, int(8 * s))

if __name__ == '__main__':
    os.makedirs(FR + '_post', exist_ok=True)
    fs = sorted(int(os.path.basename(p)[2:7]) for p in glob.glob(os.path.join(FR, 'f_*.png')))
    with ProcessPoolExecutor(JOBS) as ex: list(ex.map(draw_frame, fs, chunksize=20))
    cmd = [FF, '-y', '-framerate', str(FPS), '-start_number', str(fs[0]), '-i', os.path.join(FR + '_post', 'f_%05d.png')]
    if AUD: cmd += ['-i', AUD, '-map', '0:v', '-map', '1:a', '-c:a', 'aac', '-b:a', '192k', '-shortest']
    cmd += ['-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '20', '-movflags', '+faststart', OUT]
    subprocess.check_call(cmd); print('POST DONE', OUT)
