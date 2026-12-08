#!/usr/bin/env python3
"""Ground squirrel animatic post: on-twos frame hold, thermal look, Lockopia captions (72% H, lowercase,
white Poppins Bold, thin dark outline, 1-frame pop, problem words red), red ALL-CAPS 3D-anchored labels,
SFX cue sheet + ambience bed + VO mix, H.264 master + phone preview.
    python3 post.py RENDER_DIR OUT_DIR [--music path.mp3]
"""
import sys, os, json, glob, subprocess, math, argparse
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
ap = argparse.ArgumentParser(); ap.add_argument('rdir'); ap.add_argument('out'); ap.add_argument('--music'); ap.add_argument('--music-db', type=float, default=-24.0)
ap.add_argument('--fps', type=int, default=24); ap.add_argument('--w', type=int, default=720); ap.add_argument('--skip-frames', action='store_true')
A = ap.parse_args()
FPS = A.fps; W = A.w; H = W * 16 // 9
import os as _os
ASSETS = _os.environ.get('GS_ASSETS', _os.path.join(_os.path.dirname(_os.path.abspath(__file__)), '..', 'assets'))
VO = os.path.join(ASSETS, 'vo', 'gs_vo_locked.wav'); WORDS = os.path.join(ASSETS, 'vo', 'gs_vo_locked_words.json')
SFX = os.path.join(ASSETS, 'sfx')
FONT = os.path.join(ASSETS, 'fonts', 'Poppins-Bold.ttf'); FONTX = os.path.join(ASSETS, 'fonts', 'Poppins-ExtraBold.ttf')
os.makedirs(A.out + '/seq', exist_ok=True)
words = json.load(open(WORDS))['words']
RED = {'rattlesnake', 'snake', 'snake,', 'fangs', 'venom', 'venom.', 'bite.', 'bite', 'snake.'}

# ---- caption chunks: 1-3 words, break at punctuation; shown from first word start to next chunk start
GLUE = {'a', 'an', 'the', 'your', 'you', 'to', 'of', 'and', 'in', 'into', 'his', 'it', 'its', 'with', 'ground', 'no', 'that', 'but', 'so', 'just', 'he', 'on', 'for', 'from', 'at'}
chunks = []; cur = []
for i, w in enumerate(words):
    cur.append(w)
    t = w['word']; nxt = words[i + 1] if i + 1 < len(words) else None
    hard = t.endswith((',', '.', '!')) or (nxt and nxt['start'] - w['end'] > 0.25) or nxt is None
    nl = len(' '.join(x['word'] for x in cur + [nxt])) if nxt else 0
    glue = t.lower().strip(',.') in GLUE and nl <= 20               # don't end a chunk on 'a', 'the', 'your'... if the next word fits
    full = len(cur) >= 3 or (nxt and len(' '.join(x['word'] for x in cur + [nxt])) > 17)
    if hard or (full and not glue):
        chunks.append(cur); cur = []
if cur: chunks.append(cur)
CAP = []
for k, c in enumerate(chunks):
    t0 = c[0]['start'] - 0.03; t1 = chunks[k + 1][0]['start'] - 0.03 if k + 1 < len(chunks) else c[-1]['end'] + 0.4
    CAP.append((t0, t1, [x['word'] for x in c]))

fcap = ImageFont.truetype(FONT, int(80 * W / 1080)); flab = ImageFont.truetype(FONTX, int(62 * W / 1080))
def clean(wd): return wd.lower().strip('.,!?"')
def draw_caption(im, t):
    c = next((c for c in CAP if c[0] <= t < c[1]), None)
    if not c: return
    age = t - c[0]; s = 1.12 if age < 1.0 / FPS else 1.0         # 1-frame scale pop
    f = fcap if s == 1.0 else ImageFont.truetype(FONT, int(80 * W / 1080 * s))
    toks = [(clean(w), w.lower().strip('".!?,').rstrip(',') in {r.strip('.,') for r in RED}) for w in c[2]]
    sp = f.getlength(' '); widths = [f.getlength(w) for w, _ in toks]; tw = sum(widths) + sp * (len(toks) - 1)
    x = (W - tw) / 2; yc = 0.72 * H; asc, desc = f.getmetrics(); y = yc - (asc + desc) / 2
    shadow = Image.new('RGBA', im.size, (0, 0, 0, 0)); sd = ImageDraw.Draw(shadow)
    xx = x
    for (w, red), wd in zip(toks, widths):
        sd.text((xx + 3, y + 4), w, font=f, fill=(0, 0, 0, 150)); xx += wd + sp
    shadow = shadow.filter(ImageFilter.GaussianBlur(4)); im.alpha_composite(shadow)
    d = ImageDraw.Draw(im); xx = x
    for (w, red), wd in zip(toks, widths):
        d.text((xx, y), w, font=f, fill=(236, 46, 36, 255) if red else (255, 255, 255, 255), stroke_width=max(2, int(4 * W / 1080)), stroke_fill=(20, 12, 8, 255))
        xx += wd + sp

def draw_labels(im, labels):
    d = ImageDraw.Draw(im)
    for L in labels:
        if L['z'] <= 0: continue
        age = L['age']
        if age > 1.35: continue
        s = min(1.0, 0.4 + age / 0.12 * 0.6) if age < 0.12 else (1.0 if age < 1.15 else max(0.0, 1 - (age - 1.15) / 0.2))
        if s <= 0.05: continue
        f = ImageFont.truetype(FONTX, max(8, int(62 * W / 1080 * s)))
        x = L['x'] * W; y = (1 - L['y']) * H
        tw = f.getlength(L['text']); asc, desc = f.getmetrics()
        x = min(max(x - tw / 2, 0.06 * W), 0.94 * W - tw); y = y - (asc + desc) / 2
        y = min(max(y, 0.1 * H), 0.6 * H)                                       # stays above the caption band
        d.text((x, y), L['text'], font=f, fill=(232, 40, 32, 255), stroke_width=max(2, int(6 * W / 1080)), stroke_fill=(255, 255, 255, 255))

# thermal palette (black - purple - red - orange - yellow - white)
STOPS = [(0.0, (8, 4, 24)), (0.25, (70, 14, 110)), (0.5, (190, 30, 60)), (0.7, (245, 110, 20)), (0.88, (255, 215, 60)), (1.0, (255, 255, 235))]
LUT = np.zeros((256, 3), np.uint8)
for i in range(256):
    v = i / 255
    for (a, ca), (b, cb) in zip(STOPS[:-1], STOPS[1:]):
        if a <= v <= b:
            u = (v - a) / (b - a); LUT[i] = [int(ca[k] + (cb[k] - ca[k]) * u) for k in range(3)]; break
def thermal(im):
    a = np.asarray(im.convert('RGB')).astype(np.float32)
    lum = (0.25 * a[..., 0] + 0.6 * a[..., 1] + 0.15 * a[..., 2]) / 255
    r = a[..., 0] / 255; hot = np.clip((r - a[..., 2] / 255) * 1.4, 0, 1)       # the glowing tail is red-orange
    v = np.clip(0.15 + lum * 0.45 + hot * 0.7, 0, 1)
    out = LUT[(v * 255).astype(np.uint8)]
    return Image.fromarray(out).convert('RGBA')

metas = {int(os.path.basename(p)[2:7]): p for p in glob.glob(A.rdir + '/meta/f_*.json')}
rend = {int(os.path.basename(p)[2:7]): p for p in glob.glob(A.rdir + '/frames/f_*.png')}
NF = max(rend)
shots = {}
if not A.skip_frames:
    last = None
    for f in range(1, NF + 1):
        src = f if f in rend else None
        if src is None:
            # hold the previous rendered frame of the same shot (on twos)
            src = max(k for k in rend if k < f)
        m = json.load(open(metas[src])); m2 = json.load(open(metas[f])) if f in metas else m
        t = (f - 1) / FPS
        im = Image.open(rend[src]).convert('RGBA').resize((W, H), Image.LANCZOS)
        if m.get('fx') == 'thermal': im = thermal(im)
        dp = m2.get('dip', 0) if f in metas else 0      # planned 'through the burrow hole' darkening between surface and cutaway
        if dp > 0: im = Image.blend(im, Image.new('RGBA', im.size, (8, 5, 3, 255)), min(1.0, dp * 1.1))
        draw_labels(im, m['labels'])
        draw_caption(im, t)
        im.convert('RGB').save(A.out + '/seq/%05d.jpg' % f, quality=92)
        shots.setdefault(m['name'], [t, t])[1] = t
    json.dump(shots, open(A.out + '/shots.json', 'w'))

# ---- audio: VO + ambience bed + SFX cues (+ music when given)
CUES = [('dig', [0.0, 1.6, 8.5, 9.6, 10.8, 20.9, 29.9, 43.7, 83.0, 98.3, 129.3]), ('rattle', [5.4, 40.1, 110.9]),
        ('slither', [6.3, 14.0, 18.2, 57.1, 61.3, 62.4, 80.9, 94.8, 106.1, 122.1]), ('pack', [23.2, 23.9, 44.4, 45.2, 123.8, 124.4]),
        ('crumble', [27.7, 33.3, 98.9]), ('heat', [51.2]), ('chew', [69.7]), ('chirp', [90.4]),
        ('pop', [84.5, 84.8, 85.2, 85.5, 85.8, 88.5, 91.3, 91.5, 91.7]), ('scream', [100.5]), ('strike', [115.25]),
        ('sand', [104.2, 104.8, 120.2])]
# measured max momentary loudness (LUFS) of each generated file -> gain to a target level (VO is -20 LUFS integrated)
PEAK = dict(chew=-48.6, chirp=-19.4, crumble=-42.5, dig=-43.2, heat=-21.5, pack=-25.8, pop=-15.0, rattle=-27.9, sand=-37.1, scream=-22.7, slither=-34.7, strike=-12.5)
TGT = dict(chew=-31, chirp=-29, crumble=-30, dig=-31, heat=-31, pack=-30, pop=-32, rattle=-28, sand=-30, scream=-26, slither=-32, strike=-25)
VOL = {k: 10 ** ((TGT[k] - PEAK[k]) / 20) for k in PEAK}
inputs = ['-i', VO, '-stream_loop', '-1', '-i', SFX + '/bed.mp3']; filt = []; mixl = ['[vo]', '[bed]']
filt.append('[0:a]aformat=sample_rates=48000:channel_layouts=stereo,apad=pad_dur=1[vo]')
filt.append('[1:a]aformat=sample_rates=48000:channel_layouts=stereo,atrim=0:131.2,volume=0.75[bed]')
n = 2
for name, ts in CUES:
    for t in ts:
        inputs += ['-i', SFX + '/%s.mp3' % name]
        filt.append('[%d:a]aformat=sample_rates=48000:channel_layouts=stereo,volume=%.2f,adelay=%d|%d[s%d]' % (n, VOL[name], int(t * 1000), int(t * 1000), n))
        mixl.append('[s%d]' % n); n += 1
if A.music:
    inputs += ['-i', A.music]
    filt.append('[%d:a]aformat=sample_rates=48000:channel_layouts=stereo,volume=%.1fdB[mu]' % (n, A.music_db)); mixl.append('[mu]'); n += 1
filt.append('%samix=inputs=%d:normalize=0:duration=first,atrim=0:%.3f,loudnorm=I=-15:TP=-2.5:LRA=11[a]' % (''.join(mixl), len(mixl), NF / FPS))
subprocess.check_call(['ffmpeg', '-y', '-v', 'error'] + inputs + ['-filter_complex', ';'.join(filt), '-map', '[a]', '-ar', '48000', A.out + '/mix.wav'])
master = A.out + '/gs_animatic.mp4'
subprocess.check_call(['ffmpeg', '-y', '-v', 'error', '-framerate', str(FPS), '-i', A.out + '/seq/%05d.jpg', '-i', A.out + '/mix.wav',
                       '-c:v', 'libx264', '-crf', '20', '-preset', 'medium', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '160k',
                       '-shortest', '-movflags', '+faststart', master])
subprocess.check_call(['ffmpeg', '-y', '-v', 'error', '-i', master, '-vf', 'scale=480:-2,fps=24', '-c:v', 'libx264', '-crf', '31',
                       '-maxrate', '900k', '-bufsize', '1800k', '-c:a', 'aac', '-b:a', '80k', '-movflags', '+faststart', A.out + '/gs_animatic_phone.mp4'])
print('DONE', master)
