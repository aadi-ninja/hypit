"""Post for the beaver-look pistol shrimp motion test: beaver captions, labels, POV blur, VO + music + SFX, mp4 + phone copy.
   python post_motion.py FRAMES_DIR OUT_DIR [--music path.mp3] [--music-under 11] [--t-end 20.6]
FRAMES_DIR holds f_XXXX.png + f_XXXX.json from motion.py (30 fps). Needs Pillow + ffmpeg."""
import os, sys, json, glob, re, math, argparse, subprocess
from PIL import Image, ImageDraw, ImageFont, ImageFilter
ap = argparse.ArgumentParser(); ap.add_argument('rdir'); ap.add_argument('out')
ap.add_argument('--music', default=None); ap.add_argument('--music-under', type=float, default=11.0); ap.add_argument('--t-end', type=float, default=20.6)
ap.add_argument('--w', type=int, default=720); ap.add_argument('--cap-y', type=float, default=0.80); ap.add_argument('--name', default='pistol_beaver_motion_v1')
A = ap.parse_args(); FPS = 30; W = A.w; H = W * 16 // 9
HERE = os.path.dirname(os.path.abspath(__file__)); AS = os.path.join(HERE, 'assets')
VO = os.path.join(AS, 'vo', 'pistol_vo_v2_tight.mp3'); FONTX = os.path.join(AS, 'fonts', 'Poppins-ExtraBold.ttf')
os.makedirs(A.out + '/seq', exist_ok=True)
words = [dict(word=w['w'], start=w['s'], end=w['e']) for w in json.load(open(os.path.join(AS, 'vo', 'pistol_vo_v2_tight_words.json')))]
words = [w for w in words if w['start'] < A.t_end]
YEL = (254, 212, 58, 255); INK = (20, 14, 10, 255)

# captions: UPPERCASE, 1-3 words, white with the spoken word yellow, thick outline, at 0.80 H (beaver film)
GLUE = {'a', 'an', 'the', 'her', 'to', 'of', 'and', 'in', 'it', 'with', 'that', 'but', 'so', 'he', 'she', 'on', 'at', 'up', 'could'}
chunks = []; cur = []
for i, w in enumerate(words):
    cur.append(w); t = w['word']; nxt = words[i + 1] if i + 1 < len(words) else None
    hard = t.endswith((',', '.', '!')) or (nxt and nxt['start'] - w['end'] > 0.25) or nxt is None
    glue = t.lower().strip(',.') in GLUE and nxt and len(' '.join(x['word'] for x in cur + [nxt])) <= 18
    full = len(cur) >= 3 or (nxt and len(' '.join(x['word'] for x in cur + [nxt])) > 16)
    if hard or (full and not glue): chunks.append(cur); cur = []
if cur: chunks.append(cur)
CAP = [(c[0]['start'] - 0.03, (chunks[k + 1][0]['start'] - 0.03) if k + 1 < len(chunks) else c[-1]['end'] + 0.4, c) for k, c in enumerate(chunks)]
_F = {}
def font(px):
    px = max(8, int(px))
    if px not in _F: _F[px] = ImageFont.truetype(FONTX, px)
    return _F[px]
def clean(wd): return re.sub(r'[^\w\'.-]', '', wd).strip('.')
def draw_caption(im, t):
    c = next((c for c in CAP if c[0] <= t < c[1]), None)
    if not c: return
    age = t - c[0]; s = 1.0 + 0.12 * max(0.0, 1 - age / 0.08); f = font(84 * W / 1080 * s)
    toks = [clean(w['word']).upper() for w in c[2]]
    live = max([i for i, w in enumerate(c[2]) if w['start'] - 0.03 <= t] + [0])
    sp = f.getlength(' '); widths = [f.getlength(w) for w in toks]; tw = sum(widths) + sp * (len(toks) - 1)
    x = (W - tw) / 2; asc, desc = f.getmetrics(); y = A.cap_y * H - (asc + desc) / 2
    sh = Image.new('RGBA', im.size, (0, 0, 0, 0)); sd = ImageDraw.Draw(sh); xx = x
    for w, wd in zip(toks, widths): sd.text((xx + 3, y + 5), w, font=f, fill=(0, 0, 0, 140)); xx += wd + sp
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(4)))
    d = ImageDraw.Draw(im); xx = x
    for i, (w, wd) in enumerate(zip(toks, widths)):
        d.text((xx, y), w, font=f, fill=YEL if i == live else (255, 255, 255, 255), stroke_width=max(3, int(7 * W / 1080)), stroke_fill=INK); xx += wd + sp
def pop(age):
    return 0.5 + 0.5 * math.sin(min(1, age / 0.12) * math.pi / 2) * 1.08 if age < 0.12 else 1.0
def draw_label(im, text, ax, ay, age, line=True):
    """prairie-dog style yellow tag with a pointer line down to the thing"""
    d = ImageDraw.Draw(im); s = pop(age); f = font(46 * W / 1080 * s); tw = f.getlength(text); asc, desc = f.getmetrics(); th = asc + desc
    bw, bh = tw + 34 * W / 1080, th + 18 * W / 1080; ax, ay = ax * W, ay * H
    cx = min(max(ax, bw / 2 + 0.04 * W), W - bw / 2 - 0.04 * W); cy = min(max(ay - 0.12 * H, bh / 2 + 0.07 * H), 0.64 * H)
    if line and cy + bh / 2 < ay:
        d.line([(cx, cy + bh / 2), (ax, ay)], fill=INK, width=max(3, int(6 * W / 1080))); d.line([(cx, cy + bh / 2), (ax, ay)], fill=(255, 255, 255, 255), width=max(1, int(2 * W / 1080)))
    d.rounded_rectangle((cx - bw / 2, cy - bh / 2, cx + bw / 2, cy + bh / 2), radius=int(10 * W / 1080), fill=YEL, outline=INK, width=max(2, int(4 * W / 1080)))
    d.text((cx - tw / 2, cy - th / 2 - 2), text, font=f, fill=INK)
def pov(im, t, t0=7.59, t1=10.0):
    """her eyes: the world goes very blurry (glides in and out), soft dark vignette, tag 'WHAT SHE SEES'"""
    k = min(1.0, (t - t0) / 0.35, (t1 - t) / 0.35)
    bl = im.filter(ImageFilter.GaussianBlur(max(1, 0.035 * W * k)))
    vg = Image.new('L', im.size, 0); ImageDraw.Draw(vg).ellipse((-0.15 * W, 0.05 * H, 1.15 * W, 0.95 * H), fill=255)
    vg = vg.filter(ImageFilter.GaussianBlur(0.08 * W)); dark = Image.new('RGBA', im.size, (8, 20, 30, 255))
    out = Image.composite(bl, Image.blend(bl, dark, 0.55 * k), vg)
    if k > 0.6: draw_label(out, 'WHAT SHE SEES', 0.5, 0.42, t - t0 - 0.2, line=False)
    return out

fr = sorted(glob.glob(A.rdir + '/f_*.png')); NF = int(round(A.t_end * FPS))
have = {int(os.path.basename(p)[2:6]): p for p in fr}
for f in range(1, NF + 1):
    src = f if f in have else max(k for k in have if k <= f)
    m = json.load(open(have[src][:-4] + '.json')); t = (f - 1) / FPS
    im = Image.open(have[src]).convert('RGBA').resize((W, H), Image.LANCZOS)
    if m.get('pov'): im = pov(im, t)
    for text, (x, y), age in m.get('labels', []): draw_label(im, text, x, y, age)
    draw_caption(im, t)
    im.convert('RGB').save(A.out + '/seq/%05d.jpg' % f, quality=92)

# audio: VO, music bed ~11 dB under the voice (aadi: clearly hearable), real SFX only on on-screen actions
CUES = {'dig': [0.15, 0.65, 1.15, 1.65, 2.15, 2.6, 3.0], 'bubbles': [0.0, 12.8], 'whoosh': [12.75], 'pebble_fall': [14.95]}
TGT = {'dig': -30, 'bubbles': -36, 'whoosh': -34, 'pebble_fall': -31}
def loud(path, key='I'):
    o = subprocess.run(['ffmpeg', '-v', 'info', '-i', path, '-af', 'ebur128', '-f', 'null', '-'], capture_output=True, text=True).stderr
    if key == 'I': m = re.findall(r'I:\s*(-?[\d.]+) LUFS', o); return float(m[-1]) if m else -20.0
    ms = [float(x) for x in re.findall(r'M:\s*(-?[\d.]+)', o)]; return max(ms) if ms else -20.0
D = A.t_end; inputs = ['-i', VO]; filt = ['[0:a]aformat=sample_rates=48000:channel_layouts=stereo,atrim=0:%.3f,apad=pad_dur=1,asplit=2[vo][vosc]' % D]; mix = ['[vo]']; n = 1
for name, ts in CUES.items():
    pth = os.path.join(AS, 'sfx', name + '.mp3'); vol = 10 ** ((TGT[name] - loud(pth, 'M')) / 20)
    for t in ts:
        inputs += ['-i', pth]; filt.append('[%d:a]aformat=sample_rates=48000:channel_layouts=stereo,volume=%.3f,adelay=%d|%d[s%d]' % (n, vol, int(t * 1000), int(t * 1000), n)); mix.append('[s%d]' % n); n += 1
if A.music:
    gain = loud(VO) - A.music_under - loud(A.music)
    inputs += ['-stream_loop', '-1', '-i', A.music]
    filt.append('[%d:a]aformat=sample_rates=48000:channel_layouts=stereo,silenceremove=start_periods=1:start_threshold=-50dB,atrim=0:%.3f,volume=%.2fdB,afade=t=out:st=%.3f:d=0.6[mu0]' % (n, D, gain, D - 0.6))
    filt.append('[mu0][vosc]sidechaincompress=threshold=0.1:ratio=1.6:attack=60:release=700[mu]'); mix.append('[mu]'); n += 1
else: filt.append('[vosc]anullsink')
filt.append('%samix=inputs=%d:normalize=0:duration=first,atrim=0:%.3f,loudnorm=I=-14.5:TP=-1.5:LRA=11[a]' % (''.join(mix), len(mix), D))
fc = A.out + '/filter.txt'; open(fc, 'w').write(';'.join(filt))
_v = re.search(r'version n?(\d+)', subprocess.run(['ffmpeg', '-version'], capture_output=True, text=True).stdout)
FCOPT = '-filter_complex_script' if (_v and int(_v.group(1)) < 7) else '-/filter_complex'
subprocess.check_call(['ffmpeg', '-y', '-v', 'error'] + inputs + [FCOPT, fc, '-map', '[a]', '-ar', '48000', A.out + '/mix.wav'])
master = os.path.join(A.out, A.name + '.mp4')
subprocess.check_call(['ffmpeg', '-y', '-v', 'error', '-framerate', str(FPS), '-i', A.out + '/seq/%05d.jpg', '-i', A.out + '/mix.wav', '-c:v', 'libx264', '-crf', '18',
                       '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', master])
subprocess.check_call(['ffmpeg', '-y', '-v', 'error', '-i', master, '-vf', 'scale=480:-2', '-c:v', 'libx264', '-crf', '28', '-c:a', 'aac', '-b:a', '128k',
                       '-movflags', '+faststart', master[:-4] + '_phone.mp4'])
print('DONE', master)
