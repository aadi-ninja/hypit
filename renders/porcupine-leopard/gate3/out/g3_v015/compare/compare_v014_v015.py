# v014 vs v015: leopard face (front from the turnaround sheet, three-quarter close-up turn f121, side close-up turn f125),
# leopard legs (turnaround side + three-quarter, 2x), and a pixel diff of every sheet vs v014.
import os, json
from PIL import Image, ImageDraw, ImageFont, ImageChops
import numpy as np
G = r'D:\renders\porcupine-leopard\gates'; OUT = r'D:\renders\porcupine-leopard\hypit\renders\porcupine-leopard\gate3\out'
D = os.path.join(G, 'g3_v015', 'compare'); os.makedirs(D, exist_ok=True); V = ('g3_v014', 'g3_v015')
try: font = ImageFont.truetype('arialbd.ttf', 30)
except Exception: font = ImageFont.load_default()
def lab(im, t):
    d = ImageDraw.Draw(im); d.rectangle((0, 0, 20 + 17 * len(t), 44), fill=(0, 0, 0)); d.text((8, 5), t, fill=(255, 255, 0), font=font); return im
def sheet_tile(v, col, row=2, scale=2):
    t = Image.open(os.path.join(OUT, v, 'characters_turnaround.jpg')); W, H = t.size; cw, rh = W // 5, H // 3
    return t.crop((col * cw, row * rh, (col + 1) * cw, (row + 1) * rh)).resize((cw * scale, rh * scale), Image.LANCZOS)
def grid(rows, path):
    w, h = rows[0][0].size; g = Image.new('RGB', (w * len(rows[0]), h * len(rows)))
    for r, tiles in enumerate(rows):
        for i, t in enumerate(tiles): g.paste(t.resize((w, h)), (i * w, r * h))
    g.save(path, quality=92)
# face: front (sheet col 1, cropped to the head), three-quarter f121, side f125
face = []
for v in V:
    fr = sheet_tile(v, 1, scale=4); fw, fh = fr.size; fr = fr.crop((int(fw * .3), int(fh * .15), int(fw * .7), int(fh * .55))).resize((800, 450))
    face.append([lab(fr, v[3:] + ' face FRONT'),
                 lab(Image.open(os.path.join(G, v, 'turn', 'f_00121.jpg')).convert('RGB').resize((800, 450)), v[3:] + ' face 3/4 f121'),
                 lab(Image.open(os.path.join(G, v, 'turn', 'f_00125.jpg')).convert('RGB').resize((800, 450)), v[3:] + ' face SIDE f125')])
grid(face, os.path.join(D, 'leopard_face_front_34_side_v014_v015.jpg'))
legs = [[lab(sheet_tile(v, c, scale=2), f'{v[3:]} {n}') for c, n in ((0, 'SIDE'), (2, 'THREE Q'))] for v in V]
grid(legs, os.path.join(D, 'leopard_legs_side_34_v014_v015.jpg'))
R = {}; A, B = os.path.join(OUT, V[0]), os.path.join(OUT, V[1])
for f in sorted(os.listdir(B)):
    if not f.endswith('.jpg') or not os.path.exists(os.path.join(A, f)): continue
    a, b = Image.open(os.path.join(A, f)).convert('RGB'), Image.open(os.path.join(B, f)).convert('RGB')
    if a.size != b.size: a = a.resize(b.size)
    d = np.asarray(ImageChops.difference(a, b), float).max(2)
    R[f] = {'mean_abs_diff_vs_v014': round(float(d.mean()), 2), 'pct_px_changed_gt16': round(float((d > 16).mean() * 100), 1)}
    heat = Image.fromarray(np.clip(d * 4, 0, 255).astype(np.uint8))
    Image.blend(b.convert('L').convert('RGB'), Image.merge('RGB', (heat, Image.new('L', b.size), Image.new('L', b.size))), 0.6).save(os.path.join(D, 'diff_v014_v015_' + f), quality=88)
json.dump(R, open(os.path.join(D, 'sheet_diffs_vs_v014.json'), 'w'), indent=1)
for k, v in R.items(): print(k, v)
