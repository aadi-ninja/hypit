# Key frames post: bru3D captions (1-2 lowercase words, white, dark outline, centre at 68.5% height, problem words red),
# signs and labels on their objects, night grade, then one contact sheet + a phone sheet.
#   python post_keys.py KF_DIR WORDS_JSON [--font path.ttf]
import sys, os, json, math, glob
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
FONT = sys.argv[sys.argv.index('--font') + 1] if '--font' in sys.argv else '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
if not os.path.exists(FONT): FONT = r'C:\Windows\Fonts\arialbd.ttf'
KF = None
W, H = 1080, 1920; CAP_Y = int(H * 0.685)
INK = (24, 20, 26); YEL = (255, 205, 40); RED = (240, 64, 52); GRN = (88, 200, 90); WHITE = (255, 255, 255)
SMALL = {'a', 'an', 'the', 'to', 'of', 'and', 'in', 'on', 'her', 'she', 'it', 'is', 'up', 'so', 'but', 'for', 'with', 'by', 'at', 'from', 'its', 'if', 'that', 'he', 'his', 'him', 'one', 'just'}
CH = []
def load_words(path):
    words = json.load(open(path)); cur = []
    for w in words:
        cur.append(w); bare = w['w'].strip('.,!?…').lower()
        if bare in SMALL and len(cur) < 2 and w['w'][-1] not in '.,!?…': continue
        CH.append(cur); cur = []
    if cur: CH.append(cur)
PROBLEM = {'barely', 'blurrier', 'hungry', 'danger', 'blurry', "can't", 'thrash', 'caving', 'buried', 'eel', 'snake', 'bites', 'rare', 'night', 'dark', 'useless',
           'waiting', 'grabs', 'break', 'no', 'gun', 'jaws', 'closest', 'shoves', 'collapses', 'loudest'}
def caption(t):
    best = None
    for c in CH:
        if c[0]['s'] - 0.05 <= t: best = c
    if best and t > best[-1]['e'] + 0.5: return []
    return [w['w'].strip('.,!?…').lower() for w in best] if best else []
def font(sz): return ImageFont.truetype(FONT, sz)
def ctext(d, xy, s, f, fill, sw=7):
    d.text((xy[0] + 3, xy[1] + 5), s, font=f, fill=INK, stroke_width=sw, stroke_fill=INK, anchor='mm')
    d.text(xy, s, font=f, fill=fill, stroke_width=sw, stroke_fill=INK, anchor='mm')
def draw_caption(im, t):
    ws = caption(t)
    if not ws: return
    d = ImageDraw.Draw(im); f = font(82); sp = d.textlength(' ', font=f)
    tw = sum(d.textlength(w, font=f) for w in ws) + sp * (len(ws) - 1); x = (W - tw) / 2
    for w in ws:
        lw = d.textlength(w, font=f); ctext(d, (x + lw / 2, CAP_Y), w, f, RED if w in PROBLEM else WHITE); x += lw + sp
def clamp(x, y, m=90): return max(m, min(W - m, x)), max(170, min(CAP_Y - 150, y))
def sign(im, xy, text, col=YEL, sz=84):
    d = ImageDraw.Draw(im); x, y = clamp(*xy, m=d.textlength(text, font=font(sz)) / 2 + 30); ctext(d, (x, y), text, font(sz), col, sw=8)
def arrow(d, a, b, col):
    for wd, c in ((14, INK), (7, col)): d.line([a, b], fill=c, width=wd)
    ang = math.atan2(b[1] - a[1], b[0] - a[0])
    for L, c in ((34, INK), (25, col)):
        d.polygon([b, (b[0] - L * math.cos(ang - 0.45), b[1] - L * math.sin(ang - 0.45)), (b[0] - L * math.cos(ang + 0.45), b[1] - L * math.sin(ang + 0.45))], fill=c)
def overlay(im, lb):
    k = lb['kind']; d = ImageDraw.Draw(im)
    if k == 'sign': sign(im, lb['xy'], lb['text'])
    elif k == 'measure':
        a, b = lb['xy'], lb['xy2']; m = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
        arrow(d, m, a, YEL); arrow(d, m, b, YEL); sign(im, (m[0], m[1] - 90), lb['text'], sz=70)
    elif k in ('danger', 'ring'):
        x, y = clamp(*lb['xy']); col = (235, 60, 60) if k == 'danger' else GRN
        for r in (70, 120, 170):
            d.ellipse([x - r, y - r * 0.8, x + r, y + r * 0.8], outline=INK, width=16); d.ellipse([x - r, y - r * 0.8, x + r, y + r * 0.8], outline=col, width=10)
        if k == 'danger': ctext(d, (x, y - 175), '!', font(110), (255, 80, 70), sw=9)
    elif k == 'cross':
        x, y = clamp(*lb['xy']); s = 60
        for a, b in (((x - s, y - s), (x + s, y + s)), ((x - s, y + s), (x + s, y - s))): d.line([a, b], fill=INK, width=36); d.line([a, b], fill=(232, 70, 60), width=22)
    elif k == 'stars':
        x, y = clamp(*lb['xy'])
        for i in range(5):
            a = i / 5 * 2 * math.pi; cx, cy = x + 95 * math.cos(a), y + 32 * math.sin(a)
            pts = [(cx + (26 if j % 2 == 0 else 11) * math.cos(j * math.pi / 5 - math.pi / 2), cy + (26 if j % 2 == 0 else 11) * math.sin(j * math.pi / 5 - math.pi / 2)) for j in range(10)]
            d.polygon(pts, fill=YEL, outline=INK, width=4)
    elif k == 'burst': sign(im, lb['xy'], lb['text'], col=WHITE, sz=96)
    elif k == 'tag':
        f = font(58); txt = '>> ' + lb['text']; tw = d.textlength(txt, font=f)
        d.rounded_rectangle([60, 190, 60 + tw + 50, 290], 26, fill=(255, 255, 255), outline=INK, width=6); d.text((85, 240), txt, font=f, fill=INK, anchor='lm')
    elif k == 'hammer': pass
    elif k == 'blurview':     # what she sees: the same scene, very blurred, in a thought bubble
        x, y = 330, 470; r = 220
        base = im.copy()
        sp = os.path.join(KF, 'raw', lb.get('src', '') + '.png')
        if lb.get('src') and os.path.exists(sp): base = Image.open(sp).convert('RGB').resize((W, H))
        src = base.filter(ImageFilter.GaussianBlur(30))
        crop = src.crop((W // 2 - r, int(H * 0.36) - r, W // 2 + r, int(H * 0.36) + r)); mask = Image.new('L', (2 * r, 2 * r), 0); ImageDraw.Draw(mask).ellipse([0, 0, 2 * r, 2 * r], fill=255)
        im.paste(crop, (x - r, y - r), mask); d = ImageDraw.Draw(im)
        d.ellipse([x - r, y - r, x + r, y + r], outline=INK, width=14); d.ellipse([x - r + 5, y - r + 5, x + r - 5, y + r - 5], outline=WHITE, width=6)
        for i, (bx, by, br) in enumerate(((x - 250, y + 250, 34), (x - 330, y + 340, 22))):
            d.ellipse([bx - br, by - br, bx + br, by + br], fill=WHITE, outline=INK, width=6)
        ctext(d, (x, y + r + 60), lb['text'], font(60), WHITE)
def night(im):
    r, g, b = im.convert('RGB').split()
    r = r.point(lambda v: v * 0.42); g = g.point(lambda v: v * 0.55); b = b.point(lambda v: min(255, v * 0.85 + 18))
    return ImageEnhance.Contrast(Image.merge('RGB', (r, g, b))).enhance(1.08)
if __name__ == '__main__':
    KF = sys.argv[1]; load_words(sys.argv[2])
    os.makedirs(os.path.join(KF, 'final'), exist_ok=True)
    tiles = []
    for jp in sorted(glob.glob(os.path.join(KF, 'raw', '*.json'))):
        m = json.load(open(jp)); im = Image.open(jp[:-5] + '.png').convert('RGB').resize((W, H), Image.LANCZOS)
        if m.get('night'): im = night(im)
        for lb in m.get('labels', []): overlay(im, lb)
        draw_caption(im, m['t'])
        out = os.path.join(KF, 'final', m['key'] + '.jpg'); im.save(out, quality=92); tiles.append((m, im))
    # contact sheet: 6 per row, time + line under each
    TW, TH = 300, 533; cols = 6; rows = math.ceil(len(tiles) / cols); pad = 14
    sh = Image.new('RGB', (pad + cols * (TW + pad), 70 + rows * (TH + 70 + pad)), (243, 238, 231)); d = ImageDraw.Draw(sh)
    d.text((pad, 18), 'PISTOL SHRIMP  key frames v1 (one per beat, at its VO time)', font=font(30), fill=(30, 30, 30))
    for i, (m, im) in enumerate(tiles):
        x = pad + (i % cols) * (TW + pad); y = 70 + (i // cols) * (TH + 70 + pad)
        sh.paste(im.resize((TW, TH), Image.LANCZOS), (x, y))
        mm, ss = divmod(m['t'], 60); d.text((x, y + TH + 6), '%s  %d:%04.1f' % (m['key'][:2], mm, ss), font=font(22), fill=(30, 30, 30))
        d.text((x, y + TH + 34), m['key'][3:].replace('_', ' '), font=font(20), fill=(90, 90, 90))
    sh.save(os.path.join(KF, 'keyframes_sheet.jpg'), quality=90); print('sheet', sh.size, len(tiles))
