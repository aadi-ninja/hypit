# 2D post pass for the porcupine vs leopard film: bru3D captions (locked VO word timings), yellow labels with arrows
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
W, H = 1080, 1920; CAP_Y = int(H * 0.68); BAND = (CAP_Y - 90, CAP_Y + 90)   # aadi 2026-12-03: bru3D's caption sits at ~68% of the height (measured on the puppy Short), not 80%
FB = arg('--font', r'C:\Windows\Fonts\ariblk.ttf')
cap_f = ImageFont.truetype(FB, 74)
words = json.load(open(os.path.join(AU, 'words_locked.json')))
SMALL = {'a', 'an', 'the', 'to', 'of', 'and', 'in', 'on', 'her', 'she', 'it', 'is', 'up', 'so', 'but', 'for', 'with', 'by', 'at', 'from', 'its', 'if', 'that', 'those', 'are'}
J = []
for w in words:                                    # G4 r1: '-sharp' joins 'needle' (an orphan '-SHARP' chunk)
    if w['w'].startswith('-') and J: J[-1] = dict(J[-1], w=J[-1]['w'] + w['w'], e=w['e'])
    else: J.append(dict(w))
words = J
CH = []; cur = []
for w in words:
    cur.append(w)
    bare = w['w'].strip('.,!?').lower()
    if bare in SMALL and len(cur) < 3 and w['w'][-1] not in '.,!?': continue
    CH.append(cur); cur = []
if cur: CH.append(cur)
def caption(t):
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
def overlay(im, t):
    d = ImageDraw.Draw(im)
    for lb in SH['labels']:
        lt = t - lb['t']
        if not (0.0 <= lt <= lb['dur']): continue
        pop = min(1.0, lt / 0.18); sc_ = 0.6 + 0.4 * pop + 0.12 * math.sin(pop * math.pi)
        ax, ay = lb['xy']
        if lb.get('track'):                            # per-frame anchor (G4 r3: a fixed pixel drifted 120-170 px in camera moves)
            tr = lb['track']; j = max(0, min(len(tr) - 2, int((t - tr[0][0]) / 0.1))); u = max(0.0, min(1.0, (t - tr[j][0]) / max(1e-6, tr[j + 1][0] - tr[j][0])))
            ax = tr[j][1] + (tr[j + 1][1] - tr[j][1]) * u; ay = tr[j][2] + (tr[j + 1][2] - tr[j][2]) * u
        ax = max(60, min(W - 60, ax)); ay = max(120, min(BAND[0] - 40, ay))
        ly = ay - 330 if ay > 700 else ay + 330
        ly = max(160, min(ly, BAND[0] - 120)); lx = max(270, min(W - 270, ax + (120 if ax < W / 2 else -120)))
        f_ = ImageFont.truetype(FB, max(10, int(50 * sc_))); tw = d.textlength(lb['text'], font=f_); hh = 46 * sc_
        d.rounded_rectangle([lx - tw / 2 - 26 * sc_, ly - hh, lx + tw / 2 + 26 * sc_, ly + hh], radius=int(24 * sc_), fill=(255, 205, 60), outline=(30, 22, 16), width=6)
        text(d, (lx, ly), lb['text'], f_, (30, 22, 16), (30, 22, 16), 0)
        if pop >= 1.0: arrow(d, (lx, ly + (52 if ay > ly else -52)), (ax, ay - (20 if ay > ly else -20)))
    ws, act = caption(t)
    if ws:
        full = ' '.join(ws); f_ = cap_f
        while d.textlength(full, font=f_) > W - 80: f_ = ImageFont.truetype(FB, f_.size - 4)
        x = W / 2 - d.textlength(full, font=f_) / 2
        for k, wd in enumerate(ws):
            wl = d.textlength(wd, font=f_); col = (255, 214, 60) if k == act else (255, 255, 255)
            text(d, (x + wl / 2 + 4, CAP_Y + 6), wd, f_, (30, 22, 16), (30, 22, 16), 7)
            text(d, (x + wl / 2, CAP_Y), wd, f_, col, (30, 22, 16), 6)
            x += wl + d.textlength(' ', font=f_)
    return im
# look B (aadi 2026-12-03, PETOPIA ref): one mood colour per scene, the animals pop. --grade turns it on (library/grade.py).
DUSK = dict(gain=(1.04, 1.00, 0.93), sat=1.08, con=1.05, vig=0.16)          # golden sunset
TENSE = dict(gain=(1.03, 0.98, 0.93), sat=1.08, con=1.10, vig=0.24)         # the leopard is on her: crisper, darker corners
NIGHT = dict(gain=(0.95, 0.98, 1.06), sat=1.12, con=1.06, vig=0.28)         # the set's TOD tint already makes it blue: only a little more
ATTACK = dict(gain=(0.97, 0.98, 1.05), sat=1.14, con=1.12, vig=0.32)
SCENES = [(0.0, DUSK), (14.0, TENSE), (22.0, DUSK), (42.9, NIGHT), (66.0, ATTACK), (85.2, NIGHT)]
GR = None
if '--grade' in argv:
    sys.path.insert(0, LIB); from grade import Grader; import numpy as np; GR = Grader(W, H, SCENES)
def graded(im, t):
    return Image.fromarray(GR(np.asarray(im), t)) if GR else im             # the picture only, never the captions or labels
def src_frame(f60):
    if '--animatic' in argv:
        b = [x for x in SH['board'] if x <= f60]; return b[-1] if b else SH['board'][0]
    return f60
if '--still' in argv:
    os.makedirs(os.path.join(WORK, 'stills'), exist_ok=True)
    for f in [int(x) for x in arg('--still').split(',')]:
        im = Image.open(os.path.join(FR, 'f_%05d.jpg' % f)).convert('RGB').resize((W, H))
        overlay(graded(im, (f - 1) / SRC_FPS), (f - 1) / SRC_FPS).save(os.path.join(WORK, 'stills', 'post_%05d.jpg' % f), quality=90)
    sys.exit()
# ---- audio: VO + music + SFX cues
DUR = (NF - 1) / SRC_FPS
MIX = os.path.join(WORK, 'mix.wav')
if not os.path.exists(MIX) or '--remix' in argv:
    env = dict(os.environ); env['PATH'] = os.path.dirname(FF) + os.pathsep + env.get('PATH', '') if os.path.dirname(FF) else env.get('PATH', '')
    cmd = [sys.executable, '-I', os.path.join(LIB, 'audio', 'mix.py'), '--vo', os.path.join(AU, 'vo_locked.mp3'), '--cues', os.path.join(AU, 'sfx_cues.json'),
           '--out', MIX, '--dur', '%.3f' % DUR, '--under', arg('--under', '3'), '--sfxdir', os.path.join(LIB, 'audio', 'sfx')]
    if arg('--music'): cmd += ['--music', arg('--music')]
    subprocess.run(cmd, check=True, env=env)
# ---- frames -> mp4
out = arg('--out', os.path.join(WORK, 'film_30fps.mp4')); step = SRC_FPS // OUTF
ff = subprocess.Popen([FF, '-loglevel', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '%dx%d' % (W, H), '-r', str(OUTF), '-i', '-',
                       '-i', MIX, '-c:v', 'libx264', '-preset', 'medium', '-crf', '18', '-pix_fmt', 'yuv420p',
                       '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', '-shortest', out], stdin=subprocess.PIPE)
last = None; missing = 0
for f in range(1, NF + 1, step):
    p = os.path.join(FR, 'f_%05d.jpg' % src_frame(f))
    if os.path.exists(p):
        im = Image.open(p).convert('RGB')
        if im.size != (W, H): im = im.resize((W, H))      # low-res playblast frames
    else: im = last.copy(); missing += 1
    last = im.copy(); ff.stdin.write(overlay(graded(im, (f - 1) / SRC_FPS), (f - 1) / SRC_FPS).tobytes())
    if f % 1200 == 1: print('post', f, '/', NF, flush=True)
ff.stdin.close(); ff.wait(); print('WROTE', out, 'missing frames held:', missing)
