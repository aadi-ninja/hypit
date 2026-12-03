import sys
from PIL import Image, ImageDraw, ImageFont
S = sys.argv[1]; PREV = sys.argv[2]; PHOTO = sys.argv[3]; OUT = sys.argv[4]; TAG = sys.argv[5]
f = lambda i: Image.open('%s/f_%05d.jpg' % (S, i)).convert('RGB')
ph = Image.open(PHOTO).convert('RGB')
try: fnt = ImageFont.truetype('arialbd.ttf', 30)
except Exception: fnt = ImageFont.load_default()
row1 = [(f(1).crop((100, 600, 950, 1450)), TAG + ' face 3/4'), (f(2).crop((0, 560, 850, 1410)), TAG + ' face profile'),
        (ph.crop((40, 200, 460, 620)), 'aadi photo (head)'), (Image.open(PREV).convert('RGB').crop((0, 560, 850, 1410)), 'before: r2 profile')]
row1 = [(im.resize((700, 700)), t) for im, t in row1]
def h(im, H=910): return im.resize((int(im.width * H / im.height), H))
row2 = [(h(f(3).crop((90, 250, 990, 1850))), 'perched 3/4'), (h(f(4).crop((90, 250, 990, 1850))), 'side'), (h(f(5).crop((90, 250, 990, 1850))), 'front'),
        (h(f(6).crop((0, 300, 1080, 1400))), 'flight from below'), (h(f(7).crop((0, 300, 1080, 1400))), 'flight from above'), (h(ph), 'aadi photo')]
W = max(sum(i.width for i, _ in row1), sum(i.width for i, _ in row2)); sheet = Image.new('RGB', (W, 700 + 910 + 60 + 700), 'white'); d = ImageDraw.Draw(sheet)
x = 0
for im, t in row1: sheet.paste(im, (x, 0)); d.rectangle((x, 0, x + len(t) * 17 + 16, 44), fill='white'); d.text((x + 8, 6), t, fill='black', font=fnt); x += im.width
x = 0
for im, t in row2: sheet.paste(im, (x, 760)); d.text((x + 8, 716), t, fill='black', font=fnt); x += im.width
row3 = [(f(8), 'wing joint, below (close)'), (f(9), 'wing joint, above (close)'), (f(10), 'mid-flap up, below'), (f(11), 'mid-flap up, above'), (f(12), 'mid-flap down, below'), (f(13), 'mid-flap down, above')]
x = 0
for im, t in row3:
    im = h(im.crop((0, 300, 1080, 1400)), 640); sheet.paste(im, (x, 1730)); d.text((x + 8, 1686), t, fill='black', font=fnt); x += im.width
sheet.save(OUT, quality=88); print(sheet.size)
