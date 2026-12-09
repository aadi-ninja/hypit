# Animatic post: frames (any size, 9:16) -> 1080x1920 30 fps with
#   * night grade (cold multiply) 71.2 -> 72.2 in, 84.06 -> 85.0 out (sunrise); her blurry POV 6.07-12.6 (Gaussian blur)
#   * planned dips to black where the set changes (12.6, 34.3, 44.0, 69.67), each 5 frames out / 5 in
#   * white flash on the bubble collapse (125.95, 2 frames)
#   * red ALL-CAPS 3D-anchored labels with a pop-in (from f_XXXX.json), lowercase word-synced captions at 0.72 H with red problem words
#   python3 post_ani.py FRAMES_DIR MIX.wav OUT.mp4
import sys, os, json, subprocess, re
from PIL import Image, ImageFilter, ImageChops, ImageDraw, ImageFont
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from post_kshots import caption, FONTX, RED, WHITE
FR, MIX, OUT = sys.argv[1:4]
FPS = 30; NF = int(os.environ.get('NF', 4167)); W, H = 1080, 1920
WORDS = [d for d in json.load(open('/mnt/project-files/pistol-shrimp/vo/v2/pistol_vo_v2_tight_words.json'))]
REDW = {'barely', 'see', 'blurrier', 'hungry', 'danger', "can't", 'caving', 'buried', 'open', 'snake', 'eel', 'thrashes', 'crack', 'rare',
        'dark', 'useless', 'grabs', 'break', 'jaws', 'loudest', 'cracks', 'thrash', 'inside'}
chunks = []; cur = []
for d in WORDS:
    cur.append(d)
    if len(cur) == 3 or d['w'][-1] in ',.!?…' or (len(cur) == 2 and len(d['w']) > 7):
        chunks.append(cur); cur = []
if cur: chunks.append(cur)
spans = []
for i, c in enumerate(chunks):
    a = c[0]['s'] - 0.03; b = min(chunks[i + 1][0]['s'] - 0.03, c[-1]['e'] + 0.5) if i + 1 < len(chunks) else c[-1]['e'] + 0.3
    txt = ' '.join(x['w'] for x in c); txt = re.sub(r'[.,!?…]+', '', txt).replace(' .5', '.5').replace('2 .5', '2.5')
    reds = [x['w'].strip('.,!?…').lower() for x in c if x['w'].strip('.,!?…').lower() in REDW]
    spans.append((a, b, txt, reds))
DIPS = [12.6, 34.3, 44.0, 69.67]
def dip(t):
    k = 1.0
    for d in DIPS:
        u = abs(t - d) * FPS
        if u < 5: k = min(k, u / 5)
    return k
def ramp(t, a, b): return min(1, max(0, (t - a) / (b - a)))
def night(t): return ramp(t, 71.2, 72.2) * (1 - ramp(t, 84.06, 85.0))
def blur(t): return ramp(t, 6.07, 6.4) * (1 - 0.45 * ramp(t, 10.0, 11.5)) if t < 12.6 else 0   # the hungry fish reads through the blur from ~10 s
TINT = (0.40, 0.50, 0.82)

def label(im, text, xy, age, left):
    s = W / 1080; k = min(1, age / 0.1) * min(1, left / 0.1); k = 0.6 + 0.4 * k if k < 1 else 1.0
    if min(age, left) <= 0: return
    f = ImageFont.truetype(FONTX, max(8, int(56 * s * k))); d = ImageDraw.Draw(im)
    tw = f.getlength(text); th = int(60 * s * k)
    x = xy[0] * W - tw / 2; y = xy[1] * H - th
    m = 60 * s; x = min(max(x, m), W - m - tw); y = min(max(y, 140 * s), H * 0.64 - th)
    d.text((x, y), text, font=f, fill=RED, stroke_width=int(7 * s * k), stroke_fill=WHITE)

ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '%dx%d' % (W, H), '-r', str(FPS), '-i', '-', '-i', MIX,
                       '-c:v', 'libx264', '-crf', '20', '-preset', 'medium', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', OUT], stdin=subprocess.PIPE)
last = None
for f in range(1, NF + 1):
    t = (f - 1) / FPS; p = os.path.join(FR, 'f_%04d.png' % f)
    if not os.path.exists(p): p = last
    last = p
    src = Image.open(p).convert('RGB'); meta = json.load(open(p[:-4] + '.json'))
    b = blur(t)
    if b > 0: src = Image.blend(src, src.filter(ImageFilter.GaussianBlur(src.width / 60)), b)
    n = night(t)
    if n > 0:
        tint = Image.new('RGB', src.size, tuple(int(255 * (1 - n + n * c)) for c in TINT)); src = ImageChops.multiply(src, tint)
    im = src.resize((W, H), Image.LANCZOS).convert('RGBA')
    for text, xy, age, left in meta['labels']: label(im, text, xy, age, left)
    for a, bb, txt, reds in spans:
        if a <= t < bb: caption(im, txt, reds); break
    im = im.convert('RGB')
    if 125.95 <= t < 126.02: im = Image.blend(im, Image.new('RGB', im.size, (255, 255, 255)), 0.45)
    k = dip(t)
    if k < 1: im = Image.blend(Image.new('RGB', im.size, (0, 0, 0)), im, k)
    ff.stdin.write(im.tobytes())
ff.stdin.close(); ff.wait()
