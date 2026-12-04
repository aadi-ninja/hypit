# v006 post (aadi's v005 notes): NO white flash and NO splice -- beat 2 is a cartoon thought bubble out of the flying hawk's head showing
# the chomp-OUCH-spit (the tease pass), with OUCH! + stars; 'too wide' brackets (throat vs her) + red X at 50.4-52.0 s; HUD lock once
# the lens is behind its back. Everything else as v005.
# v005 post: + target-lock HUD (beat 1), tease splice (beat 2), feature labels with arrows (beat 3), sun glow + rays (beat 4),
# green stink lines (beat 11), hawk screech; --stills DIR renders the overlays onto single frames (f_NNNNN.jpg) for review.
# v009: hawk_screech_alt cut to its first cry (the 9 s sample has 3: one landed on 'smaller than your hand'); blood_spray_face on the jet hit; fart_stink on 'nasty'
# Horned lizard film post pass (no 3D): captions in bru3D's style (one word at a time, white bold, thin dark outline + soft shadow, centre at 68% height),
# the one label (CAMOUFLAGE, pops in on "That's her camouflage" with an arrow to her), then VO + ducked music + SFX, mux.
#   python post.py SRC.mp4 OUT.mp4 --meta DIR(with anchors.json, sfx_events.json) [--ffmpeg PATH] [--music PATH] [--fps 30] [--preview f1,f2]
# Runs on the render laptop (music lives there) or in the cloud (no --music: VO + SFX only, says so).
import json, sys, os, subprocess, math, argparse
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.normpath(os.path.join(HERE, '..', '..', '..'))
ap = argparse.ArgumentParser(); ap.add_argument('src'); ap.add_argument('out'); ap.add_argument('--meta', required=True); ap.add_argument('--fps', type=int, default=30)
ap.add_argument('--ffmpeg', default='ffmpeg'); ap.add_argument('--music', default=None); ap.add_argument('--preview')
ap.add_argument('--grade', action='store_true', help='look B per-scene colour grade (library/grade.py)')
ap.add_argument('--tease', default=None, help='dir of the cam_tease pass frames (f_NNNNN.jpg)')
ap.add_argument('--stills', default=None, help='dir of rendered stills: draw the overlays on each and write to OUT (a dir)')
ap.add_argument('--vo', default=os.path.join(HERE, '..', 'src', 'vo', 'horned_lizard_vo_locked.wav'))
a = ap.parse_args(); FPS = a.fps; FF = a.ffmpeg
TMP = os.path.join(os.path.dirname(os.path.abspath(a.out)), '_post'); os.makedirs(TMP, exist_ok=True)
FB = os.path.join(HERE, 'fonts', 'DejaVuSans-Bold.ttf')
import re, glob
if a.stills: W, H = Image.open(sorted(glob.glob(os.path.join(a.stills, 'f_*.jpg')))[0]).size
else:
    probe = subprocess.run([FF, '-hide_banner', '-i', a.src], capture_output=True, text=True).stderr
    W, H = [int(x) for x in re.search(r', (\d{3,4})x(\d{3,4})', probe).groups()]
SC = W / 1080.0
CAP_Y = int(H * 0.68); BAND_TOP = CAP_Y - int(70 * SC)   # bru3D: text centre at 68% of the height (measured on their Short)
cap_f = ImageFont.truetype(FB, int(100 * SC)); lab_f = ImageFont.truetype(FB, int(52 * SC))   # caption letters ~4% of the height
INK = (29, 34, 38); YEL = (254, 212, 58); WHITE = (255, 255, 255)
words = json.load(open(os.path.join(HERE, '..', 'src', 'vo', 'words_locked.json')))
LABELS = [dict(t=8.82, t1=10.35, text='FLAT ROUND BODY', anchor='body'), dict(t=10.56, t1=12.45, text='HORNS', anchor='horntip'),
          dict(t=12.56, t1=14.55, text='SPIKES', anchor='spikes'), dict(t=29.30, t1=30.90, text='CAMOUFLAGE', anchor='lizard')]
LABEL = LABELS[-1]
RED = (255, 52, 52)
META = json.load(open(os.path.join(a.meta, 'film_meta.json')))
SMALL = {'a', 'an', 'the', 'to', 'of', 'and', 'in', 'on', 'her', 'she', 'it', 'is', 'up', 'so', 'but', 'for', 'with', 'at', 'from', 'that', 'than',
         'too', 'its', "that's", "she's", "it's", "there's", "don't", 'one', 'has', 'can', 'as', 'when', 'your', 'out', 'down', 'into'}
CH = []; cur = []
for w in words:
    cur.append(w); bare = w['w'].strip('.,!?"').lower(); endp = w['w'][-1] in '.,!?"'
    if bare in SMALL and len(cur) < 3 and not endp: continue
    if len(cur) < 2 and not endp and len(bare) < 6: continue
    CH.append(cur); cur = []
if cur: CH.append(cur)
def chunk_at(t):
    for i, c in enumerate(CH):
        nxt = CH[i + 1][0]['s'] if i + 1 < len(CH) else 1e9
        if c[0]['s'] <= t < min(nxt, c[-1]['e'] + 0.4): return c
    return None
AN = json.load(open(os.path.join(a.meta, 'anchors.json')))
def anchor(f, key='lizard'):                                    # anchors are keyed by 30 fps frame; v007: at 60 fps blend the two nearest keys
    x = (f - 1) * 30 / FPS + 1; f0 = int(math.floor(x)); u = x - f0
    v0 = AN.get(str(f0), {}).get(key); v1 = AN.get(str(f0 + 1), {}).get(key)
    if v0 and v1: v = (v0[0] + (v1[0] - v0[0]) * u, v0[1] + (v1[1] - v0[1]) * u)
    else: v = v0 or (v1 if u > 0.25 else None)
    return (v[0] * SC, v[1] * SC) if v else None
def text(d, xy, s, f, fill, stroke, sw, anchor='mm'): d.text(xy, s, font=f, fill=fill, stroke_width=sw, stroke_fill=stroke, anchor=anchor)
def ease(x): x = max(0.0, min(1.0, x)); return x * x * (3 - 2 * x)
def pop(x):
    if x <= 0: return 0.0
    if x < 0.6: return 1.12 * ease(x / 0.6)
    return 1.12 - 0.12 * ease((x - 0.6) / 0.4)
def arrow(d, p, q, k=1.0):
    q = (p[0] + (q[0] - p[0]) * k, p[1] + (q[1] - p[1]) * k)
    for wd, c in ((int(20 * SC), INK), (int(11 * SC), WHITE)): d.line([p, q], fill=c, width=max(1, wd))
    ang = math.atan2(q[1] - p[1], q[0] - p[0])
    for L, sp, c in ((50 * SC, 0.5, INK), (38 * SC, 0.42, WHITE)):
        d.polygon([q, (q[0] - L * math.cos(ang - sp), q[1] - L * math.sin(ang - sp)), (q[0] - L * math.cos(ang + sp), q[1] - L * math.sin(ang + sp))], fill=c)
LAST = {}; DREW = [0]
def label(im, f):
    t = (f - 1) / FPS
    for LB in LABELS:
        if LB['t'] <= t < LB['t1']: im = label1(im, f, LB)
    return im
def label1(im, f, LB):
    t = (f - 1) / FPS
    age = t - LB['t']; fade = min(1.0, (LB['t1'] - t) / 0.3)
    A = anchor(f, LB['anchor']) or LAST.get(LB['text'])
    if A is None: return im
    LAST[LB['text']] = A; DREW[0] += 1; ax, ay = A
    ov = Image.new('RGBA', im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
    ly = ay - 300 * SC if ay > 640 * SC else ay + 300 * SC; ly = max(150 * SC, min(ly, BAND_TOP - 110 * SC))
    tw = d.textlength(LB['text'], font=lab_f); lx = max(tw / 2 + 50 * SC, min(W - tw / 2 - 50 * SC, ax + (120 * SC if ax < W / 2 else -120 * SC)))
    if age > 0.15: arrow(d, (ax + (lx - ax) * 0.15, ly + (50 * SC if ay > ly else -50 * SC)), (ax, ay - (24 * SC if ay > ly else -24 * SC)), k=ease((age - 0.15) / 0.25) or 0.001)
    s = pop(age / 0.3)
    if s > 0:
        bw, bh = int(tw + 56 * SC), int(92 * SC); box = Image.new('RGBA', (bw + 12, bh + 12), (0, 0, 0, 0)); bd = ImageDraw.Draw(box)
        bd.rounded_rectangle([6, 6, bw + 6, bh + 6], radius=int(26 * SC), fill=YEL, outline=INK, width=max(2, int(6 * SC)))
        text(bd, ((bw + 12) / 2, (bh + 12) / 2), LB['text'], lab_f, INK, INK, 0)
        box = box.resize((max(1, int(box.width * s)), max(1, int(box.height * s)))); ov.alpha_composite(box, (int(lx - box.width / 2), int(ly - box.height / 2)))
    if fade < 1: ov.putalpha(ov.getchannel('A').point(lambda v: int(v * fade)))
    return Image.alpha_composite(im, ov)
HUD0, HUD_LOCK, HUD1 = 1.85, 2.60, 3.70
hud_f = ImageFont.truetype(FB, int(40 * SC))
def hud(im, f):                                                  # beat 1: the hawk's target lock on her
    t = (f - 1) / FPS
    if not (HUD0 <= t < HUD1): return im
    A = anchor(f, 'lizard') or LAST.get('hud')
    if A is None: return im
    LAST['hud'] = A; ax, ay = A; DREW[0] += 1
    ov = Image.new('RGBA', im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
    u = ease((t - HUD0) / (HUD_LOCK - HUD0)); R = (330 - 215 * u) * SC; locked = t >= HUD_LOCK
    col = RED if locked else WHITE; al = int(255 * min(1.0, (t - HUD0) / 0.15, (HUD1 - t) / 0.2))
    c = col + (al,); k_ = INK + (int(al * 0.6),)
    for wd, cc in ((int(9 * SC), k_), (int(4 * SC), c)):
        d.ellipse([ax - R, ay - R, ax + R, ay + R], outline=cc, width=wd)
        for ang in (0, 90, 180, 270):                            # crosshair ticks
            ca, sa = math.cos(math.radians(ang)), math.sin(math.radians(ang))
            d.line([(ax + ca * R * 0.62, ay + sa * R * 0.62), (ax + ca * R * 1.18, ay + sa * R * 1.18)], fill=cc, width=wd)
    B = R * 1.32 + (1 - u) * 60 * SC; L = 46 * SC; rot = math.radians(45 * (1 - u))
    for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1)):            # corner brackets closing in (they turn as they close)
        cx_, cy_ = sx * B, sy * B
        pts = [(cx_, cy_ - sy * L), (cx_, cy_), (cx_ - sx * L, cy_)]
        pts = [(ax + x_ * math.cos(rot) - y_ * math.sin(rot), ay + x_ * math.sin(rot) + y_ * math.cos(rot)) for x_, y_ in pts]
        d.line(pts, fill=k_, width=int(12 * SC), joint='curve'); d.line(pts, fill=c, width=int(6 * SC), joint='curve')
    if locked:
        age = t - HUD_LOCK
        for kk in range(2):                                      # lock pulse
            v = (age - 0.16 * kk) / 0.45
            if 0 <= v < 1:
                rr = R * (1.0 + 0.9 * v); d.ellipse([ax - rr, ay - rr, ax + rr, ay + rr], outline=RED + (int(al * (1 - v)),), width=int(7 * SC))
        if int(age * 6) % 2 == 0 or age > 0.5:
            ty = ay - B - 46 * SC
            if ty < 120 * SC: ty = ay + B + 46 * SC
            text(d, (ax, ty), 'TARGET LOCKED', hud_f, RED + (al,), INK + (al,), int(3 * SC))
    return Image.alpha_composite(im, ov)
SUN0, SUN1 = 14.70, 17.35
_glow = None
def sunglow(im, f):                                              # beat 4: the hot sun glows, slow rays turn
    global _glow
    t = (f - 1) / FPS
    if not (SUN0 <= t < SUN1): return im
    A = anchor(f, 'sun') or LAST.get('sun')
    if A is None: return im
    LAST['sun'] = A; ax, ay = A; DREW[0] += 1
    al = min(1.0, (t - SUN0) / 0.3, (SUN1 - t) / 0.3)
    if _glow is None:
        import numpy as np
        R = int(520 * SC); yy, xx = np.mgrid[-R:R, -R:R]; r = np.sqrt(xx * xx + yy * yy) / R
        g = np.clip(1 - r, 0, 1) ** 2.2; arr = np.zeros((2 * R, 2 * R, 4), np.uint8)
        arr[..., 0] = 255; arr[..., 1] = 236; arr[..., 2] = 150; arr[..., 3] = (g * 210).astype(np.uint8)
        _glow = Image.fromarray(arr, 'RGBA')
    ov = Image.new('RGBA', im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
    n = 14; rot = t * 0.18; R1, R2 = 120 * SC, 900 * SC
    for i in range(n):
        a0 = rot + 2 * math.pi * i / n; w = 0.055
        d.polygon([(ax + R1 * math.cos(a0 - w), ay + R1 * math.sin(a0 - w)), (ax + R2 * math.cos(a0), ay + R2 * math.sin(a0)),
                   (ax + R1 * math.cos(a0 + w), ay + R1 * math.sin(a0 + w))], fill=(255, 240, 170, int(70 * al)))
    ov.alpha_composite(_glow, (int(ax - _glow.width / 2), int(ay - _glow.height / 2)))
    d = ImageDraw.Draw(ov); rs = 150 * SC; d.ellipse([ax - rs, ay - rs, ax + rs, ay + rs], fill=(255, 226, 92, int(255 * al)), outline=(255, 250, 220, int(255 * al)), width=int(10 * SC))
    if al < 1: ov.putalpha(ov.getchannel('A').point(lambda v: int(v * al)))
    return Image.alpha_composite(im, ov)
ST0, ST1 = 69.72, 73.40
def stink(im, f):                                                # beat 11: wavy green stink lines off its face
    t = (f - 1) / FPS
    if not (ST0 <= t < ST1): return im
    A = anchor(f, 'hface') or LAST.get('hface')
    if A is None: return im
    LAST['hface'] = A; ax, ay = A; DREW[0] += 1
    al = min(1.0, (t - ST0) / 0.25, (ST1 - t) / 0.3)
    ov = Image.new('RGBA', im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
    for i, dx in enumerate((-150, -10, 130)):
        ph = t * 7.0 + i * 1.3; rise = ((t * 0.9 + i * 0.33) % 1.0)
        x0 = ax + dx * SC; y0 = ay - 60 * SC - rise * 120 * SC; Lh = 230 * SC
        pts = [(x0 + 26 * SC * math.sin(ph + k * 0.55), y0 - Lh * k / 14) for k in range(15)]
        a_ = int(255 * al * (1 - 0.6 * rise))
        d.line(pts, fill=(36, 74, 22, a_), width=int(20 * SC), joint='curve'); d.line(pts, fill=(128, 214, 64, a_), width=int(11 * SC), joint='curve')
    for i in range(4):                                           # little green puffs
        v = ((t * 1.3 + i * 0.25) % 1.0); px_ = ax + (-120 + 80 * i) * SC; py_ = ay - (40 + 260 * v) * SC; rr = (14 + 18 * v) * SC
        d.ellipse([px_ - rr, py_ - rr, px_ + rr, py_ + rr], fill=(150, 220, 90, int(160 * al * (1 - v))), outline=(36, 74, 22, int(200 * al * (1 - v))), width=int(4 * SC))
    return Image.alpha_composite(im, ov)
TEASE = META.get('tease60' if FPS == 60 and 'tease60' in META else 'tease', {}); TZ_AT = TEASE.get('at', 3.72); TZN = TEASE.get('n', 33); TZF0 = int(round(TZ_AT * FPS)) + 1; OUCH_T = TEASE.get('ouch', 4.07)
ouch_f = ImageFont.truetype(FB, int(118 * SC)); wide_f = ImageFont.truetype(FB, int(58 * SC)); tag_f = ImageFont.truetype(FB, int(46 * SC))
def star(d, c, r, rot, fill):
    pts = []
    for i in range(10):
        rr = r if i % 2 == 0 else r * 0.45; an = rot + i * math.pi / 5; pts.append((c[0] + rr * math.cos(an), c[1] + rr * math.sin(an)))
    d.polygon(pts, fill=fill, outline=INK + (fill[3],), width=max(2, int(5 * SC)))
def tease(im, f):                                                # beat 2: a thought bubble out of its head -- "what if I eat her": chomp, OUCH, spit
    if not a.tease or not (TZF0 <= f < TZF0 + TZN): return im
    k = f - TZF0; t = (f - 1) / FPS; p_ = os.path.join(a.tease, 'f_%05d.jpg' % (TEASE['f0'] + k))
    if not os.path.exists(p_): return im
    DREW[0] += 1; age = k / FPS; left = (TZN - k) / FPS
    s_ = pop(age / 0.28) if age < 0.28 else (1.0 if left > 0.22 else max(0.0, left / 0.22))
    if s_ <= 0.01: return im
    R = int(330 * SC); cx, cy = W // 2, int(560 * SC)
    if OUCH_T <= t < OUCH_T + 0.35: cx += int(14 * SC * math.sin(k * 2.7)); cy += int(9 * SC * math.cos(k * 3.3))   # the bubble jolts on OUCH
    tz = Image.open(p_).convert('RGB'); th = tz.height; side = int(th * 0.62)                      # centre crop of the tease frame
    tz = tz.crop(((tz.width - side) // 2, (th - side) // 2, (tz.width + side) // 2, (th + side) // 2)).resize((2 * R, 2 * R))
    ov = Image.new('RGBA', im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
    A = anchor(f, 'hhead') or LAST.get('hhead') or (W * 0.5, H * 0.45); LAST['hhead'] = A
    for j, (fr, rr) in enumerate(((0.22, 26), (0.45, 40), (0.68, 56))):                        # the little thought puffs from its head
        if age < 0.05 * j: continue
        px_ = A[0] + (cx - A[0]) * fr; py_ = A[1] + (cy + R * 0.9 - A[1]) * fr; r_ = rr * SC
        d.ellipse([px_ - r_, py_ - r_, px_ + r_, py_ + r_], fill=WHITE + (255,), outline=INK + (255,), width=int(7 * SC))
    for i in range(14):                                           # cloud scallops round the bubble
        an = 2 * math.pi * i / 14; bx, by = cx + R * 1.02 * math.cos(an), cy + R * 1.02 * math.sin(an); br = R * 0.30
        d.ellipse([bx - br, by - br, bx + br, by + br], fill=WHITE + (255,), outline=INK + (255,), width=int(8 * SC))
    for i in range(14):
        an = 2 * math.pi * i / 14; bx, by = cx + R * 1.02 * math.cos(an), cy + R * 1.02 * math.sin(an); br = R * 0.30 - 8 * SC
        d.ellipse([bx - br, by - br, bx + br, by + br], fill=WHITE + (255,))
    mask = Image.new('L', (2 * R, 2 * R), 0); ImageDraw.Draw(mask).ellipse([0, 0, 2 * R - 1, 2 * R - 1], fill=255)
    ov.paste(tz, (cx - R, cy - R), mask); d = ImageDraw.Draw(ov)
    d.ellipse([cx - R, cy - R, cx + R, cy + R], outline=INK + (255,), width=int(6 * SC))
    if t >= OUCH_T:                                               # OUCH! + stars (it bit a cactus)
        ag = t - OUCH_T; sp = pop(ag / 0.22)
        for i in range(5):
            an = -math.pi / 2 + (i - 2) * 0.55 + ag * 1.5; rr_ = R * (0.75 + 0.35 * min(1.0, ag / 0.3))
            star(d, (cx + rr_ * math.cos(an), cy - R * 0.15 + rr_ * 0.6 * math.sin(an)), 34 * SC * sp, ag * 4 + i, (254, 212, 58, 255))
        if sp > 0:
            bw = int(d.textlength('OUCH!', font=ouch_f)) + 40; box = Image.new('RGBA', (bw, int(170 * SC)), (0, 0, 0, 0)); bd = ImageDraw.Draw(box)
            text(bd, (bw / 2, box.height / 2), 'OUCH!', ouch_f, RED, INK, int(8 * SC))
            box = box.rotate(-8, resample=Image.BICUBIC, expand=True); box = box.resize((max(1, int(box.width * sp)), max(1, int(box.height * sp))))
            ov.alpha_composite(box, (int(cx + R * 0.35 - box.width / 2), int(cy - R * 0.70 - box.height / 2)))
    if s_ < 0.999:                                                # pop in / out from the centre
        sw, sh_ = max(1, int(W * s_)), max(1, int(H * s_)); sm_ = ov.resize((sw, sh_)); ov = Image.new('RGBA', im.size, (0, 0, 0, 0))
        ov.alpha_composite(sm_, (int(cx - cx * s_), int(cy - cy * s_)))
    return Image.alpha_composite(im, ov)
WD0, WD1, WX = 50.40, 52.02, 51.05
def toowide(im, f):                                              # note 7: "too wide to fit down its throat" -- throat bracket vs her body bracket, then a red X
    t = (f - 1) / FPS
    if not (WD0 <= t < WD1): return im
    g1, g2, l_, r_ = anchor(f, 'gt'), anchor(f, 'gb'), anchor(f, 'wl'), anchor(f, 'wr')
    if None in (g1, g2, l_, r_):
        if 'wide' not in LAST: return im
        g1, g2, l_, r_ = LAST['wide']
    LAST['wide'] = (g1, g2, l_, r_); DREW[0] += 1
    al = min(1.0, (t - WD0) / 0.2, (WD1 - t) / 0.15); ov = Image.new('RGBA', im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
    def bracket(p, q, col, k):                                   # a measuring bracket p..q, drawn out from the middle by k
        m = ((p[0] + q[0]) / 2, (p[1] + q[1]) / 2); p = (m[0] + (p[0] - m[0]) * k, m[1] + (p[1] - m[1]) * k); q = (m[0] + (q[0] - m[0]) * k, m[1] + (q[1] - m[1]) * k)
        dx, dy = q[0] - p[0], q[1] - p[1]; L = max(1e-3, math.hypot(dx, dy)); nx, ny = -dy / L * 26 * SC, dx / L * 26 * SC
        for wd, c in ((int(15 * SC), INK + (int(255 * al),)), (int(7 * SC), col + (int(255 * al),))):
            d.line([p, q], fill=c, width=wd)
            for e in (p, q): d.line([(e[0] - nx, e[1] - ny), (e[0] + nx, e[1] + ny)], fill=c, width=wd)
        return m
    gm = bracket(g1, g2, YEL, ease((t - WD0) / 0.35))
    if t > WD0 + 0.30:
        lm = bracket((l_[0] - 14 * SC, l_[1]), (r_[0] + 14 * SC, r_[1]), RED, ease((t - WD0 - 0.30) / 0.35))
        text(d, (lm[0], lm[1] + 70 * SC), 'HER', tag_f, RED + (int(255 * al),), INK + (int(255 * al),), int(4 * SC))
    text(d, (gm[0] + 120 * SC, gm[1] - 60 * SC), 'THROAT', tag_f, YEL + (int(255 * al),), INK + (int(255 * al),), int(4 * SC))
    if t > WX:                                                    # the big red X over the throat + TOO WIDE!
        k = ease((t - WX) / 0.25); Rx = 95 * SC * k
        for wd, c in ((int(30 * SC), INK + (int(255 * al),)), (int(18 * SC), RED + (int(255 * al),))):
            d.line([(gm[0] - Rx, gm[1] - Rx), (gm[0] + Rx, gm[1] + Rx)], fill=c, width=wd); d.line([(gm[0] - Rx, gm[1] + Rx), (gm[0] + Rx, gm[1] - Rx)], fill=c, width=wd)
        sp = pop((t - WX) / 0.3)
        if sp > 0:
            box = Image.new('RGBA', (int(560 * SC), int(120 * SC)), (0, 0, 0, 0)); bd = ImageDraw.Draw(box)
            bd.rounded_rectangle([6, 6, box.width - 6, box.height - 6], radius=int(26 * SC), fill=RED + (255,), outline=INK + (255,), width=max(2, int(6 * SC)))
            text(bd, (box.width / 2, box.height / 2), 'TOO WIDE!', wide_f, WHITE, INK, int(3 * SC))
            box = box.resize((max(1, int(box.width * sp)), max(1, int(box.height * sp)))); ov.alpha_composite(box, (int(W / 2 - box.width / 2), int(300 * SC - box.height / 2)))
    return Image.alpha_composite(im, ov)
SAY = [(66.90, 69.55, 'wtf dude'), (70.45, 73.25, 'smells like ass')]   # v007-3: the hawk talks back (aadi's words)
say_f = ImageFont.truetype(FB, int(74 * SC))
def speech(im, f):
    t = (f - 1) / FPS
    for t0, t1, msg in SAY:
        if not (t0 <= t < t1): continue
        A = anchor(f, 'hface') or LAST.get('hface')
        if A is None: return im
        LAST['hface'] = A; DREW[0] += 1
        s_ = pop((t - t0) / 0.25) if t - t0 < 0.25 else min(1.0, (t1 - t) / 0.18)
        if s_ <= 0.01: return im
        d0 = ImageDraw.Draw(im); tw = d0.textlength(msg, font=say_f); bw, bh = int(tw + 90 * SC), int(150 * SC)
        bx = A[0] + 190 * SC if A[0] < W * 0.5 else A[0] - 190 * SC - bw                # beside its head on the open side, clear of the stink lines
        bx = max(30 * SC, min(W - 30 * SC - bw, bx)); by = max(150 * SC, min(CAP_Y - 260 * SC - bh, A[1] - 210 * SC - bh / 2))
        ov = Image.new('RGBA', im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
        tx = min(max(A[0], bx + 50 * SC), bx + bw - 50 * SC); tb = by + bh - 4 * SC   # the tail points down at its beak
        tip = (A[0] + (tx - A[0]) * 0.25, A[1] - 40 * SC + (tb - A[1] + 40 * SC) * 0.25)
        tail = [(tx - 34 * SC, tb), (tx + 34 * SC, tb), tip]
        d.polygon(tail, fill=WHITE + (255,), outline=INK + (255,), width=int(7 * SC))
        d.rounded_rectangle([bx, by, bx + bw, by + bh], radius=int(60 * SC), fill=WHITE + (255,), outline=INK + (255,), width=int(8 * SC))
        d.polygon([(tx - 26 * SC, tb - 8 * SC), (tx + 26 * SC, tb - 8 * SC), (tip[0], tip[1] - 14 * SC)], fill=WHITE + (255,))
        text(d, (bx + bw / 2, by + bh / 2), msg, say_f, INK + (255,), WHITE + (255,), 0)
        if s_ < 0.999:                                            # pop from the tail tip
            sw, sh_ = max(1, int(W * s_)), max(1, int(H * s_)); sm_ = ov.resize((sw, sh_)); ov = Image.new('RGBA', im.size, (0, 0, 0, 0))
            ov.alpha_composite(sm_, (int(tip[0] - tip[0] * s_), int(tip[1] - tip[1] * s_)))
        return Image.alpha_composite(im, ov)
    return im
def word_at(t):                                                 # bru3D: ONE word at a time, on screen from its start until the next word starts
    for i, w in enumerate(words):
        nxt = words[i + 1]['s'] if i + 1 < len(words) else w['e'] + 0.4
        if w['s'] <= t < min(nxt, w['e'] + 0.45): return w
    return None
def caption(im, f):
    t = (f - 1) / FPS; w = word_at(t)
    if not w: return im
    s_ = w['w'].strip('.,!?"'); d = ImageDraw.Draw(im); f_ = cap_f
    tw = d.textlength(s_, font=f_)
    if tw > W - 80 * SC: f_ = ImageFont.truetype(FB, int(100 * SC * (W - 80 * SC) / tw))
    sh = Image.new('RGBA', im.size, (0, 0, 0, 0)); ds = ImageDraw.Draw(sh)                       # soft drop shadow
    ds.text((W / 2 + 3 * SC, CAP_Y + 5 * SC), s_, font=f_, fill=(0, 0, 0, 110), anchor='mm', stroke_width=int(4 * SC), stroke_fill=(0, 0, 0, 110))
    im.alpha_composite(sh); d = ImageDraw.Draw(im)
    text(d, (W / 2, CAP_Y), s_, f_, WHITE, INK, int(4 * SC), 'mm')                                # white, thin dark outline, no box
    return im
SCENES = [(0.0, 'warm_day'), (22.6, 'tense'), (35.06, 'hot_noon'), (43.08, 'attack'), (57.75, 'inside'), (63.35, 'blood'), (73.7, 'evening')]
GR = None
if a.grade:
    sys.path.insert(0, os.path.join(REPO, 'renders', 'library')); from grade import Grader; import numpy as np; GR = Grader(W, H, SCENES)
def frame(im, f):
    if GR: im = Image.fromarray(GR(np.asarray(im.convert('RGB')), (f - 1) / FPS))   # grade the picture, never the captions
    im = im.convert('RGBA')
    return caption(speech(tease(toowide(stink(hud(sunglow(label(im, f), f), f), f), f), f), f), f).convert('RGB')
if a.stills:
    os.makedirs(a.out, exist_ok=True)
    for p_ in sorted(glob.glob(os.path.join(a.stills, 'f_*.jpg'))):
        f = int(os.path.basename(p_)[2:7]); frame(Image.open(p_).convert('RGB'), f).save(os.path.join(a.out, os.path.basename(p_)), quality=90)
    print('stills with overlays in', a.out, 'overlays drawn', DREW[0]); sys.exit()
if a.preview:
    for f in map(int, a.preview.split(',')):
        raw = subprocess.run([FF, '-loglevel', 'error', '-i', a.src, '-vf', 'select=eq(n\\,%d)' % (f - 1), '-frames:v', '1', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True).stdout
        frame(Image.frombytes('RGB', (W, H), raw), f).save(os.path.join(TMP, 'p_%05d.jpg' % f), quality=90)
    print('previews in', TMP); sys.exit()
silent = os.path.join(TMP, 'post_silent.mp4')
dec = subprocess.Popen([FF, '-loglevel', 'error', '-i', a.src, '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
enc = subprocess.Popen([FF, '-loglevel', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '%dx%d' % (W, H), '-r', str(FPS), '-i', '-',
                        '-c:v', 'libx264', '-preset', 'medium', '-crf', '17', '-pix_fmt', 'yuv420p', silent], stdin=subprocess.PIPE)
f = 0; N = W * H * 3
while True:
    buf = dec.stdout.read(N)
    if len(buf) < N: break
    f += 1; enc.stdin.write(frame(Image.frombytes('RGB', (W, H), buf), f).tobytes())
    if f % 300 == 0: print('post frame', f, flush=True)
enc.stdin.close(); enc.wait(); dec.wait(); NF = f
if DREW[0] == 0: sys.exit('OVERLAYS NOT DRAWN (no anchors) - not muxing')
print('label drawn on %d frames' % DREW[0])
SFX = {'wings': ('whoosh.mp3', 0.35), 'swoop': ('whoosh.mp3', 0.65), 'land_soft': ('hoof_land.mp3', 0.22), 'scurry': ('dig.mp3', 0.3),
       'gulp': ('bubbles.mp3', 0.35), 'puff': ('pop.mp3', 0.35), 'grab': ('sticks.mp3', 0.4), 'squirt': ('leak.mp3', 0.6), 'splat': ('blood_spray_face.mp3', 0.6),
       'shake': ('whoosh.mp3', 0.3), 'thud': ('pebble_fall.mp3', 0.5), 'screech': ('hawk_screech.mp3', 0.8), 'pop': ('pop.mp3', 0.5),
       'snap': ('sticks.mp3', 0.35), 'ouch': ('hawk_screech_alt.mp3', 0.55), 'spit': ('splash.mp3', 0.35), 'squeeze': ('mud.mp3', 0.35), 'pops': ('pop.mp3', 0.3)}
EV = json.load(open(os.path.join(a.meta, 'sfx_events.json')))
cues = [dict(sfx=SFX[e['type']][0], time=e['t'], gain=SFX[e['type']][1]) for e in EV if e['type'] in SFX]
NASTY = next(w['s'] for w in words if w['w'].lower().startswith('nasty'))
cues += [dict(sfx='fart_stink.mp3', time=NASTY, gain=0.7)]                    # v009: aadi: a fart/smell sound on 'feels so nasty'
cues += [dict(sfx='pop.mp3', time=LB['t'] + 0.05, gain=0.6) for LB in LABELS]
cues += [dict(sfx='chime.mp3', time=HUD_LOCK, gain=0.45)]
if a.tease: cues += [dict(sfx='pop.mp3', time=TZ_AT, gain=0.5), dict(sfx='sticks.mp3', time=OUCH_T, gain=0.45), dict(sfx='hawk_screech_alt.mp3', time=OUCH_T + 0.03, gain=0.5)]
cues += [dict(sfx='chime.mp3', time=WX, gain=0.35)]
def onset(name, _c={}):                                       # v007-1: seconds of lead-in before the sample's hit (first sample over 15% of its peak)
    if name not in _c:
        import array
        raw = subprocess.run([FF, '-v', 'error', '-i', os.path.join(REPO, 'renders', 'library', 'audio', 'sfx', name), '-ac', '1', '-ar', '48000', '-f', 's16le', '-'], capture_output=True).stdout
        a_ = array.array('h', raw); pk = max((abs(x) for x in a_), default=1) or 1
        _c[name] = next((i for i, x in enumerate(a_) if abs(x) > 0.15 * pk), 0) / 48000.0
    return _c[name]
for c in cues: c['time'] = round(max(0.0, c['time'] - onset(c['sfx'])), 3)
for c in cues:
    if c['sfx'] == 'hawk_screech_alt.mp3': c['dur'] = 1.15                    # v009: its first cry only
print('SFX cues: %d' % len(cues))
cj = os.path.join(TMP, 'sfx_cues.json'); json.dump(dict(cues=cues), open(cj, 'w'), indent=1)
mix = os.path.join(TMP, 'mix.wav'); MIX = os.path.join(REPO, 'renders', 'library', 'audio', 'mix.py')
env = dict(os.environ); env['PATH'] = os.path.dirname(os.path.abspath(FF)) + os.pathsep + env.get('PATH', '') if os.path.sep in FF else env.get('PATH', '')
if a.music and os.path.exists(a.music):
    subprocess.run([sys.executable, '-I', MIX, '--vo', a.vo, '--cues', cj, '--out', mix, '--music', a.music, '--dur', '%.3f' % (NF / FPS)], check=True, env=env)
else:
    print('NO MUSIC FILE: mixing VO + SFX only')
    ins = ['-i', a.vo]; fl = ['[0:a]apad=whole_dur=%.3f[vo]' % (NF / FPS)]; labs = ['[vo]']
    for k, c in enumerate(cues):
        ins += ['-i', os.path.join(REPO, 'renders', 'library', 'audio', 'sfx', c['sfx'])]; ms = int(c['time'] * 1000)
        tr = ('atrim=0:%.3f,' % c['dur']) if c.get('dur') else ''
        fl.append('[%d:a]%svolume=%.3f,adelay=%d|%d[s%d]' % (k + 1, tr, c['gain'] * 0.55, ms, ms, k)); labs.append('[s%d]' % k)
    fl.append('%samix=inputs=%d:normalize=0:duration=first,loudnorm=I=-14:TP=-1.5:LRA=11[a]' % (''.join(labs), len(labs)))
    subprocess.run([FF, '-loglevel', 'error', '-y'] + ins + ['-filter_complex', ';'.join(fl), '-map', '[a]', '-ar', '48000', '-ac', '2', mix], check=True)
subprocess.run([FF, '-loglevel', 'error', '-y', '-i', silent, '-i', mix, '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-shortest', a.out], check=True)
print('POST DONE', a.out)
