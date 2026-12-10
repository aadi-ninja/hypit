# Camel v3 animatic 2D + audio pass, graphics after the reference Short ZkUusFbeMFk (../ref_ZkUusFbeMFk/breakdown.md):
# captions per the Lockopia rule (1-3 words lowercase, 80 px, centre 72%, 1-frame pop, problem words red), red leader labels, leader-line labels on the result noun,
# black pills with a yellow outline for names, red arrow rings, live counters, a body-heat thermometer; VO + SFX from
# anim_meta*.json + wind + music on two buses solved for a flat ~17.5 dB voice gap.
#   python post_anim3.py FRAMES_DIR OUT.mp4 --vo VO.wav --words WORDS.json --sfx SFX_DIR --lib LIB_SFX_DIR [--music M.mp3]
import sys, os, json, glob, argparse, subprocess, tempfile, shutil, math
from PIL import Image, ImageDraw, ImageFont, ImageFilter
ap = argparse.ArgumentParser(); ap.add_argument('frames'); ap.add_argument('out')
ap.add_argument('--vo'); ap.add_argument('--words'); ap.add_argument('--sfx'); ap.add_argument('--lib'); ap.add_argument('--music'); ap.add_argument('--target_gap', type=float, default=12.0)   # v5: aadi could barely hear the music; ~12 dB under the voice
ap.add_argument('--tmp', default=None); ap.add_argument('--part', default=None); ap.add_argument('--nodraw', action='store_true')   # --part i/n draws every n-th frame into TMP/out (run n in parallel); --nodraw only mixes + encodes
A = ap.parse_args()
HERE = os.path.dirname(os.path.abspath(__file__)); BOLD = os.path.join(HERE, '..', 'v2', 'assets', 'Poppins-Bold.ttf')
M = {'labels': [], 'sfx': [], 'dips': [], 'haze': [], 'storm': []}
for p in sorted(glob.glob(os.path.join(A.frames, 'anim_meta_*.json'))):
    m = json.load(open(p)); M['fps'] = m['fps']; M['n'] = m['n']; M['labels'] += m['labels']; M['sfx'] = m['sfx']; M['dips'] = m.get('dips', []); M['haze'] += m.get('haze', []); M['storm'] += m.get('storm', [])
FPS = M['fps']; N = M['n']
RED_WORDS = {'burn', 'hottest', 'bakes', 'stove', 'fries', 'stabs', 'jam', 'burst'}
W_ = json.load(open(A.words))['words']
chunks, cur = [], []
for w in W_:
    cur.append(w)
    if w['word'][-1] in ',.!?\u2026' or len(cur) >= 3: chunks.append(cur); cur = []
if cur: chunks.append(cur)
CAP = [(c[0]['start'], (chunks[i + 1][0]['start']) if i + 1 < len(chunks) else N / FPS, c) for i, c in enumerate(chunks)]
LAB = {}
HAZE = {}
for f, x, y, r, st in M['haze']:
    if (x, y, r, st) not in HAZE.setdefault(f, []): HAZE[f].append((x, y, r, st))   # v5: extra workers overlap frames, so meta can repeat
STORM = {r[0]: r[1:] for r in M['storm']}
for f, kind, txt, xy in M['labels']:
    if not any(k_ == kind and t_ == txt for k_, t_, _ in LAB.setdefault(f, [])): LAB[f].append((kind, txt, xy))
if A.part or A.nodraw: tmp = A.tmp; fo = os.path.join(tmp, 'out'); os.makedirs(fo, exist_ok=True)
else: tmp = tempfile.mkdtemp(dir=A.tmp); fo = os.path.join(tmp, 'out'); os.makedirs(fo)
PI_, PN_ = (int(v) for v in A.part.split('/')) if A.part else (0, 1)
fc = ImageFont.truetype(BOLD, 80); fcp = ImageFont.truetype(BOLD, 88); fl = ImageFont.truetype(BOLD, 60); fp = ImageFont.truetype(BOLD, 46); fbig = ImageFont.truetype(BOLD, 110); fs = ImageFont.truetype(BOLD, 34)
def shadow(im, fn, blur=6, off=(0, 6), alpha=130):
    sh = Image.new('L', im.size, 0); fn(ImageDraw.Draw(sh), True); sh = sh.filter(ImageFilter.GaussianBlur(blur))
    im.paste(Image.new('RGB', im.size, (0, 0, 0)), off, sh.point(lambda v: v * alpha // 255)); fn(ImageDraw.Draw(im), False)
def word_at(t):
    cur = None
    for i, w in enumerate(W_):
        if w['start'] - 0.02 <= t: cur = i
        else: break
    if cur is None: return None
    w = W_[cur]; nxt = W_[cur + 1]['start'] if cur + 1 < len(W_) else w.get('end', w['start'] + 0.4) + 0.6
    return w if t < min(nxt, w.get('end', w['start'] + 0.4) + 0.6) else None
def arrows(d, x, y, mk, out=False, r=150):
    for k in range(4):
        a = math.pi / 4 + k * math.pi / 2; ca, sa = math.cos(a), math.sin(a)
        tip = (x + ca * (r * (1.45 if out else 0.55)), y + sa * (r * (1.45 if out else 0.55))); tail = (x + ca * r * (0.9 if out else 1.25), y + sa * r * (0.9 if out else 1.25))
        dx, dy = tip[0] - tail[0], tip[1] - tail[1]; L = math.hypot(dx, dy); ux, uy = dx / L, dy / L; px, py = -uy, ux
        head = [(tip[0], tip[1]), (tip[0] - ux * 40 + px * 30, tip[1] - uy * 40 + py * 30), (tip[0] - ux * 40 - px * 30, tip[1] - uy * 40 - py * 30)]
        d.line([tail, (tip[0] - ux * 30, tip[1] - uy * 30)], fill=255 if mk else (232, 44, 36), width=22)
        d.polygon(head, fill=255 if mk else (232, 44, 36))
import numpy as np
# v5 note 3 (aadi: "make a hand to point it ... only where necessary"): a white cartoon glove that pokes at the body part, drawn once
# with its fingertip at the centre of a square sprite, so any rotation keeps the tip on the target
def _hand_base(S=4):
    L = 200 * S; im = Image.new('RGBA', (2 * L, 2 * L), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    ox, oy = L - 340 * S, L - 117 * S           # canvas units: fingertip at (340, 117)
    R = lambda x0, y0, x1, y1: [ox + x0 * S, oy + y0 * S, ox + x1 * S, oy + y1 * S]
    parts = [('r', R(8, 80, 64, 188), 20), ('e', R(42, 52, 218, 218), 0), ('r', R(165, 95, 340, 141), 23), ('e', R(112, 36, 222, 96), 0),
             ('e', R(176, 126, 244, 170), 0), ('e', R(170, 156, 236, 198), 0), ('e', R(160, 186, 224, 222), 0)]
    def shp(kind, b, r, g, fill):
        bb = [b[0] - g, b[1] - g, b[2] + g, b[3] + g]
        if kind == 'r': d.rounded_rectangle(bb, radius=r + g, fill=fill)
        else: d.ellipse(bb, fill=fill)
    for k_, b, r in parts: shp(k_, b, r, 7 * S, (18, 14, 12, 255))
    for k_, b, r in parts[:3]: shp(k_, b, r, 0, (255, 255, 255, 255))
    for k_, b, r in parts[3:]: shp(k_, b, r, 0, (255, 255, 255, 255)); d.arc([b[0], b[1], b[2], b[3]], 200, 340, fill=(18, 14, 12, 255), width=5 * S)
    d.line([(ox + 30 * S, oy + 92 * S), (ox + 30 * S, oy + 172 * S)], fill=(200, 200, 205, 255), width=5 * S)       # cuff seam
    return im.resize((2 * L // S, 2 * L // S), Image.LANCZOS)
HAND = _hand_base(); _HC = {}
def hand_at(im, tx, ty, t, t0):
    """glove fingertip just short of (tx, ty), coming in from the open side of the frame with a little poke"""
    W_, H_ = im.size; sx = -1 if tx > W_ * 0.5 else 1; sy = 1 if ty < H_ * 0.45 else -1
    dx, dy = -sx * 0.78, -sy * 0.62; n = math.hypot(dx, dy); dx, dy = dx / n, dy / n
    gap = 14 + 22 * (0.5 + 0.5 * math.cos((t - t0) * 2 * math.pi * 1.6)); pop = min(1.0, (t - t0) / 0.18)
    ang = round(math.degrees(math.atan2(-dy, dx)) / 2) * 2
    if ang not in _HC: _HC[ang] = HAND.rotate(ang, resample=Image.BICUBIC)
    sp = _HC[ang]
    if pop < 1: sp = sp.resize((max(2, int(sp.width * pop)), max(2, int(sp.height * pop))), Image.LANCZOS)
    px, py = tx - dx * gap, ty - dy * gap
    sh = Image.new('RGBA', sp.size, (0, 0, 0, 0)); sh.putalpha(sp.split()[3].point(lambda v: v * 90 // 255))
    im.paste(sh, (int(px - sp.width / 2 + 8), int(py - sp.height / 2 + 10)), sh); im.paste(sp, (int(px - sp.width / 2), int(py - sp.height / 2)), sp)
# v4 heat haze (aadi: "the heat animation. I want some good quality"): real refraction shimmer, the picture itself wobbles in rising
# waves over the hot sand / hot body (a moving displacement field, strongest low and fading upward), plus a faint warm bloom
def haze(im, zones, t):
    a = np.asarray(im).astype(np.float32); H_, W_ = a.shape[:2]; out = a.copy()
    for x, y, r, st in zones:
        if st <= 0.01: continue
        cx, cy, R = x * W_, y * H_, min(0.42 * W_, max(60.0, r * W_ * 1.3))
        x0, x1 = int(max(0, cx - R)), int(min(W_, cx + R)); y0, y1 = int(max(0, cy - 1.6 * R)), int(min(H_, cy + 0.5 * R))
        if x1 - x0 < 4 or y1 - y0 < 4: continue
        yy, xx = np.mgrid[y0:y1, x0:x1].astype(np.float32)
        d = np.sqrt(((xx - cx) / R) ** 2 + ((yy - cy) / (1.1 * R)) ** 2); m = np.clip(1 - d, 0, 1) ** 1.5 * st
        up = (cy - yy) / R                                         # waves rise: phase moves upward with time
        dx = (3.2 * np.sin(yy * 0.085 - t * 11.0 + np.sin(xx * 0.021) * 2.0) + 1.6 * np.sin(yy * 0.19 - t * 17.0 + xx * 0.013)) * m
        dy = 1.4 * np.sin(xx * 0.06 + t * 7.0 + up * 3.0) * m
        sx = np.clip(xx + dx, 0, W_ - 1.001); sy = np.clip(yy + dy, 0, H_ - 1.001)
        ix, iy = sx.astype(np.int32), sy.astype(np.int32); fx, fy = (sx - ix)[..., None], (sy - iy)[..., None]
        p00, p01, p10, p11 = a[iy, ix], a[iy, ix + 1], a[iy + 1, ix], a[iy + 1, ix + 1]
        smp = (p00 * (1 - fx) + p01 * fx) * (1 - fy) + (p10 * (1 - fx) + p11 * fx) * fy
        glow = np.array([255.0, 150.0, 70.0]) * (0.10 * m[..., None])
        out[y0:y1, x0:x1] = np.clip(smp * (1 - 0.06 * m[..., None]) + glow, 0, 255)
    return Image.fromarray(out.astype(np.uint8))
# v4 sandstorm air (aadi: "Make it like a real world animation"): dust in the air between camera and camel, thick drifting veils
# moving with the wind, a warm brown grade that flattens contrast, and fast grit streaks, all scaled by the storm amount from the render
_rng = np.random.default_rng(7)
_n = Image.fromarray((_rng.random((240, 135)) * 255).astype(np.uint8)).resize((2160, 3840), Image.BICUBIC).filter(ImageFilter.GaussianBlur(28))
DUST = np.asarray(_n).astype(np.float32) / 255.0; DUST = (DUST - DUST.min()) / (DUST.max() - DUST.min() + 1e-6)
_g = np.zeros((1920, 1080), np.float32)
for _k in range(900):
    gx, gy, gl = _rng.integers(0, 1080), _rng.integers(0, 1920), _rng.integers(25, 90); _g[gy, max(0, gx - gl):gx] = _rng.uniform(0.35, 1.0)
GRIT = np.asarray(Image.fromarray((_g * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.2))).astype(np.float32) / 255.0
def storm(im, amt, wdx, wdy, t):
    if amt <= 0.01: return im
    a = np.asarray(im).astype(np.float32); H_, W_ = a.shape[:2]
    L = len(DUST); ox = int((-t * 260 * (1 if wdx >= 0 else -1)) % (DUST.shape[1] - W_)); oy = int((t * 40) % (DUST.shape[0] - H_))
    v = DUST[oy:oy + H_, ox:ox + W_][..., None]
    dust = np.array([214.0, 160.0, 102.0])
    mean = a.mean(axis=(0, 1), keepdims=True); a = mean + (a - mean) * (1 - 0.14 * amt)          # contrast drops in the dusty air
    a = a * (1 - 0.24 * amt * (0.4 + 0.6 * v)) + dust * (0.24 * amt * (0.4 + 0.6 * v))
    gox = int((-t * 2400) % W_); g = np.roll(np.roll(GRIT, gox, axis=1), int(t * 300) % H_, axis=0)[..., None]
    a = a * (1 - 0.45 * amt * g) + np.array([236.0, 196.0, 140.0]) * (0.45 * amt * g)
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
src = sorted(glob.glob(os.path.join(A.frames, 'f_*.png'))); have = {int(os.path.basename(p)[2:6]): p for p in src}
last = None
for f in range(1, N + 1):
    if f in have: last = have[f]
    if last is None or A.nodraw or f % PN_ != PI_ % PN_: continue   # i/n with i=n means remainder 0
    if os.environ.get('POST_SUB'):
        _sk, _sm = (int(v) for v in os.environ['POST_SUB'].split('/'))
        if (f // PN_) % _sm != _sk: continue
    if os.environ.get('POST_FRAMES') and not any(int(a) <= f <= int(b) for a, b in (r.split('-') for r in os.environ['POST_FRAMES'].split(','))): continue
    t = (f - 1) / FPS
    im = Image.open(last).convert('RGB')
    if im.size != (1080, 1920): im = im.resize((1080, 1920), Image.LANCZOS)
    W, H = im.size
    if f in HAZE: im = haze(im, HAZE[f], t)
    if f in STORM: im = storm(im, *STORM[f], t)
    for kind, txt, xy in LAB.get(f, []):
        if kind == 'lead' and xy:
            ax, ay = min(max(xy[0] * W, 120), W - 120), min(max(xy[1] * H, 300), H * 0.9); ty = max(170, ay - 260)
            def fn(dd, mk, ax=ax, ay=ay, ty=ty, txt=txt):
                dd.line([(ax, ty + 40), (ax, ay)], fill=255 if mk else (255, 255, 255), width=6); dd.ellipse([ax - 9, ay - 9, ax + 9, ay + 9], fill=255 if mk else (255, 255, 255))
                tw = dd.textlength(txt, font=fl); x = min(max(ax, tw / 2 + 40), W - tw / 2 - 40)
                dd.text((x, ty), txt, font=fl, fill=255 if mk else (232, 44, 36), stroke_width=8, stroke_fill=255 if mk else (255, 255, 255), anchor='mm')
            shadow(im, fn)
        elif kind == 'pill':
            def fn(dd, mk, txt=txt):
                tw = dd.textlength(txt, font=fp); x0, x1, y0, y1 = W / 2 - tw / 2 - 44, W / 2 + tw / 2 + 44, 210, 290
                dd.rounded_rectangle([x0, y0, x1, y1], radius=40, fill=255 if mk else (18, 16, 14), outline=255 if mk else (255, 214, 0), width=6)
                dd.text((W / 2, (y0 + y1) / 2), txt, font=fp, fill=255 if mk else (255, 255, 255), anchor='mm')
            shadow(im, fn)
        elif kind == 'count' and xy:
            x, y = min(max(xy[0] * W, 260), W - 260), min(max(xy[1] * H, 220), H * 0.55)
            shadow(im, lambda dd, mk, x=x, y=y, txt=txt: dd.text((x, y), txt, font=fbig, fill=255 if mk else (255, 255, 255), stroke_width=9, stroke_fill=255 if mk else (15, 10, 8), anchor='mm'))
        elif kind == 'strike' and xy:
            x, y = min(max(xy[0] * W, 200), W - 200), min(max(xy[1] * H, 220), H * 0.6)
            def fn(dd, mk, x=x, y=y, txt=txt):
                dd.text((x, y), txt, font=fl, fill=255 if mk else (79, 178, 255), stroke_width=7, stroke_fill=255 if mk else (15, 10, 8), anchor='mm')
                tw = dd.textlength(txt, font=fl); dd.line([(x - tw / 2 - 20, y + 10), (x + tw / 2 + 20, y - 10)], fill=255 if mk else (232, 44, 36), width=14)
            shadow(im, fn)
        elif kind == 'hand' and xy:
            hand_at(im, min(max(xy[0] * W, 60), W - 60), min(max(xy[1] * H, 120), H * 0.9), t, float(txt))
        elif kind in ('arrows_in', 'arrows_out') and xy:
            x, y = xy[0] * W, xy[1] * H
            shadow(im, lambda dd, mk, x=x, y=y, o=(kind == 'arrows_out'): arrows(dd, x, y, mk, o))
        elif kind == 'thermo':
            v = {'34': 0.35, '41': 0.95, 'dump': 0.35}[txt]
            if txt == '41': v = 0.35 + 0.6 * min(1, (t - 50.36) / 1.0)
            if txt == 'dump': v = 0.95 - 0.6 * min(1, (t - 52.12) / 1.0)
            if txt == '34': v = 0.35
            deg = 34 + (v - 0.35) / 0.6 * 7
            def fn(dd, mk, v=v, deg=deg):
                x, y0, y1 = 120, 170, 470
                dd.rounded_rectangle([x - 26, y0, x + 26, y1], radius=26, fill=255 if mk else (245, 245, 245), outline=255 if mk else (20, 20, 20), width=6)
                dd.ellipse([x - 48, y1 - 30, x + 48, y1 + 66], fill=255 if mk else (232, 44, 36), outline=255 if mk else (20, 20, 20), width=6)
                c = (79, 178, 255) if v < 0.5 else (255, 140, 40) if v < 0.8 else (232, 44, 36)
                dd.rectangle([x - 14, y1 - (y1 - y0 - 24) * v, x + 14, y1], fill=255 if mk else c)
                dd.text((x + 70, y0 + 40), '%d°C' % round(deg), font=fl, fill=255 if mk else (255, 255, 255), stroke_width=7, stroke_fill=255 if mk else (15, 10, 8), anchor='lm')
                dd.text((x, y1 + 96), 'BODY HEAT', font=fs, fill=255 if mk else (255, 255, 255), stroke_width=5, stroke_fill=255 if mk else (15, 10, 8), anchor='mm')
            shadow(im, fn)
    for c0, c1, ws in CAP:
        if c0 - 0.03 <= t < c1:
            pop = t - c0 < 1.0 / FPS
            font = fcp if pop else fc
            parts = [((w['word'].lower().strip(',.!?\u2026') + ' '), w['word'].lower().strip(',.!?\u2026') in RED_WORDS) for w in ws]
            d = ImageDraw.Draw(im); tot = sum(d.textlength(s_, font=font) for s_, r in parts) - d.textlength(' ', font=font); x0 = W / 2 - tot / 2; y = H * 0.72
            def cap(dd, mk, parts=parts, x0=x0, y=y, font=font):
                x = x0
                for s_, r in parts:
                    dd.text((x, y), s_, font=font, fill=255 if mk else ((232, 44, 36) if r else (255, 255, 255)), stroke_width=5, stroke_fill=255 if mk else (20, 14, 10), anchor='lm'); x += dd.textlength(s_, font=font)
            shadow(im, cap, 7, (0, 6), 140); break
    for b in M['dips']:                                   # planned dip to black where the camera dives into the mouth / vein
        if abs(t - b) < 0.2:
            im = Image.blend(Image.new('RGB', im.size, (0, 0, 0)), im, abs(t - b) / 0.2)
    im.save(os.path.join(fo, 'f_%04d.png' % f))
    if f % 300 == 0: print('POST', f, flush=True)
DUR = N / FPS
if A.part: print('PART DONE', A.part); sys.exit(0)
# ---- audio
V4SFX = os.path.join(HERE, 'sfx')
def P(s):
    if not s: return None
    k, n = s.split(':', 1)
    if k == 'v4': return os.path.join(V4SFX, n + '.mp3')
    if k == 'v5': return os.path.join(HERE, 'sfx5', n + '.mp3')   # v5 premium ElevenLabs takes
    return os.path.join(A.sfx if k == 'sfx' else A.lib, n)
def pick(s, fb):
    for c in (P(s), P(fb)):
        if c and os.path.exists(c): return c
    return None
cues = [(e[0], pick(e[1], e[3] if len(e) > 3 else None), e[2]) for e in M['sfx']]
missing = [e[1] for e, c in zip(M['sfx'], cues) if c[1] is None]
if missing: print('SFX MISSING (no take, no fallback):', sorted(set(missing)))
cues = [c for c in cues if c[1]]
files = sorted(set(p for t, p, db in cues))
inp = ['-t', str(DUR), '-i', A.vo, '-stream_loop', '-1', '-t', str(DUR), '-i', os.path.join(A.sfx, '01_desert_wind.mp3')]
flt = ['[1:a]aresample=48000,aformat=channel_layouts=stereo,volume=0dB[vo]', '[2:a]aresample=48000,aformat=channel_layouts=stereo,volume=-27dB[wind]']; mix = ['[vo]', '[wind]']
for i, p in enumerate(files):
    inp += ['-i', p]; uses = [c for c in cues if c[1] == p]
    flt.append('[%d:a]aresample=48000,aformat=channel_layouts=stereo,asplit=%d%s' % (3 + i, len(uses), ''.join('[f%d_%d]' % (i, j) for j in range(len(uses)))) if len(uses) > 1 else '[%d:a]aresample=48000,aformat=channel_layouts=stereo,anull[f%d_0]' % (3 + i, i))
    for j, (t, _, db) in enumerate(uses):
        flt.append('[f%d_%d]volume=%ddB,adelay=%d:all=1[c%d_%d]' % (i, j, db, int(t * 1000), i, j)); mix.append('[c%d_%d]' % (i, j))
k = 3 + len(files)
if A.music:
    inp += ['-stream_loop', '-1', '-t', str(DUR), '-i', A.music]; flt.append('[%d:a]aresample=48000,aformat=channel_layouts=stereo,volume=-8dB[mu]' % k); mix.append('[mu]')
sfx_l = [m_ for m_ in mix[2:] if m_ != '[mu]']; mus_l = ['[wind]'] + (['[mu]'] if A.music else [])
busdefs = {'mus': '%samix=inputs=%d:normalize=0:duration=first[mus]' % (''.join(mus_l), len(mus_l)) if len(mus_l) > 1 else '[wind]anull[mus]',
           'sfx': '%samix=inputs=%d:normalize=0:duration=first,alimiter=limit=0.2:attack=2:release=60:level=0[sfx]' % (''.join(sfx_l), len(sfx_l))}
import re as _re, numpy as np, wave
flt_shift = [_re.sub(r'\[(\d+):a\]', lambda mm: '[%d:a]' % (int(mm.group(1)) - 1), x) for x in flt]
def stem(nm):
    p = os.path.join(tmp, nm + '.wav'); fc_ = flt_shift[0] if nm == 'vo' else ';'.join(flt_shift[1:] + [busdefs['mus'], busdefs['sfx']] + ['[%s]anullsink' % o for o in ('mus', 'sfx') if o != nm])
    subprocess.run(['ffmpeg', '-y', '-v', 'error'] + inp + ['-filter_complex', fc_, '-map', '[%s]' % nm, '-ac', '1', '-ar', '16000', p], check=True)
    w = wave.open(p); x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768; hop = 800; n = len(x) // hop
    return (x[:n * hop].reshape(n, hop) ** 2).mean(1)
V, Mu, Sf = stem('vo'), stem('mus'), stem('sfx'); n = min(len(V), len(Mu), len(Sf)); V, Mu, Sf = V[:n], Mu[:n], Sf[:n]
db = lambda p: 10 * np.log10(p + 1e-12); sp = db(V) > np.percentile(db(V), 40)
def gaps(gm, gs):
    bed = Mu * 10 ** (gm / 10) + Sf * 10 ** (gs / 10)
    return float(np.median(db(V)[sp]) - np.median(db(bed)[sp])), float(np.percentile(db(V)[sp], 95) - np.percentile(db(bed)[sp], 95))
best = None
for gm in np.arange(-20, 15.1, 0.5):
    for gs in np.arange(0, -20.1, -1):
        g50_, g95_ = gaps(gm, gs)
        if g95_ >= A.target_gap - 2.0:
            sc_ = abs(g50_ - A.target_gap)
            if best is None or sc_ < best[0] - 1e-6: best = (sc_, gm, gs, g50_, g95_)
            break
_, GM, GS, G50, G95 = best
print('BED GAP before %.1f %.1f -> music bus %+.1f dB, sfx bus %+.1f dB -> p50 %.1f p95 %.1f' % (*gaps(0, 0), GM, GS, G50, G95))
flt += [busdefs['mus'], busdefs['sfx'], '[mus]volume=%.1fdB[musg]' % GM, '[sfx]volume=%.1fdB[sfxg]' % GS,
        '[vo][musg][sfxg]amix=inputs=3:normalize=0:duration=first,loudnorm=I=-16:TP=-1.5:LRA=7[a]']
vin = ['-framerate', str(FPS), '-i', os.path.join(fo, 'f_%04d.png')]
cmd = ['ffmpeg', '-y', '-v', 'error'] + vin + inp + ['-filter_complex', ';'.join(flt), '-map', '0:v', '-map', '[a]',
       '-c:v', 'libx264', '-crf', '19', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', '-shortest', A.out]
subprocess.run(cmd, check=True)
if not A.nodraw: shutil.rmtree(tmp)
print('ANIM OUT', A.out, round(DUR, 2), 's')
