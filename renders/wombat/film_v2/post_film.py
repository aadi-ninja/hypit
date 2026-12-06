# 2D post pass for the wombat vs dingo film v2 (copied from film/post_film.py; red problem words) (from porcupine-leopard): bru3D captions (locked VO word timings), yellow labels with arrows
# (QUILLS, CREST), then the mix (library/audio/mix.py: VO + Crystal Skies from 0:10 ducked + SFX cues) and the mux.
#   python post_film.py --work DIR --frames DIR --out film_30fps.mp4 [--fps 30] [--animatic] [--still 1,301]
# --animatic: holds each storyboard frame (shots.json 'board') until the next one, with captions, labels and audio.
import json, sys, os, subprocess, math
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); AU = os.path.join(HERE, 'audio'); LIB = os.path.normpath(os.path.join(HERE, '..', '..', 'library'))
argv = sys.argv[1:]
def arg(k, d=None): return argv[argv.index(k) + 1] if k in argv else d
WORK = arg('--work'); FR = arg('--frames', os.path.join(WORK, 'frames')); OUTF = 30 if '--fps' not in argv else int(arg('--fps'))
FF = arg('--ffmpeg', 'ffmpeg'); FP = arg('--ffprobe', FF.replace('ffmpeg.exe', 'ffprobe.exe') if FF.endswith('.exe') else 'ffprobe')
SH = json.load(open(os.path.join(WORK, 'shots.json'))); SRC_FPS = SH['fps']; NF = SH['nf']
W, H = 1080, 1920; CAP_Y = int(H * 0.685); BAND = (CAP_Y - 90, CAP_Y + 90)   # bru3D puppy Short: caption centre at ~68.5% of the height (measured, aadi 2026-12-03)
FB = arg('--font', r'C:\Windows\Fonts\ariblk.ttf')
cap_f = ImageFont.truetype(FB, 64)
words = json.load(open(os.path.join(AU, 'words_locked.json')))
SMALL = {'a', 'an', 'the', 'to', 'of', 'and', 'in', 'on', 'her', 'she', 'it', 'is', 'up', 'so', 'but', 'for', 'with', 'by', 'at', 'from', 'its', 'if', 'that', 'those', 'are'}
CH = []; cur = []
for w in words:
    cur.append(w)
    bare = w['w'].strip('.,!?').lower()
    if bare in SMALL and len(cur) < 3 and w['w'][-1] not in '.,!?': continue
    CH.append(cur); cur = []
if cur: CH.append(cur)
PROBLEM = {'heat', 'starve', 'hungry', 'kill', 'sweat', 'starving', 'dirt', 'fire', 'dingo', 'finds', 'sixty', '60', 'fast', 'follows', 'fight', 'bite', 'reach', 'starve', 'drink', 'gap', 'mistake'}
def caption(t):
    cur = None
    for i, c in enumerate(CH):
        if c[0]['s'] - 0.05 <= t: cur = i
    if cur is None: return None, None
    c = CH[cur]; nxt = CH[cur + 1][0]['s'] if cur + 1 < len(CH) else 1e9
    if t > c[-1]['e'] + 0.6 and t < nxt - 0.05: return None, None
    act = max([k for k, w in enumerate(c) if w['s'] - 0.03 <= t] or [0])
    return [w['w'].strip('.,!?').lower() for w in c], act       # bru3D: lowercase, 1-2 words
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
from PIL import ImageFilter
def whip(im, t):                                     # the loop seam hides inside a fast whip (last frames + first frames)
    for a, b in SH.get('whip', []):
        if a <= t <= b:
            k = 1 - abs((t - (a + b) / 2) / max(1e-3, (b - a) / 2)) if a > 0 else 1 - t / max(1e-3, b)
            k = max(0.0, min(1.0, k)); n = int(90 * k)
            if n < 2: return im
            acc = im.copy(); w_ = 1
            for s_ in range(6, n, 6):
                sh = Image.new('RGB', im.size); sh.paste(im, (s_, 0)); acc = Image.blend(acc, sh, 1.0 / (w_ + 1)); w_ += 1
            return acc
    return im
def overlay(im, t):
    im = whip(im, t); d = ImageDraw.Draw(im)
    for lb in SH['labels']:
        lt = t - lb['t']
        if not (0.0 <= lt <= lb['dur']): continue
        pop = min(1.0, lt / 0.18); sc_ = 0.6 + 0.4 * pop + 0.12 * math.sin(pop * math.pi)
        ax, ay = lb['xy']; ax = max(60, min(W - 60, ax)); ay = max(int(H * 0.25), min(BAND[0] - 40, ay))
        k_ = lb.get('kind')
        if k_ in SIGNS: im = SIGNS[k_](im, lb, lt, track_xy(lb, t)); d = ImageDraw.Draw(im); continue
        if k_ == 'bubble':                  # comic bubble (BONK!, ?!, SQUISH!, TICK... TOCK..., GRRRMBL): white, ink edge, pops, no arrow
            f_ = ImageFont.truetype(FB, max(10, int(64 * sc_))); tw = d.textlength(lb['text'], font=f_); hh = 58 * sc_
            bx = max(tw / 2 + 60, min(W - tw / 2 - 60, ax)); by = max(200, min(BAND[0] - 140, ay - 150))
            d.polygon([(bx - 30, by + hh - 6), (bx + 10, by + hh - 6), (ax, max(by + hh + 20, min(ay - 20, by + hh + 90)))], fill=(255, 255, 255), outline=(30, 22, 16))
            d.ellipse([bx - tw / 2 - 50 * sc_, by - hh, bx + tw / 2 + 50 * sc_, by + hh], fill=(255, 255, 255), outline=(30, 22, 16), width=7)
            text(d, (bx, by), lb['text'], f_, (30, 22, 16), (30, 22, 16), 0)
            continue
        ly = ay - 330 if ay > 700 else ay + 330
        f_ = ImageFont.truetype(FB, max(10, int(50 * sc_))); tw = d.textlength(lb['text'], font=f_); hh = 46 * sc_
        tw1 = d.textlength(lb['text'], font=ImageFont.truetype(FB, 56)); m_ = tw1 / 2 + 50   # keep the whole box on screen (critic g5 r1)
        ly = max(160, min(ly, BAND[0] - 120)); lx = max(m_, min(W - m_, ax + (120 if ax < W / 2 else -120)))
        d.rounded_rectangle([lx - tw / 2 - 26 * sc_, ly - hh, lx + tw / 2 + 26 * sc_, ly + hh], radius=int(24 * sc_), fill=(255, 205, 60), outline=(30, 22, 16), width=6)
        text(d, (lx, ly), lb['text'], f_, (30, 22, 16), (30, 22, 16), 0)
        if pop >= 1.0: arrow(d, (lx, ly + (52 if ay > ly else -52)), (ax, ay - (20 if ay > ly else -20)))
    ws, act = caption(t)
    if ws:
        full = ' '.join(ws); f_ = cap_f
        while d.textlength(full, font=f_) > W - 80: f_ = ImageFont.truetype(FB, f_.size - 4)
        x = W / 2 - d.textlength(full, font=f_) / 2
        for k, wd in enumerate(ws):
            wl = d.textlength(wd, font=f_); col = (255, 70, 60) if wd.strip('.,!?…').lower() in PROBLEM else (255, 255, 255)   # problem words in red (aadi 2026-12-04)
            text(d, (x + wl / 2 + 2, CAP_Y + 4), wd, f_, (30, 22, 16), (30, 22, 16), 4)    # soft drop shadow
            text(d, (x + wl / 2, CAP_Y), wd, f_, col, (30, 22, 16), 3)                     # thin outline like bru3D
            x += wl + d.textlength(' ', font=f_)
    return im
def src_frame(f60):
    if '--animatic' in argv:
        b = [x for x in SH['board'] if x <= f60]; return b[-1] if b else SH['board'][0]
    return f60
if '--still' in argv:
    os.makedirs(os.path.join(WORK, 'stills'), exist_ok=True)
    for f in [int(x) for x in arg('--still').split(',')]:
        im = Image.open(os.path.join(FR, 'f_%05d.jpg' % f)).convert('RGB').resize((W, H))
        overlay(im, (f - 1) / SRC_FPS).save(os.path.join(WORK, 'stills', 'post_%05d.jpg' % f), quality=90)
    sys.exit()
# ---- audio: VO + music + SFX cues
DUR = (NF - 1) / SRC_FPS
MIX = os.path.join(WORK, 'mix.wav')
if not os.path.exists(MIX) or '--remix' in argv:
    env = dict(os.environ); env['PATH'] = os.path.dirname(FF) + os.pathsep + env.get('PATH', '') if os.path.dirname(FF) else env.get('PATH', '')
    cmd = [sys.executable, '-I', os.path.join(LIB, 'audio', 'mix.py'), '--vo', os.path.join(AU, 'vo_locked.mp3'), '--cues', os.path.join(AU, 'sfx_cues.json'),
           '--out', MIX, '--dur', '%.3f' % DUR, '--sfxdir', os.path.join(LIB, 'audio', 'sfx')]
    if arg('--music'): cmd += ['--music', arg('--music')]
    if '--no_music' in argv: cmd += ['--no_music']
    elif not arg('--music'): cmd += ['--bed', arg('--bed', '10:54,72:148,20:60')]
    if arg('--music_start'): cmd += ['--music_start', arg('--music_start')]
    if arg('--fadein'): cmd += ['--fadein', arg('--fadein')]          # aadi v4 note 14: skip the track's 0:54-1:12 breakdown, music to the very end
    subprocess.run(cmd, check=True, env=env)
# ---- frames -> mp4
out = arg('--out', os.path.join(WORK, 'film_30fps.mp4')); step = max(1, SRC_FPS // OUTF)
if OUTF == 2 * SRC_FPS and '--animatic' not in argv:      # v6 final: 60 fps frames from render60.py (f_k = time (k-1)/60), same overlay/audio
    ff = subprocess.Popen([FF, '-loglevel', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '%dx%d' % (W, H), '-r', str(OUTF), '-i', '-',
                           '-i', MIX, '-c:v', 'libx264', '-preset', 'medium', '-crf', '16', '-pix_fmt', 'yuv420p',
                           '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', '-shortest', out], stdin=subprocess.PIPE)
    last = None; missing = 0; K = 2 * NF - 1
    for k in range(1, K + 1):
        p = os.path.join(FR, 'f_%05d.jpg' % k)
        if os.path.exists(p):
            im = Image.open(p).convert('RGB')
            if im.size != (W, H): im = im.resize((W, H))
        else: im = last.copy(); missing += 1
        last = im.copy(); ff.stdin.write(overlay(im, (k - 1) / OUTF).tobytes())
        if k % 1200 == 1: print('post', k, '/', K, flush=True)
    ff.stdin.close(); ff.wait(); print('WROTE', out, 'missing frames held:', missing); sys.exit(0)
ff = subprocess.Popen([FF, '-loglevel', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '%dx%d' % (W, H), '-r', str(OUTF), '-i', '-',
                       '-i', MIX, '-c:v', 'libx264', '-preset', 'medium', '-crf', '18', '-pix_fmt', 'yuv420p',
                       '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', '-shortest', out], stdin=subprocess.PIPE)
last = None; missing = 0
for f in range(1, NF + 1, step):
    p = os.path.join(FR, 'f_%05d.jpg' % src_frame(f))
    if os.path.exists(p):
        im = Image.open(p).convert('RGB')
        if im.size != (W, H): im = im.resize((W, H))
    else: im = last.copy(); missing += 1
    last = im.copy(); ff.stdin.write(overlay(im, (f - 1) / SRC_FPS).tobytes())
    if f % 1200 == 1: print('post', f, '/', NF, flush=True)
ff.stdin.close(); ff.wait(); print('WROTE', out, 'missing frames held:', missing)
