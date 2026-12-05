# Termite film, gate 3: draw captions + labels + signs on the key-frame stills (bru3D/Desarmado style).
#   python post_keys.py IN_DIR OUT_DIR [--font path.ttf]
# Caption: one word, centred, text centre at 68% of the height (bru3D), white with a thin dark outline + soft shadow;
# problem words RED (Desarmado, approved 2026-12-04). Labels: yellow bold word, no box, sitting on the thing named,
# always above the caption band. Signs: measure bar, counter, red X, green tick, danger ring, stink lines, thermometer, bang.
import sys, os, json, glob, math
from PIL import Image, ImageDraw, ImageFont, ImageFilter
argv = sys.argv[1:]
IN, OUT = argv[0], argv[1]; os.makedirs(OUT, exist_ok=True)
def arg(k, d=None): return argv[argv.index(k) + 1] if k in argv else d
FB = arg('--font')
for cand in ([FB] if FB else []) + [r'C:\Windows\Fonts\ariblk.ttf', '/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf', '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf']:
    if cand and os.path.exists(cand): FB = cand; break
INK = (28, 20, 16); WHITE = (255, 255, 255); RED = (238, 52, 44); YEL = (254, 212, 58); GRN = (110, 205, 70); BLUE = (90, 180, 255)
OV = {}
for f in glob.glob(os.path.join(IN, 'overlays_*.json')): OV.update(json.load(open(f)))

def font(px): return ImageFont.truetype(FB, int(px))
def txt(d, xy, s, f, fill, sw, anchor='mm', shadow=True):
    if shadow: d.text((xy[0] + sw * 0.6, xy[1] + sw * 0.9), s, font=f, fill=(0, 0, 0, 110), stroke_width=sw, stroke_fill=(0, 0, 0, 110), anchor=anchor)
    d.text(xy, s, font=f, fill=fill, stroke_width=sw, stroke_fill=INK, anchor=anchor)

def run(path, ov):
    im = Image.open(path).convert('RGBA'); W, H = im.size; s = W / 1080.0
    lay = Image.new('RGBA', im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    capy = H * 0.68; band = (capy - 70 * s, capy + 70 * s)
    def P(xy): return (xy[0] * W, xy[1] * H)
    def clampy(y): return min(y, band[0] - 90 * s)
    for sg in ov.get('signs', []):
        k = sg['kind']
        if k == 'measure':
            a, b = P(sg['a_xy']), P(sg['b_xy'])
            a = (max(40 * s, min(W - 40 * s, a[0])), a[1]); b = (max(40 * s, min(W - 40 * s, b[0])), b[1])
            if not sg.get('vertical'): a = (a[0], clampy(a[1])); b = (b[0], clampy(b[1]))
            d.line([a, b], fill=INK, width=int(12 * s)); d.line([a, b], fill=WHITE, width=int(6 * s))
            for p in (a, b):
                dx, dy = b[0] - a[0], b[1] - a[1]; L = math.hypot(dx, dy) or 1; nx, ny = -dy / L * 22 * s, dx / L * 22 * s
                d.line([(p[0] - nx, p[1] - ny), (p[0] + nx, p[1] + ny)], fill=INK, width=int(12 * s)); d.line([(p[0] - nx, p[1] - ny), (p[0] + nx, p[1] + ny)], fill=WHITE, width=int(6 * s))
            m = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
            off = (-60 * s, 0) if sg.get('vertical') else (0, -46 * s)
            txt(d, (m[0] + off[0], m[1] + off[1]), sg['text'], font(58 * s), YEL, int(6 * s), anchor='rm' if sg.get('vertical') else 'mm')
        elif k in ('tag', 'counter'):
            x, y = P(sg['at_xy']); y = clampy(y); x = max(160 * s, min(W - 160 * s, x))
            txt(d, (x, y), sg['text'], font((96 if k == 'counter' else 58) * s), YEL, int((8 if k == 'counter' else 6) * s))
        elif k == 'cross':
            x, y = P(sg['at_xy']); y = clampy(y); r = 70 * s
            for (p, q) in (((x - r, y - r), (x + r, y + r)), ((x - r, y + r), (x + r, y - r))):
                d.line([p, q], fill=INK, width=int(36 * s)); d.line([p, q], fill=RED, width=int(24 * s))
        elif k == 'tick':
            x, y = P(sg['at_xy']); y = clampy(y); r = 70 * s; pts = [(x - r, y), (x - r * 0.3, y + r * 0.7), (x + r, y - r * 0.8)]
            d.line(pts, fill=INK, width=int(38 * s), joint='curve'); d.line(pts, fill=GRN, width=int(24 * s), joint='curve')
        elif k == 'danger':
            x, y = P(sg['at_xy']); y = clampy(y); x = max(120 * s, min(W - 120 * s, x))
            for r, w_, c in ((92, 14, INK), (92, 9, RED), (62, 10, INK), (62, 6, RED)):
                d.ellipse([x - r * s, y - r * s, x + r * s, y + r * s], outline=c, width=int(w_ * s))
            txt(d, (x, y), '!', font(96 * s), RED, int(7 * s))
        elif k == 'stink':
            x, y = P(sg['at_xy']); y = clampy(y)
            for i in range(3):
                pts = [(x + (i - 1) * 90 * s + 22 * s * math.sin(j * 0.9), y - j * 22 * s) for j in range(9)]
                d.line(pts, fill=INK, width=int(18 * s), joint='curve'); d.line(pts, fill=(150, 200, 60), width=int(10 * s), joint='curve')
        elif k == 'thermo':
            x, y = P(sg['at_xy']); y = clampy(y); x = max(140 * s, min(W - 220 * s, x)); h = 190 * s; w_ = 34 * s
            d.rounded_rectangle([x - w_ / 2, y - h, x + w_ / 2, y], radius=w_ / 2, fill=WHITE, outline=INK, width=int(7 * s))
            d.ellipse([x - w_, y - w_ * 0.4, x + w_, y + w_ * 1.6], fill=RED, outline=INK, width=int(7 * s))
            d.rounded_rectangle([x - w_ / 4, y - h * 0.6, x + w_ / 4, y + 4 * s], radius=w_ / 4, fill=RED)
            txt(d, (x + w_ + 18 * s, y - h * 0.55), sg['text'], font(72 * s), YEL, int(7 * s), anchor='lm')
        elif k == 'bang':
            x, y = P(sg['at_xy']); y = clampy(y)
            for i in range(7):
                a = -math.pi / 2 + (i - 3) * 0.42; r0, r1 = 60 * s, 110 * s
                p, q = (x + r0 * math.cos(a), y + r0 * math.sin(a)), (x + r1 * math.cos(a), y + r1 * math.sin(a))
                d.line([p, q], fill=INK, width=int(16 * s)); d.line([p, q], fill=YEL, width=int(9 * s))
    if 'label' in ov:
        x, y = P(ov['label']['xy']); f = font(92 * s); tw = d.textlength(ov['label']['text'], font=f)
        x = max(tw / 2 + 40 * s, min(W - tw / 2 - 40 * s, x)); y = max(150 * s, min(band[0] - 120 * s, y))
        txt(d, (x, y), ov['label']['text'], f, YEL, int(9 * s))
    if ov.get('caption'):
        txt(d, (W / 2, capy), ov['caption'], font(84 * s), RED if ov.get('red') else WHITE, int(7 * s))
    im = Image.alpha_composite(im, lay).convert('RGB'); return im

for p in sorted(glob.glob(os.path.join(IN, 'K*.png'))):
    k = os.path.basename(p)[:3]
    run(p, OV.get(k, {})).save(os.path.join(OUT, os.path.basename(p).replace('.png', '.jpg')), quality=92); print('POST', k)
