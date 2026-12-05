# Look board sheets (wombat format): refs with a blue border first, then our tiles.
#   python make_board.py CAST_DIR SETS_DIR REFS_DIR OUT_DIR
import sys, os
from PIL import Image, ImageDraw, ImageFont
CAST, SETS, REFS, OUT = sys.argv[1:5]; os.makedirs(OUT, exist_ok=True)
try: F = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 30)
except Exception: F = ImageFont.load_default()
T = 320; PAD = 10; BLUE = (40, 110, 210)

def tile(path, ref=False, w=T, h=T):
    im = Image.open(path).convert('RGB'); im.thumbnail((w, h)); c = Image.new('RGB', (w, h), 'white')
    c.paste(im, ((w - im.width) // 2, (h - im.height) // 2))
    if ref: ImageDraw.Draw(c).rectangle([0, 0, w - 1, h - 1], outline=BLUE, width=5)
    return c

def sheet(rows, fn, w=T, h=T):
    W = PAD + max(len(r[1]) for r in rows) * (w + PAD); H = sum(50 + h + PAD for _ in rows) + PAD
    S = Image.new('RGB', (W, H), (243, 238, 232)); d = ImageDraw.Draw(S); y = PAD
    for title, items in rows:
        d.text((PAD, y + 8), title, fill=(30, 30, 30), font=F); y += 50; x = PAD
        for p, ref in items:
            if os.path.exists(p): S.paste(tile(p, ref, w, h), (x, y))
            x += w + PAD
        y += h + PAD
    S.save(os.path.join(OUT, fn), quality=90); print('saved', fn, S.size)

R = lambda f: (os.path.join(REFS, f), True); C = lambda f: (os.path.join(CAST, f + '.png'), False); S_ = lambda f: (os.path.join(SETS, f + '.png'), False)
sheet([('WORKER (blue = your ref, rest = ours). Blind: eyelids shut, mood in brows', [R('aadi/05_worker_macro.jpg'), C('01_worker_side'), C('02_worker_threeq'), C('03_worker_front'), C('04_worker_happy'), C('05_worker_scared'), C('06_worker_determined')]),
       ('SOLDIER: big red-brown head, black crossing jaws', [R('soldier.jpg'), C('07_soldier_side'), C('08_soldier_threeq'), C('09_soldier_face')]),
       ('QUEEN (open eyes) + WINGED NEW QUEEN', [R('aadi/04_queen_chamber.jpg'), C('11_queen_threeq'), C('12_queen_face'), R('comb.webp'), C('10_alate_threeq')]),
       ('AARDVARK ("Africa\'s anteater")', [R('aadi/01_aardvark_face.jpg'), R('aadi/02_aardvark_standing.jpg'), C('13_aardvark_side'), C('14_aardvark_threeq'), C('15_aardvark_front'), C('16_aardvark_face')])],
      'lookboard_cast_v1.jpg')
sheet([('MOUND + SAVANNA (blue = your refs)', [R('aadi/06_mound_sunset.jpg'), R('aadi/07_mound_red.jpg'), S_('S1_savanna_wide'), S_('S2_mound_close'), S_('S6_aardvark_scale')]),
       ('INSIDE: cutaway, fungus farm, royal chamber', [R('comb.webp'), R('aadi/04_queen_chamber.jpg'), S_('S3_cutaway'), S_('S4_fungus_farm'), S_('S5_royal_chamber')])],
      'lookboard_sets_v1.jpg', w=300, h=533)
