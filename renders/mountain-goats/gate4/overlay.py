# Mountain goats Gate 4 2D overlay (cloud, no 3D rendering): live caption chunks from the VO timings, term labels + arrows,
# per-beat extras (50-storey scale bar, view cone, level line, foothold rings, sneak arrows); storyboard sheets; animatic.
#   python overlay.py <gate4/out dir with sb/beat_NN.jpg + shots.json> <deliver dir>
# shots.json: list of {n, t, [end], [txt], anchors: {name: [x, y]} in 1080x1920 px}. Missing anchors are skipped.
import json, sys, os, subprocess, math
from PIL import Image, ImageDraw, ImageFont
IN, OUT = sys.argv[1], sys.argv[2]; HERE = os.path.dirname(os.path.abspath(__file__))
TMP = os.environ.get('SBO_TMP', '/tmp/claude-0/mg/sbo'); os.makedirs(TMP, exist_ok=True); os.makedirs(OUT, exist_ok=True)
VO = '/mnt/project-files/mountain-goats/vo/goat_vo.wav'; WORDS = '/mnt/project-files/mountain-goats/vo/words.json'
W, H = 1080, 1920; CAP_Y = int(H * 0.80); BAND_TOP = CAP_Y - 100
FB = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
cap_f = ImageFont.truetype(FB, 70); lab_f = ImageFont.truetype(FB, 50); small_f = ImageFont.truetype(FB, 38)
sm = ImageFont.truetype(FB, 20); md = ImageFont.truetype(FB, 26)
INK = (29, 34, 38); YEL = (254, 212, 58); WHITE = (255, 255, 255)
VO_END = 76.8
# beat text (picture) and overlay spec, keyed by beat number; matches beats.md
SPEC = {
 1: dict(txt='Leopard bursts from the rocks at Mum in the meadow'),
 2: dict(txt='Mum runs for the cliff edge, leopard behind'),
 3: dict(txt='Out along a lip two fingers wide', arrows=['lip_edge']),
 4: dict(txt='Pull back: a 50-storey-tall face', scale=True),
 5: dict(txt="Leopard stuck at the lip, Mum above"),
 6: dict(txt='Mum lands a jump, hooves planting'),
 7: dict(txt='Hoof splits in two, hard rim hooks edges', arrows=['hoof_split', 'hoof_rim']),
 8: dict(txt='Soft rubbery pad grips', arrows=['hoof_pad']),
 9: dict(txt='CLIMBING HOOF', label='CLIMBING HOOF', anchor='hoof_split'),
 10: dict(txt='Stepping down the steep slab'),
 11: dict(txt='Dewclaws dig in like brakes', arrows=['dewclaw_1', 'dewclaw_2']),
 12: dict(txt='DEWCLAW', label='DEWCLAW', anchor='dewclaw_1'),
 13: dict(txt='One wrong step: a pebble falls into the drop'),
 14: dict(txt='Sideways pupils see almost all the way round', cone=True),
 15: dict(txt='Head down, pupils stay level', level=True),
 16: dict(txt='She spots every foothold ahead', rings=True),
 17: dict(txt='PANORAMA EYE', label='PANORAMA EYE', anchor='eye'),
 18: dict(txt='Mum reaches the nursery, kid runs to her'),
 19: dict(txt='In the meadow, danger from every side', sneak=True),
 20: dict(txt='Mum jumps on up; nothing can follow'),
 21: dict(txt='ESCAPE TERRAIN', label='ESCAPE TERRAIN', anchor='cliff_face'),
 22: dict(txt='The kid: too small to outrun anything'),
 23: dict(txt='Kept high and narrow, leopard far below'),
 24: dict(txt='NURSERY LEDGE', label='NURSERY LEDGE', anchor='nursery'),
 25: dict(txt='One day the kid steps out... (loops)'),
}
ALIAS = {'hard_rim': 'hoof_rim', 'pad': 'hoof_pad', 'mum_head': 'head'}
def norm_anchors(raw):
    out = {}
    for k, v in (raw or {}).items():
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
shots = json.load(open(os.path.join(IN, 'shots.json')))
shots = shots['beats'] if isinstance(shots, dict) else shots
shots.sort(key=lambda s: s['t'])
for i, s in enumerate(shots):
    s.setdefault('end', shots[i + 1]['t'] if i + 1 < len(shots) else VO_END)
    s['spec'] = SPEC.get(s['n'], {}); s.setdefault('txt', s['spec'].get('txt', ''))
    s['A'] = norm_anchors(s.get('anchors'))
words = json.load(open(WORDS))
SMALL = {'a', 'an', 'the', 'to', 'of', 'and', 'in', 'on', 'her', 'she', 'it', 'is', 'up', 'so', 'but', 'for', 'with', 'by', 'at', 'from', 'no', 'that', 'than',
         'too', 'its', "that's", "she's", "it's", "can't", "won't", 'one', 'each', 'has', 'can', 'will', 'as', 'when', 'even', 'any', 'two'}
CH = []; cur = []
for w in words:
    cur.append(w); bare = w['w'].strip('.,!?"').lower(); endp = w['w'][-1] in '.,!?"'
    if bare in SMALL and len(cur) < 3 and not endp: continue
    if len(cur) < 2 and not endp and len(bare) < 6: continue
    CH.append(cur); cur = []
if cur: CH.append(cur)
def ctext(c): return ' '.join(w['w'].strip('.,!?"') for w in c).upper()
def text(d, xy, s, f, fill, stroke, sw, anchor='mm'): d.text(xy, s, font=f, fill=fill, stroke_width=sw, stroke_fill=stroke, anchor=anchor)
def arrow(d, a, b, col=WHITE):
    for wd, c in ((14, INK), (7, col)): d.line([a, b], fill=c, width=wd)
    ang = math.atan2(b[1] - a[1], b[0] - a[0])
    for L, sp, c in ((34, 0.45, INK), (25, 0.38, col)):
        d.polygon([b, (b[0] - L * math.cos(ang - sp), b[1] - L * math.sin(ang - sp)), (b[0] - L * math.cos(ang + sp), b[1] - L * math.sin(ang + sp))], fill=c)
def arrow_to(d, t, k=0):
    ax, ay = t; ang = -2.2 + 0.9 * k if ax > W / 2 else -0.9 - 0.9 * k          # come in from above, away from the edge
    L = 210; a = (ax + L * math.cos(ang), ay + L * math.sin(ang))
    a = (min(W - 40, max(40, a[0])), min(BAND_TOP - 40, max(120, a[1])))
    u = math.hypot(ax - a[0], ay - a[1]) or 1; b = (ax - 26 * (ax - a[0]) / u, ay - 26 * (ay - a[1]) / u)
    arrow(d, a, b)
def dashed(d, p, q, col, wd, dash=24):
    L = math.hypot(q[0] - p[0], q[1] - p[1]); n = max(1, int(L / dash))
    for i in range(0, n, 2):
        a = (p[0] + (q[0] - p[0]) * i / n, p[1] + (q[1] - p[1]) * i / n); b = (p[0] + (q[0] - p[0]) * min(n, i + 1) / n, p[1] + (q[1] - p[1]) * min(n, i + 1) / n)
        d.line([a, b], fill=col, width=wd)
def base(s):
    im = Image.open(os.path.join(IN, 'sb', 'beat_%02d.jpg' % s['n'])).convert('RGBA').resize((W, H))
    ov = Image.new('RGBA', (W, H), (0, 0, 0, 0)); do = ImageDraw.Draw(ov); d = ImageDraw.Draw(im); sp = s['spec']; A = s['A']
    if sp.get('cone') and ('eye' in A or 'head' in A):               # ~320 deg field of view fan centred on the eye, blind spot behind the head
        hx, hy = A.get('eye', A.get('head')); sx, sy = A.get('snout', (hx + 100, hy)); back = math.degrees(math.atan2(hy - sy, hx - sx))
        do.pieslice([hx - 420, hy - 420, hx + 420, hy + 420], back + 20, back + 340, fill=(254, 212, 58, 70), outline=(254, 212, 58, 200), width=5)
    if sp.get('sneak') and 'meadow' in A:
        mx, my = A['meadow']
        for k in range(4):
            g = k * math.pi / 2 + 0.6; a = (mx + 330 * math.cos(g), my + 250 * math.sin(g)); a = (min(W - 40, max(40, a[0])), min(BAND_TOP - 40, max(120, a[1])))
            arrow(d, a, (mx + 60 * math.cos(g), my + 50 * math.sin(g)), col=(235, 80, 60))
    im = Image.alpha_composite(im, ov); d = ImageDraw.Draw(im)
    inside = lambda v: 0 <= v[0] <= W and 0 <= v[1] <= H
    for k, nm in enumerate(sp.get('arrows', [])):
        if nm in A and inside(A[nm]): arrow_to(d, A[nm], k)
    if sp.get('scale') and 'cliff_top' in A and 'cliff_bottom' in A:   # dotted 50-storey tower beside the face
        (tx, ty), (bx, by) = A['cliff_top'], A['cliff_bottom']; ty = max(110, ty); by = min(BAND_TOP - 30, by); x0 = min(W - 150, max(tx, bx) + 40); w = 110
        for p, q in (((x0, ty), (x0, by)), ((x0 + w, ty), (x0 + w, by)), ((x0, ty), (x0 + w, ty)), ((x0, by), (x0 + w, by))):
            dashed(d, p, q, INK, 9); dashed(d, p, q, WHITE, 5)
        for i in range(1, 50):
            y = ty + (by - ty) * i / 50
            if i % 5 == 0: d.line([(x0 + 10, y), (x0 + w - 10, y)], fill=WHITE, width=3)
        text(d, (x0 + w / 2, ty - 50), '50 STOREYS', small_f, WHITE, INK, 6)
    if sp.get('level') and 'eye' in A:
        ex, ey = A['eye']; p = (ex - 220, ey); q = (ex + 220, ey); dashed(d, p, q, INK, 10); dashed(d, p, q, YEL, 6)
    if sp.get('rings'):
        for nm, v in A.items():
            if nm.startswith('foothold'):
                d.ellipse([v[0] - 34, v[1] - 20, v[0] + 34, v[1] + 20], outline=INK, width=9); d.ellipse([v[0] - 34, v[1] - 20, v[0] + 34, v[1] + 20], outline=YEL, width=5)
    if sp.get('label'):
        ax, ay = A.get(sp.get('anchor'), (W / 2, H / 2)); lab = sp['label']
        ly = ay - 300 if ay > 640 else ay + 300; ly = max(150, min(ly, BAND_TOP - 110))
        tw = d.textlength(lab, font=lab_f); lx = max(tw / 2 + 50, min(W - tw / 2 - 50, ax))
        d.rounded_rectangle([lx - tw / 2 - 28, ly - 46, lx + tw / 2 + 28, ly + 46], radius=26, fill=YEL, outline=INK, width=6)
        text(d, (lx, ly), lab, lab_f, INK, INK, 0)
        if sp.get('anchor') in A: arrow(d, (ax + (lx - ax) * 0.15, ly + (50 if ay > ly else -50)), (ax, ay - (24 if ay > ly else -24)))
    return im
def cap(im, c):
    im = im.copy(); d = ImageDraw.Draw(im); t = ctext(c)
    f = cap_f if d.textlength(t, font=cap_f) <= W - 80 else ImageFont.truetype(FB, int(70 * (W - 80) / d.textlength(t, font=cap_f)))
    text(d, (W / 2 + 4, CAP_Y + 6), t, f, INK + (150,), INK + (150,), 7); text(d, (W / 2, CAP_Y), t, f, WHITE, INK, 6)
    return im.convert('RGB')
B = [base(s) for s in shots]
cuts = sorted({s['t'] for s in shots} | {c[0]['s'] for c in CH} | {shots[-1]['end']})
segs = []
for a, b in zip(cuts, cuts[1:]):
    if b - a < 0.02: continue
    bi = max(i for i, s in enumerate(shots) if s['t'] <= a + 1e-6)
    ci = max([i for i, c in enumerate(CH) if c[0]['s'] <= a + 1e-6] or [0])
    if CH[ci][-1]['e'] + 0.4 < a: ci = None
    segs.append((a, b, bi, ci))
cache = {}; lst = os.path.join(TMP, 'list.txt')
with open(lst, 'w') as fh:
    for a, b, bi, ci in segs:
        k = (bi, ci); p = os.path.join(TMP, 'o_%02d_%s.jpg' % (bi + 1, ci))
        if k not in cache: (cap(B[bi], CH[ci]) if ci is not None else B[bi].convert('RGB')).save(p, quality=92); cache[k] = p
        fh.write("file '%s'\nduration %.3f\n" % (p, b - a))
    fh.write("file '%s'\n" % p)
subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', lst, '-i', VO, '-vf', 'fps=30,scale=720:1280',
                '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '22', '-c:a', 'aac', '-b:a', '160k', '-shortest', os.path.join(OUT, 'animatic.mp4')], check=True)
TW, TH = 300, 533; cols, rows = 5, 2; per = cols * rows; pages = []; first = []
for i, s in enumerate(shots):
    ci = next((c for a, b, bi, c in segs if bi == i and c is not None), None); first.append(cap(B[i], CH[ci]) if ci is not None else B[i].convert('RGB'))
for pi in range(0, len(shots), per):
    sh = Image.new('RGB', (cols * (TW + 20) + 20, rows * (TH + 150) + 70), (250, 247, 240)); d = ImageDraw.Draw(sh)
    d.text((20, 18), 'Mountain goats storyboard, page %d of %d (times = voiceover seconds)' % (pi // per + 1, math.ceil(len(shots) / per)), font=md, fill=INK)
    for k, s in enumerate(shots[pi:pi + per]):
        x = 20 + (k % cols) * (TW + 20); y = 64 + (k // cols) * (TH + 150)
        sh.paste(first[pi + k].resize((TW, TH)), (x, y))
        d.text((x, y + TH + 6), '#%d  %.1f-%.1f s (%.1f s)' % (s['n'], s['t'], s['end'], s['end'] - s['t']), font=sm, fill=INK)
        line = ''; ly = y + TH + 32
        for w in s['txt'].split():
            if d.textlength(line + ' ' + w, font=sm) > TW: d.text((x, ly), line.strip(), font=sm, fill=(80, 64, 52)); ly += 24; line = ''
            line += ' ' + w
        d.text((x, ly), line.strip(), font=sm, fill=(80, 64, 52))
    pp = os.path.join(OUT, 'storyboard_p%d.jpg' % (pi // per + 1)); sh.save(pp, quality=88); pages.append(pp)
for i, im in enumerate(first): im.save(os.path.join(TMP, 'full_%02d.jpg' % (i + 1)), quality=90)
print('pages', pages, 'segments', len(segs), 'caption frames', len(cache))
