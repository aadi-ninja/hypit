# Animatic v2 post: day + night frames -> one sequence with dips to black at the time jumps (morning 40.1, night 79.8,
# sunrise 93.8: no sky tilts), night grade, the bru3D/wombat cue signs on their tracked anchors, captions (68.5% height,
# problem words red), then muxed with the mix (VO + music at beaver level + SFX, from mix_v2.sh) and a phone copy.
#   python post_v2.py RENDER_DIR WORDS_JSON MIX_WAV OUT_MP4 [--ffmpeg ffmpeg] [--step N] [--frames a-b] [--stills f,f,..]
import sys, os, json, subprocess
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import post_keys as PK
import cues_lib as CL
RD, WJ, MIX, OUTV = sys.argv[1:5]
def arg(k, d=None): return sys.argv[sys.argv.index(k) + 1] if k in sys.argv else d
FF = arg('--ffmpeg', 'ffmpeg'); STEP = int(arg('--step', '1'))
PK.load_words(WJ)
MD = json.load(open(os.path.join(RD, 'meta_day.json'))); MN = json.load(open(os.path.join(RD, 'meta_night.json')))
FPS = MD['fps']; NF = MD['nf']
def conv(M):
    out = []
    for lb in M['labels']:
        L = dict(lb); L['t'] = lb['t0']; L['dur'] = lb['t1'] - lb['t0']
        L['track'] = [[(r[0] - 1) / FPS] + r[1:] for r in lb['track']]; L['xy'] = L['track'][0][1:3]; out.append(L)
    return out
LD, LN = conv(MD), conv(MN)
DIPS = [(39.85, 40.10, 40.35), (79.55, 79.80, 80.05), (93.55, 93.80, 94.05), (101.6, 101.75, 101.9)]   # v4: into the hole      # fade out, cut (black), fade in
NA, NB = 79.80, 93.80
def load(mode, f):
    for ext in ('png', 'jpg'):
        p = os.path.join(RD, mode, 'f_%05d.%s' % (f, ext))
        if os.path.exists(p): return Image.open(p).convert('RGB').resize((CL.W, CL.H), Image.LANCZOS)
    return None
def frame(f):
    t = (f - 1) / FPS
    if NA <= t < NB:
        im = load('night', f); im = PK.night(im) if im else None; labs = LN
    else: im = load('day', f); labs = LD
    return im, labs
def dipk(t):
    for a, c, b in DIPS:
        if a <= t <= b: return abs(t - c) / (c - a if t < c else b - c)
    return 1.0
def compose(f, last):
    t = (f - 1) / FPS; im, labs = frame(f)
    if im is None:
        im = last.copy() if last is not None else Image.new('RGB', (CL.W, CL.H)); print('missing frame', f, flush=True)
    base = im.copy()
    k = dipk(t)
    if k < 1.0: im = Image.blend(Image.new('RGB', im.size), im, max(0.0, k))
    for lb in labs:                                                  # full-frame cues first (blur), then signs on top
        if lb['kind'] == 'blurpov' and 0 <= t - lb['t'] <= lb['dur']: im = CL.SIGNS['blurpov'](im, lb, t - lb['t'], CL.track_xy(lb, t))
    for lb in labs:
        lt = t - lb['t']
        if lb['kind'] == 'blurpov' or not (0.0 <= lt <= lb['dur']): continue
        im = CL.SIGNS[lb['kind']](im, lb, lt, CL.track_xy(lb, t))
    PK.draw_caption(im, t)
    return im, base
if arg('--stills'):
    od = os.path.join(RD, 'post_stills'); os.makedirs(od, exist_ok=True)
    for f in [int(x) for x in arg('--stills').split(',')]:
        im, _ = compose(f, None); im.save(os.path.join(od, 'p_%05d.jpg' % f), quality=88)
    sys.exit(0)
a, b = (1, NF) if not arg('--frames') else map(int, arg('--frames').split('-'))
fr = FPS / STEP
ff = subprocess.Popen([FF, '-loglevel', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '%dx%d' % (CL.W, CL.H), '-r', '%g' % fr, '-i', '-',
                       '-i', MIX, '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-preset', 'medium', '-crf', '19', '-pix_fmt', 'yuv420p',
                       '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', '-shortest', OUTV], stdin=subprocess.PIPE)
last = None
for f in range(a, b + 1, STEP):
    im, last = compose(f, last); ff.stdin.write(im.tobytes())
    if f % 600 == 1: print('post', f, '/', NF, flush=True)
ff.stdin.close(); ff.wait()
phone = OUTV.replace('.mp4', '_phone.mp4')
subprocess.run([FF, '-loglevel', 'error', '-y', '-i', OUTV, '-vf', 'scale=720:1280', '-c:v', 'libx264', '-crf', '25', '-preset', 'slow', '-c:a', 'aac', '-b:a', '128k', phone], check=True)
print('done', OUTV, phone, flush=True)
