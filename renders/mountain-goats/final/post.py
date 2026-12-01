# Mountain goats film post pass (cloud, no 3D): captions (1-3 words, spoken word in yellow), term labels that pop in on
# "That's the ___", per-beat graphics tracking the laptop's per-frame anchors, then VO + ducked music + SFX mix and mux.
#   python post.py <dir with film_<fps>fps.mp4, anchors.json, sfx_events.json> <out.mp4> [--fps 30]
# anchors.json: {"<frame>": {name: [x, y]}} (or a list indexed by frame-1), 1080x1920 px.
# sfx_events.json: [{"frame": f, "type": "hoof_land"|"jump"|"run"|"leopard_burst"|"snarl"|"lash"|"pebble"|"glide"|"bleat"|...}]
import json, sys, os, subprocess, math, argparse
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.normpath(os.path.join(HERE, '..', '..', '..'))
ap = argparse.ArgumentParser(); ap.add_argument('src'); ap.add_argument('out'); ap.add_argument('--fps', type=int, default=30)
ap.add_argument('--vo', default='/mnt/project-files/mountain-goats/vo/goat_vo.wav'); ap.add_argument('--preview', help='comma frames: write PNGs only')
a = ap.parse_args(); FPS = a.fps
SRC = next(p for p in (os.path.join(a.src, 'film_v3_%dfps.mp4' % FPS), os.path.join(a.src, 'film_v2_%dfps.mp4' % FPS), os.path.join(a.src, 'film_%dfps.mp4' % FPS)) if os.path.exists(p))
TMP = os.path.join(os.path.dirname(os.path.abspath(a.out)), '_post'); os.makedirs(TMP, exist_ok=True)
W, H = 1080, 1920; CAP_Y = int(H * 0.80); BAND_TOP = CAP_Y - 100
FB = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
cap_f = ImageFont.truetype(FB, 74); lab_f = ImageFont.truetype(FB, 52); small_f = ImageFont.truetype(FB, 38)
INK = (29, 34, 38); YEL = (254, 212, 58); WHITE = (255, 255, 255); RED = (235, 80, 60)
words = json.load(open(os.path.join(REPO, 'renders', 'mountain-goats', 'src', 'words.json')))
ST = [0.0, 0.86, 1.7, 4.66, 5.88, 7.24, 10.14, 12.18, 14.86, 16.36, 17.78, 20.16, 23.72, 25.4, 28.16, 30.32, 33.78, 35.22, 37.98, 40.2, 42.48, 44.88,
      47.92, 49.76, 52.02, 54.72, 55.84, 58.86, 61.0, 64.26, 66.1, 68.2, 71.14, 72.96, 74.72]
BEATS = [(t, i + 1) for i, t in enumerate(ST)]                  # v2: 35 shots, one per spoken phrase (measure, tower, view circle are in 3D)
SPEC = {6: dict(tag='50 STOREYS', anchor='tower_top'), 10: dict(arrows=['hoof_split']), 11: dict(arrows=['hoof_rim']), 12: dict(arrows=['hoof_pad']),
        13: dict(label='CLIMBING HOOF', anchor='hoof_split'), 15: dict(arrows=['dewclaw_1', 'dewclaw_2']), 17: dict(label='DEWCLAW', anchor='dewclaw_1'),
        19: dict(arrows=['eye']), 21: dict(level=True), 22: dict(rings=True), 23: dict(label='PANORAMA EYE', anchor='eye'), 27: dict(targets=['goat_body']), 5: dict(width=True),
        30: dict(label='ESCAPE TERRAIN', anchor='cliff_face'), 34: dict(label='NURSERY LEDGE', anchor='nursery')}
def beat_at(t): return [b for b in BEATS if b[0] <= t + 1e-6][-1]
# ---- caption chunks: small words attach to the next word, 1-3 words
SMALL = {'a', 'an', 'the', 'to', 'of', 'and', 'in', 'on', 'her', 'she', 'it', 'is', 'up', 'so', 'but', 'for', 'with', 'by', 'at', 'from', 'no', 'that', 'than',
         'too', 'its', "that's", "she's", "it's", "can't", "won't", 'one', 'each', 'has', 'can', 'will', 'as', 'when', 'even', 'any', 'two'}
CH = []; cur = []
for w in words:
    cur.append(w); bare = w['w'].strip('.,!?"').lower(); endp = w['w'][-1] in '.,!?"'
    if bare in SMALL and len(cur) < 3 and not endp: continue
    if len(cur) < 2 and not endp and len(bare) < 6: continue
    CH.append(cur); cur = []
if cur: CH.append(cur)
def chunk_at(t):
    for i, c in enumerate(CH):
        nxt = CH[i + 1][0]['s'] if i + 1 < len(CH) else 1e9
        if c[0]['s'] <= t < min(nxt, c[-1]['e'] + 0.4): return c
    return None
# ---- anchors
ALIAS = {'hard_rim': 'hoof_rim', 'pad': 'hoof_pad', 'mum_head': 'head'}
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
def anchors(f):
    v = AN.get(str(f)) if isinstance(AN, dict) else (AN[f - 1] if 0 < f <= len(AN) else None)
    return {k: p for k, p in norm_anchors(v).items() if k.startswith('cliff_') or (-50 <= p[0] <= W + 50 and -50 <= p[1] <= H + 50)}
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
def need(sp): return sp.get('arrows', []) + ([sp['anchor']] if 'anchor' in sp else []) + (['eye'] if sp.get('level') else []) + (['foothold_1'] if sp.get('rings') else []) + (['meadow'] if sp.get('sneak') else []) + (sp.get('targets') or []) + (['lip_front', 'lip_back'] if sp.get('width') else [])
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
            cx, cy = A[nm]; kk = ease((age - 0.25 * i) / 0.35); r = 150 - 70 * kk; spin = age * 90
            for wd, c in ((12, INK), (6, RED)):
                d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=c, width=wd)
                for j in range(4):
                    g = math.radians(spin + 90 * j); d.line([(cx + (r - 26) * math.cos(g), cy + (r - 26) * math.sin(g)), (cx + (r + 26) * math.cos(g), cy + (r + 26) * math.sin(g))], fill=c, width=wd)
            if kk >= 1 and int(age * 6) % 2 == 0: text(d, (cx, cy - r - 40), 'TARGET LOCKED', small_f, RED, INK, 6)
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
        tx, ty = A[sp['anchor']]; text(d, (min(W - 170, max(170, tx)), max(110, ty - 60)), sp['tag'], lab_f, WHITE, INK, 7)
    if sp.get('level') and 'eye' in A:
        ex, ey = A['eye']; e = 220 * k; dashed(d, (ex - e, ey), (ex + e, ey), INK, 10); dashed(d, (ex - e, ey), (ex + e, ey), YEL, 6)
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
    d = ImageDraw.Draw(im); ws = [w['w'].strip('.,!?"').upper() for w in c]; sp = d.textlength(' ', font=cap_f)
    tot = sum(d.textlength(w, font=cap_f) for w in ws) + sp * (len(ws) - 1); f_ = cap_f
    if tot > W - 80: f_ = ImageFont.truetype(FB, int(74 * (W - 80) / tot)); sp = d.textlength(' ', font=f_); tot = sum(d.textlength(w, font=f_) for w in ws) + sp * (len(ws) - 1)
    x = (W - tot) / 2
    for w, s in zip(c, ws):
        on = w['s'] <= t + 0.02; col = YEL if on and (t < w['e'] + 0.15 or w is c[-1]) and all(not (x2['s'] <= t + 0.02) for x2 in c[c.index(w) + 1:]) else WHITE
        text(d, (x + 4, CAP_Y + 6), s, f_, INK, INK, 7, 'lm'); text(d, (x, CAP_Y), s, f_, col, INK, 6, 'lm'); x += d.textlength(s, font=f_) + sp
    return im
def frame(im, f):
    base = im.convert('RGBA'); g = graphics(base.copy(), f); t = (f - 1) / FPS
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
                        '-c:v', 'libx264', '-preset', 'medium', '-crf', '16', '-pix_fmt', 'yuv420p', silent], stdin=subprocess.PIPE)
f = 0; N = W * H * 3
while True:
    buf = dec.stdout.read(N)
    if len(buf) < N: break
    f += 1; enc.stdin.write(frame(Image.frombytes('RGB', (W, H), buf), f).tobytes())
    if f % 300 == 0: print('post frame', f, flush=True)
enc.stdin.close(); enc.wait(); dec.wait(); NF = f
MISS = sorted(set(SPEC) - DRAWN)
if MISS: sys.exit('GRAPHICS MISSING for shots %s (anchors not found) - not muxing' % MISS)
print('all %d graphic shots drew' % len(SPEC))
# ---- audio: SFX cues from the laptop's action events + label pops + glide whooshes
SFX = {'hoof_land': ('hoof_land.mp3', 0.7), 'land': ('hoof_land.mp3', 0.7), 'jump': ('whoosh.mp3', 0.35), 'takeoff': ('whoosh.mp3', 0.35),
       'run': ('hoof_clatter.mp3', 0.5), 'gallop': ('hoof_clatter.mp3', 0.5), 'leopard_burst': ('snarl.mp3', 0.8), 'snarl': ('snarl.mp3', 0.8),
       'lash': ('growl.mp3', 0.45), 'growl': ('growl.mp3', 0.5), 'pebble': ('pebble_fall.mp3', 0.7), 'glide': ('whoosh.mp3', 0.4), 'bleat': ('bleat.mp3', 0.6)}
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
subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-i', silent, '-i', mix, '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-shortest', a.out], check=True)
print('POST DONE', a.out, NF, 'frames,', len(cues), 'sfx cues', ('skipped types: %s' % sorted(skipped)) if skipped else '')
