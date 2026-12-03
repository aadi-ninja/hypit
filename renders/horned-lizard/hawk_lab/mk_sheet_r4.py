import sys
from PIL import Image, ImageDraw, ImageFont
S, PREV, PHOTO, OPEN, OUT = sys.argv[1:6]
f = lambda i: Image.open('%s/f_%05d.jpg' % (S, i)).convert('RGB')
try: fnt = ImageFont.truetype('arialbd.ttf', 28)
except Exception: fnt = ImageFont.load_default()
T = [(f(1).crop((100, 600, 950, 1450)), 'r4 face 3/4'), (f(2).crop((0, 560, 850, 1410)), 'r4 profile'), (f(14).crop((115, 560, 965, 1410)), 'r4 front'),
     (f(15).crop((115, 560, 965, 1410)), 'r4 from below'), (Image.open(PHOTO).convert('RGB').crop((40, 200, 460, 620)), 'aadi photo (head)'),
     (Image.open(PREV).convert('RGB').crop((0, 560, 850, 1410)), 'before: r3 profile'), (Image.open(OPEN).convert('RGB').crop((0, 560, 850, 1410)), 'jaw hinge test (open)')]
sheet = Image.new('RGB', (700 * 4, 1400 + 50), 'white'); d = ImageDraw.Draw(sheet)
for k, (im, t) in enumerate(T):
    x, y = (k % 4) * 700, (k // 4) * 725
    sheet.paste(im.resize((700, 700)), (x, y + 25)); d.rectangle((x, y + 25, x + len(t) * 16 + 16, y + 65), fill='white'); d.text((x + 8, y + 30), t, fill='black', font=fnt)
sheet.save(OUT, quality=88); print(sheet.size)
