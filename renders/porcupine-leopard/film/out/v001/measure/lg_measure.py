import json, numpy as np
from PIL import Image, ImageDraw
import sys; sys.path.insert(0, r'D:\renders\porcupine-leopard\gates\g3_v014')
def lab(rgb):
    c = np.asarray(rgb, float) / 255.0; c = np.where(c > 0.04045, ((c + 0.055) / 1.055) ** 2.4, c / 12.92)
    M = np.array([[0.4124, 0.3576, 0.1805], [0.2126, 0.7152, 0.0722], [0.0193, 0.1192, 0.9505]])
    xyz = c @ M.T / np.array([0.95047, 1.0, 1.08883]); f = np.where(xyz > 0.008856, np.cbrt(xyz), 7.787 * xyz + 16 / 116)
    return np.stack([116 * f[..., 1] - 16, 500 * (f[..., 0] - f[..., 1]), 200 * (f[..., 1] - f[..., 2])], -1)
B = {  # frame: (light, leopard torso box, grass box(es))
 1015: ('sunset', (460, 840, 600, 880), {'grass_beside': (700, 1200, 1050, 1300)}),
 1255: ('sunset', (600, 850, 780, 890), {'grass_beside': (840, 1020, 1060, 1120)}),
 2401: ('sunset', (500, 830, 660, 870), {'grass_beside': (300, 1000, 800, 1100)}),
 2809: ('night', (470, 880, 600, 920), {'grass_beside': (400, 1050, 900, 1150)}),
 4681: ('night', (200, 800, 460, 860), {'grass_band_behind': (0, 800, 100, 860), 'near_grass': (50, 1500, 1050, 1700)}),
 4933: ('night', (150, 770, 380, 830), {'grass_band_behind': (0, 900, 100, 950), 'near_grass': (50, 1500, 1050, 1700)}),
}
R = {}
for f, (lt, lb, gb) in B.items():
    im = Image.open(f'board/f_{f:05d}.jpg').convert('RGB'); L = lab(np.asarray(im)); d = ImageDraw.Draw(im)
    m = lambda b: L[b[1]:b[3], b[0]:b[2]].reshape(-1, 3).mean(0)
    lm = m(lb); r = {'light': lt}
    for k, b in gb.items(): r['leopard_vs_' + k] = round(float(np.linalg.norm(lm - m(b))), 1); d.rectangle(b, outline=(255, 0, 255), width=4)
    d.rectangle(lb, outline=(0, 255, 255), width=4); im.resize((540, 960)).save(f'lg_box_{f}.jpg', quality=85); R[f] = r
print(json.dumps(R, indent=1)); json.dump(R, open('leopard_vs_grass_board.json', 'w'), indent=1)
