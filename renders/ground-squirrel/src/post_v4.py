#!/usr/bin/env python3
"""Ground squirrel animatic v4 post, beaver / prairie dog style (aadi 10 Dec: "everything like praire and beaver"):
  captions  : UPPERCASE, 1-3 words, white with the spoken word in yellow #fed43a, thick dark outline, at CAP_Y of the height
  labels    : yellow tag boxes with dark text and a pointer line down to the thing (prairie NURSERY / LOOKOUT LAWN style)
  bubbles   : white speech bubbles with a tail and red shout text (prairie BARK! / DANGER!)
  counts    : big pop-in numbers (5, 10, 20)
  sound     : VO + day ambience + ~100 SFX cues (digs, patter, slither, rattle, pack, pops, a soft tick per label,
              a whoosh on every big camera glide) + music ~8 dB under the voice, side-chain ducked so it swells in the breaths
    python3 post_v4.py RENDER_DIR OUT_DIR [--music path.mp3] [--music-db -26] [--cap-y 0.80]
"""
import random, sys, os, json, glob, subprocess, math, argparse, re
from PIL import Image, ImageDraw, ImageFont, ImageFilter
ap = argparse.ArgumentParser(); ap.add_argument('rdir'); ap.add_argument('out'); ap.add_argument('--music'); ap.add_argument('--music-db', type=float, default=-23.0)
ap.add_argument('--fps', type=int, default=24); ap.add_argument('--w', type=int, default=720); ap.add_argument('--cap-y', type=float, default=0.80)
ap.add_argument('--skip-frames', action='store_true'); ap.add_argument('--lower', action='store_true', help='Lockopia lowercase captions instead')
A = ap.parse_args()
FPS = A.fps; W = A.w; H = W * 16 // 9
HERE = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.environ.get('GS_ASSETS', os.path.join(HERE, '..', 'assets')); PREM = os.path.join(HERE, '..', '..', 'library', 'audio', 'sfx_premium')
VO = os.path.join(ASSETS, 'vo', 'gs_vo_locked.wav'); WORDS = os.path.join(ASSETS, 'vo', 'gs_vo_locked_words.json'); SFX = os.path.join(ASSETS, 'sfx')
FONTX = os.path.join(ASSETS, 'fonts', 'Poppins-ExtraBold.ttf')
os.makedirs(A.out + '/seq', exist_ok=True)
words = json.load(open(WORDS))['words']
YEL = (254, 212, 58, 255); INK = (20, 14, 10, 255); RED = (226, 38, 30, 255)

# ---- caption chunks: 1-3 words, break at punctuation / pauses
GLUE = {'a', 'an', 'the', 'your', 'you', 'to', 'of', 'and', 'in', 'into', 'his', 'it', 'with', 'no', 'that', 'but', 'so', 'just', 'he', 'on', 'for', 'from', 'at'}
chunks = []; cur = []
for i, w in enumerate(words):
    cur.append(w); t = w['word']; nxt = words[i + 1] if i + 1 < len(words) else None
    hard = t.endswith((',', '.', '!')) or (nxt and nxt['start'] - w['end'] > 0.25) or nxt is None
    glue = t.lower().strip(',.') in GLUE and nxt and len(' '.join(x['word'] for x in cur + [nxt])) <= 18
    full = len(cur) >= 3 or (nxt and len(' '.join(x['word'] for x in cur + [nxt])) > 16)
    if hard or (full and not glue): chunks.append(cur); cur = []
if cur: chunks.append(cur)
CAP = []
for k, c in enumerate(chunks):
    t0 = c[0]['start'] - 0.03; t1 = chunks[k + 1][0]['start'] - 0.03 if k + 1 < len(chunks) else c[-1]['end'] + 0.4
    CAP.append((t0, t1, c))
_F = {}
def font(px):
    px = max(8, int(px))
    if px not in _F: _F[px] = ImageFont.truetype(FONTX, px)
    return _F[px]
def clean(wd): return re.sub(r'[^\w\'-]', '', wd)
def draw_caption(im, t):
    c = next((c for c in CAP if c[0] <= t < c[1]), None)
    if not c: return
    age = t - c[0]; s = 1.0 + 0.12 * max(0.0, 1 - age / 0.08)
    f = font(84 * W / 1080 * s)
    toks = [clean(w['word']) for w in c[2]]; toks = [x.lower() if A.lower else x.upper() for x in toks]
    live = max([i for i, w in enumerate(c[2]) if w['start'] - 0.03 <= t] + [0])
    sp = f.getlength(' '); widths = [f.getlength(w) for w in toks]; tw = sum(widths) + sp * (len(toks) - 1)
    x = (W - tw) / 2; asc, desc = f.getmetrics(); y = A.cap_y * H - (asc + desc) / 2
    sh = Image.new('RGBA', im.size, (0, 0, 0, 0)); sd = ImageDraw.Draw(sh); xx = x
    for w, wd in zip(toks, widths): sd.text((xx + 3, y + 5), w, font=f, fill=(0, 0, 0, 140)); xx += wd + sp
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(4)))
    d = ImageDraw.Draw(im); xx = x
    for i, (w, wd) in enumerate(zip(toks, widths)):
        d.text((xx, y), w, font=f, fill=YEL if i == live else (255, 255, 255, 255), stroke_width=max(3, int(7 * W / 1080)), stroke_fill=INK); xx += wd + sp

def pop_scale(age, hold=1.6):
    if age < 0.12: return 0.5 + 0.5 * math.sin(age / 0.12 * math.pi / 2) * 1.08
    if age > hold: return max(0.0, 1 - (age - hold) / 0.18)
    return 1.0
def rbox(d, box, r, fill, outline, wid):
    d.rounded_rectangle(box, radius=r, fill=fill, outline=outline, width=wid)
def draw_xray(im, d, ax, ay, age):
    """inside view (aadi v4d): a round x-ray window into her blood vessel: red cells stream past and the purple venom
    drops shrink and vanish as the blood breaks them down"""
    import math as _m
    s = pop_scale(age); R = 0.2 * W * s
    if R < 4: return
    cx, cy = 0.5 * W, 0.33 * H
    lw = max(3, int(6 * W / 1080))
    d.line([(cx, cy + R), (ax, ay)], fill=INK, width=lw); d.line([(cx, cy + R), (ax, ay)], fill=(255, 255, 255, 255), width=max(1, lw // 3))
    win = Image.new('RGBA', (int(2 * R), int(2 * R)), (90, 18, 24, 255)); wd = ImageDraw.Draw(win); r = R
    wd.rectangle((0, r - 0.55 * r, 2 * r, r + 0.55 * r), fill=(170, 30, 38, 255))              # the vessel
    wd.line([(0, r - 0.55 * r), (2 * r, r - 0.55 * r)], fill=(120, 20, 28, 255), width=max(2, int(r * 0.04)))
    wd.line([(0, r + 0.55 * r), (2 * r, r + 0.55 * r)], fill=(120, 20, 28, 255), width=max(2, int(r * 0.04)))
    rr = random.Random(11)
    for i in range(14):                                                                            # red blood cells drifting right
        x = ((rr.random() * 2.4 + age * 0.9) % 2.4 - 0.2) * r; y = r + (rr.random() - 0.5) * 0.85 * r; c = 0.13 * r
        wd.ellipse((x - c, y - c * 0.62, x + c, y + c * 0.62), fill=(225, 52, 58, 255), outline=(140, 18, 26, 255), width=max(1, int(r * 0.02)))
        wd.ellipse((x - c * 0.45, y - c * 0.25, x + c * 0.45, y + c * 0.25), fill=(196, 36, 44, 255))
    for i in range(7):                                                                             # venom drops broken down one by one
        k = max(0.0, min(1.0, (age - 0.25 - 0.17 * i) / 0.6)); sz = 0.085 * r * (1 - k)
        if sz < 1: continue
        x = (0.25 + 0.22 * i) % 1.8 * r + 0.1 * r + age * 0.25 * r; y = r + (rr.random() - 0.5) * 0.6 * r
        wd.ellipse((x - sz, y - sz, x + sz, y + sz), fill=(150, 60, 210, int(255 * (1 - k * 0.6))))
    mask = Image.new('L', win.size, 0); ImageDraw.Draw(mask).ellipse((0, 0, 2 * r - 1, 2 * r - 1), fill=255)
    im.paste(win, (int(cx - r), int(cy - r)), mask)
    d.ellipse((cx - r, cy - r, cx + r, cy + r), outline=INK, width=lw + 2); d.ellipse((cx - r + lw, cy - r + lw, cx + r - lw, cy + r - lw), outline=(255, 255, 255, 255), width=max(2, lw // 2))
def draw_overlays(im, labels):
    d = ImageDraw.Draw(im)
    for L in labels:
        if L['z'] <= 0: continue
        s = pop_scale(L['age'])
        if s <= 0.04: continue
        ax, ay = L['x'] * W, (1 - L['y']) * H
        if L['kind'] == 'count':
            f = font(250 * W / 1080 * s); tw = f.getlength(L['text']); asc, desc = f.getmetrics()
            d.text(((W - tw) / 2, 0.30 * H - (asc + desc) / 2), L['text'], font=f, fill=(255, 255, 255, 255), stroke_width=int(12 * W / 1080), stroke_fill=INK); continue
        if L['kind'] == 'xray':
            draw_xray(im, d, ax, ay, L['age']); continue
        if L['kind'] == 'bubble':
            f = font(74 * W / 1080 * s); tw = f.getlength(L['text']); asc, desc = f.getmetrics(); th = asc + desc
            bw_, bh = tw + 70 * W / 1080, th + 46 * W / 1080
            cx = min(max(ax + 0.12 * W, bw_ / 2 + 0.04 * W), W - bw_ / 2 - 0.04 * W); cy = min(max(ay - 0.13 * H, bh / 2 + 0.08 * H), 0.62 * H)
            lw = max(3, int(6 * W / 1080))
            tail = [(cx - 0.03 * W, cy + bh / 2 - 4), (cx + 0.02 * W, cy + bh / 2 - 4), (ax + (cx - ax) * 0.35, ay + (cy - ay) * 0.35)]
            d.polygon(tail, fill=(255, 255, 255, 255), outline=INK, width=lw)
            d.ellipse((cx - bw_ / 2, cy - bh / 2, cx + bw_ / 2, cy + bh / 2), fill=(255, 255, 255, 255), outline=INK, width=lw)
            d.text((cx - tw / 2, cy - th / 2), L['text'], font=f, fill=RED, stroke_width=max(1, int(2 * W / 1080)), stroke_fill=INK); continue
        f = font(46 * W / 1080 * s); tw = f.getlength(L['text']); asc, desc = f.getmetrics(); th = asc + desc
        bw_, bh = tw + 34 * W / 1080, th + 18 * W / 1080
        cx = min(max(ax, bw_ / 2 + 0.04 * W), W - bw_ / 2 - 0.04 * W); cy = min(max(ay - 0.11 * H, bh / 2 + 0.07 * H), 0.64 * H)
        if cy + bh / 2 < ay: d.line([(cx, cy + bh / 2), (ax, ay)], fill=INK, width=max(3, int(6 * W / 1080))); d.line([(cx, cy + bh / 2), (ax, ay)], fill=(255, 255, 255, 255), width=max(1, int(2 * W / 1080)))
        rbox(d, (cx - bw_ / 2, cy - bh / 2, cx + bw_ / 2, cy + bh / 2), int(10 * W / 1080), YEL, INK, max(2, int(4 * W / 1080)))
        d.text((cx - tw / 2, cy - th / 2 - 2), L['text'], font=f, fill=INK)

metas = {int(os.path.basename(p)[2:7]): p for p in glob.glob(A.rdir + '/meta/f_*.json')}
rend = {int(os.path.basename(p)[2:7]): p for p in glob.glob(A.rdir + '/frames/f_*.png') if not p.endswith('_b.png')}
NF = max(metas)
label_starts = []; glides = []
for f in sorted(metas):
    m = json.load(open(metas[f])); t = (f - 1) / FPS
    for L in m.get('labels', []):
        if L['age'] < 1.0 / FPS + 1e-6 and L['kind'] in ('label', 'count'): label_starts.append(t)
    if m.get('glide', 0) > 1.2: glides.append((t, m['glide']))
if not A.skip_frames:
    for f in range(1, NF + 1):
        src = f if f in rend else max(k for k in rend if k < f)
        m = json.load(open(metas[f] if f in metas else metas[src])); t = (f - 1) / FPS
        im = Image.open(rend[src]).convert('RGBA').resize((W, H), Image.LANCZOS)
        pb = rend[src][:-4] + '_b.png'
        if 'xfade' in m and os.path.exists(pb):                    # loop seam: story world dissolves into the frame-1 world
            im = Image.blend(im, Image.open(pb).convert('RGBA').resize((W, H), Image.LANCZOS), m['xfade'] ** 2 * (3 - 2 * m['xfade']))
        draw_overlays(im, m.get('labels', [])); draw_caption(im, t)
        im.convert('RGB').save(A.out + '/seq/%05d.jpg' % f, quality=92)

# ---- audio
def p(name):
    if name in ('soft_dig', 'pup_chirp'): return os.path.join(SFX, name + '.mp3')
    return os.path.join(PREM, name + '.mp3') if os.path.exists(os.path.join(PREM, name + '.mp3')) else os.path.join(SFX, name + '.mp3')
CUES = {
    'dig': [0.4, 0.85, 1.3, 8.45, 8.85, 9.25, 9.65, 10.05, 10.45, 20.95, 21.3, 29.7, 30.2, 30.7, 83.1, 83.5, 98.4, 98.9, 99.4, 130.3],
    'patter': [1.9, 8.1, 11.7, 21.75, 25.3, 31.4, 43.5, 47.0, 60.9, 66.0, 67.0, 82.6, 101.3, 102.2],
    'slither': [4.9, 6.3, 7.9, 13.7, 16.6, 18.3, 27.8, 31.0, 37.1, 56.95, 61.3, 62.4, 66.3, 80.7, 93.0, 94.8, 96.5, 105.9, 109.9, 122.0],
    'rattle': [5.44, 40.1, 49.6, 112.5], 'hiss': [7.3, 34.5, 55.0, 64.9, 115.0],
    'pack': [23.24, 23.7, 24.3, 43.75, 44.35, 44.95, 45.5, 46.05, 123.85, 124.3, 124.9],
    'pebble_fall': [27.75, 28.3, 33.4], 'heat': [51.26], 'chew': [69.76], 'nibble': [63.4], 'squeak': [2.6, 7.4, 64.5, 91.1],
    'chirp': [90.44], 'scream': [100.58], 'pop': [84.56, 84.8, 85.24, 91.2, 91.32, 91.44], 'strike': [115.18], 'sand': [104.26, 104.9, 120.22],
}
# aadi 10 Dec 5:37 PM IST: no ringing/chimes/pops/label ticks/glide whooshes; only real sounds for on-screen actions (RULEBOOK N1210-13)
for k in ('pop', 'heat', 'squeak', 'nibble'): CUES.pop(k, None)
CUES['dig'] = [t for t in CUES['dig'] if t < 82 or t > 87]
# aadi 12 Dec 3:41 PM IST: the digging sound was annoying and the walking patter didn't fit a squirrel -> no patter, digs + packs use a soft low scoop
CUES.pop('patter', None); CUES['soft_dig'] = sorted(CUES.pop('dig') + CUES.pop('pack'))
# aadi 12 Dec 10:46 PM IST: cute little fear chirps from the pups whenever they're in danger
CUES['pup_chirp'] = [5.7, 7.0, 7.6, 64.8, 65.5, 91.0, 91.4, 115.35]
TGT = dict(pup_chirp=-33, soft_dig=-39, dig=-31, patter=-33, slither=-32, rattle=-28, hiss=-30, pack=-30, pebble_fall=-31, heat=-31, chew=-31, nibble=-33, squeak=-30,
           chirp=-27, scream=-26, pop=-31, strike=-25, sand=-30, label_soft=-36, whoosh=-33)
def peak(path):
    o = subprocess.run(['ffmpeg', '-v', 'info', '-i', path, '-af', 'apad=pad_dur=0.5,ebur128', '-f', 'null', '-'], capture_output=True, text=True).stderr
    ms = [float(x) for x in re.findall(r'M:\s*(-?[\d.]+)', o)]; return max(-40.0, max(ms)) if ms else -20.0   # 13 Dec: clips <0.4 s read ~-120 and got x24000 gain
inputs = ['-i', VO, '-stream_loop', '-1', '-i', p('amb_day')]; filt = []; mixl = ['[vo]', '[bed]']
filt.append('[0:a]aformat=sample_rates=48000:channel_layouts=stereo,apad=pad_dur=1,asplit=2[vo][vosc]')
filt.append('[1:a]aformat=sample_rates=48000:channel_layouts=stereo,atrim=0:%.3f,volume=0.15[bed]' % (NF / FPS))
n = 2; ncue = 0
for name, ts in CUES.items():
    if not ts: continue
    path = p(name); vol = 10 ** ((TGT[name] - peak(path)) / 20)
    for t in ts:
        inputs += ['-i', path]
        filt.append('[%d:a]aformat=sample_rates=48000:channel_layouts=stereo,volume=%.3f,adelay=%d|%d[s%d]' % (n, vol, int(t * 1000), int(t * 1000), n))
        mixl.append('[s%d]' % n); n += 1; ncue += 1
if A.music:
    inputs += ['-stream_loop', '-1', '-i', A.music]
    filt.append('[%d:a]aformat=sample_rates=48000:channel_layouts=stereo,silenceremove=start_periods=1:start_threshold=-50dB,atrim=0:%.3f,volume=%.1fdB[mu0]' % (n, NF / FPS, A.music_db))
    filt.append('[mu0][vosc]sidechaincompress=threshold=0.08:ratio=2:attack=40:release=600:makeup=1[mu]'); mixl.append('[mu]'); n += 1
else:
    filt.append('[vosc]anullsink')
filt.append('%samix=inputs=%d:normalize=0:duration=first,atrim=0:%.3f,loudnorm=I=-16:TP=-1.5:LRA=11[a]' % (''.join(mixl), len(mixl), NF / FPS))
_v = re.search(r'version n?(\d+)', subprocess.run(['ffmpeg', '-version'], capture_output=True, text=True).stdout)
FCOPT = '-filter_complex_script' if (_v and int(_v.group(1)) < 7) else '-/filter_complex'   # git 'N-' builds are new too   # ffmpeg 7+ dropped -filter_complex_script
fc = A.out + '/filter.txt'; open(fc, 'w').write(';'.join(filt))
subprocess.check_call(['ffmpeg', '-y', '-v', 'error'] + inputs + [FCOPT, fc, '-map', '[a]', '-ar', '48000', A.out + '/mix.wav'])
json.dump({k: v for k, v in CUES.items()}, open(A.out + '/sfx_cues.json', 'w'), indent=0)
print('SFX cues', ncue)
master = A.out + '/gs_animatic.mp4'
subprocess.check_call(['ffmpeg', '-y', '-v', 'error', '-framerate', str(FPS), '-i', A.out + '/seq/%05d.jpg', '-i', A.out + '/mix.wav',
                       '-c:v', 'libx264', '-crf', '20', '-preset', 'medium', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '160k', '-shortest', '-movflags', '+faststart', master])
subprocess.check_call(['ffmpeg', '-y', '-v', 'error', '-i', master, '-vf', 'scale=480:-2', '-c:v', 'libx264', '-crf', '30', '-maxrate', '1200k', '-bufsize', '2400k',
                       '-c:a', 'aac', '-b:a', '96k', '-movflags', '+faststart', A.out + '/gs_animatic_phone.mp4'])
print('DONE', master)
