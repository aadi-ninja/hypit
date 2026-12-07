# Cartoon cue signs for the pistol shrimp animatic (copied from the approved wombat post_film.py v6 so every film shares the
# same bru3D ink style), plus pistol cues: blurpov (her blurry view), stars, burst, shock, tag, ring.
import math, os
from PIL import Image, ImageDraw, ImageFont, ImageFilter
W, H = 1080, 1920; CAP_Y = int(H * 0.685); BAND = (CAP_Y - 90, CAP_Y + 90)
FB = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
for _p in (r'C:\Windows\Fonts\ariblk.ttf', '/usr/share/fonts/truetype/msttcorefonts/Arial_Black.ttf'):
    if os.path.exists(_p): FB = _p; break
def text(d, xy, s, f, fill, stroke, sw, anchor='mm'):
    d.text(xy, s, font=f, fill=fill, stroke_width=sw, stroke_fill=stroke, anchor=anchor)
def arrow(d, a, b, col=(255, 255, 255), outline=(30, 22, 16)):
    for wdt, c in ((14, outline), (7, col)): d.line([a, b], fill=c, width=wdt)
    ang = math.atan2(b[1] - a[1], b[0] - a[0]); L = 34
    d.polygon([b, (b[0] - L * math.cos(ang - 0.45), b[1] - L * math.sin(ang - 0.45)), (b[0] - L * math.cos(ang + 0.45), b[1] - L * math.sin(ang + 0.45))], fill=outline)
    d.polygon([b, (b[0] - (L - 9) * math.cos(ang - 0.38), b[1] - (L - 9) * math.sin(ang - 0.38)), (b[0] - (L - 9) * math.cos(ang + 0.38), b[1] - (L - 9) * math.sin(ang + 0.38))], fill=col)

# bru3D signs (refs_study.md): ride on their object (pixel track), pop in, never boxed
INK = (30, 22, 16); COLS = {'yellow': (255, 205, 40), 'red': (255, 92, 70), None: (255, 205, 40)}
def track_xy(lb, t):
    tr = lb.get('track')
    if not tr: return list(lb['xy'])
    for a, b in zip(tr, tr[1:]):
        if a[0] <= t <= b[0]:
            u = (t - a[0]) / max(1e-6, b[0] - a[0]); return [a[i] + (b[i] - a[i]) * u for i in range(1, len(a))]
    return tr[0][1:] if t < tr[0][0] else tr[-1][1:]
def clampxy(x, y, m=70): return max(m, min(W - m, x)), max(int(H * 0.27), min(BAND[0] - 60, y))   # aadi v4: cues sit mid-frame, never up at the top
def s_sign(im, lb, lt, xy):
    d = ImageDraw.Draw(im); pop = min(1.0, lt / 0.2); n = max(1, int(len(lb['text']) * min(1.0, lt / 0.3) + 0.999))
    f_ = ImageFont.truetype(FB, max(10, int(84 * (0.7 + 0.3 * pop + 0.1 * math.sin(pop * math.pi)))))
    tw = d.textlength(lb['text'], font=f_); x, y = clampxy(xy[0], xy[1] - 110, tw / 2 + 40)
    txt = lb['text'][:n]; x0 = x - tw / 2
    d.text((x0 + 3, y + 5), txt, font=f_, fill=INK, stroke_width=8, stroke_fill=INK, anchor='lm')
    d.text((x0, y), txt, font=f_, fill=COLS[lb.get('col')], stroke_width=6, stroke_fill=INK, anchor='lm'); return im
def s_measure(im, lb, lt, xy):
    d = ImageDraw.Draw(im); b0 = lb.get('xy2') or xy[2:4]; a = clampxy(xy[0], xy[1]); b = clampxy(b0[0], b0[1]); u = min(1.0, lt / 0.35)
    m = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
    for p_ in (a, b):
        q = (m[0] + (p_[0] - m[0]) * u, m[1] + (p_[1] - m[1]) * u); arrow(d, m, q, col=COLS['yellow'], outline=INK)
    return im
def s_tick(im, lb, lt, xy):
    d = ImageDraw.Draw(im); x, y = clampxy(xy[0], xy[1] - 40); s_ = 60 * min(1.0, 0.6 + lt / 0.2 * 0.4)
    pts = [(x - s_ * 0.6, y), (x - s_ * 0.15, y + s_ * 0.45), (x + s_ * 0.75, y - s_ * 0.55)]
    d.line(pts, fill=INK, width=30, joint='curve'); d.line(pts, fill=(88, 200, 90), width=18, joint='curve'); return im
def s_cross(im, lb, lt, xy):
    d = ImageDraw.Draw(im); x, y = clampxy(xy[0], xy[1] - 30); s_ = 52 * min(1.0, 0.6 + lt / 0.2 * 0.4)
    for a, b in (((x - s_, y - s_), (x + s_, y + s_)), ((x - s_, y + s_), (x + s_, y - s_))):
        d.line([a, b], fill=INK, width=34); d.line([a, b], fill=(232, 70, 60), width=22)
    return im
def s_danger(im, lb, lt, xy):
    x, y = clampxy(xy[0], xy[1]); L = Image.new('RGBA', im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    for k in range(3):
        ph = (lt * 1.4 + k / 3) % 1.0; r = 50 + 140 * ph; al = int(220 * (1 - ph))
        d.ellipse([x - r, y - r * 0.8, x + r, y + r * 0.8], outline=(235, 60, 60, al), width=14)
    im = Image.alpha_composite(im.convert('RGBA'), L).convert('RGB'); d = ImageDraw.Draw(im)
    f_ = ImageFont.truetype(FB, 110); bob = 10 * math.sin(lt * 9)
    d.text((x, y - 190 + bob), '!', font=f_, fill=(235, 60, 60), stroke_width=7, stroke_fill=INK, anchor='mm'); return im
def s_bar(im, lb, lt, xy):
    d = ImageDraw.Draw(im); x, y = xy; bw = 640; a, b = lb['fill']; t = lb['t'] + lt
    u = max(0.0, min(1.0, (t - a) / max(0.1, b - a))); pop = min(1.0, lt / 0.2)
    d.rounded_rectangle([x - bw / 2, y - 22, x + bw / 2, y + 22], radius=22, fill=(255, 255, 255), outline=INK, width=6)
    if u > 0.02: d.rounded_rectangle([x - bw / 2 + 7, y - 15, x - bw / 2 + 7 + (bw - 14) * u, y + 15], radius=15, fill=(120, 205, 80))
    f_ = ImageFont.truetype(FB, int(70 * (0.7 + 0.3 * pop)))
    d.text((x, y - 80), lb['text'], font=f_, fill=(120, 205, 80), stroke_width=6, stroke_fill=INK, anchor='mm'); return im
def s_sparkle(im, lb, lt, xy):                       # a cartoon shine: a 4-point star that flashes and turns, with two small ones
    x, y = clampxy(xy[0], xy[1]); d = ImageDraw.Draw(im); u = lt / max(0.1, lb['dur'])
    for k, (dx, dy, s0) in enumerate(((0, 0, 1.0), (60, -50, 0.5), (-50, 40, 0.4))):
        ph = max(0.0, min(1.0, (u - 0.12 * k) / 0.5)); s_ = 120 * s0 * math.sin(math.pi * ph)
        if s_ < 2: continue
        a0 = lt * 2.5 + k; cx, cy = x + dx, y + dy; pts = []
        for j in range(8):
            r_ = s_ if j % 2 == 0 else s_ * 0.22; a_ = a0 + j * math.pi / 4; pts.append((cx + r_ * math.cos(a_), cy + r_ * math.sin(a_)))
        d.polygon(pts, fill=(255, 255, 240), outline=INK, width=4)
    return im
SIGNS = dict(sparkle=s_sparkle, sign=s_sign, measure=s_measure, tick=s_tick, cross=s_cross, danger=s_danger, bar=s_bar)

# ---- v3 cue signs (aadi's 26 notes, 2026-12-04): one cartoon cue per line, all in the same bru3D ink style
BLUE = (80, 170, 255); RED = (235, 70, 60); WHITE_ = (255, 255, 255)
def popk(lt, d=0.18): p = min(1.0, lt / d); return 0.6 + 0.4 * p + 0.15 * math.sin(p * math.pi)
def s_big1(im, lb, lt, xy):                          # "only needs ONE thing": a big bouncing 1
    d = ImageDraw.Draw(im); x, y = clampxy(xy[0], xy[1] - 60); f_ = ImageFont.truetype(FB, int(210 * popk(lt)))
    d.text((x + 6, y + 8), '1', font=f_, fill=INK, stroke_width=14, stroke_fill=INK, anchor='mm')
    d.text((x, y), '1', font=f_, fill=COLS['yellow'], stroke_width=10, stroke_fill=INK, anchor='mm'); return im
def s_heat(im, lb, lt, xy):                          # heat shimmer rising off the baking ground
    L = Image.new('RGBA', im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(L); x0, y0 = xy[0], min(xy[1], BAND[0] - 40)
    for k in range(7):
        cx = x0 - 330 + 110 * k; ph = lt * 2.2 + k * 0.37; pts = []
        for j in range(26):
            yy = y0 - 12 * j - 60 * ((ph % 1.0)); pts.append((cx + 16 * math.sin(j * 0.55 + ph * 6), yy))
        al = int(150 * min(1.0, lt / 0.3) * min(1.0, (lb['dur'] - lt) / 0.3))
        d.line(pts, fill=(255, 236, 200, al), width=6, joint='curve')
    return Image.alpha_composite(im.convert('RGBA'), L).convert('RGB')
def s_thermo(im, lb, lt, xy):                        # thermometer that fills (red hot / blue cool) with its reading
    d = ImageDraw.Draw(im); x, y = clampxy(xy[0], xy[1]); s_ = popk(lt); col = BLUE if lb.get('col') == 'blue' else RED
    h = 190 * s_; w = 36 * s_; u = min(1.0, lt / 0.6) * (0.92 if col == RED else 0.35)
    d.rounded_rectangle([x - w / 2, y - h, x + w / 2, y], radius=int(w / 2), fill=WHITE_, outline=INK, width=6)
    d.ellipse([x - w * 0.95, y - w * 0.6, x + w * 0.95, y + w * 1.3], fill=col, outline=INK, width=6)
    d.rounded_rectangle([x - w / 2 + 9, y - (h - 14) * u - 8, x + w / 2 - 9, y], radius=6, fill=col)
    f_ = ImageFont.truetype(FB, int(64 * s_)); d.text((x + w + 18, y - h * 0.6), lb['text'], font=f_, fill=col, stroke_width=6, stroke_fill=INK, anchor='lm'); return im
def drop(d, x, y, s_, col):
    d.polygon([(x, y - 62 * s_), (x - 34 * s_, y), (x + 34 * s_, y)], fill=col, outline=INK)
    d.ellipse([x - 36 * s_, y - 30 * s_, x + 36 * s_, y + 40 * s_], fill=col, outline=INK, width=6)
    d.polygon([(x - 31 * s_, y - 4 * s_), (x, y - 56 * s_), (x + 31 * s_, y - 4 * s_)], fill=col)
def xmark(d, x, y, s_):
    for a, b in (((x - s_, y - s_), (x + s_, y + s_)), ((x - s_, y + s_), (x + s_, y - s_))):
        d.line([a, b], fill=INK, width=30); d.line([a, b], fill=RED, width=18)
def s_nosweat(im, lb, lt, xy):                       # a sweat drop, crossed out
    d = ImageDraw.Draw(im); x, y = clampxy(xy[0] + 150, xy[1] - 40); s_ = popk(lt); drop(d, x, y, 1.2 * s_, BLUE)
    if lt > 0.35: xmark(d, x, y - 10, 58 * s_)
    return im
def s_nodrink(im, lb, lt, xy):                       # water she can't reach: a drop crossed out over the waterhole
    d = ImageDraw.Draw(im); x, y = clampxy(xy[0], xy[1] - 80); s_ = popk(lt); drop(d, x, y, 1.1 * s_, BLUE)
    if lt > 0.35: xmark(d, x, y - 10, 55 * s_)
    return im
def s_nograss(im, lb, lt, xy):                       # thought bubble: grass, crossed out
    d = ImageDraw.Draw(im); x, y = clampxy(xy[0] - 60, xy[1] - 170, 140); s_ = popk(lt)
    for k, (dx, dy, r) in enumerate(((-120, 120, 14), (-90, 80, 22))): d.ellipse([x + dx - r, y + dy - r, x + dx + r, y + dy + r], fill=WHITE_, outline=INK, width=5)
    d.ellipse([x - 110 * s_, y - 80 * s_, x + 110 * s_, y + 70 * s_], fill=WHITE_, outline=INK, width=7)
    for k in range(7):
        bx = x - 54 * s_ + 18 * s_ * k; d.polygon([(bx - 9 * s_, y + 40 * s_), (bx + 9 * s_, y + 40 * s_), (bx + 6 * s_ * math.sin(k), y - 40 * s_)], fill=(110, 185, 70), outline=INK)
    if lt > 0.4: xmark(d, x, y, 52 * s_)
    return im
def s_clock(im, lb, lt, xy):                         # a clock face whose hand spins round: "eight hours a night"
    d = ImageDraw.Draw(im); x, y = clampxy(xy[0] + 170, xy[1] - 60); s_ = popk(lt); r = 78 * s_
    d.ellipse([x - r, y - r, x + r, y + r], fill=WHITE_, outline=INK, width=8)
    for k in range(12): a = k * math.pi / 6; d.line([(x + 0.78 * r * math.cos(a), y + 0.78 * r * math.sin(a)), (x + 0.9 * r * math.cos(a), y + 0.9 * r * math.sin(a))], fill=INK, width=5)
    a = -math.pi / 2 + lt * 2 * math.pi * 1.6; d.line([(x, y), (x + 0.7 * r * math.cos(a), y + 0.7 * r * math.sin(a))], fill=RED, width=9)
    a2 = -math.pi / 2 + lt * 2 * math.pi * 0.25; d.line([(x, y), (x + 0.45 * r * math.cos(a2), y + 0.45 * r * math.sin(a2))], fill=INK, width=11)
    f_ = ImageFont.truetype(FB, int(60 * s_)); d.text((x, y + r + 44), lb['text'], font=f_, fill=COLS['yellow'], stroke_width=6, stroke_fill=INK, anchor='mm'); return im
def s_pin(im, lb, lt, xy):                           # map pin over a burrow (home / several burrows)
    d = ImageDraw.Draw(im); x, y = xy[0], xy[1]
    if not (0 < x < W and 0 < y < BAND[0] - 20): return im
    s_ = popk(lt); bob = 8 * math.sin(lt * 5); y = y - 40 + bob; r = 34 * s_
    d.polygon([(x - r * 0.8, y - r * 0.6), (x + r * 0.8, y - r * 0.6), (x, y + r * 1.2)], fill=RED, outline=INK)
    d.ellipse([x - r, y - 2.2 * r, x + r, y - 0.2 * r], fill=RED, outline=INK, width=6); d.ellipse([x - r * 0.4, y - 1.6 * r, x + r * 0.4, y - 0.8 * r], fill=WHITE_)
    if lb.get('text'):
        f_ = ImageFont.truetype(FB, int(58 * s_)); d.text((x, y - 2.2 * r - 40), lb['text'], font=f_, fill=COLS['yellow'], stroke_width=6, stroke_fill=INK, anchor='mm')
    return im
def s_speed(im, lb, lt, xy):                         # cartoon speed lines streaming past the runner
    L = Image.new('RGBA', im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(L); rnd_ = __import__('random').Random(int(lb['t'] * 100))
    al = int(200 * min(1.0, lt / 0.15) * min(1.0, (lb['dur'] - lt) / 0.2))
    for k in range(16):
        yy = xy[1] - 360 + rnd_.uniform(0, 620); ln = rnd_.uniform(160, 380); sp = rnd_.uniform(1800, 2800)
        xx = (rnd_.uniform(0, W) + lt * sp) % (W + 400) - 200
        d.line([(xx, yy), (xx + ln, yy)], fill=(255, 255, 255, al), width=rnd_.choice((6, 9, 12)))
    return Image.alpha_composite(im.convert('RGBA'), L).convert('RGB')
def s_arrowsign(im, lb, lt, xy):                     # a fat arrow with a word: dir -1 = to the left/back, 0 = pointing down at it
    d = ImageDraw.Draw(im); x, y = clampxy(xy[0], xy[1]); s_ = popk(lt); dr = lb.get('dir', -1)
    if dr == 0: a, b = (x, y - 230 * s_), (x, y - 40)
    else: a, b = (x + 60, y - 60), (x + 60 - 260 * s_, y - 60)
    for wdt, c in ((30, INK), (18, COLS['yellow'])): d.line([a, b], fill=c, width=wdt)
    ang = math.atan2(b[1] - a[1], b[0] - a[0]); Lh = 54
    d.polygon([(b[0] + 18 * math.cos(ang), b[1] + 18 * math.sin(ang)), (b[0] - Lh * math.cos(ang - 0.6), b[1] - Lh * math.sin(ang - 0.6)), (b[0] - Lh * math.cos(ang + 0.6), b[1] - Lh * math.sin(ang + 0.6))], fill=COLS['yellow'], outline=INK)
    if lb.get('text'):
        f_ = ImageFont.truetype(FB, int(60 * s_)); tx = (a[0], a[1] - 50) if dr == 0 else ((a[0] + b[0]) / 2, a[1] - 60)
        d.text(tx, lb['text'], font=f_, fill=COLS['yellow'], stroke_width=6, stroke_fill=INK, anchor='mm')
    return im
def s_noturn(im, lb, lt, xy):                        # a U-turn arrow, crossed out: she can't turn round in there
    d = ImageDraw.Draw(im); x, y = clampxy(xy[0], xy[1] - 120); s_ = popk(lt); r = 70 * s_
    for wdt, c in ((28, INK), (16, COLS['yellow'])): d.arc([x - r, y - r, x + r, y + r], 180, 360, fill=c, width=wdt)
    for wdt, c in ((28, INK), (16, COLS['yellow'])): d.line([(x - r, y), (x - r, y + 70 * s_)], fill=c, width=wdt); d.line([(x + r, y), (x + r, y + 40 * s_)], fill=c, width=wdt)
    d.polygon([(x + r - 30 * s_, y + 40 * s_), (x + r + 30 * s_, y + 40 * s_), (x + r, y + 90 * s_)], fill=COLS['yellow'], outline=INK)
    if lt > 0.35: xmark(d, x, y + 20, 62 * s_)
    return im
def s_skid(im, lb, lt, xy):                          # teeth skidding off: sparks + scrape streaks
    d = ImageDraw.Draw(im); x, y = xy[0], xy[1]; rnd_ = __import__('random').Random(7)
    for k in range(9):
        a = rnd_.uniform(-2.6, -0.5); ln = 50 + 70 * ((lt * 3 + k * 0.13) % 1.0); x0 = x + 30 * math.cos(a); y0 = y + 30 * math.sin(a)
        d.line([(x0, y0), (x0 + ln * math.cos(a), y0 + ln * math.sin(a))], fill=(255, 225, 90), width=8)
    for k in range(3): d.line([(x - 120, y + 18 * k - 18), (x + 120, y + 18 * k - 30)], fill=(255, 255, 255), width=5)
    return im
def s_circle(im, lb, lt, xy):                        # a red ring round the tiny tail, pulsing, with a "?"
    d = ImageDraw.Draw(im); x, y = xy[0], xy[1]; r = 70 + 8 * math.sin(lt * 10)
    d.ellipse([x - r, y - r, x + r, y + r], outline=INK, width=16); d.ellipse([x - r, y - r, x + r, y + r], outline=RED, width=9)
    f_ = ImageFont.truetype(FB, 110); d.text((x + r + 40, y - r - 10), '?', font=f_, fill=WHITE_, stroke_width=7, stroke_fill=INK, anchor='mm'); return im
def s_growl(im, lb, lt, xy):                         # hungry belly rumble: wavy lines buzzing off the belly
    d = ImageDraw.Draw(im); x, y = xy[0], xy[1]
    for sd in (-1, 1):
        for k in range(3):
            r = 60 + 34 * k + 10 * math.sin(lt * 20 + k); pts = [(x + sd * (r + 8 * math.sin(j + lt * 30)), y - 50 + j * 12) for j in range(9)]
            d.line(pts, fill=INK, width=10, joint='curve'); d.line(pts, fill=WHITE_, width=5, joint='curve')
    return im
def s_ff(im, lb, lt, xy):                            # fast-forward: two fat triangles flashing + "x8"
    d = ImageDraw.Draw(im); x, y = clampxy(xy[0], xy[1] - 60); s_ = popk(lt); r = 48 * s_; on = (lt * 5) % 1 < 0.6
    for k in (-1, 1):
        cx = x + k * r * 0.85
        d.polygon([(cx - r * 0.8, y - r), (cx - r * 0.8, y + r), (cx + r * 0.95, y)], fill=WHITE_ if on else COLS['yellow'], outline=INK, width=7)
    f_ = ImageFont.truetype(FB, int(58 * s_)); d.text((x, y + r + 42), lb.get('text', ''), font=f_, fill=COLS['yellow'], stroke_width=6, stroke_fill=INK, anchor='mm'); return im
SIGNS.update(ff=s_ff, big1=s_big1, heat=s_heat, thermo=s_thermo, nosweat=s_nosweat, nodrink=s_nodrink, nograss=s_nograss, clock=s_clock, pin=s_pin,
             speed=s_speed, arrowsign=s_arrowsign, noturn=s_noturn, skid=s_skid, circle=s_circle, growl=s_growl)

# ---- pistol shrimp cues
COLS['green'] = (110, 215, 90)
def s_stars(im, lb, lt, xy):                          # daze stars circling
    d = ImageDraw.Draw(im); x, y = clampxy(xy[0], xy[1])
    for i in range(5):
        a = i / 5 * 2 * math.pi + lt * 5; cx, cy = x + 95 * math.cos(a), y + 32 * math.sin(a)
        pts = [(cx + (28 if j % 2 == 0 else 12) * math.cos(j * math.pi / 5 - math.pi / 2), cy + (28 if j % 2 == 0 else 12) * math.sin(j * math.pi / 5 - math.pi / 2)) for j in range(10)]
        d.polygon(pts, fill=COLS['yellow'], outline=INK, width=4)
    return im
def s_burst(im, lb, lt, xy):                          # comic impact burst with the word
    d = ImageDraw.Draw(im); x, y = clampxy(xy[0], xy[1] - 120); s_ = popk(lt, 0.12) * 1.1; n = 14
    pts = [(x + (200 if j % 2 == 0 else 120) * s_ * math.cos(j * math.pi / n + 0.2), y + (150 if j % 2 == 0 else 90) * s_ * math.sin(j * math.pi / n + 0.2)) for j in range(2 * n)]
    d.polygon(pts, fill=(255, 236, 90), outline=INK, width=8)
    f_ = ImageFont.truetype(FB, int(78 * s_)); d.text((x, y), lb['text'], font=f_, fill=RED, stroke_width=6, stroke_fill=INK, anchor='mm'); return im
def s_shock(im, lb, lt, xy):                          # white shock rings racing out (the crack)
    L = Image.new('RGBA', im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(L); x, y = xy[0], xy[1]
    for k in range(3):
        ph = lt / lb['dur'] * 1.6 - k * 0.25
        if not 0 < ph < 1: continue
        r = 40 + 520 * ph; al = int(235 * (1 - ph))
        d.ellipse([x - r, y - r, x + r, y + r], outline=(255, 255, 255, al), width=int(18 * (1 - ph)) + 3)
    return Image.alpha_composite(im.convert('RGBA'), L).convert('RGB')
def s_tag(im, lb, lt, xy):                            # ">> morning" time-jump tag (bru3D corner tag), pops in
    d = ImageDraw.Draw(im); s_ = popk(lt); f_ = ImageFont.truetype(FB, int(62 * s_)); txt = '>> ' + lb['text']; tw = d.textlength(txt, font=f_)
    x0, y0 = 70, 300
    d.rounded_rectangle([x0, y0 - 50 * s_, x0 + tw + 56, y0 + 50 * s_], radius=int(28 * s_), fill=WHITE_, outline=INK, width=7)
    d.text((x0 + 28, y0), txt, font=f_, fill=INK, anchor='lm'); return im
def s_ring(im, lb, lt, xy):
    d = ImageDraw.Draw(im); x, y = clampxy(xy[0], xy[1]); r = 80 + 10 * math.sin(lt * 9)
    d.ellipse([x - r, y - r, x + r, y + r], outline=INK, width=16); d.ellipse([x - r, y - r, x + r, y + r], outline=COLS['green'], width=9); return im
def s_blurpov(im, lb, lt, xy):                        # her view: the whole frame melts into a blur, with a label
    k = min(1.0, lt / 0.3, max(0.0, (lb['dur'] - lt) / 0.3)); bl = im.filter(ImageFilter.GaussianBlur(4 + 40 * k))
    im = Image.blend(im, bl, min(1.0, 0.2 + k)); d = ImageDraw.Draw(im)
    L = Image.new('L', im.size, 0); ImageDraw.Draw(L).ellipse([-260, 120, W + 260, H - 120], fill=255); L = L.filter(ImageFilter.GaussianBlur(120))
    im = Image.composite(im, Image.new('RGB', im.size, (20, 16, 24)), L); d = ImageDraw.Draw(im)
    f_ = ImageFont.truetype(FB, int(70 * popk(lt))); d.text((W / 2, 470), lb.get('text', ''), font=f_, fill=WHITE_, stroke_width=7, stroke_fill=INK, anchor='mm'); return im
def s_bubble(im, lb, lt, xy):                         # comic speech bubble (GET IN!, CHOMP!, SNAP!)
    d = ImageDraw.Draw(im); sc_ = popk(lt); ax, ay = xy[0], xy[1]
    f_ = ImageFont.truetype(FB, max(10, int(64 * sc_))); tw = d.textlength(lb['text'], font=f_); hh = 58 * sc_
    bx = max(tw / 2 + 60, min(W - tw / 2 - 60, ax)); by = max(int(H * 0.27), min(BAND[0] - 140, ay - 170))
    d.polygon([(bx - 30, by + hh - 6), (bx + 10, by + hh - 6), (ax, max(by + hh + 20, min(ay - 20, by + hh + 90)))], fill=WHITE_, outline=INK)
    d.ellipse([bx - tw / 2 - 50 * sc_, by - hh, bx + tw / 2 + 50 * sc_, by + hh], fill=WHITE_, outline=INK, width=7)
    d.text((bx, by), lb['text'], font=f_, fill=INK, anchor='mm'); return im
SIGNS.update(stars=s_stars, burst=s_burst, shock=s_shock, tag=s_tag, ring=s_ring, blurpov=s_blurpov, bubble=s_bubble)
def s_flashframe(im, lb, lt, xy):                     # v3: a white frame flash that decays (the snap / the crack)
    a = max(0.0, 1.0 - lt / max(0.05, lb['dur'])) ** 1.6
    return Image.blend(im, Image.new('RGB', im.size, (255, 255, 255)), 0.85 * a)
def s_xray(im, lb, lt, xy):                           # v3: "X-RAY" corner badge with a scan line sweeping down
    d = ImageDraw.Draw(im); s_ = popk(lt); f_ = ImageFont.truetype(FB, int(60 * s_)); x0, y0 = 70, 300
    tw = d.textlength('X-RAY', font=f_)
    d.rounded_rectangle([x0, y0 - 48 * s_, x0 + tw + 56, y0 + 48 * s_], radius=int(24 * s_), fill=(143, 214, 255), outline=INK, width=7)
    d.text((x0 + 28, y0), 'X-RAY', font=f_, fill=INK, anchor='lm')
    L = Image.new('RGBA', im.size, (0, 0, 0, 0)); dl = ImageDraw.Draw(L); yy = int((lt / lb['dur']) * H * 1.2) % H
    dl.rectangle([0, yy - 6, W, yy + 6], fill=(143, 214, 255, 150))
    return Image.alpha_composite(im.convert('RGBA'), L).convert('RGB')
SIGNS.update(flashframe=s_flashframe, xray=s_xray)
def s_hammer(im, lb, lt, xy):                         # v5: a cartoon revolver; its hammer pulls back (cocks) then holds, with a click flash
    d = ImageDraw.Draw(im); x, y = clampxy(xy[0], xy[1] - 60); s_ = popk(lt, 0.15) * 1.25
    G, Gd = (70, 74, 84), (40, 42, 50); P_ = lambda pts: [(x + px * s_, y + py * s_) for px, py in pts]
    d.polygon(P_([(-120, -30), (90, -30), (90, 0), (-60, 0), (-60, 10), (-120, 10)]), fill=G, outline=INK)          # barrel + frame
    d.rounded_rectangle([x - 70 * s_, y - 40 * s_, x - 20 * s_, y + 22 * s_], radius=int(10 * s_), fill=Gd, outline=INK, width=4)   # cylinder
    d.polygon(P_([(-20, 0), (40, 0), (70, 110), (20, 115), (5, 20)]), fill=(150, 92, 52), outline=INK)            # grip
    d.arc([x - 30 * s_, y + 2 * s_, x + 10 * s_, y + 42 * s_], 0, 180, fill=INK, width=5)                             # trigger guard
    ang = math.radians(-60 * min(1.0, lt / 0.45))                                                                       # hammer swings back
    hx, hy = x - 5 * s_, y - 30 * s_; L = 48 * s_
    tip = (hx + L * math.sin(ang), hy - L * math.cos(ang))
    d.line([(hx, hy), tip], fill=INK, width=int(18 * s_)); d.line([(hx, hy), tip], fill=Gd, width=int(11 * s_))
    if 0.42 < lt < 0.62: d.text((tip[0] - 40 * s_, tip[1] - 30 * s_), 'click', font=ImageFont.truetype(FB, int(40 * s_)), fill=(255, 220, 60), stroke_width=5, stroke_fill=INK, anchor='mm')
    return im
SIGNS.update(hammer=s_hammer)
