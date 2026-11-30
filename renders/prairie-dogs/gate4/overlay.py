# Gate 4 2D overlay (cloud, no 3D rendering): live caption chunks from the VO timings, term labels + arrows,
# BARK! bubble; storyboard sheets; animatic (each beat frame held, captions change with the words, approved VO).
#   python overlay.py <gate4/out dir with sb/beat_NN.jpg + shots.json> <deliver dir>
import json, sys, os, subprocess, math
from PIL import Image, ImageDraw, ImageFont
IN, OUT = sys.argv[1], sys.argv[2]; HERE = os.path.dirname(os.path.abspath(__file__))
TMP = '/tmp/claude-0/pd/sbo'; os.makedirs(TMP, exist_ok=True); os.makedirs(OUT, exist_ok=True)
VO = '/mnt/project-files/prairie-dogs/vo/prairie_vo.wav'
W, H = 1080, 1920; CAP_Y = int(H * 0.80); BAND_TOP = CAP_Y - 100
FB = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
cap_f = ImageFont.truetype(FB, 70); lab_f = ImageFont.truetype(FB, 50); bark_f = ImageFont.truetype(FB, 64)
sm = ImageFont.truetype(FB, 20); md = ImageFont.truetype(FB, 26)
INK = (30, 22, 16)
shots = json.load(open(os.path.join(IN, 'shots.json')))
words = [w for i, w in enumerate(json.load(open(os.path.join(HERE, '..', 'src', 'words.json')))) if not (i == 0 and w['e'] - w['s'] < 0.05)]  # drop the 24 ms 'quick,' breath artifact
SMALL = {'a', 'an', 'the', 'to', 'of', 'and', 'in', 'on', 'her', 'she', 'it', 'is', 'up', 'so', 'but', 'for', 'with', 'by', 'at', 'from', 'no', 'that', 'than', 'too', 'its', 'how', "that's", "she's", "it's", 'can\'t', 'one'}
CH = []; cur = []
for w in words:
    cur.append(w); bare = w['w'].strip('.,!?"').lower()
    if bare in SMALL and len(cur) < 3 and w['w'][-1] not in '.,!?"': continue
    if len(cur) < 2 and w['w'][-1] not in '.,!?"' and len(bare) < 6: continue
    CH.append(cur); cur = []
if cur: CH.append(cur)
def ctext(c): return ' '.join(w['w'].strip('.,!?"') for w in c).upper()
def text(d, xy, s, f, fill, stroke, sw, anchor='mm'): d.text(xy, s, font=f, fill=fill, stroke_width=sw, stroke_fill=stroke, anchor=anchor)
def arrow(d, a, b, col=(255, 255, 255)):
    for wd, c in ((14, INK), (7, col)): d.line([a, b], fill=c, width=wd)
    ang = math.atan2(b[1] - a[1], b[0] - a[0])
    for L, sp, c in ((34, 0.45, INK), (25, 0.38, col)):
        d.polygon([b, (b[0] - L * math.cos(ang - sp), b[1] - L * math.sin(ang - sp)), (b[0] - L * math.cos(ang + sp), b[1] - L * math.sin(ang + sp))], fill=c)
def base(s):
    im = Image.open(os.path.join(IN, 'sb', 'beat_%02d.jpg' % s['n'])).convert('RGBA').resize((W, H)); d = ImageDraw.Draw(im)
    if s.get('label'):
        ax, ay = s.get('anchor_xy') or (W / 2, H / 2)
        ly = ay - 300 if ay > 640 else ay + 300; ly = max(150, min(ly, BAND_TOP - 110))
        tw = d.textlength(s['label'], font=lab_f); lx = max(tw / 2 + 50, min(W - tw / 2 - 50, ax - (260 if s.get('bark_xy') else 0)))
        d.rounded_rectangle([lx - tw / 2 - 28, ly - 46, lx + tw / 2 + 28, ly + 46], radius=26, fill=(255, 205, 60), outline=INK, width=6)
        text(d, (lx, ly), s['label'], lab_f, INK, INK, 0)
        if s.get('anchor_xy'): arrow(d, (ax + (lx - ax) * 0.15, ly + (50 if ay > ly else -50)), (ax, ay - (24 if ay > ly else -24)))
    if s.get('bark_xy') and not s.get('label'):
        bx, by = s['bark_xy']; cx, cy = min(W - 200, bx + 190), max(170, by - 230)
        d.polygon([(bx + 30, by - 40), (cx - 60, cy + 40), (cx - 10, cy + 60)], fill='white', outline=INK)
        d.ellipse([cx - 170, cy - 80, cx + 170, cy + 80], fill='white', outline=INK, width=7)
        text(d, (cx, cy), 'BARK!', bark_f, (200, 40, 30), INK, 0)
    for fx_, fy_ in s.get('fart_xy', []):                       # the fart gag
        tx, ty = fx_ - 40, fy_ - 110
        for k in range(3):                                       # wavy stink lines rising off the puff
            x0 = fx_ - 30 + 30 * k; pts = [(x0 + 9 * math.sin(j * 0.9 + k), fy_ - 20 - 9 * j) for j in range(8)]
            d.line(pts, fill=INK, width=9, joint='curve'); d.line(pts, fill=(169, 196, 60), width=5, joint='curve')
        text(d, (tx + 4, ty + 5), 'PFFT!', lab_f, INK, INK, 0); text(d, (tx, ty), 'PFFT!', lab_f, (169, 196, 60), INK, 5)
    for hx, hy in s.get('shake_xy', []):                         # tremble marks either side of a shaking head
        for sg in (-1, 1):
            for k in range(3):
                x0 = hx + sg * (38 + 14 * k); d.line([(x0, hy - 22 + 6 * k), (x0 + sg * 8, hy - 8 + 6 * k), (x0, hy + 6 + 6 * k)], fill=(255, 255, 255), width=5, joint='curve')
    return im
def cap(im, c):
    im = im.copy(); d = ImageDraw.Draw(im); t = ctext(c)
    while d.textlength(t, font=cap_f) > W - 80 and ' ' in t: break
    f = cap_f if d.textlength(t, font=cap_f) <= W - 80 else ImageFont.truetype(FB, int(70 * (W - 80) / d.textlength(t, font=cap_f)))
    text(d, (W / 2 + 4, CAP_Y + 6), t, f, INK + (150,), INK + (150,), 7); text(d, (W / 2, CAP_Y), t, f, (255, 255, 255), INK, 6)
    return im.convert('RGB')
# segments: beat boundaries x caption chunk starts
B = [base(s) for s in shots]
cuts = sorted({s['t'] for s in shots} | {c[0]['s'] for c in CH} | {shots[-1]['end']})
segs = []
for a, b in zip(cuts, cuts[1:]):
    if b - a < 0.02: continue
    bi = max(i for i, s in enumerate(shots) if s['t'] <= a + 1e-6)
    ci = max([i for i, c in enumerate(CH) if c[0]['s'] <= a + 1e-6] or [0])
    if CH[ci][-1]['e'] + 0.4 < a: ci = None   # silence: no caption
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
# sheets: 5 x 2 per page, first caption of each beat
TW, TH = 300, 533; cols, rows = 5, 2; per = cols * rows; pages = []
first = []
for i, s in enumerate(shots):
    ci = next((c for a, b, bi, c in segs if bi == i and c is not None), None); first.append(cap(B[i], CH[ci]) if ci is not None else B[i].convert('RGB'))
for pi in range(0, len(shots), per):
    sh = Image.new('RGB', (cols * (TW + 20) + 20, rows * (TH + 150) + 70), (250, 247, 240)); d = ImageDraw.Draw(sh)
    d.text((20, 18), 'Prairie dogs storyboard, page %d of %d (times = voiceover seconds)' % (pi // per + 1, math.ceil(len(shots) / per)), font=md, fill=INK)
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
