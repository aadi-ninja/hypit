# v012 vs v013: leopard turnaround side + front side-by-side, and a pixel diff of every sheet.
# usage: python compare_v012_v013.py <out_v012> <out_v013> <dest>
import sys, os, json
from PIL import Image, ImageDraw, ImageChops, ImageFont
import numpy as np
A, B, D = sys.argv[1:4]; os.makedirs(D, exist_ok=True)
try: font = ImageFont.truetype('arialbd.ttf', 28)
except Exception: font = ImageFont.load_default()

def lab(im, t):
    d = ImageDraw.Draw(im); d.rectangle((0, 0, 8 + 16 * len(t), 40), fill=(0, 0, 0)); d.text((6, 4), t, fill=(255, 255, 0), font=font); return im

# characters_turnaround.jpg: 5 columns x 3 rows; leopard is the last row, side = col 0, front = col 1
ta, tb = Image.open(os.path.join(A, 'characters_turnaround.jpg')), Image.open(os.path.join(B, 'characters_turnaround.jpg'))
W, H = ta.size; cw, rh = W // 5, H // 3
tiles = []
for col, nm in ((0, 'SIDE'), (1, 'FRONT')):
    box = (col * cw, 2 * rh, (col + 1) * cw, 3 * rh)
    ca, cb = ta.crop(box).resize((cw * 2, rh * 2), Image.LANCZOS), tb.crop(box).resize((cw * 2, rh * 2), Image.LANCZOS)
    tiles += [lab(ca, f'v012 LEOPARD {nm}'), lab(cb, f'v013 LEOPARD {nm}')]
g = Image.new('RGB', (cw * 4, rh * 4), 'white')
for i, t in enumerate(tiles): g.paste(t, ((i % 2) * cw * 2, (i // 2) * rh * 2))
g.save(os.path.join(D, 'leopard_v012_vs_v013_side_front.jpg'), quality=92)

R = {}
for f in sorted(os.listdir(B)):
    if not f.endswith('.jpg') or not os.path.exists(os.path.join(A, f)): continue
    a, b = Image.open(os.path.join(A, f)).convert('RGB'), Image.open(os.path.join(B, f)).convert('RGB')
    if a.size != b.size: R[f] = {'size_v012': a.size, 'size_v013': b.size}; a = a.resize(b.size)
    d = np.asarray(ImageChops.difference(a, b), float).max(2)
    R[f] = {**R.get(f, {}), 'mean_abs_diff': round(float(d.mean()), 2), 'pct_px_changed_gt16': round(float((d > 16).mean() * 100), 1)}
    heat = np.clip(d * 4, 0, 255).astype(np.uint8)          # x4 so small changes show
    over = Image.blend(b.convert('L').convert('RGB'), Image.merge('RGB', (Image.fromarray(heat), Image.new('L', b.size), Image.new('L', b.size))), 0.6)
    over.save(os.path.join(D, 'diff_' + f), quality=88)
json.dump(R, open(os.path.join(D, 'sheet_diffs.json'), 'w'), indent=1)
for k, v in R.items(): print(k, v)
