# v005 post: + target-lock HUD (beat 1), tease splice (beat 2), feature labels with arrows (beat 3), sun glow + rays (beat 4),
# green stink lines (beat 11), hawk screech; --stills DIR renders the overlays onto single frames (f_NNNNN.jpg) for review.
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
def anchor(f, key='lizard'):                                    # anchors are keyed by 30 fps frame
    f30 = int(round((f - 1) * 30 / FPS)) + 1; v = AN.get(str(f30), {}).get(key)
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
HUD0, HUD_LOCK, HUD1 = 1.55, 2.40, 3.82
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
TEASE = META.get('tease', {}); TZ_AT = TEASE.get('at', 3.85); TZN = TEASE.get('n', 30); TZF0 = int(round(TZ_AT * FPS)) + 1
def tease(im, f):                                                # beat 2: 1 s flash-forward (her puffed, horns at the lens), white flash in/out, shake
    if not a.tease or not (TZF0 <= f < TZF0 + TZN): return im
    k = f - TZF0; p_ = os.path.join(a.tease, 'f_%05d.jpg' % (TEASE['f0'] + k))
    if not os.path.exists(p_): return im
    tz = Image.open(p_).convert('RGBA').resize(im.size); DREW[0] += 1
    sx, sy = int(14 * SC * math.sin(k * 2.3)), int(10 * SC * math.cos(k * 3.1)); z = 1.04
    tz = tz.resize((int(W * z), int(H * z))); tz = tz.crop((int((tz.width - W) / 2) + sx, int((tz.height - H) / 2) + sy, int((tz.width - W) / 2) + sx + W, int((tz.height - H) / 2) + sy + H))
    fl = 1.0 if k < 1 else 0.55 if k < 3 else (0.8 if k >= TZN - 1 else 0.0)
    if fl: tz = Image.blend(tz, Image.new('RGBA', im.size, (255, 255, 255, 255)), fl)
    return tz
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
    im = tease(im.convert('RGBA'), f)
    return caption(stink(hud(sunglow(label(im, f), f), f), f), f).convert('RGB')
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
       'gulp': ('bubbles.mp3', 0.35), 'puff': ('pop.mp3', 0.35), 'grab': ('sticks.mp3', 0.4), 'squirt': ('leak.mp3', 0.6), 'splat': ('splash.mp3', 0.3),
       'shake': ('whoosh.mp3', 0.3), 'thud': ('pebble_fall.mp3', 0.5), 'screech': ('hawk_screech.mp3', 0.8), 'pop': ('pop.mp3', 0.5),
       'snap': ('sticks.mp3', 0.35), 'spit': ('splash.mp3', 0.35), 'squeeze': ('mud.mp3', 0.35), 'pops': ('pop.mp3', 0.3)}
EV = json.load(open(os.path.join(a.meta, 'sfx_events.json')))
cues = [dict(sfx=SFX[e['type']][0], time=e['t'], gain=SFX[e['type']][1]) for e in EV if e['type'] in SFX]
cues += [dict(sfx='pop.mp3', time=LB['t'] + 0.05, gain=0.6) for LB in LABELS]
cues += [dict(sfx='chime.mp3', time=HUD_LOCK, gain=0.45)]
if a.tease: cues += [dict(sfx='whoosh.mp3', time=TZ_AT, gain=0.6), dict(sfx='whoosh.mp3', time=TZ_AT + TZN / FPS - 0.05, gain=0.45)]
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
        fl.append('[%d:a]volume=%.3f,adelay=%d|%d[s%d]' % (k + 1, c['gain'] * 0.55, ms, ms, k)); labs.append('[s%d]' % k)
    fl.append('%samix=inputs=%d:normalize=0:duration=first,loudnorm=I=-14:TP=-1.5:LRA=11[a]' % (''.join(labs), len(labs)))
    subprocess.run([FF, '-loglevel', 'error', '-y'] + ins + ['-filter_complex', ';'.join(fl), '-map', '[a]', '-ar', '48000', '-ac', '2', mix], check=True)
subprocess.run([FF, '-loglevel', 'error', '-y', '-i', silent, '-i', mix, '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-shortest', a.out], check=True)
print('POST DONE', a.out)
