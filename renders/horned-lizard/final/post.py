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
ap.add_argument('--vo', default=os.path.join(HERE, '..', 'src', 'vo', 'horned_lizard_vo_locked.wav'))
a = ap.parse_args(); FPS = a.fps; FF = a.ffmpeg
TMP = os.path.join(os.path.dirname(os.path.abspath(a.out)), '_post'); os.makedirs(TMP, exist_ok=True)
FB = os.path.join(HERE, 'fonts', 'DejaVuSans-Bold.ttf')
probe = subprocess.run([FF, '-hide_banner', '-i', a.src], capture_output=True, text=True).stderr
import re
W, H = [int(x) for x in re.search(r', (\d{3,4})x(\d{3,4})', probe).groups()]; SC = W / 1080.0
CAP_Y = int(H * 0.68); BAND_TOP = CAP_Y - int(70 * SC)   # bru3D: text centre at 68% of the height (measured on their Short)
cap_f = ImageFont.truetype(FB, int(100 * SC)); lab_f = ImageFont.truetype(FB, int(52 * SC))   # caption letters ~4% of the height
INK = (29, 34, 38); YEL = (254, 212, 58); WHITE = (255, 255, 255)
words = json.load(open(os.path.join(HERE, '..', 'src', 'vo', 'words_locked.json')))
LABEL = dict(t=29.30, t1=30.90, text='CAMOUFLAGE', anchor='lizard')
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
def anchor(f):                                                 # anchors are keyed by 30 fps frame
    f30 = int(round((f - 1) * 30 / FPS)) + 1; v = AN.get(str(f30), {}).get(LABEL['anchor'])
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
LAST = [None]; DREW = [0]
def label(im, f):
    t = (f - 1) / FPS
    if not (LABEL['t'] <= t < LABEL['t1']): return im
    age = t - LABEL['t']; fade = min(1.0, (LABEL['t1'] - t) / 0.3)
    A = anchor(f) or LAST[0]
    if A is None: return im
    LAST[0] = A; DREW[0] += 1; ax, ay = A
    ov = Image.new('RGBA', im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
    ly = ay - 300 * SC if ay > 640 * SC else ay + 300 * SC; ly = max(150 * SC, min(ly, BAND_TOP - 110 * SC))
    tw = d.textlength(LABEL['text'], font=lab_f); lx = max(tw / 2 + 50 * SC, min(W - tw / 2 - 50 * SC, ax))
    if age > 0.15: arrow(d, (ax + (lx - ax) * 0.15, ly + (50 * SC if ay > ly else -50 * SC)), (ax, ay - (24 * SC if ay > ly else -24 * SC)), k=ease((age - 0.15) / 0.25) or 0.001)
    s = pop(age / 0.3)
    if s > 0:
        bw, bh = int(tw + 56 * SC), int(92 * SC); box = Image.new('RGBA', (bw + 12, bh + 12), (0, 0, 0, 0)); bd = ImageDraw.Draw(box)
        bd.rounded_rectangle([6, 6, bw + 6, bh + 6], radius=int(26 * SC), fill=YEL, outline=INK, width=max(2, int(6 * SC)))
        text(bd, ((bw + 12) / 2, (bh + 12) / 2), LABEL['text'], lab_f, INK, INK, 0)
        box = box.resize((max(1, int(box.width * s)), max(1, int(box.height * s)))); ov.alpha_composite(box, (int(lx - box.width / 2), int(ly - box.height / 2)))
    if fade < 1: ov.putalpha(ov.getchannel('A').point(lambda v: int(v * fade)))
    return Image.alpha_composite(im, ov)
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
    return caption(label(im.convert('RGBA'), f), f).convert('RGB')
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
if DREW[0] == 0: sys.exit('LABEL NOT DRAWN (no anchor) - not muxing')
print('label drawn on %d frames' % DREW[0])
SFX = {'wings': ('whoosh.mp3', 0.35), 'swoop': ('whoosh.mp3', 0.65), 'land_soft': ('hoof_land.mp3', 0.22), 'scurry': ('dig.mp3', 0.3),
       'gulp': ('bubbles.mp3', 0.35), 'puff': ('pop.mp3', 0.35), 'grab': ('sticks.mp3', 0.4), 'squirt': ('leak.mp3', 0.6), 'splat': ('splash.mp3', 0.3),
       'shake': ('whoosh.mp3', 0.3), 'thud': ('pebble_fall.mp3', 0.5)}
EV = json.load(open(os.path.join(a.meta, 'sfx_events.json')))
cues = [dict(sfx=SFX[e['type']][0], time=e['t'], gain=SFX[e['type']][1]) for e in EV if e['type'] in SFX]
cues.append(dict(sfx='pop.mp3', time=LABEL['t'] + 0.05, gain=0.7))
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
