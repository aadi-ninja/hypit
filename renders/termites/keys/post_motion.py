# Termite gate 3 motion test post: bru3D captions on the real VO (one word, 68% height, problem words red), the 30 cm
# measure, alarm bang lines, the SOLDIER SQUAD label; then mux with the VO segment.
#   python post_motion.py FRAMES_DIR OVERLAYS.json OUT.mp4 [--font X.ttf] [--ffmpeg ffmpeg]
import sys, os, json, glob, math, subprocess
from PIL import Image, ImageDraw, ImageFont
argv = sys.argv[1:]; FR, OVJ, OUT = argv[0], argv[1], argv[2]
def arg(k, d=None): return argv[argv.index(k) + 1] if k in argv else d
HERE = os.path.dirname(os.path.abspath(__file__))
FB = arg('--font')
for cand in ([FB] if FB else []) + [r'C:\Windows\Fonts\ariblk.ttf', '/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf']:
    if cand and os.path.exists(cand): FB = cand; break
FF = arg('--ffmpeg', 'ffmpeg')
OV = json.load(open(OVJ)); T0, FPS = OV['T0'], OV['fps']
VO = json.load(open(os.path.join(HERE, 'vo_words.json')))
RED = set('rips claws tongue sticky'.split())
INK = (28, 20, 16); WHITE = (255, 255, 255); REDC = (238, 52, 44); YEL = (254, 212, 58)
def font(px): return ImageFont.truetype(FB, int(px))
def txt(d, xy, s, f, fill, sw):
    d.text((xy[0] + sw * 0.6, xy[1] + sw * 0.9), s, font=f, fill=(0, 0, 0, 110), stroke_width=sw, stroke_fill=(0, 0, 0, 110), anchor='mm')
    d.text(xy, s, font=f, fill=fill, stroke_width=sw, stroke_fill=INK, anchor='mm')
def word(t):
    for w in VO:
        if w['start'] <= t < w['end'] + 0.08: return w['word'].strip('.,…').lower()
    return ''
os.makedirs(FR + '_post', exist_ok=True)
fs = sorted(glob.glob(os.path.join(FR, 'f_*.png')))
for p in fs:
    f = int(os.path.basename(p)[2:7]); t = (f - 1) / FPS
    im = Image.open(p).convert('RGBA'); W, H = im.size; s = W / 1080
    lay = Image.new('RGBA', im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    m = OV['measure']['frames'].get(str(f))
    if m:
        a, b = (m[0][0] * W, m[0][1] * H), (m[1][0] * W, m[1][1] * H)
        d.line([a, b], fill=INK, width=int(12 * s)); d.line([a, b], fill=WHITE, width=int(6 * s))
        txt(d, ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2 - 50 * s), '30 cm', font(60 * s), YEL, int(6 * s))
    for sg in OV['signs']:
        if not (sg['t0'] <= t <= sg['t1']): continue
        x, y = sg['xy'][0] * W, sg['xy'][1] * H
        if sg['kind'] == 'bang':
            for i in range(7):
                a_ = -math.pi / 2 + (i - 3) * 0.42; r0, r1 = (55 + 10 * ((f // 3) % 2)) * s, (100 + 14 * ((f // 3) % 2)) * s
                P, Q = (x + r0 * math.cos(a_), y + r0 * math.sin(a_)), (x + r1 * math.cos(a_), y + r1 * math.sin(a_))
                d.line([P, Q], fill=INK, width=int(16 * s)); d.line([P, Q], fill=YEL, width=int(9 * s))
        elif sg['kind'] == 'label':
            k = min(1.0, (t - sg['t0']) / 0.15); txt(d, (x, y), sg['text'], font(92 * s * (0.6 + 0.4 * k)), YEL, int(9 * s))
    w = word(T0 + t)
    if w: txt(d, (W / 2, H * 0.68), w, font(84 * s), REDC if w in RED else WHITE, int(7 * s))
    Image.alpha_composite(im, lay).convert('RGB').save(os.path.join(FR + '_post', os.path.basename(p)))
f0 = int(os.path.basename(fs[0])[2:7])
subprocess.check_call([FF, '-y', '-framerate', str(FPS), '-start_number', str(f0), '-i', os.path.join(FR + '_post', 'f_%05d.png'),
                       '-ss', str(T0 + (f0 - 1) / FPS), '-t', str(len(fs) / FPS), '-i', os.path.join(HERE, 'vo_locked.mp3'),
                       '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '18', '-c:a', 'aac', '-b:a', '192k', '-shortest', OUT])
print('POST DONE', OUT)
