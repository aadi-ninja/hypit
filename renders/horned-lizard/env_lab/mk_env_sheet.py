import sys, glob
from PIL import Image, ImageDraw, ImageFont
S, BV, OUT = sys.argv[1:4]
B = sorted(glob.glob(BV + '/*.png'))
names = ['wide', 'her eye level (camo dirt)', 'high 3/4', 'v004 shot: ants (18.9 s)', 'v004 shot: grab (55.1 s)', 'v004 shot: cutaway (61.3 s)', 'v004 shot: blood (65.6 s)', 'low angle to the hot sun']
try: fnt = ImageFont.truetype('arialbd.ttf', 26)
except Exception: fnt = ImageFont.load_default()
W, H = 450, 800; sheet = Image.new('RGB', (W * 2 * 4, (H + 40) * 2), 'white'); d = ImageDraw.Draw(sheet)
for k in range(8):
    x, y = (k % 4) * 2 * W, (k // 4) * (H + 40)
    sheet.paste(Image.open('%s/f_%05d.jpg' % (S, k + 1)).convert('RGB').resize((W, H)), (x, y + 40))
    sheet.paste(Image.open(B[k % len(B)]).convert('RGB').resize((W, H)), (x + W, y + 40))
    d.text((x + 6, y + 6), 'v005 ' + names[k], fill='black', font=fnt); d.text((x + W + 6, y + 6), 'beaver ' + __import__('os').path.basename(B[k % len(B)])[:-4], fill='black', font=fnt)
sheet.save(OUT, quality=86); print(sheet.size)
