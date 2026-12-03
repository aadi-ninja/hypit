# Look B test stills on the render laptop (GPU viewport renders, never the cloud): the same film frames before and after
# the look upgrade, side by side, on an already built film.blend (no rebuild: look_pl --retrofit repaints the leopard coat).
#   set FILM_WORK=D:\renders\porcupine-leopard\film\v006   (holds film.blend + shots.json)
#   python look_test.py [--frames 337,1147,...]
# Writes FILM_WORK\look_test\{before,after}\f_*.jpg, film_look.blend, and pushes-ready pairs + sheet to <repo>/renders/porcupine-leopard/film/out/look_test.
import os, sys, subprocess, time, json
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.normpath(os.path.join(HERE, '..', '..', '..'))
ROOT = os.path.dirname(REPO)
while not os.path.exists(os.path.join(ROOT, 'blender', 'blender.exe')) and os.path.dirname(ROOT) != ROOT: ROOT = os.path.dirname(ROOT)
BL = os.path.join(ROOT, 'blender', 'blender.exe')
WORK = os.environ['FILM_WORK']; LT = os.path.join(WORK, 'look_test'); OUT = os.path.join(HERE, 'out', 'look_test')
os.makedirs(LT, exist_ok=True); os.makedirs(OUT, exist_ok=True)
a = sys.argv[1:]
FR = a[a.index('--frames') + 1] if '--frames' in a else '337,1147,1915,2389,3001,3601,4261,4879'   # 5.6 19.1 31.9 39.8 50.0 60.0 71.0 81.3 s
VP = os.path.join(HERE, 'render_vp.py'); SRC = os.path.normpath(os.path.join(HERE, '..', 'src'))
def log(*x): print(time.strftime('%H:%M:%S'), *x, flush=True)
def vp(blend, out):
    return subprocess.Popen([BL, blend, '--python', VP, '--', '--out', os.path.join(LT, out), '--frames', FR, '--samples', '16'],
                            stdout=open(os.path.join(LT, out + '.log'), 'w'), stderr=subprocess.STDOUT)
t = time.time(); FB = os.path.join(WORK, 'film.blend'); LB = os.path.join(LT, 'film_look.blend')
log('before'); vp(FB, 'before').wait()
log('look pass'); r = subprocess.run([BL, '-b', FB, '--python', os.path.join(SRC, 'look_pl.py'), '--', '--retrofit', '--save', LB], capture_output=True, text=True)
open(os.path.join(LT, 'look.log'), 'w').write(r.stdout + r.stderr)
if 'LOOK DONE' not in r.stdout: sys.exit('LOOK PASS FAILED, see ' + os.path.join(LT, 'look.log'))
import shutil; shutil.copy(os.path.join(WORK, 'shots.json'), os.path.join(LT, 'shots.json'))   # render_vp reads glides next to the .blend
import glob
for p_ in glob.glob(os.path.join(LT, 'after', 'f_*.jpg')): os.remove(p_)      # the look changed: never reuse old 'after' frames
log('after'); vp(LB, 'after').wait()
# pairs: before | after (graded like the film's post --grade), and one sheet
sys.path.insert(0, os.path.normpath(os.path.join(HERE, '..', '..', 'library')))
from PIL import Image, ImageDraw, ImageFont
import numpy as np
from grade import Grader
G = None
try:                                                # the film's own mood table (post_film.py SCENES)
    src = open(os.path.join(HERE, 'post_film.py')).read(); ns = {}
    exec(src[src.index('DUSK = dict'):src.index('GR = None')], ns); G = Grader(1080, 1920, ns['SCENES'])
except Exception as e: log('grade unavailable', e)
try: font = ImageFont.truetype(r'C:\Windows\Fonts\ariblk.ttf', 40)
except Exception: font = ImageFont.load_default()
pairs = []
for f in [int(x) for x in FR.split(',')]:
    b = Image.open(os.path.join(LT, 'before', 'f_%05d.jpg' % f)).convert('RGB'); af = Image.open(os.path.join(LT, 'after', 'f_%05d.jpg' % f)).convert('RGB')
    if G: af = Image.fromarray(G(np.asarray(af), (f - 1) / 60.0))
    im = Image.new('RGB', (2160, 1920)); im.paste(b, (0, 0)); im.paste(af, (1080, 0)); d = ImageDraw.Draw(im)
    for x, s in ((20, 'BEFORE (v006)'), (1100, 'AFTER (look B)')): d.text((x, 20), s + '  %.1f s' % ((f - 1) / 60), font=font, fill=(255, 255, 255), stroke_width=4, stroke_fill=(20, 20, 30))
    p = os.path.join(OUT, 'pair_%05d.jpg' % f); im.save(p, quality=90); pairs.append(im)
sh = Image.new('RGB', (1440, 640 * ((len(pairs) + 1) // 2)), (20, 20, 30))
for i, im in enumerate(pairs): sh.paste(im.resize((720, 640)), ((i % 2) * 720, (i // 2) * 640))
sh.save(os.path.join(OUT, 'look_sheet.jpg'), quality=88)
json.dump(dict(total_s=round(time.time() - t, 1), frames=FR), open(os.path.join(OUT, 'times.json'), 'w'))
log('LOOK TEST DONE', OUT)
