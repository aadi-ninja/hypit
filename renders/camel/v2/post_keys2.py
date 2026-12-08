# Lockopia 2D pass for camel key stills: lowercase white Poppins caption (thin dark outline + soft shadow, ~80 px at 1080,
# centre 72% height), red ALL-CAPS label with white outline beside the object, struck-out myth word, contact sheet.
#   python3 post_keys2.py IN_DIR OUT_DIR
import sys, os, json, glob
from PIL import Image, ImageDraw, ImageFont, ImageFilter
IN, OUT = sys.argv[1], sys.argv[2]; os.makedirs(OUT, exist_ok=True)
HERE = os.path.dirname(os.path.abspath(__file__))
BOLD = os.path.join(HERE, 'assets', 'Poppins-Bold.ttf'); XB = os.path.join(HERE, '..', '..', 'beaver-v2', 'fonts', 'Poppins-ExtraBold.ttf')
XB = XB if os.path.exists(XB) else BOLD
RED = (232, 44, 36); WHITE = (255, 255, 255); INK = (24, 16, 12)

def shadowed(im, draw_fn, blur=6, off=(0, 5), alpha=150):
    sh = Image.new('L', im.size, 0); draw_fn(ImageDraw.Draw(sh), True); sh = sh.filter(ImageFilter.GaussianBlur(blur))
    dark = Image.new('RGB', im.size, (0, 0, 0)); im.paste(dark, off, sh.point(lambda v: v * alpha // 255))
    draw_fn(ImageDraw.Draw(im), False)

sheet = []
for jf in sorted(glob.glob(os.path.join(IN, 'K*.json'))):
    J = json.load(open(jf)); k = J['key']; p = os.path.join(IN, k + '.png')
    if not os.path.exists(p): continue
    im = Image.open(p).convert('RGB')
    if im.width != 1080: im = im.resize((1080, 1920), Image.LANCZOS)
    W, H = im.size
    if J.get('label'):
        txt, (x, y) = J['label']; f = ImageFont.truetype(XB, 74); d = ImageDraw.Draw(im)
        tw = d.textlength(txt, font=f); x = min(max(x * W, tw / 2 + W * 0.08), W - tw / 2 - W * 0.08); y = min(max(y * H, 140), H * 0.64)
        def lab(dd, mask): dd.text((x, y), txt, font=f, fill=255 if mask else RED, stroke_width=9, stroke_fill=255 if mask else WHITE, anchor='mm')
        shadowed(im, lab, blur=5, off=(0, 6), alpha=110)
    if J.get('strike'):
        txt, (x, y) = J['strike']; f = ImageFont.truetype(XB, 70); d = ImageDraw.Draw(im)
        tw = d.textlength(txt, font=f); x = min(max(x * W, tw / 2 + W * 0.08), W - tw / 2 - W * 0.08); y = min(max(y * H, 140), H * 0.64)
        d.text((x, y), txt, font=f, fill=WHITE, stroke_width=6, stroke_fill=INK, anchor='mm'); bb = d.textbbox((x, y), txt, font=f, anchor='mm')
        d.line([(bb[0] - 12, bb[3] + 6), (bb[2] + 12, bb[1] - 6)], fill=WHITE, width=20); d.line([(bb[0] - 12, bb[3] + 6), (bb[2] + 12, bb[1] - 6)], fill=RED, width=12)
    if J.get('cap'):
        f = ImageFont.truetype(BOLD, 80); d = ImageDraw.Draw(im)
        parts = J['cap']; total = sum(d.textlength(t, font=f) for t, c in parts); x0 = W / 2 - total / 2; y = H * 0.72
        def cap(dd, mask):
            x = x0
            for t, c in parts:
                dd.text((x, y), t, font=f, fill=255 if mask else (RED if c == 'r' else WHITE), stroke_width=5, stroke_fill=255 if mask else INK, anchor='lm'); x += dd.textlength(t, font=f)
        shadowed(im, cap, blur=7, off=(0, 6), alpha=140)
    im.save(os.path.join(OUT, k + '.jpg'), quality=92); sheet.append((k, im))
w, h = 270, 480; cols = 7; rows = (len(sheet) + cols - 1) // cols
S = Image.new('RGB', (w * cols + 10 * (cols + 1), (h + 40) * rows + 10), 'white'); d = ImageDraw.Draw(S); f = ImageFont.truetype(BOLD, 22)
for i, (k, im) in enumerate(sheet):
    x = 10 + (i % cols) * (w + 10); y = 10 + (i // cols) * (h + 40); d.text((x, y), k, font=f, fill=INK); S.paste(im.resize((w, h), Image.LANCZOS), (x, y + 30))
S.save(os.path.join(OUT, 'keyframes_sheet.jpg'), quality=90); print('POST', len(sheet))
