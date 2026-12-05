# Compose the look board: aadi's refs (blue frame) beside our models. python make_board.py CAST_DIR SET_DIR REF_DIR OUT_DIR
import sys, os
from PIL import Image, ImageDraw, ImageFont, ImageEnhance
C, S, R, O = sys.argv[1:5]
F = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 30)
F2 = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 22)
BG = (243, 238, 231); BLUE = (40, 110, 210)
def night(im):     # night grade: deep moonlit blue, value ~0.4 (porcupine lesson), animals still readable
    im = im.convert('RGB'); r, g, b = im.split()
    r = r.point(lambda v: v * 0.42); g = g.point(lambda v: v * 0.55); b = b.point(lambda v: min(255, v * 0.85 + 18))
    return ImageEnhance.Contrast(Image.merge('RGB', (r, g, b))).enhance(1.08)
def fit(im, w, h, bg=(255, 255, 255)):
    im = im.convert('RGB'); im.thumbnail((w, h)); c = Image.new('RGB', (w, h), bg); c.paste(im, ((w - im.width) // 2, (h - im.height) // 2)); return c
def sheet(rows, tw, th, out, title):
    pad = 14; cols = max(len(r[1]) for r in rows)
    W = pad + cols * (tw + pad); Hh = 60 + sum(50 + th + 34 + pad for _ in rows)
    sh = Image.new('RGB', (W, Hh), BG); d = ImageDraw.Draw(sh); d.text((pad, 14), title, font=F, fill=(30, 30, 30)); y = 60
    for label, tiles in rows:
        d.text((pad, y + 8), label, font=F, fill=(30, 30, 30)); y += 50
        for i, (path, cap, ref, fx) in enumerate(tiles):
            x = pad + i * (tw + pad); im = Image.open(path)
            if fx == 'night': im = night(im)
            sh.paste(fit(im, tw, th), (x, y))
            if ref: d.rectangle((x - 3, y - 3, x + tw + 2, y + th + 2), outline=BLUE, width=5)
            d.text((x + 2, y + th + 6), cap, font=F2, fill=BLUE if ref else (60, 60, 60))
        y += th + 34 + pad
    sh.save(out, quality=90); print(out, sh.size)
r = lambda n: os.path.join(R, n); c = lambda n: os.path.join(C, n + '.png'); s = lambda n: os.path.join(S, n + '.png')
sheet([
 ('TIGER PISTOL SHRIMP (Alpheus bellulus)  ~4.5 cm', [(r('01_shrimp_tiger_top.png'), 'ref 01 (model)', 1, 0), (r('04_claw_spotted_closeup.png'), 'ref 04 (claw shape)', 1, 0),
   (c('shrimp_top34'), 'top 3/4 (as ref 01)', 0, 0), (c('shrimp_side'), 'side: big claw = her right', 0, 0), (c('shrimp_front'), 'front: big + small claw', 0, 0), (c('shrimp_claw_open'), 'claw cocked open', 0, 0)]),
 ('YELLOW WATCHMAN GOBY (Cryptocentrus cinctus)  ~8.5 cm', [(r('06_goby_side.png'), 'ref 06', 1, 0), (r('09_goby_shrimp_antenna.png'), 'ref 09 (feeler on goby)', 1, 0),
   (c('goby_side'), 'side', 0, 0), (c('goby_34'), '3/4', 0, 0), (c('goby_face'), 'face', 0, 0), (c('pair_antenna'), 'her feeler on his tail', 0, 0)]),
 ('SPOTTED SNAKE EEL (Myrichthys maculosus)  ~1 m', [(r('10_snake_eel_spotted.png'), 'ref 10', 1, 0), (r('11_snake_eel_in_sand_night.png'), 'ref 11 (head)', 1, 0),
   (c('eel_top'), 'whole body from above', 0, 0), (c('eel_head'), 'head: pointed snout, tube nostrils', 0, 0), (c('scale'), 'scale: eel head vs goby + shrimp', 0, 0)]),
], 420, 420, os.path.join(O, 'lookboard_cast_v1.jpg'), 'PISTOL SHRIMP  look board v1: cast  (blue = your ref, rest = ours)')
sheet([
 ('SETS  (9:16 film frames)', [(r('12_reef_sand_flat.png'), 'ref 12', 1, 0), (r('13_sand_ripples_caustics.png'), 'ref 13', 1, 0), (r('07_goby_in_burrow.png'), 'ref 07 (door)', 1, 0),
   (s('set_wide_day'), 'sand flat, surface above', 0, 0), (s('set_door_close'), 'burrow door: goby on watch', 0, 0), (s('set_look_up'), 'looking up: surface window', 0, 0)]),
 ('CUTAWAY + NIGHT', [(r('05_shrimp_at_burrow.png'), 'ref 05', 1, 0), (r('14_night_mood.png'), 'ref 14 (night mood)', 1, 0),
   (s('set_cutaway'), 'see-through sand: tunnel', 0, 0), (s('set_night_wide'), 'night sand flat', 0, 'night'), (s('set_night_sealed'), 'night: door sealed with sand', 0, 'night')]),
], 300, 533, os.path.join(O, 'lookboard_sets_v1.jpg'), 'PISTOL SHRIMP  look board v1: sets  (blue = your ref, rest = ours)')
