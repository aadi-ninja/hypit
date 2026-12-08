# Motion test post: frames (540x960) -> 1080x1920 30 fps with word-synced captions (0.72 H, red problem words) + the mix.
#   python3 post_kmotion.py FRAMES_DIR MIX.wav OUT.mp4
import sys, os, json, subprocess
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from post_kshots import caption
FR, MIX, OUT = sys.argv[1:4]
meta = json.load(open(os.path.join(FR, 'shots.json'))); T0, T1, FPS, NF = meta['t0'], meta['t1'], meta['fps'], meta['nf']
W = [d for d in json.load(open('/mnt/project-files/pistol-shrimp/vo/v2/pistol_vo_v2_tight_words.json')) if T0 - 0.01 <= d['s'] < T1]
RED = {'snake', 'eel', 'thrashes.', "can't", 'crack!'}
# 1-3 word chunks, broken at punctuation
chunks = []; cur = []
for d in W:
    cur.append(d)
    if len(cur) == 3 or d['w'][-1] in ',.!?' or (len(cur) == 2 and len(d['w']) > 7):
        chunks.append(cur); cur = []
if cur: chunks.append(cur)
spans = []
for i, c in enumerate(chunks):
    a = c[0]['s'] - 0.03; b = chunks[i + 1][0]['s'] - 0.03 if i + 1 < len(chunks) else T1
    txt = ' '.join(x['w'] for x in c).replace('.', '').replace(',', '')
    reds = [x['w'].rstrip('.,').lower() for x in c if x['w'].lower() in RED or x['w'].rstrip('.,').lower() in RED]
    if i > 1: reds = [r for r in reds if r not in ('snake', 'eel') or 'snake' in txt.lower()]
    spans.append((a, b, txt, reds))
ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '1080x1920', '-r', str(FPS), '-i', '-', '-i', MIX,
                       '-c:v', 'libx264', '-crf', '18', '-preset', 'medium', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', OUT], stdin=subprocess.PIPE)
for f in range(1, NF + 1):
    t = T0 + (f - 1) / FPS
    im = Image.open(os.path.join(FR, 'f_%04d.png' % f)).convert('RGB').resize((1080, 1920), Image.LANCZOS).convert('RGBA')
    for a, b, txt, reds in spans:
        if a <= t < b:
            caption(im, txt, reds); break
    ff.stdin.write(im.convert('RGB').tobytes())
ff.stdin.close(); ff.wait()
