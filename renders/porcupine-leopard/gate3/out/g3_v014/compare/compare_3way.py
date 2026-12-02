# v012 / v013 / v014 leopard face at turn f121 and leopard front view (turnaround sheet), plus sheet pixel diff v013 -> v014.
import os, json
from PIL import Image, ImageDraw, ImageFont, ImageChops
import numpy as np
G = r'D:\renders\porcupine-leopard\gates'; OUT = r'D:\renders\porcupine-leopard\hypit\renders\porcupine-leopard\gate3\out'
D = os.path.join(G, 'g3_v014', 'compare'); os.makedirs(D, exist_ok=True)
V = ('g3_v012', 'g3_v013', 'g3_v014')
try: font = ImageFont.truetype('arialbd.ttf', 30)
except Exception: font = ImageFont.load_default()
def lab(im, t):
    d = ImageDraw.Draw(im); d.rectangle((0, 0, 20 + 17 * len(t), 44), fill=(0, 0, 0)); d.text((8, 5), t, fill=(255, 255, 0), font=font); return im
# face f121 (1600x900 each) -> 3 across at half size
ims = [lab(Image.open(os.path.join(G, v, 'turn', 'f_00121.jpg')).convert('RGB').resize((800, 450)), v[3:] + ' face f121') for v in V]
g = Image.new('RGB', (2400, 450)); [g.paste(im, (i * 800, 0)) for i, im in enumerate(ims)]; g.save(os.path.join(D, 'leopard_face_f121_v012_v013_v014.jpg'), quality=92)
# front + side views from characters_turnaround.jpg (5 cols x 3 rows, leopard last row)
rows = []
for col, nm in ((1, 'FRONT'), (0, 'SIDE')):
    tiles = []
    for v in V:
        t = Image.open(os.path.join(OUT, v, 'characters_turnaround.jpg')); W, H = t.size; cw, rh = W // 5, H // 3
        tiles.append(lab(t.crop((col * cw, 2 * rh, (col + 1) * cw, 3 * rh)).resize((cw * 2, rh * 2), Image.LANCZOS), f'{v[3:]} {nm}'))
    rows.append(tiles)
g = Image.new('RGB', (cw * 6, rh * 4))
for r, tiles in enumerate(rows):
    for i, t in enumerate(tiles): g.paste(t, (i * cw * 2, r * rh * 2))
g.save(os.path.join(D, 'leopard_front_side_v012_v013_v014.jpg'), quality=92)
R = {}
A, B = os.path.join(OUT, 'g3_v013'), os.path.join(OUT, 'g3_v014')
for f in sorted(os.listdir(B)):
    if not f.endswith('.jpg') or not os.path.exists(os.path.join(A, f)): continue
    a, b = Image.open(os.path.join(A, f)).convert('RGB'), Image.open(os.path.join(B, f)).convert('RGB')
    if a.size != b.size: a = a.resize(b.size)
    d = np.asarray(ImageChops.difference(a, b), float).max(2)
    R[f] = {'mean_abs_diff_vs_v013': round(float(d.mean()), 2), 'pct_px_changed_gt16': round(float((d > 16).mean() * 100), 1)}
    heat = Image.fromarray(np.clip(d * 4, 0, 255).astype(np.uint8))
    Image.blend(b.convert('L').convert('RGB'), Image.merge('RGB', (heat, Image.new('L', b.size), Image.new('L', b.size))), 0.6).save(os.path.join(D, 'diff_v013_v014_' + f), quality=88)
json.dump(R, open(os.path.join(D, 'sheet_diffs_vs_v013.json'), 'w'), indent=1)
for k, v in R.items(): print(k, v)
