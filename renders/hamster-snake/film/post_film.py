# 2D post pass for the hamster vs whip snake ANIMATIC (gate 4, 2026-12-07); signs copied from wombat/film_v2/post_film.py.
# bru3D captions from the locked VO word timings (1-2 words, lowercase, white, thin dark outline, centre at 68.5% height,
# problem words red), yellow labels / signs that ride on their object (pixel tracks from build.py), black dips where the
# camera dives into the door (no scene cuts), then the mix (library/audio/mix.py: VO + music from its first sound at beaver
# level + SFX cues) and the mux.
#   python post_film.py --work DIR [--frames DIR] --out film.mp4 [--music PATH --music_start S --under 5] [--ffmpeg PATH] [--font PATH]
#                       [--still 1,301] [--no_music]
import json, sys, os, subprocess, math, glob
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); AU = os.path.join(HERE, 'audio'); LIB = os.path.normpath(os.path.join(HERE, '..', '..', 'library'))
argv = sys.argv[1:]
def arg(k, d=None): return argv[argv.index(k) + 1] if k in argv else d
WORK = arg('--work'); FR = arg('--frames', os.path.join(WORK, 'frames')); OUTF = int(arg('--fps', '30'))   # FIN: --fps 60 (frames rendered at 60)
VOF = arg('--vo', 'locked')   # FIN: 'fin' = the natural locked read (vo_v4_locked.mp3 + its words, SFX cues moved onto it)
FF = arg('--ffmpeg', 'ffmpeg')
SHS = [json.load(open(p)) for p in sorted(glob.glob(os.path.join(WORK, 'shots_*.json')))]
SH = dict(labels=sum([s['labels'] for s in SHS], []), dips=SHS[0]['dips']); SRC_FPS = OUTF; NF = SHS[0]['nf'] * OUTF // 30
W, H = 1080, 1920; CAP_Y = int(H * 0.72); BAND = (CAP_Y - 100, CAP_Y + 100)   # v5 Lockopia: captions at 72%, ~80 px
FB = arg('--font', r'C:\Windows\Fonts\ariblk.ttf' if os.name == 'nt' else '/usr/share/fonts/opentype/inter/Inter-Black.otf')
cap_f = ImageFont.truetype(FB, 80)
words = [dict(w=x['word'], s=x['start'], e=x['end']) for x in json.load(open(os.path.join(AU, 'words_v4_locked.json' if VOF == 'fin' else 'words_locked.json')))]
SMALL = {'a', 'an', 'the', 'to', 'of', 'and', 'in', 'on', 'her', 'she', 'it', 'is', 'up', 'so', 'but', 'for', 'with', 'by', 'at', 'from', 'its', 'if', 'that', 'those', 'are', 'your', 'be', 'can'}
CH = []; cur = []
for w in words:
    cur.append(w)
    bare = w['w'].strip('.,!?…').lower()
    if bare in SMALL and len(cur) < 3 and w['w'][-1] not in '.,!?…': continue
    CH.append(cur); cur = []
if cur: CH.append(cur)
PROBLEM = {'last', 'hungry', 'whip', 'snake', "snake's", 'chasing', 'chases', 'follows', 'slide', 'waiting', 'smaller', 'hot', 'awake', 'cold'}
def caption(t):
    cur = None
    for i, c in enumerate(CH):
        if c[0]['s'] - 0.05 <= t: cur = i
    if cur is None: return None, None
    c = CH[cur]; nxt = CH[cur + 1][0]['s'] if cur + 1 < len(CH) else 1e9
    if t > c[-1]['e'] + 0.6 and t < nxt - 0.05: return None, None
    act = max([k for k, w in enumerate(c) if w['s'] - 0.03 <= t] or [0])
    return [w['w'].strip('.,!?…').lower() for w in c], act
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
def clampxy(x, y, m=70): return max(m, min(W - m, x)), max(150, min(BAND[0] - 60, y))
def s_sign(im, lb, lt, xy):
    lb = dict(lb, text=lb['text'].upper(), col=lb.get('col') or 'red')   # v5 Lockopia: red ALL-CAPS label next to the object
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
SIGNS.update(big1=s_big1, heat=s_heat, thermo=s_thermo, nosweat=s_nosweat, nodrink=s_nodrink, nograss=s_nograss, clock=s_clock, pin=s_pin,
             speed=s_speed, arrowsign=s_arrowsign, noturn=s_noturn, skid=s_skid, circle=s_circle, growl=s_growl)
# ---- hamster film signs
def s_poof(im, lb, lt, xy):                          # cartoon poof: white puffs burst out and fade (bowl vanishes / appears)
    L = Image.new('RGBA', im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(L); x, y = xy[0], xy[1]; u = lt / max(0.1, lb['dur'])
    for k in range(9):
        a = k * 2 * math.pi / 9; r = 30 + 150 * u; s_ = 60 * (1 - u) + 10; al = int(255 * (1 - u))
        cx, cy = x + r * math.cos(a), y + r * math.sin(a) * 0.7
        d.ellipse([cx - s_, cy - s_, cx + s_, cy + s_], fill=(255, 255, 255, al), outline=(30, 22, 16, al), width=5)
    return Image.alpha_composite(im.convert('RGBA'), L).convert('RGB')
def s_bar(im, lb, lt, xy):                           # scale bar between two tracked points with its number (key frames style)
    d = ImageDraw.Draw(im); x0, y0 = xy[0], xy[1]; x1, y1 = xy[3], xy[4]; u = min(1.0, lt / 0.35)
    ang = math.atan2(y1 - y0, x1 - x0); nx, ny = -math.sin(ang), math.cos(ang); off = 50
    if abs(math.sin(ang)) < 0.45: ny, nx = 1.0, 0.0; yb = max(y0, y1); y0 = y1 = yb
    A = (x0 + nx * off, y0 + ny * off); B = (x1 + nx * off, y1 + ny * off); M_ = ((A[0] + B[0]) / 2, (A[1] + B[1]) / 2)
    A = (M_[0] + (A[0] - M_[0]) * u, M_[1] + (A[1] - M_[1]) * u); B = (M_[0] + (B[0] - M_[0]) * u, M_[1] + (B[1] - M_[1]) * u)
    d.line([A, B], fill=INK, width=14); d.line([A, B], fill=(255, 255, 255), width=7)
    for p in (A, B): d.line([(p[0] - nx * 20, p[1] - ny * 20), (p[0] + nx * 20, p[1] + ny * 20)], fill=(255, 255, 255), width=7)
    f_ = ImageFont.truetype(FB, int(66 * popk(lt))); col = RED if lb.get('col') == 'red' else COLS['yellow']
    tx, ty = M_[0] + nx * 60, min(M_[1] + ny * 60, BAND[0] - 50); text(d, (tx, ty), lb['text'], f_, col, INK, 6); return im
def s_sun(im, lb, lt, xy):                           # a big hot (or low cold) sun with turning rays
    d = ImageDraw.Draw(im); x, y = max(160, min(W - 160, xy[0])), max(220, min(700, xy[1])); s_ = popk(lt); r = 95 * s_
    for k in range(12):
        a = lt * 0.8 + k * math.pi / 6; d.line([(x + 1.25 * r * math.cos(a), y + 1.25 * r * math.sin(a)), (x + 1.75 * r * math.cos(a), y + 1.75 * r * math.sin(a))], fill=INK, width=22)
        d.line([(x + 1.25 * r * math.cos(a), y + 1.25 * r * math.sin(a)), (x + 1.75 * r * math.cos(a), y + 1.75 * r * math.sin(a))], fill=(255, 196, 40), width=12)
    d.ellipse([x - r, y - r, x + r, y + r], fill=(255, 205, 50), outline=INK, width=8); return im
def s_arrowdown(im, lb, lt, xy):                     # DROP SHAFT: a long yellow arrow straight down the shaft + its name
    d = ImageDraw.Draw(im); x, y = xy[0], xy[1]; ax = min(W - 120, x + 260); u = min(1.0, lt / 0.35)
    a, b = (ax, y - 220), (ax, y - 220 + 330 * u)
    for wdt, c in ((30, INK), (18, COLS['yellow'])): d.line([a, b], fill=c, width=wdt)
    d.polygon([(b[0], b[1] + 30), (b[0] - 36, b[1] - 20), (b[0] + 36, b[1] - 20)], fill=COLS['yellow'], outline=INK)
    f_ = ImageFont.truetype(FB, int(76 * popk(lt))); tw = d.textlength(lb['text'], font=f_)
    text(d, (min(ax, W - tw / 2 - 30), y - 280), lb['text'], f_, COLS['yellow'], INK, 6); return im
def s_tag(im, lb, lt, xy):                           # time-jump tag in the corner
    d = ImageDraw.Draw(im); f_ = ImageFont.truetype(FB, int(64 * popk(lt))); text(d, (xy[0], xy[1]), '>> ' + lb['text'], f_, (255, 255, 255), INK, 6, anchor='lm'); return im
def s_bubble(im, lb, lt, xy):                        # comic bubble (BONK!)
    d = ImageDraw.Draw(im); ax, ay = xy[0], xy[1]; sc_ = popk(lt); f_ = ImageFont.truetype(FB, max(10, int(72 * sc_))); tw = d.textlength(lb['text'], font=f_); hh = 62 * sc_
    bx = max(tw / 2 + 60, min(W - tw / 2 - 60, ax + 180)); by = max(200, min(BAND[0] - 160, ay - 170))
    d.polygon([(bx - 30, by + hh - 6), (bx + 10, by + hh - 6), (ax, ay - 20)], fill=(255, 255, 255), outline=INK)
    d.ellipse([bx - tw / 2 - 50 * sc_, by - hh, bx + tw / 2 + 50 * sc_, by + hh], fill=(255, 255, 255), outline=INK, width=7)
    text(d, (bx, by), lb['text'], f_, INK, INK, 0); return im
def s_slow(im, lb, lt, xy):                          # "can barely move": a sleepy snail-slow 'zz' over the cold snake
    d = ImageDraw.Draw(im); x, y = clampxy(xy[0] + 90, xy[1] - 80)
    for k in range(3):
        ph = (lt * 0.6 + k / 3) % 1.0; f_ = ImageFont.truetype(FB, int(44 + 40 * ph))
        text(d, (x + 60 * ph * 2, y - 160 * ph), 'z', f_, (210, 235, 255), INK, 5)
    return im
def s_think(im, lb, lt, xy):                         # v4 (hamster note 15): the predator 'thinks': dots rise to a cloud with her in it + '?' -> '!'
    d = ImageDraw.Draw(im); ax, ay = xy[0], xy[1]; s_ = popk(lt, 0.25)
    bx = max(260, min(W - 260, ax + 170)); by = max(330, min(BAND[0] - 260, ay - 300))
    for k, (u, r) in enumerate(((0.25, 14), (0.5, 22), (0.75, 30))):
        if lt < 0.08 * k: continue
        x, y = ax + (bx - 120 - ax) * u, ay - 40 + (by + 90 - ay + 40) * u; d.ellipse([x - r, y - r, x + r, y + r], fill=(255, 255, 255), outline=INK, width=6)
    if lt < 0.25: return im
    R = 150 * s_
    for dx, dy, rr in ((-0.75, 0.1, 0.55), (-0.3, -0.35, 0.6), (0.3, -0.38, 0.62), (0.75, 0.05, 0.55), (0.35, 0.38, 0.55), (-0.35, 0.38, 0.55)):
        d.ellipse([bx + dx * R - rr * R, by + dy * R - rr * R, bx + dx * R + rr * R, by + dy * R + rr * R], fill=INK)
    for dx, dy, rr in ((-0.75, 0.1, 0.55), (-0.3, -0.35, 0.6), (0.3, -0.38, 0.62), (0.75, 0.05, 0.55), (0.35, 0.38, 0.55), (-0.35, 0.38, 0.55)):
        rr -= 0.05; d.ellipse([bx + dx * R - rr * R, by + dy * R - rr * R, bx + dx * R + rr * R, by + dy * R + rr * R], fill=(255, 255, 255))
    d.ellipse([bx - 0.95 * R, by - 0.55 * R, bx + 0.95 * R, by + 0.6 * R], fill=(255, 255, 255))
    hx, hy, q = bx - 0.3 * R, by + 0.05 * R, R / 150                     # the little hamster in the cloud
    OR, CR = (232, 140, 52), (250, 226, 190)
    d.ellipse([hx - 62 * q, hy - 38 * q, hx + 50 * q, hy + 42 * q], fill=OR, outline=INK, width=5)
    d.ellipse([hx + 12 * q, hy - 52 * q, hx + 78 * q, hy + 14 * q], fill=OR, outline=INK, width=5)
    d.ellipse([hx + 40 * q, hy - 70 * q, hx + 62 * q, hy - 46 * q], fill=(120, 90, 80), outline=INK, width=4)
    d.ellipse([hx + 30 * q, hy - 18 * q, hx + 74 * q, hy + 12 * q], fill=CR)
    d.ellipse([hx + 46 * q, hy - 34 * q, hx + 58 * q, hy - 22 * q], fill=INK)
    d.ellipse([hx + 70 * q, hy - 14 * q, hx + 80 * q, hy - 4 * q], fill=(240, 130, 150))
    mk = '!' if lt > 0.95 else '?'; f_ = ImageFont.truetype(FB, int(130 * s_ * (1.0 + (0.25 * math.sin(min(1, (lt - 0.95) / 0.2) * math.pi) if lt > 0.95 else 0))))
    text(d, (bx + 0.48 * R, by - 0.02 * R), mk, f_, RED if mk == '!' else (255, 255, 255), INK, 7); return im
SIGNS.update(poof=s_poof, bar=s_bar, sun=s_sun, arrowdown=s_arrowdown, tag=s_tag, bubble=s_bubble, slow=s_slow, think=s_think)
def track_at(lb, t):
    tr = lb.get('track')
    if not tr: return list(lb['xy'])
    for a, b in zip(tr, tr[1:]):
        if a[0] <= t <= b[0]:
            u = (t - a[0]) / max(1e-6, b[0] - a[0]); return [a[i] + (b[i] - a[i]) * u for i in range(1, len(a))]
    return tr[0][1:] if t < tr[0][0] else tr[-1][1:]
def overlay(im, t):
    for lb in SH['labels']:
        lt = t - lb['t']
        if not (0.0 <= lt <= lb['dur']): continue
        xy = track_at(lb, t)
        if len(xy) > 2 and xy[2] < 0: continue                     # behind the camera
        if lb['kind'] in SIGNS: im = SIGNS[lb['kind']](im, lb, lt, xy)
    d = ImageDraw.Draw(im)
    ws, act = caption(t)
    if ws:
        full = ' '.join(ws); f_ = cap_f
        while d.textlength(full, font=f_) > W - 80: f_ = ImageFont.truetype(FB, f_.size - 4)
        x = W / 2 - d.textlength(full, font=f_) / 2
        for k, wd in enumerate(ws):
            wl = d.textlength(wd, font=f_); col = (255, 70, 60) if wd.strip('.,!?…').lower() in PROBLEM else (255, 255, 255)
            text(d, (x + wl / 2 + 2, CAP_Y + 4), wd, f_, INK, INK, 4); text(d, (x + wl / 2, CAP_Y), wd, f_, col, INK, 3)
            x += wl + d.textlength(' ', font=f_)
    for c, h in SH['dips']:                                         # dive into the door: dip through black
        p_ = 0.05 if h < 0.25 else h - 0.09                         # wide dips hold full black longer (v019: dive showed the ground underside)
        k = 1.0 - (abs(t - c) - p_) / max(1e-3, h - p_)
        if k > 0: im = Image.blend(im, Image.new('RGB', im.size, (0, 0, 0)), min(1.0, k))
    return im
def load(f):
    p = os.path.join(FR, 'f_%05d.jpg' % f)
    if not os.path.exists(p): return None
    im = Image.open(p).convert('RGB'); return im.resize((W, H), Image.LANCZOS) if im.size != (W, H) else im
if '--still' in argv:
    os.makedirs(os.path.join(WORK, 'stills'), exist_ok=True)
    for f in [int(x) for x in arg('--still').split(',')]:
        im = load(f)
        if im: overlay(im, (f - 1) / SRC_FPS).save(os.path.join(WORK, 'stills', 'post_%05d.jpg' % f), quality=90)
    sys.exit()
DUR = NF / SRC_FPS
MIX = os.path.join(WORK, 'mix.wav')
if not os.path.exists(MIX) or '--remix' in argv:
    env = dict(os.environ)
    if os.path.dirname(FF): env['PATH'] = os.path.dirname(FF) + os.pathsep + env.get('PATH', '')
    cmd = [sys.executable, '-I', os.path.join(LIB, 'audio', 'mix.py'), '--vo', os.path.join(AU, 'vo_v4_locked.mp3' if VOF == 'fin' else 'vo_locked.mp3'), '--cues', os.path.join(AU, 'sfx_cues_fin.json' if VOF == 'fin' else 'sfx_cues.json'),
           '--out', MIX, '--dur', '%.3f' % DUR, '--sfxdir', os.path.join(LIB, 'audio', 'sfx'), '--under', arg('--under', '5'), '--music_start', arg('--music_start', '0.0')]
    if arg('--music'): cmd += ['--music', arg('--music')]
    if '--no_music' in argv: cmd += ['--no_music']
    if '--flat' in argv: cmd += ['--flat', '--sfx_db', arg('--sfx_db', '0')]   # factory A02 flat bed (2026-12-08)
    subprocess.run(cmd, check=True, env=env)
out = arg('--out', os.path.join(WORK, 'animatic.mp4'))
ff = subprocess.Popen([FF, '-loglevel', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '%dx%d' % (W, H), '-r', str(OUTF), '-i', '-',
                       '-i', MIX, '-c:v', 'libx264', '-preset', 'medium', '-crf', '22', '-pix_fmt', 'yuv420p',
                       '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', '-shortest', out], stdin=subprocess.PIPE)
last = None; missing = []
for f in range(1, NF + 1):
    im = load(f)
    if im is None: im = last.copy() if last else Image.new('RGB', (W, H)); missing.append(f)
    last = im.copy(); ff.stdin.write(overlay(im, (f - 1) / SRC_FPS).tobytes())
    if f % 600 == 1: print('post', f, '/', NF, flush=True)
ff.stdin.close(); ff.wait(); print('WROTE', out, 'missing frames held:', len(missing), missing[:10])
