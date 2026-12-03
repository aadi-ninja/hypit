# Archer fish film post pass (cloud or laptop, no 3D; adapted from mountain-goats/final/post.py): captions (1-3 words, spoken
# word in yellow), labels and arrows on the build's per-frame anchors, then VO + ducked music + SFX mix and mux.
#   python post.py <dir with film_<fps>fps.mp4, anchors.json, sfx_events.json> <out.mp4> [--fps 30]
# anchors.json: {"<frame>": {name: [x, y]}} (or a list indexed by frame-1), 1080x1920 px.
# sfx_events.json: [{"frame": f, "type": "hoof_land"|"jump"|"run"|"leopard_burst"|"snarl"|"lash"|"pebble"|"glide"|"bleat"|...}]
import json, sys, os, subprocess, math, argparse
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.normpath(os.path.join(HERE, '..', '..', '..'))
ap = argparse.ArgumentParser(); ap.add_argument('src'); ap.add_argument('out'); ap.add_argument('--fps', type=int, default=30)
ap.add_argument('--vo', default='/mnt/project-files/archer-fish/vo/archer_vo_locked.wav'); ap.add_argument('--words', default='/mnt/project-files/archer-fish/vo/words_locked.json'); ap.add_argument('--preview', help='comma frames: write PNGs only')
a = ap.parse_args(); FPS = a.fps
SRC = next(p for p in (os.path.join(a.src, 'film_v3_%dfps.mp4' % FPS), os.path.join(a.src, 'film_v2_%dfps.mp4' % FPS), os.path.join(a.src, 'film_%dfps.mp4' % FPS)) if os.path.exists(p))
TMP = os.path.join(os.path.dirname(os.path.abspath(a.out)), '_post'); os.makedirs(TMP, exist_ok=True)
W, H = 1080, 1920; CAP_Y = int(H * 0.68); BAND_TOP = CAP_Y - 100   # v7: Bru3D caption height (text centre at 68% from the top); BAND_TOP = CAP_Y - 100
FB = next(p for p in ('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', r'C:\Windows\Fonts\arialbd.ttf') if os.path.exists(p))
cap_f = ImageFont.truetype(FB, 92); lab_f = ImageFont.truetype(FB, 52); small_f = ImageFont.truetype(FB, 38)
INK = (29, 34, 38); YEL = (254, 212, 58); WHITE = (255, 255, 255); RED = (235, 80, 60)
words = json.load(open(a.words))
META = json.load(open(os.path.join(a.src, 'film_meta.json')))
MFPS = META.get('fps', FPS)                                          # v9: the 60 fps film is rendered from the 30 fps build (time remap)
BEATS = [((sh['f0'] - 1) / MFPS, sh['n']) for sh in META['shots']]   # one beat per shot of build_film.py
SPEC = {2: dict(label='ARCHER FISH', anchor='fish_eye'), 7: dict(label='DRAGONFLY', anchor='fly_head'),
        8: dict(label='NEAR 360\u00b0 VISION', anchor='fly_head'), 10: dict(label='BACKWARDS!', anchor='fly_head'),
        19: dict(label='MOUTH TIP', anchor='fish_mouth'), 
        22: dict(level=True), 23: dict(targets=['fly_head']), 24: dict(label='SNAP!', anchor='fish_eye'), 26: dict(label='WATER JET', anchor='jet_tip'),
        27: dict(label='ONE HEAVY BLOB', anchor='jet_tip'), 29: dict(tag='0.1 SECOND', anchor='fish_eye')}
def beat_at(t): return [b for b in BEATS if b[0] <= t + 1e-6][-1]
# ---- caption chunks: small words attach to the next word, 1-3 words
SMALL = {'a', 'an', 'the', 'to', 'of', 'and', 'in', 'on', 'her', 'she', 'it', 'is', 'up', 'so', 'but', 'for', 'with', 'by', 'at', 'from', 'no', 'that', 'than',
         'too', 'its', "that's", "she's", "it's", "can't", "won't", 'one', 'each', 'has', 'can', 'will', 'as', 'when', 'even', 'any', 'two'}
CH = []; cur = []
for w in words:
    cur.append(w); bare = w['w'].strip('.,!?"').lower(); endp = w['w'][-1] in '.,!?"'
    if bare in SMALL and len(cur) < 2 and not endp: continue      # v7 (Bru3D): one word at a time; a small word rides with the next
    CH.append(cur); cur = []
if cur: CH.append(cur)
def chunk_at(t):
    for i, c in enumerate(CH):
        nxt = CH[i + 1][0]['s'] if i + 1 < len(CH) else 1e9
        if c[0]['s'] <= t < min(nxt, c[-1]['e'] + 0.4): return c
    return None
# ---- anchors
ALIAS = {}
def norm_anchors(raw):
    out = {}
    for k, v in (raw or {}).items():
        if not isinstance(v, (list, tuple)): continue
        pts = v if (v and isinstance(v[0], (list, tuple))) else ([v] if v else [])
        pts = [(float(p[0]), float(p[1])) for p in pts]
        if not pts: continue
        out[ALIAS.get(k, k)] = pts[0]
        for i, p in enumerate(pts): out['%s_%d' % (ALIAS.get(k, k), i + 1)] = p
    if 'dewclaws_1' in out: out['dewclaw_1'] = out['dewclaws_1']
    if 'dewclaws_2' in out: out['dewclaw_2'] = out['dewclaws_2']
    ms = [out[k] for k in ('meadow_n', 'meadow_s', 'meadow_w', 'meadow_e') if k in out]
    if ms and 'meadow' not in out: out['meadow'] = (sum(p[0] for p in ms) / len(ms), sum(p[1] for p in ms) / len(ms))
    return out
AN = json.load(open(next(p for p in (os.path.join(a.src, 'anchors_%d.json' % FPS), os.path.join(a.src, 'anchors.json')) if FPS != 30 and os.path.exists(p) or p.endswith('anchors.json'))))
if isinstance(AN, dict) and 'frames' in AN: AN = AN['frames']
AFPS = MFPS if not os.path.exists(os.path.join(a.src, 'anchors_%d.json' % FPS)) else FPS
def _an(g):
    return AN.get(str(g)) if isinstance(AN, dict) else (AN[g - 1] if 0 < g <= len(AN) else None)
def anchors(f):
    if AFPS == FPS: v = _an(f)
    else:                                                             # 60 fps output, 30 fps anchors: blend the two nearest build frames
        g = (f - 1) * AFPS / FPS + 1; g0 = int(g); w = g - g0; A0, A1 = _an(g0) or {}, _an(g0 + 1) or {}
        v = {k: [A0[k][0] * (1 - w) + A1[k][0] * w, A0[k][1] * (1 - w) + A1[k][1] * w] if (k in A1 and w > 0) else A0[k] for k in A0}
    return {k: p for k, p in norm_anchors(v).items() if (-50 <= p[0] <= W + 50 and -50 <= p[1] <= H + 50)}
def text(d, xy, s, f, fill, stroke, sw, anchor='mm'): d.text(xy, s, font=f, fill=fill, stroke_width=sw, stroke_fill=stroke, anchor=anchor)
def arrow(d, p, q, col=WHITE, k=1.0):
    q = (p[0] + (q[0] - p[0]) * k, p[1] + (q[1] - p[1]) * k)
    for wd, c in ((20, INK), (11, col)): d.line([p, q], fill=c, width=wd)
    ang = math.atan2(q[1] - p[1], q[0] - p[0])
    for L, sp, c in ((50, 0.5, INK), (38, 0.42, col)):
        d.polygon([q, (q[0] - L * math.cos(ang - sp), q[1] - L * math.sin(ang - sp)), (q[0] - L * math.cos(ang + sp), q[1] - L * math.sin(ang + sp))], fill=c)
def arrow_to(d, t, i, k):
    ax, ay = t; ang = -2.2 + 0.9 * i if ax > W / 2 else -0.9 - 0.9 * i
    s = (min(W - 40, max(40, ax + 320 * math.cos(ang))), min(BAND_TOP - 40, max(120, ay + 320 * math.sin(ang))))
    u = math.hypot(ax - s[0], ay - s[1]) or 1; arrow(d, s, (ax - 8 * (ax - s[0]) / u, ay - 8 * (ay - s[1]) / u), k=k)
def dashed(d, p, q, col, wd, dash=24):
    L = math.hypot(q[0] - p[0], q[1] - p[1]); n = max(1, int(L / dash))
    for i in range(0, n, 2):
        d.line([(p[0] + (q[0] - p[0]) * i / n, p[1] + (q[1] - p[1]) * i / n), (p[0] + (q[0] - p[0]) * min(n, i + 1) / n, p[1] + (q[1] - p[1]) * min(n, i + 1) / n)], fill=col, width=wd)
def ease(x): x = max(0.0, min(1.0, x)); return x * x * (3 - 2 * x)
def pop(x):                                                     # 0 -> overshoot 1.12 -> 1
    if x <= 0: return 0.0
    if x < 0.6: return 1.12 * ease(x / 0.6)
    return 1.12 - 0.12 * ease((x - 0.6) / 0.4)
DRAWN = set(); LAST = {}
def need(sp): return sp.get('arrows', []) + ([sp['anchor']] if 'anchor' in sp else []) + (['surface'] if sp.get('level') else []) + (['foothold_1'] if sp.get('rings') else []) + (['meadow'] if sp.get('sneak') else []) + (sp.get('targets') or []) + (['lip_front', 'lip_back'] if sp.get('width') else [])
def graphics(im, f):
    t = (f - 1) / FPS; bt, bn = beat_at(t); sp = SPEC.get(bn); A = anchors(f)
    if not sp: return im
    if all(k in A for k in need(sp)): DRAWN.add(bn)
    age = t - bt; k = ease(age / 0.25)
    ov = Image.new('RGBA', (W, H), (0, 0, 0, 0)); do = ImageDraw.Draw(ov)
    if sp.get('cone') and ('eye' in A or 'head' in A):
        hx, hy = A.get('eye', A.get('head')); sx, sy = A.get('snout', (hx + 100, hy)); back = math.degrees(math.atan2(hy - sy, hx - sx)); r = 420 * k
        do.pieslice([hx - r, hy - r, hx + r, hy + r], back + 20, back + 340, fill=(254, 212, 58, 70), outline=(254, 212, 58, 200), width=5)
    im = Image.alpha_composite(im, ov); d = ImageDraw.Draw(im)
    for i, nm in enumerate(sp.get('targets') or []):           # target-lock reticle on the prey (the predators' view)
        if nm in A and age > 0.25 * i:
            cx, cy = A[nm]; sl = 1 - ease((age - 0.5) / 0.9); cx += 150 * sl; cy -= 130 * sl   # v6: starts off the fly and slides on: the aim shifts
            kk = ease((age - 0.25 * i) / 0.35); r = 150 - 70 * kk; spin = age * 90
            for wd, c in ((12, INK), (6, RED)):
                d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=c, width=wd)
                for j in range(4):
                    g = math.radians(spin + 90 * j); d.line([(cx + (r - 26) * math.cos(g), cy + (r - 26) * math.sin(g)), (cx + (r + 26) * math.cos(g), cy + (r + 26) * math.sin(g))], fill=c, width=wd)
            if kk >= 1 and sl < 0.02 and int(age * 6) % 2 == 0: text(d, (cx, cy - r - 40), 'TARGET LOCKED', small_f, RED, INK, 6)
    if sp.get('width') and 'lip_front' in A and 'lip_back' in A:
        (fx, fy), (bx, by) = A['lip_front'], A['lip_back']; kk = ease(age / 0.4); mx, my = (fx + bx) / 2, (fy + by) / 2
        p, q = (mx + (fx - mx) * kk, my + (fy - my) * kk), (mx + (bx - mx) * kk, my + (by - my) * kk)
        if kk > 0.05:
            for wd, c in ((14, INK), (7, YEL)): d.line([p, q], fill=c, width=wd)
            for e in (p, q): d.ellipse([e[0] - 12, e[1] - 12, e[0] + 12, e[1] + 12], fill=YEL, outline=INK, width=5)
        if age > 0.45: text(d, (mx, min(fy, by) - 70), 'ONLY THIS WIDE', lab_f, YEL, INK, 7)
    if sp.get('sneak') and 'meadow' in A:
        mx, my = A['meadow']
        for i in range(4):
            g = i * math.pi / 2 + 0.6; s = (min(W - 40, max(40, mx + 330 * math.cos(g))), min(BAND_TOP - 40, max(120, my + 250 * math.sin(g))))
            arrow(d, s, (mx + 60 * math.cos(g), my + 50 * math.sin(g)), col=RED, k=ease((age - 0.3 * i) / 0.4) or 0.001)
    for i, nm in enumerate(sp.get('arrows', [])):
        if nm in A and age > 0.35 * i and A[nm][1] < 0.72 * H: arrow_to(d, A[nm], i, ease((age - 0.35 * i) / 0.3) or 0.001)   # never on the caption band
    if sp.get('scale') and 'cliff_top' in A and 'cliff_bottom' in A:
        (tx, ty), (bx, by) = A['cliff_top'], A['cliff_bottom']; ty = max(110, ty); by = min(BAND_TOP - 30, by); x0 = min(W - 150, max(tx, bx) + 40); w = 110; yb = by; yt = by + (ty - by) * ease(age / 1.2)
        for p, q in (((x0, yt), (x0, yb)), ((x0 + w, yt), (x0 + w, yb)), ((x0, yt), (x0 + w, yt)), ((x0, yb), (x0 + w, yb))):
            dashed(d, p, q, INK, 9); dashed(d, p, q, WHITE, 5)
        for i in range(5, 50, 5):
            y = by + (ty - by) * i / 50
            if y >= yt: d.line([(x0 + 10, y), (x0 + w - 10, y)], fill=WHITE, width=3)
        if age > 1.2: text(d, (x0 + w / 2, ty - 50), '50 STOREYS', small_f, WHITE, INK, 6)
    if sp.get('tag') and sp['anchor'] in A and age > 0.6:
        tx, ty = A[sp['anchor']]; text(d, (min(W - 170, max(170, tx)), max(110, ty - 230)), sp['tag'], lab_f, WHITE, INK, 7)   # v5: above the head, off the eye
    if sp.get('level') and 'surface' in A:                       # the water surface where light bends
        ex, ey = A['surface']; e = 420 * k; dashed(d, (ex - e, ey), (ex + e, ey), INK, 10); dashed(d, (ex - e, ey), (ex + e, ey), YEL, 6)
    if sp.get('rings'):
        for i, (nm, v) in enumerate(sorted((n, v) for n, v in A.items() if n.startswith('foothold'))):
            kk = ease((age - 0.25 * i) / 0.25)
            if kk > 0 and v[1] + 30 < 0.72 * H:
                rx, ry = 34 * kk, 20 * kk; d.ellipse([v[0] - rx, v[1] - ry, v[0] + rx, v[1] + ry], outline=INK, width=9); d.ellipse([v[0] - rx, v[1] - ry, v[0] + rx, v[1] + ry], outline=YEL, width=5)
    if sp.get('label'):
        if sp['anchor'] in A: LAST[bn] = A[sp['anchor']]
        ax, ay = A.get(sp['anchor'], LAST.get(bn, (W / 2, H / 2))); lab = sp['label']; s = pop(age / 0.3)   # hold last on-screen point, no jump
        ly = ay - 300 if ay > 640 else ay + 300; ly = max(150, min(ly, BAND_TOP - 110))
        tw = d.textlength(lab, font=lab_f); lx = max(tw / 2 + 50, min(W - tw / 2 - 50, ax))
        if sp['anchor'] in A and age > 0.15: arrow(d, (ax + (lx - ax) * 0.15, ly + (50 if ay > ly else -50)), (ax, ay - (24 if ay > ly else -24)), k=ease((age - 0.15) / 0.25) or 0.001)
        if s > 0:
            bw, bh = int(tw + 56), 92; box = Image.new('RGBA', (bw + 12, bh + 12), (0, 0, 0, 0)); bd = ImageDraw.Draw(box)
            bd.rounded_rectangle([6, 6, bw + 6, bh + 6], radius=26, fill=YEL, outline=INK, width=6); text(bd, ((bw + 12) / 2, (bh + 12) / 2), lab, lab_f, INK, INK, 0)
            box = box.resize((max(1, int(box.width * s)), max(1, int(box.height * s)))); im.alpha_composite(box, (int(lx - box.width / 2), int(ly - box.height / 2)))
    return im
def caption(im, f):
    t = (f - 1) / FPS; c = chunk_at(t)
    if not c: return im
    d = ImageDraw.Draw(im); ws = [w['w'].strip('.,!?"').lower() for w in c]; sp = d.textlength(' ', font=cap_f)
    tot = sum(d.textlength(w, font=cap_f) for w in ws) + sp * (len(ws) - 1); f_ = cap_f
    if tot > W - 80: f_ = ImageFont.truetype(FB, int(74 * (W - 80) / tot)); sp = d.textlength(' ', font=f_); tot = sum(d.textlength(w, font=f_) for w in ws) + sp * (len(ws) - 1)
    x = (W - tot) / 2
    for w, s in zip(c, ws):
        text(d, (x, CAP_Y), s, f_, WHITE, (0, 0, 0), 10, 'lm'); x += d.textlength(s, font=f_) + sp   # v7: white, thick black outline, static
    return im
import numpy as _np
CUTF = []   # v9 (aadi #3): one continuous camera, no cuts, so no whip smears
def whip(im, f):
    """v8: hard cuts read as Zack D whip-pans: a fast horizontal smear over the 3 frames each side of the cut"""
    d = min((abs(f - c + 0.5), c) for c in CUTF) if CUTF else (99, 0)
    if d[0] > 3: return im
    n = int((3.5 - d[0]) * 26); sgn = 1 if CUTF.index(d[1]) % 2 else -1; a = _np.asarray(im).astype(_np.float32); acc = _np.zeros_like(a)
    for k in range(7): acc += _np.roll(a, sgn * int(n * (k - 3) / 3), axis=1)
    return Image.fromarray((acc / 7).astype(_np.uint8))
def frame(im, f):
    im = whip(im, f); base = im.convert('RGBA'); g = graphics(base.copy(), f); t = (f - 1) / FPS
    nxt = [b[0] for b in BEATS if b[0] > t + 1e-6]; left = (nxt[0] - t) if nxt else 9
    if left < 0.3: g = Image.blend(base, g, max(0.0, left / 0.3))
    return caption(g, f).convert('RGB')
if a.preview:
    for f in map(int, a.preview.split(',')):
        raw = subprocess.run(['ffmpeg', '-loglevel', 'error', '-i', SRC, '-vf', 'select=eq(n\\,%d)' % (f - 1), '-frames:v', '1', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True).stdout
        frame(Image.frombytes('RGB', (W, H), raw), f).save(os.path.join(TMP, 'p_%05d.jpg' % f), quality=90)
    print('previews in', TMP); sys.exit()
# ---- video pass
silent = os.path.join(TMP, 'post_silent.mp4')
dec = subprocess.Popen(['ffmpeg', '-loglevel', 'error', '-i', SRC, '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
enc = subprocess.Popen(['ffmpeg', '-loglevel', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '%dx%d' % (W, H), '-r', str(FPS), '-i', '-',
                        '-vf', 'eq=saturation=1.18:contrast=1.04:gamma_r=1.02:gamma_b=0.98', '-c:v', 'libx264', '-preset', 'medium', '-crf', '16', '-pix_fmt', 'yuv420p', silent], stdin=subprocess.PIPE)   # v8: richer, slightly warm grade
# v9 (critic r4 B4: "one neutral grade for every scene"): a per-scene grade. Underwater/glass frames go cooler and deeper, air
# frames warmer and sunnier, picked by how teal the frame is (smoothed, so the travel moves blend), plus a soft vignette for depth.
import numpy as np
_yy, _xx = np.mgrid[0:H, 0:W]; VIG = (1 - 0.16 * (((_xx - W / 2) / (W / 2)) ** 2 * 0.6 + ((_yy - H / 2) / (H / 2)) ** 2) ** 1.3)[..., None].astype(np.float32)
GS = {'w': None}
def grade(buf):
    a_ = np.frombuffer(buf, np.uint8).reshape(H, W, 3).astype(np.float32) / 255
    m = a_[::16, ::16].reshape(-1, 3).mean(0); teal = float(np.clip(((m[1] + m[2]) / 2 - m[0] - 0.05) / 0.25, 0, 1))
    GS['w'] = teal if GS['w'] is None else GS['w'] * 0.85 + teal * 0.15; w = GS['w']
    warm = np.array([1.05, 1.01, 0.93], np.float32); cool = np.array([0.94, 1.00, 1.05], np.float32)
    a_ = a_ * (warm * (1 - w) + cool * w)
    a_ = a_ ** (1.0 + 0.10 * w)                                       # deeper mids under water
    a_ = np.clip(a_ * VIG, 0, 1)
    return Image.fromarray((a_ * 255 + 0.5).astype(np.uint8))
f = 0; N = W * H * 3
while True:
    buf = dec.stdout.read(N)
    if len(buf) < N: break
    f += 1; enc.stdin.write(frame(grade(buf), f).tobytes())
    if f % 300 == 0: print('post frame', f, flush=True)
enc.stdin.close(); enc.wait(); dec.wait(); NF = f
MISS = sorted(set(SPEC) - DRAWN)
print('GRAPHICS MISSING for shots %s (anchors not found)' % MISS if MISS else 'all %d graphic shots drew' % len(SPEC))
# ---- audio: SFX cues from the laptop's action events + label pops + glide whooshes
SFX = {'splash': ('splash.mp3', 0.75), 'gulp': ('splash.mp3', 0.45), 'jet': ('whoosh.mp3', 0.6), 'impact': ('splash.mp3', 0.5),
       'snap': ('pop.mp3', 0.9), 'dart': ('whoosh.mp3', 0.3), 'bubbles': ('bubbles.mp3', 0.5)}
cues = []; skipped = set()
ev = os.path.join(a.src, 'sfx_events.json')
EV = json.load(open(ev)) if os.path.exists(ev) else []
EV = EV.get('events', []) if isinstance(EV, dict) else EV
for e in EV:
    s = SFX.get(e.get('type'))
    tt = e['t'] if 't' in e else (e.get('frame', e.get('f30', 1)) - 1) / FPS
    if s: cues.append(dict(sfx=s[0], time=tt, gain=e.get('gain', s[1])))
    else: skipped.add(e.get('type'))
for bt, bn in BEATS:
    if SPEC.get(bn, {}).get('label'): cues.append(dict(sfx='pop.mp3', time=bt + 0.05, gain=0.7))
cj = os.path.join(TMP, 'sfx_cues.json'); json.dump(dict(cues=cues), open(cj, 'w'), indent=1)
mix = os.path.join(TMP, 'mix.wav')
subprocess.run([sys.executable, '-I', os.path.join(REPO, 'renders', 'library', 'audio', 'mix.py'), '--vo', a.vo, '--cues', cj, '--out', mix,
                '--music', os.path.join(REPO, 'renders', 'beaver-v3', 'audio', 'crystal_skies_sped_up.mp3'), '--dur', '%.3f' % (NF / FPS)], check=True)
# v5: one-pass loudnorm in mix.py lands ~-16.7 LUFS (critic: below -16.5); measure and correct to -14.5 with true peak kept under -1.5
import re as _re
_m = subprocess.run(['ffmpeg', '-hide_banner', '-i', mix, '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True).stderr
_I = float(_re.findall(r'I:\s+(-?[\d.]+) LUFS', _m)[-1]); _TP = float(_re.findall(r'Peak:\s+(-?[\d.]+) dBFS', _m)[-1])
_g = min(-14.5 - _I, -1.5 - _TP); mix2 = os.path.join(TMP, 'mix_lvl.wav')
subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-i', mix, '-af', 'volume=%.2fdB' % _g, mix2], check=True); mix = mix2
print('loudness %.1f LUFS, true peak %.1f dB -> gain %+.1f dB' % (_I, _TP, _g))
subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-i', silent, '-i', mix, '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-shortest', a.out], check=True)
print('POST DONE', a.out, NF, 'frames,', len(cues), 'sfx cues', ('skipped types: %s' % sorted(skipped)) if skipped else '')
