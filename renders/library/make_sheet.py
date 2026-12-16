# Stitch the per-row renders from build_library.py into one labelled contact sheet.
#   python make_sheet.py [out_dir]   -> <out_dir>/library_sheet.png and renders/library/library_sheet.jpg (< 1 MB)
import json, os, sys
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = sys.argv[1] if len(sys.argv) > 1 else 'D:/renders/library'
tiles = json.load(open(os.path.join(OUT, '_rows.json')))
F = ImageFont.truetype(r'C:\Windows\Fonts\arialbd.ttf', 22); H = ImageFont.truetype(r'C:\Windows\Fonts\ariblk.ttf', 30)
rows = []
for name, path, labs in tiles:
    im = Image.open(path).convert('RGB'); W, Hh = im.size
    band = Image.new('RGB', (W, Hh + 90), (250, 247, 240)); band.paste(im, (0, 50)); d = ImageDraw.Draw(band)
    d.text((16, 8), name, font=H, fill=(30, 22, 16))
    for label, px in labs: d.text((px * W, Hh + 60), label, font=F, fill=(60, 45, 35), anchor='mm')
    rows.append(band)
sheet = Image.new('RGB', (rows[0].width, sum(r.height for r in rows)), (250, 247, 240)); y = 0
for r in rows: sheet.paste(r, (0, y)); y += r.height
sheet.save(os.path.join(OUT, 'library_sheet.png'))
small = sheet.resize((sheet.width * 3 // 4, sheet.height * 3 // 4)); q = 85
while True:
    small.save(os.path.join(HERE, 'library_sheet.jpg'), quality=q)
    if os.path.getsize(os.path.join(HERE, 'library_sheet.jpg')) < 950_000 or q < 40: break
    q -= 10
print('sheet', sheet.size, os.path.getsize(os.path.join(HERE, 'library_sheet.jpg')))
