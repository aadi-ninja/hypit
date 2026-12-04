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
PROBLEM = {'heat', 'kill', 'sweat', 'starving', 'dirt', 'fire', 'dingo', 'finds', 'sixty', '60', 'fast', 'follows', 'fight', 'bite', 'reach', 'starve', 'drink', 'gap', 'mistake'}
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
def clampxy(x, y, m=70): return max(m, min(W - m, x)), max(150, min(BAND[0] - 60, y))
def s_sign(im, lb, lt, xy):
    d = ImageDraw.Draw(im); pop = min(1.0, lt / 0.2); n = max(1, int(len(lb['text']) * min(1.0, lt / 0.3) + 0.999))
    f_ = ImageFont.truetype(FB, max(10, int(84 * (0.7 + 0.3 * pop + 0.1 * math.sin(pop * math.pi)))))
    tw = d.textlength(lb['text'], font=f_); x, y = clampxy(xy[0], xy[1] - 110, tw / 2 + 40)
    txt = lb['text'][:n]; x0 = x - tw / 2
    d.text((x0 + 3, y + 5), txt, font=f_, fill=INK, stroke_width=8, stroke_fill=INK, anchor='lm')
    d.text((x0, y), txt, font=f_, fill=COLS[lb.get('col')], stroke_width=6, stroke_fill=INK, anchor='lm'); return im
def s_measure(im, lb, lt, xy):
    d = ImageDraw.Draw(im); a = clampxy(xy[0], xy[1]); b = clampxy(xy[2], xy[3]); u = min(1.0, lt / 0.35)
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
def overlay(im, t):
    d = ImageDraw.Draw(im)
    for lb in SH['labels']:
        lt = t - lb['t']
        if not (0.0 <= lt <= lb['dur']): continue
        pop = min(1.0, lt / 0.18); sc_ = 0.6 + 0.4 * pop + 0.12 * math.sin(pop * math.pi)
        ax, ay = lb['xy']; ax = max(60, min(W - 60, ax)); ay = max(120, min(BAND[0] - 40, ay))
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
    subprocess.run(cmd, check=True, env=env)
# ---- frames -> mp4
out = arg('--out', os.path.join(WORK, 'film_30fps.mp4')); step = SRC_FPS // OUTF
ff = subprocess.Popen([FF, '-loglevel', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '%dx%d' % (W, H), '-r', str(OUTF), '-i', '-',
                       '-i', MIX, '-c:v', 'libx264', '-preset', 'medium', '-crf', '18', '-pix_fmt', 'yuv420p',
                       '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', '-shortest', out], stdin=subprocess.PIPE)
last = None; missing = 0
for f in range(1, NF + 1, step):
    p = os.path.join(FR, 'f_%05d.jpg' % src_frame(f))
    if os.path.exists(p): im = Image.open(p).convert('RGB')
    else: im = last.copy(); missing += 1
    last = im.copy(); ff.stdin.write(overlay(im, (f - 1) / SRC_FPS).tobytes())
    if f % 1200 == 1: print('post', f, '/', NF, flush=True)
ff.stdin.close(); ff.wait(); print('WROTE', out, 'missing frames held:', missing)
