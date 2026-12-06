# python3 make_board.py TILES_DIR SETS_DIR REFS_DIR OUT_DIR -> lookboard_cast.jpg, lookboard_sets.jpg
import sys, os
from PIL import Image, ImageDraw, ImageFont
T, S, R, O = sys.argv[1:5]; os.makedirs(O, exist_ok=True)
F = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 26)
FH = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 40)
def tile(path, w, h, label, ref=False):
    im = Image.open(path).convert('RGB'); r = max(w / im.width, h / im.height)
    im = im.resize((int(im.width * r) + 1, int(im.height * r) + 1)); l = (im.width - w) // 2; t = (im.height - h) // 2
    im = im.crop((l, t, l + w, t + h)); d = ImageDraw.Draw(im)
    tw = d.textlength(label, font=F); bg = (40, 90, 160) if ref else (25, 25, 30)
    d.rectangle((0, h - 40, tw + 20, h), fill=bg); d.text((10, h - 36), label, font=F, fill='white')
    return im
def board(rows, out, W=1800, title=''):
    imgs = []
    for heading, items, h in rows:
        n = len(items); w = W // n; row = Image.new('RGB', (W, h + 60), 'white'); d = ImageDraw.Draw(row); d.text((12, 8), heading, font=FH, fill=(20, 20, 20))
        for k, (p, lab, ref) in enumerate(items): row.paste(tile(p, w - 6, h, lab, ref), (k * w + 3, 60))
        imgs.append(row)
    H = sum(i.height for i in imgs) + 80; B = Image.new('RGB', (W, H), 'white'); d = ImageDraw.Draw(B); d.text((12, 15), title, font=FH, fill=(0, 0, 0))
    y = 80
    for i in imgs: B.paste(i, (0, y)); y += i.height
    B.save(out, quality=90); print(out, B.size)
t = lambda n: os.path.join(T, n + '.png'); s = lambda n: os.path.join(S, n + '.png'); r = lambda n: os.path.join(R, n)
board([
  ('Hamster: your refs vs our model', [(r('01_hamster_front.png'), 'REF front', True), (t('03_hamster_front'), 'front', False), (r('02_hamster_side.jpg'), 'REF side', True), (t('02_hamster_side'), 'side', False), (t('01_hamster_threeq'), '3/4', False), (t('04_hamster_back'), 'back', False)], 300),
  ('Cheek pouches stuffed full + moods', [(t('05_pouch_full'), 'pouches full 3/4', False), (t('06_pouch_front'), 'pouches full front', False), (t('07_happy'), 'happy', False), (t('08_scared'), 'scared', False), (t('09_determined'), 'determined', False)], 360),
  ('Large whip snake: your refs vs our model', [(r('04_snake_head.jpg'), 'REF head', True), (t('11_snake_head_side'), 'head side', False), (r('03_snake_tongue.jpg'), 'REF tongue', True), (t('12_snake_head_threeq'), 'head 3/4, tongue', False)], 360),
  ('', [(r('05_snake_full.jpg'), 'REF body', True), (t('10_snake_full'), 'full body (2 m)', False), (r('06_snake_raised.jpg'), 'REF raised', True), (t('13_snake_raised'), 'head raised', False), (t('14_size_vs_snake'), 'size: 15 cm vs 2 m', False)], 360),
], os.path.join(O, 'lookboard_cast.jpg'), title='Hamster vs whip snake - look board v1: cast')
board([
  ('Field (Syria, wheat stubble after harvest), day', [(s('S1_field_wide'), 'wide: margin + wheat', False), (s('S2_field_low'), 'her eye level', False), (s('S3_escape_route'), 'escape route', False), (s('S4_hole'), 'door: 5 cm, straight down', False), (r('07_hole_peek.jpg'), 'REF door', True)], 560),
  ('Burrow cutaway + cold dawn (early shift)', [(r('08_burrow_cutaway.png'), 'REF burrow', True), (s('S7_burrow_cutaway'), 'shaft, plug, pantry, nest', False), (s('S8_pantry_close'), 'pantry', False), (s('S5_cold_dawn'), 'cold dawn wide', False), (s('S6_cold_dawn_low'), 'cold dawn + frost', False)], 560),
], os.path.join(O, 'lookboard_sets.jpg'), title='Hamster vs whip snake - look board v1: sets')
