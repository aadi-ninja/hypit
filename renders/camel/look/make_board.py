# python3 make_board.py TILES_DIR REFS_DIR OUT_DIR -> lookboard_cast.jpg, lookboard_sets.jpg
import sys, os
from PIL import Image, ImageDraw, ImageFont
T, R, O = sys.argv[1:4]; os.makedirs(O, exist_ok=True)
F = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 24)
FH = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 38)
def tile(path, w, h, label, ref=False):
    im = Image.open(path).convert('RGB'); r = max(w / im.width, h / im.height)
    im = im.resize((int(im.width * r) + 1, int(im.height * r) + 1), Image.LANCZOS); l = (im.width - w) // 2; t = (im.height - h) // 2
    im = im.crop((l, t, l + w, t + h)); d = ImageDraw.Draw(im)
    tw = d.textlength(label, font=F); bg = (40, 90, 160) if ref else (25, 25, 30)
    d.rectangle((0, h - 36, tw + 18, h), fill=bg); d.text((9, h - 33), label, font=F, fill='white')
    return im
def board(rows, out, W=1800, title=''):
    imgs = []
    for heading, items, h in rows:
        n = len(items); w = W // n; top = 56 if heading else 6
        row = Image.new('RGB', (W, h + top), 'white'); d = ImageDraw.Draw(row)
        if heading: d.text((12, 6), heading, font=FH, fill=(20, 20, 20))
        for k, (p, lab, ref) in enumerate(items): row.paste(tile(p, w - 6, h, lab, ref), (k * w + 3, top))
        imgs.append(row)
    H = sum(i.height for i in imgs) + 76; B = Image.new('RGB', (W, H), 'white'); d = ImageDraw.Draw(B); d.text((12, 14), title, font=FH, fill=(0, 0, 0))
    y = 76
    for i in imgs: B.paste(i, (0, y)); y += i.height
    B.save(out, quality=90); print(out, B.size)
t = lambda n: (os.path.join(T, n + '.png')); r = lambda n: os.path.join(R, n + '.png')
board([
  ('Start form: the first ancestor (Protylopus, 0.8 m)', [(r('01_ancestor_protylopus'), 'REF ancestor', True), (t('05_anc_side'), 'side', False), (t('06_anc_threeq'), '3/4', False),
                                                         (t('07_anc_front'), 'front', False), (t('19_anc_foot'), 'four little toes', False), (t('18_anc_scared'), 'scared', False)], 300),
  ('End form: one-hump dromedary (1.9 m at the shoulder)', [(r('02_camel_side_1'), 'REF side', True), (t('01_camel_side'), 'side', False), (r('03_camel_side_2'), 'REF side 2', True),
                                                           (t('02_camel_threeq'), '3/4', False), (t('03_camel_front'), 'front', False), (t('04_camel_back'), 'back', False)], 300),
  ('Upgrades up close: your refs vs our model', [(r('04_foot_two_toes'), 'REF foot', True), (t('12_foot'), 'sand shoe', False), (r('07_eye_lashes'), 'REF lashes', True), (t('10_eye_lashes'), 'two rows of lashes', False)], 360),
  ('', [(r('05_face_nostril_slits'), 'REF nostrils', True), (t('11_nose_lips'), 'slit nose + split lip', False), (r('06_face_lips_front'), 'REF lips', True), (t('08_head_side'), 'head side', False)], 360),
  ('Moods, hunger, size', [(t('13_happy'), 'happy', False), (t('14_scared'), 'scared', False), (t('15_determined'), 'determined', False),
                          (t('16_skinny_hump_gone'), 'ribs show, hump used up', False), (t('17_size'), 'size: ancestor vs camel', False)], 340),
], os.path.join(O, 'lookboard_cast.jpg'), title='Camel from scratch - look board v3: cast')
board([
  ('Sahara: day, hot sand, sunset', [(r('12_dunes_golden'), 'REF dunes', True), (t('S1_sahara_wide'), 'ancestor dropped in', False), (t('S2_hot_sand_low'), 'hot sand, low', False),
                                    (t('S3_camel_day'), 'camel, midday', False), (r('13_acacia_sunset_dunes'), 'REF sunset', True), (t('S4_sunset_dunes'), 'sunset', False)], 520),
  ('Cold night, sandstorm, drought, thorn tree', [(t('S5_cold_night'), 'cold night (heat out)', False), (r('14_sandstorm_wall'), 'REF storm', True), (t('S6_sandstorm'), 'sandstorm wall', False),
                                                 (t('S7_drought'), 'plants dried up', False), (r('15_acacia_tree'), 'REF acacia', True), (t('S8_acacia'), 'acacia, neck up', False)], 520),
  ('Thorns, water, inside the body', [(r('10_lips_thorn_branch'), 'REF thorns', True), (t('S9_thorns_close'), 'thorn twig close-up', False), (t('S10_waterhole'), 'waterhole drink', False),
                                     (r('08_hump_fat_infographic'), 'REF fat look', True), (t('S11_hump_fat_xray'), 'hump = fat', False), (r('11_blood_oval_cells'), 'REF cells', True), (t('S12_blood_vein'), 'round jam vs ovals', False)], 520),
], os.path.join(O, 'lookboard_sets.jpg'), title='Camel from scratch - look board v3: sets')
