# Captions + 3D-anchored labels on the KEY stills (Lockopia rules), plus the contact sheet.
#   python3 post_kshots.py RAW_DIR OUT_DIR
# Caption: lowercase white Poppins Bold ~80 px at 1080 wide, thin black outline + soft shadow, centre at 0.72 H, problem words red.
# Label: red ALL-CAPS with a white outline, beside its object (2D anchor from kshots.py), kept inside the safe area and above the caption band.
import sys, os, json, glob
from PIL import Image, ImageDraw, ImageFont, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__))
FONT = os.path.normpath(os.path.join(HERE, '..', '..', 'beaver-v2', 'fonts', 'Poppins-Bold.ttf'))
FONTX = os.path.normpath(os.path.join(HERE, '..', '..', 'beaver-v2', 'fonts', 'Poppins-ExtraBold.ttf'))
RED = (236, 38, 38); WHITE = (255, 255, 255); BLACK = (0, 0, 0)

def caption(im, text, red_words, y_frac=0.72):
    W, H = im.size; s = W / 1080; f = ImageFont.truetype(FONT, int(84 * s)); words = text.lower().split()
    reds = set(w.lower() for w in red_words)
    sp = f.getlength(' '); widths = [f.getlength(w) for w in words]; total = sum(widths) + sp * (len(words) - 1)
    if total > W * 0.88:      # two lines
        half = len(words) // 2 + len(words) % 2; lines = [words[:half], words[half:]]
    else: lines = [words]
    lh = int(98 * s); y0 = int(H * y_frac - lh * len(lines) / 2)
    shadow = Image.new('RGBA', im.size, (0, 0, 0, 0)); ds = ImageDraw.Draw(shadow); d = ImageDraw.Draw(im)
    for li, ln in enumerate(lines):
        tw = sum(f.getlength(w) for w in ln) + sp * (len(ln) - 1); x = (W - tw) / 2; y = y0 + li * lh
        for w in ln:
            ds.text((x + 4 * s, y + 6 * s), w, font=f, fill=(0, 0, 0, 150))
            x += f.getlength(w) + sp
    im.alpha_composite(shadow.filter(ImageFilter.GaussianBlur(6 * s)))
    for li, ln in enumerate(lines):
        tw = sum(f.getlength(w) for w in ln) + sp * (len(ln) - 1); x = (W - tw) / 2; y = y0 + li * lh
        for w in ln:
            d.text((x, y), w, font=f, fill=RED if w.strip('.,!') in reds or w in reds else WHITE, stroke_width=int(5 * s), stroke_fill=BLACK)
            x += f.getlength(w) + sp

def label(im, text, xy):
    W, H = im.size; s = W / 1080; f = ImageFont.truetype(FONTX, int(56 * s)); d = ImageDraw.Draw(im)
    tw = f.getlength(text); th = int(60 * s)
    x = xy[0] * W - tw / 2; y = xy[1] * H - th
    m = 60 * s; x = min(max(x, m), W - m - tw); y = min(max(y, 140 * s), H * 0.64 - th)
    d.text((x, y), text, font=f, fill=RED, stroke_width=int(7 * s), stroke_fill=WHITE)

def main(raw, out):
    os.makedirs(out, exist_ok=True); tiles = []
    for js in sorted(glob.glob(os.path.join(raw, 'K*.json'))):
        k = os.path.basename(js)[:3]; meta = json.load(open(js))
        im = Image.open(os.path.join(raw, k + '.png')).convert('RGBA')
        for t, xy in meta['labels']: label(im, t, xy)
        caption(im, meta['cap'], meta.get('red', []))
        im = im.convert('RGB'); im.save(os.path.join(out, k + '.jpg'), quality=92); tiles.append((k, meta, im))
    tw, th = 360, 640; cols = 8; rows = (len(tiles) + cols - 1) // cols
    S = Image.new('RGB', (tw * cols, (th + 44) * rows), (24, 24, 28)); d = ImageDraw.Draw(S); f = ImageFont.truetype(FONT, 24)
    for i, (k, meta, im) in enumerate(tiles):
        x, y = (i % cols) * tw, (i // cols) * (th + 44)
        S.paste(im.resize((tw, th)), (x, y + 44))
        m, sec = divmod(meta['t'], 60); d.text((x + 8, y + 8), '%s  %d:%04.1f  %s' % (k, m, sec, meta['id'][4:].replace('_', ' ')), font=f, fill=WHITE)
    S.save(os.path.join(out, 'keyframes_sheet.jpg'), quality=90)

if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
