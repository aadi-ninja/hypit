# Animatic post: day + night frames -> one sequence (0.4 s crossfades while the camera looks up at the surface, night grade on
# the night part), tracked labels/signs, bru3D captions (68.5% height, problem words red), muxed with the locked VO + phone copy.
#   python post_animatic.py RENDER_DIR VO_MP3 WORDS_JSON OUT_MP4 [--ffmpeg ffmpeg] [--step N] [--size 540]
import sys, os, json, subprocess
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import post_keys as PK
RD, VO, WJ, OUTV = sys.argv[1:5]
FF = sys.argv[sys.argv.index('--ffmpeg') + 1] if '--ffmpeg' in sys.argv else 'ffmpeg'
STEP = int(sys.argv[sys.argv.index('--step') + 1]) if '--step' in sys.argv else 1
PK.load_words(WJ); PK.KF = RD   # post_keys' blurview joins KF with 'raw' even when src is '' (falls back to the frame itself)
MD = json.load(open(os.path.join(RD, 'meta_day.json'))); MN = json.load(open(os.path.join(RD, 'meta_night.json')))
FPS = MD['fps']; NF = MD['nf']; (na, nb) = MD['night']; (xa0, xa1), (xb0, xb1) = MD['xf']
def F(t): return int(round(1 + t * FPS))
def track(lb, f):
    tr = lb['track']
    if f <= tr[0][0]: return tr[0][1:]
    for r0, r1 in zip(tr, tr[1:]):
        if r0[0] <= f <= r1[0]:
            u = (f - r0[0]) / max(1, r1[0] - r0[0]); return [a + (b - a) * u for a, b in zip(r0[1:], r1[1:])]
    return tr[-1][1:]
def load(mode, f):
    p = os.path.join(RD, mode, 'f_%05d.png' % f)
    return Image.open(p).convert('RGB').resize((PK.W, PK.H), Image.LANCZOS) if os.path.exists(p) else None
OUTD = os.path.join(RD, 'post'); os.makedirs(OUTD, exist_ok=True)
last = None; n = 0
for f in range(1, NF + 1, STEP):
    t = (f - 1) / FPS
    if t < xa0 or t > xb1: im = load('day', f); metas = [MD]
    elif xa1 <= t <= xb0: im = load('night', f); im = PK.night(im) if im else None; metas = [MN]
    else:
        d = load('day', f); nn = load('night', f)
        u = (t - xa0) / (xa1 - xa0) if t < xa1 + 1e-6 else 1 - (t - xb0) / (xb1 - xb0)
        im = Image.blend(d, PK.night(nn), max(0.0, min(1.0, u))) if d and nn else (d or nn); metas = [MD if u < 0.5 else MN]
    if im is None:
        im = last.copy() if last else Image.new('RGB', (PK.W, PK.H)); print('missing frame', f)
    base = im.copy()
    for M in metas:
        for lb in M['labels']:
            if lb['t0'] <= t <= lb['t1']:
                L = dict(lb); tr = track(lb, f); L['xy'] = tr[:2]
                if lb['kind'] == 'measure': L['xy2'] = tr[2:4]
                if lb['kind'] == 'blurview': L['src'] = ''
                PK.overlay(im, L)
    PK.draw_caption(im, t)
    im.save(os.path.join(OUTD, 'p_%05d.jpg' % f), quality=92); last = base; n += 1
print('frames', n)
seq = os.path.join(OUTD, 'p_%05d.jpg')
fr = FPS / STEP
if STEP > 1:     # sparse preview: renumber
    import glob, shutil
    tmp = os.path.join(RD, 'post_seq'); os.makedirs(tmp, exist_ok=True)
    for i, p in enumerate(sorted(glob.glob(os.path.join(OUTD, 'p_*.jpg')))): shutil.copy(p, os.path.join(tmp, 's_%05d.jpg' % (i + 1)))
    seq = os.path.join(tmp, 's_%05d.jpg')
subprocess.run([FF, '-y', '-framerate', '%g' % fr, '-i', seq, '-i', VO, '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '20',
                '-r', '30', '-c:a', 'aac', '-b:a', '192k', '-shortest', OUTV], check=True)
phone = OUTV.replace('.mp4', '_phone.mp4')
subprocess.run([FF, '-y', '-i', OUTV, '-vf', 'scale=720:1280', '-c:v', 'libx264', '-crf', '24', '-preset', 'slow', '-c:a', 'aac', '-b:a', '128k', phone], check=True)
print('done', OUTV, phone)
